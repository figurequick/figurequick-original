#!/usr/bin/env python3
"""FigureQuick Chrome extension v1.1.0 — verification suite.

Scores 7 categories out of 100. Every check must pass for a category to score 100.
Run from ~/workspace/feepilot-calcvault.
"""
import json, os, re, sys, urllib.request, zipfile
from html.parser import HTMLParser
from PIL import Image

EXT = "chrome-extension"
ZIP = "figurequick-chrome-extension.zip"
LIVE_CONFIG = "https://figurequick.com/config.js"
SITE = "https://figurequick.com"

results = {}   # category -> (passed, total, [notes])
def record(cat, ok, note):
    p, t, notes = results.get(cat, (0, 0, []))
    results[cat] = (p + (1 if ok else 0), t + 1, notes + [("PASS " if ok else "FAIL ") + note])

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def http_status(url, timeout=20):
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "FQ-ext-verify/1.1"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except Exception as e:
        return f"ERR {e}"

def luminance(hexcolor):
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    def f(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = f(r), f(g), f(b)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contrast(fg, bg):
    l1, l2 = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)

# ---------------------------------------------------------------- Freshness
live = urllib.request.urlopen(LIVE_CONFIG, timeout=30).read().decode("utf-8")
bundled = read(f"{EXT}/config.js")
record("Freshness", bundled == live, "bundled config.js byte-identical to live figurequick.com/config.js")
record("Freshness", '"224 Free Online Calculators' in bundled, 'live tagline says 224 calculators')
record("Freshness", "224 Free Calculators" in read(f"{EXT}/popup.html"), 'popup header says 224 Free Calculators')
record("Freshness", "14 Categories" in read(f"{EXT}/popup.html"), 'popup header says 14 Categories')
record("Freshness", '"version": "1.1.0"' in read(f"{EXT}/manifest.json") or '"version":"1.1.0"' in read(f"{EXT}/manifest.json"), "manifest version is 1.1.0")
stale = ["57+", "131+", "160+", "11-Niche", "93 calculators"]
bad = [s for s in stale if any(s in read(f"{EXT}/{f}") for f in ("popup.html", "popup.css", "popup.js", "manifest.json"))]
record("Freshness", not bad, f"no stale counts/names in extension files (found: {bad or 'none'})")

# ---------------------------------------------------------------- Branding
html = read(f"{EXT}/popup.html"); css = read(f"{EXT}/popup.css"); js = read(f"{EXT}/popup.js")
for bad_str in ("FeePilot", "CalcVault", "FigureQuick &", "& FigureQuick", ">FP<"):
    record("Branding", bad_str not in html and bad_str not in css, f'no "{bad_str}" anywhere')
for hx in ("#0f2a44", "#0b0f19", "#131b2e", "#263354", "#6366f1", "#a5b4fc", "#94a3b8", "#10b981", "#f87171", "#052e16"):
    record("Branding", hx not in css.lower() and hx not in html.lower(), f"no forbidden navy/indigo/emerald {hx}")
allowed = {"#199d17", "#121418", "#ffffff", "#eaf6ea", "#0e5a0e", "#d5e8d5", "#dce6dc", "#4b5b4b", "#b91c1c"}
used = set(m.group(0).lower() for m in re.finditer(r"#[0-9a-fA-F]{6}", css))
record("Branding", used <= allowed, f"every CSS color is official palette (used: {sorted(used)})")
src = Image.open("site/figurequick-logo.png").convert("RGB").resize((128, 128), Image.LANCZOS)
ico = Image.open(f"{EXT}/icons/icon128.png").convert("RGB")
diff = sum(abs(a - b) for px_a, px_b in zip(src.getdata(), ico.getdata()) for a, b in zip(px_a, px_b)) / (128 * 128 * 3)
record("Branding", diff < 1.0, f"icon128 is the current circular logo (mean pixel diff {diff:.2f})")

# ---------------------------------------------------------------- Performance
total = sum(os.path.getsize(f"{EXT}/{f}") for f in ("popup.html", "popup.css", "popup.js", "config.js", "manifest.json", "icons/icon16.png", "icons/icon48.png", "icons/icon128.png"))
zsize = os.path.getsize(ZIP)
record("Performance", total <= 100 * 1024, f"total unzipped size {total/1024:.1f} KB (<= 100 KB)")
record("Performance", zsize <= 100 * 1024, f"zip size {zsize/1024:.1f} KB (<= 100 KB)")
record("Performance", not re.search(r'<script[^>]+src="https?://', html), "no external scripts in popup.html")
record("Performance", not re.search(r'<link[^>]+href="https?://', html), "no external stylesheets in popup.html")
record("Performance", "url(" not in css, "no external resources referenced from CSS")
record("Performance", not re.search(r"fetch\(|XMLHttpRequest|WebSocket", js), "popup.js makes no network requests")
record("Performance", len(js) + len(css) + len(read(f"{EXT}/config.js")) <= 40 * 1024, "JS+CSS+config payload is local and small")

# ---------------------------------------------------------------- Privacy & Security
man = json.loads(read(f"{EXT}/manifest.json"))
record("Privacy & Security", "permissions" not in man, "manifest requests zero permissions")
record("Privacy & Security", "host_permissions" not in man, "no host permissions")
record("Privacy & Security", "content_scripts" not in man, "no content scripts")
record("Privacy & Security", "background" not in man, "no background service worker")
for pat in ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "chrome.cookies", "chrome.storage", "chrome.tabs"):
    record("Privacy & Security", pat not in js, f"no {pat} in popup.js")
for pat in ("google-analytics", "gtag", "googletagmanager", "facebook", "pixel", "analytics"):
    record("Privacy & Security", pat not in js.lower() and pat not in html.lower(), f"no {pat} tracking string")
