#!/usr/bin/env python3
"""Add the FigureQuick Stripe Climate link (https://climate.stripe.com/T1NN69)
to the site footer (after the newsletter line, all pages + templates),
the About page footer, and the media-kit contact block (both copies).
Run once; asserts counts."""
import pathlib

ROOT = pathlib.Path('/home/hatch/workspace/feepilot-calcvault')
SITE = ROOT / 'site'
CLIMATE_URL = 'https://climate.stripe.com/T1NN69'

NEWS_PARA = ('<p class="footer-newsletter">Get the free '
    '<a href="https://figurequick.beehiiv.com/subscribe" target="_blank" rel="noopener">'
    'Home Buying Numbers Checklist</a> — join the weekly email.</p>')
CLIMATE_PARA = (f'<p class="footer-climate">FigureQuick contributes 1% of revenue to permanent '
    f'carbon removal — <a href="{CLIMATE_URL}" target="_blank" rel="noopener">'
    f'our Stripe Climate commitment</a>.</p>')

def replace(path, old, new, expect=1):
    t = path.read_text()
    n = t.count(old)
    assert n == expect, f'{path}: expected {expect} occurrence(s), found {n}'
    path.write_text(t.replace(old, new))
    return n

# 1. build_catalog.py templates (3 copies of the newsletter paragraph)
replace(ROOT / 'build_catalog.py', NEWS_PARA, NEWS_PARA + '\n' + CLIMATE_PARA, expect=3)
print('build_catalog.py: 3 template footers updated')

# 2. All built site files carrying the newsletter line
files = sorted(p for p in SITE.rglob('*.html') if NEWS_PARA in p.read_text())
print(f'site files with newsletter line: {len(files)}')
for p in files:
    replace(p, NEWS_PARA, NEWS_PARA + '\n' + CLIMATE_PARA, expect=1)
print(f'site files updated: {len(files)}')

# 3. About page footer (custom footer, no newsletter line): add under the
# compliance notice in the left footer div.
about = SITE / 'about.html'
old_notice = ('Some partner links may earn a referral commission (FTC 16 CFR Part 255). '
    'All calculations execute 100% locally in your browser.\n </span>')
new_notice = ('Some partner links may earn a referral commission (FTC 16 CFR Part 255). '
    'All calculations execute 100% locally in your browser.\n </span>\n'
    ' <span style="display:block;margin-top:4px;font-size:0.78rem;line-height:1.45;">\n'
    f' FigureQuick contributes 1% of revenue to permanent carbon removal — '
    f'<a href="{CLIMATE_URL}" target="_blank" rel="noopener">our Stripe Climate commitment</a>.\n'
    ' </span>')
replace(about, old_notice, new_notice, expect=1)
print('about.html: footer updated')

# 4. Media kit contact block, both HTML copies (after the Stripe line added
# for the Stripe profile link).
old_contact = '<b>Stripe:</b> stripe.com/@figurequick</p>'
new_contact = ('<b>Stripe:</b> stripe.com/@figurequick<br>\n'
               f'    <b>Climate:</b> 1% of revenue to carbon removal — climate.stripe.com/T1NN69</p>')
for mk in (SITE / 'media-kit.html',
           pathlib.Path('/home/hatch/workspace/your_files/figurequick-media-kit/media-kit.html')):
    replace(mk, old_contact, new_contact, expect=1)
    print(f'{mk}: contact block updated')

print('DONE — climate link applied')
