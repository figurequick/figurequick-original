#!/usr/bin/env python3
"""Phase 2 Script 4: normalize NICHE_TEMPLATE header to absolute paths and
hub card links to extensionless absolute paths (match the homepage pattern:
nav links .html absolute, card links extensionless absolute).
Then the build must be re-run (hubs regenerate from NICHE_TEMPLATE).
Run from ~/workspace/feepilot-calcvault.
"""
import re

PATH = 'build_catalog.py'
src = open(PATH, encoding='utf-8').read()

# 1. NICHE_TEMPLATE header: ./ -> / (header block only).
i = src.find('NICHE_TEMPLATE')
assert i != -1
h = src.find('<header', i)
j = src.find('</header>', h) + len('</header>')
hdr = src[h:j]
assert './index.html' in hdr, 'NICHE_TEMPLATE header not found'
hdr_new = hdr.replace('href="./', 'href="/')
assert hdr_new != hdr
src = src[:h] + hdr_new + src[j:]
print('NICHE_TEMPLATE header: ./ -> / (', hdr_new.count('href="/'), 'hrefs)')

# 2. render_niche_page listing: card links ./slug.html -> /slug (extensionless).
old = """        lis.append('  <li%s><a href="./%s.html">%s</a><span>%s</span></li>\\n' % (cls, c['slug'], c['title'], c['blurb']))"""
assert src.count(old) == 1, f'listing line count {src.count(old)}'
new = """        lis.append('  <li%s><a href="/%s">%s</a><span>%s</span></li>\\n' % (cls, c['slug'], c['title'], c['blurb']))"""
src = src.replace(old, new)
print('render_niche_page listing: card links -> extensionless absolute')

open(PATH, 'w', encoding='utf-8').write(src)
print('WROTE', PATH)
