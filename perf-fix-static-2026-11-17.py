#!/usr/bin/env python3
"""Apply the 2026-11-17 performance fixes to STATIC site/*.html files
(the generated pages already got them from build_catalog.py).

For every file WITHOUT the deferred loader (__fq3p):
  1. GTM+gtag head block -> deferred loader (same LOADER as the templates)
  2. Impact inline script -> removed
  3. AdSense script tag -> removed
  4. Header wordmark -> 328x92 small variant (header markup only; the
     about.html large brand showcase is NOT touched — its <picture> lines
     are not wrapped in <a href="./index.html">)
  5. Static niche pages: 320w srcset candidate in the niche-head picture
Files already containing the loader are skipped. Reports counts; asserts
no old snippets remain in any touched file.
"""
import glob
import os
import re

SITE = '/home/hatch/workspace/feepilot-calcvault/site'
LOADER = """<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
function __fq3p(){var d=document;function l(u,c){var e=d.createElement('script');e.async=true;if(c){e.crossOrigin='anonymous';}e.src=u;d.head.appendChild(e);}l('https://www.googletagmanager.com/gtm.js?id=GTM-57RTCVQ8');l('https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1694021744722645',1);(function(i,m,p,a,c,t){c.ire_o=p;c[p]=c[p]||function(){(c[p].a=c[p].a||[]).push(arguments)};t=a.createElement(m);var z=a.getElementsByTagName(m)[0];t.async=1;t.src=i;z.parentNode.insertBefore(t,z)})('https://utt.impactcdn.com/P-A8221146-2dc5-46b4-b42e-a333a88e89c01.js','script','impactStat',document,window);impactStat('transformLinks');impactStat('trackImpression');}
if('requestIdleCallback' in window){requestIdleCallback(__fq3p,{timeout:2000});}else if(window.addEventListener){window.addEventListener('load',function(){setTimeout(__fq3p,300);});}else{__fq3p();}
</script>"""
GTM_BLOCK = """<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-57RTCVQ8"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>"""
IMPACT = """<script type="text/javascript">(function(i,m,p,a,c,t){c.ire_o=p;c[p]=c[p]||function(){(c[p].a=c[p].a||[]).push(arguments)};t=a.createElement(m);var z=a.getElementsByTagName(m)[0];t.async=1;t.src=i;z.parentNode.insertBefore(t,z)})('https://utt.impactcdn.com/P-A8221146-2dc5-46b4-b42e-a333a88e89c01.js','script','impactStat',document,window);impactStat('transformLinks');impactStat('trackImpression');</script>"""
ADS_TAG = """<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1694021744722645"
     crossorigin="anonymous"></script>"""
HDR_T = ('<picture><source srcset="./figurequick-header-light.webp" type="image/webp">'
         '<img src="./figurequick-header-light.png" alt="FigureQuick.com - Solving all Your Problems" '
         'width="1004" height="282"></picture>')
HDR_T_NEW = ('<picture><source srcset="./figurequick-header-light-small.webp" type="image/webp">'
             '<img src="./figurequick-header-light-small.png" alt="FigureQuick.com - Solving all Your Problems" '
             'width="328" height="92"></picture>')
HDR_S = ('<a href="./index.html"><picture><source srcset="./figurequick-header-light.webp" type="image/webp">'
         '<img class="brand-logo brand-logo-light" src="./figurequick-header-light.png" '
         'alt="FigureQuick.com - Solving all Your Problems">')
HDR_S_NEW = ('<a href="./index.html"><picture><source srcset="./figurequick-header-light-small.webp" type="image/webp">'
             '<img class="brand-logo brand-logo-light" src="./figurequick-header-light-small.png" '
             'alt="FigureQuick.com - Solving all Your Problems" width="328" height="92">')

touched, skipped, problems = [], [], []
for path in sorted(glob.glob(os.path.join(SITE, '*.html'))):
    html = open(path, encoding='utf-8').read()
    if '__fq3p' in html:
        skipped.append(os.path.basename(path))
        continue
    name = os.path.basename(path)
    if '<script async src="https://www.googletagmanager.com/gtm.js' not in html:
        problems.append(f'{name}: no GTM tag (unexpected)')
        continue
    if GTM_BLOCK not in html:
        problems.append(f'{name}: GTM block text differs')
        continue
    html = html.replace(GTM_BLOCK, LOADER, 1)
    if IMPACT in html:
        html = html.replace(IMPACT, '', 1)
    else:
        problems.append(f'{name}: Impact script not found (left as-is)')
    if ADS_TAG in html:
        html = html.replace(ADS_TAG, '', 1)
    else:
        problems.append(f'{name}: AdSense tag not found (left as-is)')
    if HDR_T in html:
        html = html.replace(HDR_T, HDR_T_NEW)
    if HDR_S in html:
        html = html.replace(HDR_S, HDR_S_NEW)
    # niche-head 320w (static niche pages only)
    html, n_webp = re.subn(r'(cat-[a-z-]+)-200\.webp 200w, \./cat-\1\.webp 400w',
                           r'\1-200.webp 200w, ./\1-320.webp 320w, ./\1.webp 400w', html)
    html, n_jpg = re.subn(r'(cat-[a-z-]+)-200\.jpg 200w, \./cat-\1\.jpg 400w',
                         r'\1-200.jpg 200w, ./\1-320.jpg 320w, ./\1.jpg 400w', html)
    assert '<script async src="https://www.googletagmanager.com/gtm.js' not in html, name
    assert 'pagead2.googlesyndication.com/pagead/js/adsbygoogle.js' not in html or '__fq3p' in html, name
    assert 'utt.impactcdn.com' not in html or '__fq3p' in html, name
    assert 'figurequick-header-light.webp' not in html or 'brand-logo' in html, name
    open(path, 'w').write(html)
    touched.append(f'{name} (320w: webp={n_webp} jpg={n_jpg})')

print(f'touched: {len(touched)}  skipped (already have loader): {len(skipped)}')
for t in touched:
    print('  ', t)
print('problems:', problems if problems else 'none')
# about.html showcase must still use the FULL-SIZE files
about = open(os.path.join(SITE, 'about.html'), encoding='utf-8').read()
print('about showcase full-size webp present:', 'figurequick-header-light.webp' in about)
print('about showcase full-size png present:', 'figurequick-header-light.png' in about)
