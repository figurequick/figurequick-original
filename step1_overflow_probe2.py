"""Step 1.4 targeted probe: find what widens tdee/bmi to 502/478 at 390px.
Scrolls through the page to force .explainer layout, then reports:
- documentElement.scrollWidth
- the #guideSections rect and the table's parent chain
- every element with right edge > 390 (after scrolling into view)
"""
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8123/'
SLUGS = ['tdee-macro-calculator', 'bmi-calculator']

JS = """() => {
  const vw = window.innerWidth;
  const out = {scrollWidth: document.documentElement.scrollWidth, vw, wide: [], guide: null};
  // force layout of everything by scrolling to bottom then top
  window.scrollTo(0, document.body.scrollHeight);
  window.scrollTo(0, 0);
  const gs = document.getElementById('guideSections');
  if (gs) {
    const r = gs.getBoundingClientRect();
    const t = gs.querySelector('table');
    out.guide = {gsW: Math.round(r.width), gsRight: Math.round(r.right),
                 gsOverflowX: getComputedStyle(gs).overflowX,
                 tableW: t ? Math.round(t.getBoundingClientRect().width) : null,
                 tableParent: t ? t.parentElement.tagName + '#' + (t.parentElement.id||'') + '.' + (t.parentElement.className||'').toString().slice(0,40) : null};
  }
  for (const e of document.querySelectorAll('body *')) {
    const r = e.getBoundingClientRect();
    if (r.right > vw + 1 && r.width > 0) {
      const cls = (e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className || '').toString();
      out.wide.push({tag: e.tagName, id: e.id || '', cls: cls.slice(0, 60),
                     w: Math.round(r.width), right: Math.round(r.right),
                     text: (e.textContent || '').trim().slice(0, 30)});
    }
  }
  out.wide = out.wide.slice(0, 20);
  out.scrollWidthAfter = document.documentElement.scrollWidth;
  return out;
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for slug in SLUGS:
        pg = b.new_page(viewport={'width': 390, 'height': 844})
        pg.goto(BASE + slug + '.html', wait_until='networkidle')
        pg.wait_for_timeout(800)
        r = pg.evaluate(JS)
        print(f'== {slug} ==')
        print(f'  scrollWidth={r["scrollWidth"]} -> after scroll {r["scrollWidthAfter"]} vw={r["vw"]}')
        print(f'  guide: {r["guide"]}')
        for w in r['wide']:
            print(f'  WIDE {w["tag"]}#{w["id"]} .{w["cls"]} w={w["w"]} right={w["right"]} text={w["text"]!r}')
        pg.close()
    b.close()
print('probe done')
