#!/usr/bin/env python3
"""Mobile/desktop verifier for FigureQuick calculator pages (UX P0 gate).

Runs the BUILT page (local file:// — Playwright here cannot reach live URLs:
the egress proxy rejects Chromium's CONNECT) at exact viewports and checks:
  * every visible interactive element (button, a.btn, input, select, textarea)
    is >= 44px tall AND >= 44px wide (Jacob's touch-target rule)
  * button text is centred (computed text-align == center, or flex
    justify-content == center)
  * no horizontal overflow (documentElement.scrollWidth == innerWidth)
  * no console errors / page errors on load
  * screenshots per viewport

Usage:
  ~/workspace/.venv-playwright/bin/python verify_mobile.py <slug> [--widths 360,390,768,1440] [--url <live-or-file-url>]
  Default URL is the local built page: file://.../site/<slug>.html
  Screenshots + JSON report go to
  ~/workspace/goals/feepilot-calcvault-site-launch/hidden_files/mobile-verify/<slug>/

Exit code 0 = all checks pass at every width; 1 = any failure.
Requires: ~/workspace/.venv-playwright (Playwright + stock Chromium).
"""
import json
import sys
from pathlib import Path

SITE = Path.home() / "workspace" / "feepilot-calcvault" / "site"
OUT_ROOT = Path.home() / "workspace" / "goals" / "feepilot-calcvault-site-launch" / "hidden_files" / "mobile-verify"

MEASURE_JS = """() => {
  const els = [...document.querySelectorAll('button, a.btn, input, select, textarea, [role="button"]')]
    .filter(e => e.offsetParent !== null && !e.disabled);
  const rows = els.map(e => {
    const r = e.getBoundingClientRect();
    const cs = getComputedStyle(e);
    const label = (e.id ? '#' + e.id : '') + (e.textContent || e.value || '').trim().slice(0, 40);
    return {
      tag: e.tagName, label,
      w: Math.round(r.width), h: Math.round(r.height),
      textAlign: cs.textAlign, justifyContent: cs.justifyContent,
      display: cs.display,
    };
  });
  const wide = [...document.querySelectorAll('body *')].filter(e => {
    const r = e.getBoundingClientRect();
    return r.width > window.innerWidth + 1 && r.width > 0;
  }).slice(0, 10).map(e => ({
    tag: e.tagName, cls: (e.className.baseVal !== undefined ? e.className.baseVal : e.className || '').toString().slice(0, 50),
    w: Math.round(e.getBoundingClientRect().width),
  }));
  return {
    innerWidth: window.innerWidth,
    scrollWidth: document.documentElement.scrollWidth,
    scrollHeight: document.documentElement.scrollHeight,
    elements: rows, overflowing: wide,
    title: document.title,
  };
}"""


def check_width(page, url, width, out_dir):
    page.set_viewport_size({"width": width, "height": 800})
    errors = []
    # Resource-load failures for external hosts (GTM, Clarity, fonts) are
    # environmental here: this Chromium cannot reach the network (the egress
    # proxy rejects its CONNECT), so they are recorded, not failed on. Real
    # JS errors (pageerror, console errors from the page's own scripts) fail.
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" and "Failed to load resource" not in m.text else None)
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2500)
    m = page.evaluate(MEASURE_JS)
    page.screenshot(path=str(out_dir / f"{width}.png"), full_page=False)
    fails = []
    for el in m["elements"]:
        if el["h"] < 44:
            fails.append(f"{el['tag']} {el['label']} height {el['h']}px < 44")
        if el["w"] < 44:
            fails.append(f"{el['tag']} {el['label']} width {el['w']}px < 44")
        centered = (el["textAlign"] == "center") or (el["justifyContent"] == "center")
        if el["tag"] in ("BUTTON", "A") and not centered:
            fails.append(f"{el['tag']} {el['label']} text not centred (text-align={el['textAlign']}, justify-content={el['justifyContent']})")
    if m["scrollWidth"] > m["innerWidth"]:
        fails.append(f"horizontal overflow: scrollWidth {m['scrollWidth']} > innerWidth {m['innerWidth']}")
        for o in m["overflowing"]:
            fails.append(f"  overflowing element: {o['tag']}.{o['cls']} width {o['w']}px")
    fails.extend(errors)
    return {"width": width, "title": m["title"], "elements_checked": len(m["elements"]),
            "scrollWidth": m["scrollWidth"], "fails": fails}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    slug = sys.argv[1]
    widths = [360, 390, 768, 1440]
    url = None
    for a in sys.argv[2:]:
        if a.startswith("--widths="):
            widths = [int(x) for x in a.split("=", 1)[1].split(",")]
        elif a.startswith("--url="):
            url = a.split("=", 1)[1]
    url = url or f"file://{SITE}/{slug}.html"
    out_dir = OUT_ROOT / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    results = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page()
        for w in widths:
            results.append(check_width(pg, url, w, out_dir))
        b.close()
    report = {"slug": slug, "url": url, "results": results,
              "pass": all(not r["fails"] for r in results)}
    (out_dir / "report.json").write_text(json.dumps(report, indent=2))
    for r in results:
        status = "PASS" if not r["fails"] else "FAIL"
        print(f"[{status}] {r['width']}px — {r['elements_checked']} interactive elements, scrollWidth {r['scrollWidth']}")
        for f in r["fails"]:
            print(f"    - {f}")
    print(f"Report + screenshots: {out_dir}")
    sys.exit(0 if report["pass"] else 1)


if __name__ == "__main__":
    main()
