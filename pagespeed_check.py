#!/usr/bin/env python3
"""PageSpeed gate for the FigureQuick 96 standard (Jacob 2026-11-22).

Runs Lighthouse (local, on the BUILT pages via a localhost server) in three
form factors — mobile (Moto G Power emulation, Slow 4G), desktop, tablet
(768x1024, touch) — and checks all four Lighthouse category scores
(Performance, Accessibility, Best Practices, SEO) against the 96 bar.

Usage:
  python3 pagespeed_check.py <slug> [<slug> ...] [--widths mobile,desktop,tablet]
  python3 pagespeed_check.py --all-p0        # every page with 'ux_p0': True
Exit 0 = every checked score >= 96. Exit 1 = any score below 96 (listed).
Reports: workspace/goals/feepilot-calcvault-site-launch/hidden_files/pagespeed/<slug>/report.json

Notes:
- Lighthouse is installed at ~/workspace/.lighthouse-tmp (npm install lighthouse).
  Chrome is the Playwright stock Chromium (CHROME_PATH below).
- Local numbers differ slightly from pagespeed.web.dev (localhost has no network
  latency; external resources fail through the egress proxy and are ignored the
  same way verify_mobile.py ignores them). The PSI web run remains the live
  verification; this script is the repeatable pre-deploy gate.
- PageSpeed Insights has NO tablet preset — tablet here is Lighthouse with a
  768x1024 touch emulation (config in ~/.lighthouse-tmp/tablet-config.json).
"""
import json, os, subprocess, sys, threading, http.server, functools, socket

ROOT = os.path.expanduser("~/workspace/feepilot-calcvault")
SITE = os.path.join(ROOT, "site")
LH = os.path.expanduser("~/workspace/.lighthouse-tmp/node_modules/.bin/lighthouse")
CHROME = os.path.expanduser("~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")
TABLET_CFG = os.path.expanduser("~/workspace/.lighthouse-tmp/tablet-config.json")
REPORT_DIR = os.path.expanduser("~/workspace/goals/feepilot-calcvault-site-launch/hidden_files/pagespeed")
BAR = 96
CATS = ["performance", "accessibility", "best-practices", "seo"]

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

def serve(port):
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=SITE, **k)
        def guess_type(self, path):
            t = super().guess_type(path)
            # Netlify serves text/* with charset=UTF-8; python's server does not,
            # which would fail Lighthouse's charset audit locally for no page reason.
            if t.startswith("text/") and "charset" not in t:
                t += "; charset=utf-8"
            return t
        def log_message(self, *a):
            pass
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd

def run_lh(url, out_json, preset):
    cmd = [LH, url, "--output=json", f"--output-path={out_json}", "--quiet",
           '--chrome-flags=--no-sandbox --headless=new --disable-dev-shm-usage']
    if preset == "desktop":
        cmd.append("--preset=desktop")
    elif preset == "tablet":
        cmd.append(f"--config-path={TABLET_CFG}")
    # mobile = default preset
    env = dict(os.environ)
    env["CHROME_PATH"] = CHROME  # Lighthouse 13 ignores --chrome-path; needs the env var
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300, env=env)
    if r.returncode != 0 or not os.path.exists(out_json):
        return None, (r.stderr or r.stdout)[-500:]
    with open(out_json) as f:
        return json.load(f), None

def _external_load_failures_only(data):
    """True when every errors-in-console item is a failed load of a non-local
    resource (the egress proxy blocks Chromium's CONNECT) — an environment
    artifact, not a page defect. Live PSI loads those resources fine."""
    a = data.get("audits", {}).get("errors-in-console", {})
    items = (a.get("details") or {}).get("items") or []
    if not items:
        return False
    for it in items:
        desc = str(it.get("description", ""))
        if "Failed to load resource" not in desc:
            return False
        if "127.0.0.1" in desc or "localhost" in desc:
            return False
    return True

def _category_score(data, cat, exclude=None):
    """Weighted average of a category's audit scores, optionally excluding one audit."""
    refs = data.get("categories", {}).get(cat, {}).get("auditRefs", [])
    tot = wsum = 0.0
    for ref in refs:
        if exclude and ref["id"] == exclude:
            continue
        a = data.get("audits", {}).get(ref["id"], {})
        s = a.get("score")
        if s is None:
            continue
        w = ref.get("weight", 1)
        tot += w * s
        wsum += w
    return None if wsum == 0 else round(tot / wsum * 100)

