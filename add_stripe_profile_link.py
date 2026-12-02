#!/usr/bin/env python3
"""Add the FigureQuick Stripe profile link (https://stripe.com/@figurequick)
to the site: footer social row (all pages + templates), About footer row,
Advertise FTC callout, media-kit contact block (both copies), and the
index.html JSON-LD sameAs array. Run once; asserts counts."""
import pathlib, sys

ROOT = pathlib.Path('/home/hatch/workspace/feepilot-calcvault')
SITE = ROOT / 'site'
STRIPE_URL = 'https://stripe.com/@figurequick'
STRIPE_ANCHOR = f'<a href="{STRIPE_URL}" target="_blank" rel="me noopener">Stripe</a>'

OLD_PARA = ('<p class="social-links">Follow FigureQuick: '
    '<a href="https://www.linkedin.com/in/figurequick/" target="_blank" rel="me noopener">LinkedIn</a>'
    '<a href="https://www.facebook.com/profile.php?id=61596327165375" target="_blank" rel="me noopener">Facebook</a>'
    '<a href="https://x.com/thefigurequick" target="_blank" rel="me noopener">X</a>'
    '<a href="https://www.reddit.com/user/HoneydewEntire6691/" target="_blank" rel="me noopener">Reddit</a></p>')
NEW_PARA = OLD_PARA.replace('Reddit</a></p>', 'Reddit</a>' + STRIPE_ANCHOR + '</p>')
assert STRIPE_URL in NEW_PARA and NEW_PARA.count('Stripe</a>') == 1

def replace(path, old, new, expect=1):
    t = path.read_text()
    n = t.count(old)
    assert n == expect, f'{path}: expected {expect} occurrence(s) of pattern, found {n}'
    path.write_text(t.replace(old, new))
    return n

# 1. build_catalog.py templates (3 copies of the footer paragraph)
n = replace(ROOT / 'build_catalog.py', OLD_PARA, NEW_PARA, expect=3)
print(f'build_catalog.py: {n} template paragraphs updated')

# 2. All built site files carrying the footer paragraph
files = sorted(p for p in SITE.rglob('*.html') if OLD_PARA in p.read_text())
print(f'site files with footer paragraph: {len(files)}')
for p in files:
    replace(p, OLD_PARA, NEW_PARA, expect=1)
print(f'site files updated: {len(files)}')

# 3. About page footer link row (different markup: one link per line)
about = SITE / 'about.html'
old_a = '<a href="https://www.reddit.com/user/HoneydewEntire6691/" target="_blank" rel="me noopener">Reddit</a>'
assert OLD_PARA not in about.read_text(), 'about.html unexpectedly contains the full paragraph'
replace(about, old_a, old_a + '\n ' + STRIPE_ANCHOR, expect=1)
print('about.html: footer row updated')

# 4. index.html JSON-LD sameAs
idx = SITE / 'index.html'
old_sameas = '          "https://www.reddit.com/user/HoneydewEntire6691/"\n        ]'
new_sameas = ('          "https://www.reddit.com/user/HoneydewEntire6691/",\n'
              f'          "{STRIPE_URL}"\n        ]')
replace(idx, old_sameas, new_sameas, expect=1)
print('index.html: sameAs updated')

# 5. Advertise page FTC callout — link the word Stripe
adv = SITE / 'advertise.html'
replace(adv, 'via Stripe/Merchant of Record',
        f'via <a href="{STRIPE_URL}" target="_blank" rel="noopener">Stripe</a>/Merchant of Record',
        expect=1)
print('advertise.html: FTC callout updated')

# 6. Media kit contact block, both HTML copies
old_contact = '<b>LinkedIn:</b> linkedin.com/in/figurequick</p>'
new_contact = ('<b>LinkedIn:</b> linkedin.com/in/figurequick<br>\n'
               f'    <b>Stripe:</b> stripe.com/@figurequick</p>')
for mk in (SITE / 'media-kit.html',
           pathlib.Path('/home/hatch/workspace/your_files/figurequick-media-kit/media-kit.html')):
    replace(mk, old_contact, new_contact, expect=1)
    print(f'{mk}: contact block updated')

print('DONE — all placements applied')
