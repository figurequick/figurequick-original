#!/usr/bin/env python3
"""Add FigureQuick social links to the site footer (all templates + all static pages)
and update the JSON-LD sameAs in index.html. Idempotent: skips files that already
have social-links. Run from ~/workspace/feepilot-calcvault."""
import glob
import os
import re

SOCIAL_P = ('<p class="social-links">Follow FigureQuick: '
            '<a href="https://www.linkedin.com/in/figurequick/" target="_blank" rel="me noopener">LinkedIn</a>'
            '<a href="https://www.facebook.com/profile.php?id=61596327165375" target="_blank" rel="me noopener">Facebook</a>'
            '<a href="https://x.com/thefigurequick" target="_blank" rel="me noopener">X</a>'
            '<a href="https://www.reddit.com/user/HoneydewEntire6691/" target="_blank" rel="me noopener">Reddit</a></p>')

DISCLAIMER = ('<p>FigureQuick is an independent financial education publisher, not a bank, '
              'lender, adviser, CPA firm, or law firm. Some partner links may earn a referral '
              'commission (FTC 16 CFR Part 255). All calculations run 100% locally in your browser.</p>')

# 1. Templates in build_catalog.py (exactly 3 occurrences of the full disclaimer)
p = 'build_catalog.py'
s = open(p, encoding='utf-8').read()
n = s.count(DISCLAIMER)
assert n == 3, f'build_catalog.py disclaimer count = {n}, expected 3'
s = s.replace(DISCLAIMER, SOCIAL_P + '\n' + DISCLAIMER)
open(p, 'w', encoding='utf-8').write(s)
print(f'build_catalog.py: {n} template footers updated')

# 2. All static/generated pages in site/ with a footer
changed, skipped, nofooter = [], [], []
for f in sorted(glob.glob('site/*.html')):
    s = open(f, encoding='utf-8').read()
    if 'site-footer' not in s:
        nofooter.append(f)
        continue
    if 'social-links' in s:
        skipped.append(f)
        continue
    if DISCLAIMER not in s:
        print(f'WARNING: {f} has a footer but no disclaimer paragraph — skipped')
        skipped.append(f)
        continue
    s = s.replace(DISCLAIMER, SOCIAL_P + '\n' + DISCLAIMER, 1)
    open(f, 'w', encoding='utf-8').write(s)
    changed.append(f)
print(f'site/*.html: {len(changed)} updated, {len(skipped)} skipped (already have links or no disclaimer), {len(nofooter)} no footer')

# 3. JSON-LD sameAs in index.html (homepage only — the only page with sameAs)
idx = 'site/index.html'
s = open(idx, encoding='utf-8').read()
old_sameas = '''        "sameAs": [
          "https://www.linkedin.com/in/figurequick"
        ]'''
new_sameas = '''        "sameAs": [
          "https://www.linkedin.com/in/figurequick",
          "https://www.facebook.com/profile.php?id=61596327165375",
          "https://x.com/thefigurequick",
          "https://www.reddit.com/user/HoneydewEntire6691/"
        ]'''
assert s.count(old_sameas) == 1, 'index.html sameAs block not found exactly once'
s = s.replace(old_sameas, new_sameas)
open(idx, 'w', encoding='utf-8').write(s)
print('site/index.html: sameAs updated to all 4 profiles')