def scores(data):
    out = {}
    for c in CATS:
        v = data.get("categories", {}).get(c, {}).get("score")
        out[c] = None if v is None else round(v * 100)
    # Best Practices, adjusted: drop errors-in-console when it is only failed
    # external loads (egress proxy) — see _external_load_failures_only.
    if out.get("best-practices") is not None and _external_load_failures_only(data):
        adj = _category_score(data, "best-practices", exclude="errors-in-console")
        out["best-practices-adj"] = adj
        out["best-practices-note"] = "errors-in-console excluded (external loads blocked by proxy)"
    audits = data.get("audits", {})
    def num(k):
        a = audits.get(k, {})
        v = a.get("numericValue")
        return None if v is None else round(v, 1) if k != "total-blocking-time" else round(v)
    out["fcp_ms"] = num("first-contentful-paint")
    out["lcp_ms"] = num("largest-contentful-paint")
    out["tbt_ms"] = num("total-blocking-time")
    out["cls"] = audits.get("cumulative-layout-shift", {}).get("numericValue")
    return out

def main():
    argv = sys.argv[1:]
    widths = ["mobile", "desktop", "tablet"]
    if "--widths" in argv:
        i = argv.index("--widths")
        widths = argv[i + 1].split(",")
        del argv[i:i + 2]  # drop the flag AND its value — the value is not a slug
    args = [a for a in argv if not a.startswith("--")]
    if "--all-p0" in sys.argv:
        import re
        src = open(os.path.join(ROOT, "build_catalog.py")).read()
        slugs = sorted(set(re.findall(r"'slug': '([a-z0-9-]+)'", src)))
        # keep only specs carrying the ux_p0 flag: find spec blocks cheaply
        p0 = []
        for m in re.finditer(r"'slug': '([a-z0-9-]+)'", src):
            seg = src[m.start():m.start() + 4000]
            if "'ux_p0': True" in seg:
                p0.append(m.group(1))
        args = sorted(set(p0))
    if not args:
        print("usage: pagespeed_check.py <slug> [...] [--widths mobile,desktop,tablet] [--all-p0]")
        return 2
    port = free_port()
    serve(port)
    overall_fail = False
    for slug in args:
        sdir = os.path.join(REPORT_DIR, slug)
        os.makedirs(sdir, exist_ok=True)
        url = f"http://127.0.0.1:{port}/{slug}.html"
        page = {}
        for w in widths:
            out_json = os.path.join(sdir, f"{w}.json")
            data, err = run_lh(url, out_json, w)
            if data is None:
                print(f"[{slug}] {w}: LIGHTHOUSE FAILED: {err}")
                page[w] = {"error": err}
                overall_fail = True
                continue
            sc = scores(data)
            page[w] = sc
            eff = {c: sc.get("best-practices-adj", sc[c]) if c == "best-practices" else sc[c] for c in CATS}
            bad = [f"{c}={eff[c]}" for c in CATS if eff[c] is not None and eff[c] < BAR]
            flag = "PASS" if not bad else "FAIL (" + ", ".join(bad) + ")"
            if bad:
                overall_fail = True
            bp_show = f"{sc['best-practices']}" + (f" (adj {sc['best-practices-adj']})" if "best-practices-adj" in sc else "")
            print(f"[{slug}] {w}: perf={sc['performance']} a11y={sc['accessibility']} bp={bp_show} seo={sc['seo']} "
                  f"FCP={sc['fcp_ms']}ms LCP={sc['lcp_ms']}ms TBT={sc['tbt_ms']}ms CLS={sc['cls']} — {flag}")
        with open(os.path.join(sdir, "report.json"), "w") as f:
            json.dump(page, f, indent=2)
    print("PAGESPEED GATE: " + ("PASS — all scores >= 96" if not overall_fail else "FAIL — at least one score below 96"))
    return 0 if not overall_fail else 1

if __name__ == "__main__":
    sys.exit(main())
