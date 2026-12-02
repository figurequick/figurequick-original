#!/usr/bin/env python3
"""Phase 2 Script 3b: Variant C header/footer sweep.
Variant C = same classes as the new chrome but WITHOUT the id attribute
(<header class="sticky top-0 ..."> and <footer class="border-t ...">).
These 12 pages have the old nav (Login + Start Free pills) inside an
otherwise-new-looking header, so Script 3's id-anchored regex missed them.
Also sweeps site-wide for any other Variant C header/footer.
Run from ~/workspace/feepilot-calcvault.
"""
import re, os, glob

SITE = 'site'
NEW_HEADER = open('/tmp/new_header.html').read()
NEW_FOOTER = open('/tmp/new_footer.html').read()

# Variant C header: <header class="sticky top-0 z-40 ..."> WITHOUT id="siteHeader".
# Match any <header ...> that is NOT the new one (no id=siteHeader) and replace.
HDR_C = re.compile(r'<header class="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-slate-200">.*?</header>', re.S)
# Variant C footer: <footer class="border-t border-slate-200 ..."> WITHOUT id.
FTR_C = re.compile(r'<footer class="border-t border-slate-200 py-8 px-4 sm:px-6 lg:px-8(?: mt-8)?">.*?</footer>', re.S)

targets = ['about.html', 'calculators.html', 'contact.html', 'cookie-policy.html',
    'for-business.html', 'guides.html', 'login.html', 'methodology.html',
    'pricing.html', 'privacy.html', 'terms.html',
    'guides/cost-of-waiting-2026.html']

log = []
for rel in targets:
    p = os.path.join(SITE, rel)
    src = open(p, encoding='utf-8').read()
    orig = src
    notes = []
    m = HDR_C.search(src)
    if m:
        src = src[:m.start()] + NEW_HEADER + src[m.end():]
        notes.append('header C->new')
    else:
        notes.append('header C not found')
    m2 = FTR_C.search(src)
    if m2:
        src = src[:m2.start()] + NEW_FOOTER + src[m2.end():]
        notes.append('footer C->new')
    else:
        notes.append('footer C not found')
    if src != orig:
        open(p, 'w', encoding='utf-8').write(src)
    log.append(f'{rel}: {"; ".join(notes)}')

# Site-wide sweep: any other file still carrying a Variant C header/footer?
print('\n'.join(log))
print('\n=== site-wide sweep for remaining Variant C ===')
remaining_h = []
remaining_f = []
for p in sorted(glob.glob(f'{SITE}/**/*.html', recursive=True)):
    s = open(p, encoding='utf-8').read()
    if HDR_C.search(s):
        remaining_h.append(p)
    if FTR_C.search(s):
        remaining_f.append(p)
print('files with Variant C header:', remaining_h if remaining_h else 'NONE')
print('files with Variant C footer:', remaining_f if remaining_f else 'NONE')
print()
print('=== site-wide: any <header> that is not NEW_HEADER? ===')
bad_h = []
for p in sorted(glob.glob(f'{SITE}/**/*.html', recursive=True)):
    s = open(p, encoding='utf-8').read()
    for m in re.finditer(r'<header.*?</header>', s, re.S):
        if m.group(0) != NEW_HEADER:
            bad_h.append((p, m.group(0)[:80]))
            break
print('files with non-new header:', [b[0] for b in bad_h] if bad_h else 'NONE')
for b in bad_h[:10]:
    print('  ', b[0], '->', repr(b[1]))