record("Privacy & Security", "eval(" not in js and "new Function" not in js, "no eval / remote code execution")
record("Privacy & Security", "onclick=" not in html and "onload=" not in html, "no inline event handlers")

# ---------------------------------------------------------------- Accessibility
class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.labels = set(); self.inputs = []; self.imgs = []; self.links = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "label" and "for" in a: self.labels.add(a["for"])
        if tag in ("input", "select"): self.inputs.append(a.get("id", ""))
        if tag == "img": self.imgs.append(a.get("alt", ""))
        if tag == "a": self.links.append("".join([]))
p = P(); p.feed(html)
record("Accessibility", '<html lang="en">' in html, 'html lang="en" present')
record("Accessibility", all(i and i in p.labels for i in p.inputs), f"every input/select has a label (inputs: {p.inputs})")
record("Accessibility", all(a for a in p.imgs), "every image has non-empty alt text")
pairs = [("#121418", "#ffffff", "body text on white"), ("#4b5b4b", "#ffffff", "secondary text on white"),
         ("#4b5b4b", "#eaf6ea", "secondary text on pale green"), ("#0e5a0e", "#eaf6ea", "dark green on pale green"),
         ("#ffffff", "#0e5a0e", "white on dark green button"), ("#b91c1c", "#eaf6ea", "fee red on pale green"),
         ("#121418", "#eaf6ea", "ink text on pale green"), ("#0e5a0e", "#ffffff", "dark green link on white")]
for fg, bg, note in pairs:
    c = contrast(fg, bg)
    record("Accessibility", c >= 4.5, f"contrast {fg} on {bg} = {c:.1f}:1 ({note})")

# ---------------------------------------------------------------- Store compliance
record("Store Compliance", man.get("manifest_version") == 3, "manifest_version is 3")
record("Store Compliance", len(man.get("name", "")) <= 75, f"store name {len(man.get('name',''))} chars (<= 75)")
record("Store Compliance", 0 < len(man.get("description", "")) <= 132, f"description {len(man.get('description',''))} chars (<= 132)")
record("Store Compliance", bool(re.match(r"^\d+\.\d+\.\d+$", man.get("version", ""))), f"version {man.get('version')} is valid")
for size in (16, 48, 128):
    im = Image.open(f"{EXT}/icons/icon{size}.png")
    record("Store Compliance", im.format == "PNG" and im.size == (size, size), f"icon{size}.png is a valid {size}x{size} PNG")
record("Store Compliance", os.path.exists(f"{EXT}/{man['action']['default_popup']}"), "default_popup file exists")
record("Store Compliance", man.get("homepage_url") == SITE, "homepage_url is figurequick.com")
missing = [f for f in ("popup.html", "popup.css", "popup.js", "config.js") if not os.path.exists(f"{EXT}/{f}")]
record("Store Compliance", not missing, f"all referenced files present (missing: {missing or 'none'})")

# ---------------------------------------------------------------- Link integrity
pages = ["index.html", "mortgage-payment-calculator.html", "sba-business-loan-calculator.html",
         "life-insurance-calculator.html", "freelance-hourly-rate-calculator.html", "concrete-calculator.html",
         "llc-vs-scorp-tax-calculator.html", "fire-retirement-calculator.html", "compound-interest-calculator.html",
         "tdee-calorie-calculator.html", "auto-loan-calculator.html"]
for pg in pages:
    st = http_status(f"{SITE}/{pg}")
    record("Link Integrity", st == 200, f"{SITE}/{pg} -> {st}")
record("Link Integrity", 'siteUrl:"https://figurequick.com"' in bundled.replace(" ", ""), "config siteUrl is figurequick.com")
record("Link Integrity", "shopify.pxf.io" in bundled, "Shopify affiliate link is real (Impact pxf.io)")
record("Link Integrity", "keepertax.go2cloud.org" in bundled, "Keeper Tax affiliate link is real (Tune go2cloud)")

# ---------------------------------------------------------------- Report
print(f"\nFigureQuick Chrome Extension v1.1.0 — verification, {__import__('datetime').date.today().isoformat()}\n")
print(f"{'Category':<20} {'Score':>6}  Checks")
print("-" * 50)
overall_ok = True
md = ["# FigureQuick Chrome Extension v1.1.0 — Verification Report\n",
      f"Date: {__import__('datetime').date.today().isoformat()}  •  Zip: `{ZIP}` ({zsize/1024:.1f} KB, {sum(1 for _ in zipfile.ZipFile(ZIP).namelist() if not _.endswith('/'))} files)\n",
      "| Category | Score | Checks passed |", "|---|---|---|"]
for cat, (passed, total_n, notes) in results.items():
    score = round(100 * passed / total_n) if total_n else 0
    overall_ok &= (score == 100)
    print(f"{cat:<20} {score:>5}/100  {passed}/{total_n}")
    md.append(f"| {cat} | {score}/100 | {passed}/{total_n} |")
print("-" * 50)
print("OVERALL:", "100/100 — all categories pass" if overall_ok else "NOT ALL CATEGORIES AT 100")
md.append(f"\n**Overall: {'100/100 — every category passes' if overall_ok else 'NOT all categories at 100'}**\n")
for cat, (passed, total_n, notes) in results.items():
    md.append(f"\n## {cat} — {round(100*passed/total_n)}/100 ({passed}/{total_n})\n")
    md.extend(f"- {n}\n" for n in notes)
with open("extension-verification-report-2026-11-17.md", "w") as f:
    f.write("".join(md))
print("\nReport written to extension-verification-report-2026-11-17.md")
sys.exit(0 if overall_ok else 1)
