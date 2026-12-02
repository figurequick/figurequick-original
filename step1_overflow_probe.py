"""Step 1.4 overflow probe: tdee-macro + bmi at 390px over http.
Reports documentElement.scrollWidth AND every element whose right edge
exceeds the viewport (content-visibility can hide .explainer overflow from
scrollWidth, so measure rects directly).
"""
import json
import sys
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8123/'
SLUGS = ['tdee-macro-calculator', 'bmi-calculator']

JS = """() => {
  const vw = window.innerWidth;
  const out = {scrollWidth: document.documentElement.scrollWidth, innerWidth: vw, wide: []};
  for (const e of document.querySelectorAll('body *')) {
    const r = e.getBoundingClientRect();
    if (r.width > vw + 1 && r.width > 0) {
      const cls = (e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className || '').toString();
      out.wide.push({tag: e.tagName, id: e.id || '', cls: cls.slice(0, 80),
                     w: Math.round(r.width), right: Math.round(r.right),
                     text: (e.textContent || '').trim().slice(0, 40)});
    }
  }
  out.wide = out.wide.slice(0, 15);
  return out;
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for slug in SLUGS:
        pg = b.new_page(viewport={'width': 390, 'height': 844})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + slug + '.html', wait_until='networkidle')
        pg.wait_for_timeout(500)
        r = pg.evaluate(JS)
        print(f'== {slug} ==')
        print(f'  scrollWidth={r["scrollWidth"]} innerWidth={r["innerWidth"]} consoleErrors={len(errs)}')
        for w in r['wide']:
            print(f'  WIDE {w["tag"]}#{w["id"]} .{w["cls"]} w={w["w"]} right={w["right"]} text={w["text"]!r}')
        pg.close()
    b.close()
print('probe done')
