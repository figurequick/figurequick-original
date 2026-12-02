#!/usr/bin/env python3
"""Phase 2 Script 1: mechanical source edits to build_catalog.py.
- category_banner_html -> return '' (kills 'Embed all N' bar on all hubs)
- render_niche_page: insert HOMEPAGE_PRO_BAND before </main> (dark slate-900 Pro band on all hubs)
- Embed popup aria-label: 'Embed all calculators' -> 'Embed these calculators'
All edits assert exactly-once (or expected-count) matches. Run from ~/workspace/feepilot-calcvault.
"""
import re, sys

PATH = 'build_catalog.py'
src = open(PATH, encoding='utf-8').read()
orig = src

def replace_once(old, new, label):
    global src
    n = src.count(old)
    assert n == 1, f"{label}: expected 1 occurrence, found {n}"
    src = src.replace(old, new)
    print(f"OK {label}")

# 1. category_banner_html -> return '' (keep the function + signature, drop the bar)
old_banner = """def category_banner_html(page, count):
    prof = CATEGORY_BANNER_PROF.get(page, 'Business owner?')
    return ('<p class="cat-banner" style="text-align:center;margin:0 0 16px;">'
            '<a data-wl-cta href="./white-label.html" style="display:inline-block;background:#157a13;color:#ffffff;font-weight:700;padding:10px 18px;border-radius:8px;text-decoration:none;">'
            '%s Embed all %d calculators on your site &rarr; $29/mo.</a></p>' % (prof, count))"""
new_banner = """def category_banner_html(page, count):
    # Phase 2 (2026-11-26): the "Embed all N calculators -> $29/mo" bar is
    # removed from every hub page. Return '' so render_niche_page emits no
    # banner (the __BANNER__ token is replaced with '').
    return ''"""
replace_once(old_banner, new_banner, "category_banner_html -> ''")

# 2. render_niche_page: insert the Pro band before </main>.
# The template ends the main content with '</main>' just before the footer.
# Insert HOMEPAGE_PRO_BAND (defined later in the file; resolved at call time).
old_ret = """    if not calcs:
        # Nothing indexable left in this category: omit the listing section
        # entirely (count line + empty <ul>) instead of shipping "0 free
        # calculators" with an empty list. The banner is omitted too — it
        # would read "Embed all 0 calculators". Intro + FAQ + footer stay.
        html = html.replace('<p>0 free calculators. Click any one to open it.</p>', '')
        html = html.replace('<ul class="niche-list" id="nicheList">\\n\\n</ul>', '')
    return html"""
new_ret = """    if not calcs:
        # Nothing indexable left in this category: omit the listing section
        # entirely (count line + empty <ul>) instead of shipping "0 free
        # calculators" with an empty list. Intro + FAQ + footer stay.
        html = html.replace('<p>0 free calculators. Click any one to open it.</p>', '')
        html = html.replace('<ul class="niche-list" id="nicheList">\\n\\n</ul>', '')
    # Phase 2 (2026-11-26): unified dark slate-900 Pro conversion band
    # above the footer on every hub page (HOMEPAGE_PRO_BAND, same markup
    # as the homepage). Inserted before </main> so it sits above the footer.
    html = html.replace('</main>', HOMEPAGE_PRO_BAND + '\\n</main>', 1)
    return html"""
replace_once(old_ret, new_ret, "render_niche_page Pro band insert")

# 3. Embed popup aria-label (all-calculators.html): 'Embed all calculators' -> 'Embed these calculators'
old_aria = "p.setAttribute('aria-label','Embed all calculators')"
new_aria = "p.setAttribute('aria-label','Embed these calculators')"
replace_once(old_aria, new_aria, "embed popup aria-label")

assert src != orig
open(PATH, 'w', encoding='utf-8').write(src)
print("WROTE", PATH)
# sanity: no 'Embed all' left in the source
assert 'Embed all' not in src, "source still contains 'Embed all'"
print("source clean of 'Embed all'")
