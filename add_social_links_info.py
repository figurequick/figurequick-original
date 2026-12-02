#!/usr/bin/env python3
"""Add social links to the 7 info pages' plain <footer> (they lack class="site-footer").
Inserts the 4 social links right after the sitemap link in the footer's links div.
Skips media-kit.html (print document). Idempotent."""
import glob

SOCIAL = ('\n <a href="https://www.linkedin.com/in/figurequick/" target="_blank" rel="me noopener">LinkedIn</a>'
          '\n <a href="https://www.facebook.com/profile.php?id=61596327165375" target="_blank" rel="me noopener">Facebook</a>'
          '\n <a href="https://x.com/thefigurequick" target="_blank" rel="me noopener">X</a>'
          '\n <a href="https://www.reddit.com/user/HoneydewEntire6691/" target="_blank" rel="me noopener">Reddit</a>')

PAGES = ['404', 'about', 'advertise', 'affiliate-disclosure',
         'marketplace-fee-comparison-chart', 'privacy-policy', 'terms-of-service']

for name in PAGES:
    f = f'site/{name}.html'
    s = open(f, encoding='utf-8').read()
    if 'social-links' in s or 'linkedin.com/in/figurequick' in s:
        print(f'{f}: already has social links — skipped')
        continue
    # Anchor: the sitemap link line (two variants across the 7 pages)
    for anchor in (' <a href="./sitemap.xml">Sitemap (136 Pages)</a>',
                   ' <a href="./sitemap.xml">Sitemap</a>'):
        if anchor in s:
            s = s.replace(anchor, anchor + SOCIAL, 1)
            open(f, 'w', encoding='utf-8').write(s)
            print(f'{f}: social links added after sitemap link')
            break
    else:
        print(f'WARNING: {f}: no sitemap anchor found — skipped')
