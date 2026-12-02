#!/usr/bin/env python3
"""Add the Stripe Climate embeddable badge (small, light) to the site footer,
right under the climate text line, plus the About page footer.
Run once; asserts counts."""
import pathlib

ROOT = pathlib.Path('/home/hatch/workspace/feepilot-calcvault')
SITE = ROOT / 'site'

CLIMATE_PARA = ('<p class="footer-climate">FigureQuick contributes 1% of revenue to permanent '
    'carbon removal — <a href="https://climate.stripe.com/T1NN69" target="_blank" rel="noopener">'
    'our Stripe Climate commitment</a>.</p>')
BADGE = ('<p class="footer-climate-badge"><iframe title="FigureQuick Stripe Climate commitment" '
    'width="380" height="38" style="border:0;max-width:100%;" '
    'src="https://climate.stripe.com/badge/3OtznW?theme=light&size=small&locale=en-US">'
    '</iframe></p>')

def replace(path, old, new, expect=1):
    t = path.read_text()
    n = t.count(old)
    assert n == expect, f'{path}: expected {expect} occurrence(s), found {n}'
    assert 'badge/3OtznW' not in t, f'{path}: badge already present'
    path.write_text(t.replace(old, new))
    return n

# 1. Templates (3 copies)
replace(ROOT / 'build_catalog.py', CLIMATE_PARA, CLIMATE_PARA + '\n' + BADGE, expect=3)
print('build_catalog.py: 3 template footers updated')

# 2. All built site files carrying the climate line
files = sorted(p for p in SITE.rglob('*.html') if CLIMATE_PARA in p.read_text())
print(f'site files with climate line: {len(files)}')
for p in files:
    replace(p, CLIMATE_PARA, CLIMATE_PARA + '\n' + BADGE, expect=1)
print(f'site files updated: {len(files)}')

# 3. About page footer (custom footer): badge under the climate span.
about = SITE / 'about.html'
old = ('<a href="https://climate.stripe.com/T1NN69" target="_blank" rel="noopener">'
       'our Stripe Climate commitment</a>.\n </span>')
new = ('<a href="https://climate.stripe.com/T1NN69" target="_blank" rel="noopener">'
       'our Stripe Climate commitment</a>.\n </span>\n'
       ' <div style="margin-top:8px;"><iframe title="FigureQuick Stripe Climate commitment" '
       'width="380" height="38" style="border:0;max-width:100%;" '
       'src="https://climate.stripe.com/badge/3OtznW?theme=light&size=small&locale=en-US">'
       '</iframe></div>')
replace(about, old, new, expect=1)
print('about.html: footer updated')

print('DONE — climate badge added')
