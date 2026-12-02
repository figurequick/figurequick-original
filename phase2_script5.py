#!/usr/bin/env python3
"""Phase 2 Script 5: add step 5b to build() — post-process all-calculators.html
after step 5 writes it from ALL_TEMPLATE (whose chrome is legacy). Applies the
unified header/footer, Pro band, and styles.min.css so a future build cannot
revert the Phase 2 patch. Run from ~/workspace/feepilot-calcvault.
"""
import re

PATH = 'build_catalog.py'
src = open(PATH, encoding='utf-8').read()

anchor = "    print('all-calculators.html written (5 sections in homepage format, 19 calculators)')\n"
assert src.count(anchor) == 1, f'step-5 anchor count {src.count(anchor)}'
step5b = anchor + """
    # 5b. Phase 2: all-calculators.html is built from ALL_TEMPLATE (legacy
    # chrome). Post-process the written file to the unified chrome so a
    # rebuild cannot revert it: new header (from NICHE_TEMPLATE, now
    # absolute-path), new footer (HOMEPAGE_FOOTER), Pro band before </main>,
    # styles.min.css for the .fq-pro-band rules.
    _ac_path = os.path.join(SITE, 'all-calculators.html')
    _ac = open(_ac_path).read()
    _new_hdr = re.search(r'<header.*?</header>', NICHE_TEMPLATE, re.S).group(0)
    _ac = re.sub(r'<header class="site-header">.*?</header>', _new_hdr, _ac, count=1, flags=re.S)
    _ac = re.sub(r'<footer class="site-footer">.*?</footer>', HOMEPAGE_FOOTER, _ac, count=1, flags=re.S)
    if 'fq-pro-band' not in _ac and '</main>' in _ac:
        _ac = _ac.replace('</main>', HOMEPAGE_PRO_BAND + '\\n</main>', 1)
    if 'styles.min.css' not in _ac:
        _m = re.search(r'<link[^>]*stylesheet[^>]*>', _ac)
        if _m:
            _ac = _ac[:_m.end()] + '\\n<link rel="stylesheet" href="/css/styles.min.css">' + _ac[_m.end():]
    open(_ac_path, 'w').write(_ac)
    print('all-calculators.html unified chrome applied (Phase 2 step 5b)')
"""
src = src.replace(anchor, step5b)
open(PATH, 'w', encoding='utf-8').write(src)
print('WROTE', PATH)
print('step 5b inserted')
