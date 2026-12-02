#!/usr/bin/env python3
"""Performance fixes for build_catalog.py templates (2026-11-17).

- Defer GTM + AdSense + Impact behind requestIdleCallback (was: async in
  <head>, competing with first paint on Slow 4G). The dataLayer/gtag init
  stays inline so the queue works when GTM loads.
- Header wordmark: use the 328x92 small variant (displayed at 46px tall
  everywhere in the header). The full-size file stays for about.html's
  large brand showcase.
- Category images: add a 320w srcset candidate (mobile DPR-2 fetches 320w
  instead of 400w).
- NICHE_TEMPLATE: home.js gets defer.
All replacements assert exact occurrence counts before writing.
"""
import ast
import re
import sys

PATH = '/home/hatch/workspace/feepilot-calcvault/build_catalog.py'
src = open(PATH).read()
orig = src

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

ADS_TAG = """<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1694021744722645"
     crossorigin="anonymous"></script>"""


def must_replace(text, old, new, expect, label):
    n = text.count(old)
    assert n == expect, f'{label}: found {n}, expected {expect}'
    return text.replace(old, new)


# 1. GTM+gtag block (3 template heads) -> deferred loader
src = must_replace(src, GTM_BLOCK, LOADER, 3, 'GTM block')
# 2. __IMPACT__ placeholder lines in templates (3; the 3 replace() calls stay)
src = must_replace(src, '\n__IMPACT__\n', '\n', 3, 'IMPACT placeholder')
# 3. AdSense tag (3 template heads) -> removed (now inside the loader)
src = must_replace(src, ADS_TAG, '', 3, 'AdSense tag')
# 4. Header wordmark -> small variant (3 template headers)
src = must_replace(src, 'figurequick-header-light.webp', 'figurequick-header-light-small.webp', 3, 'header webp')
src = must_replace(src, 'figurequick-header-light.png', 'figurequick-header-light-small.png', 3, 'header png')
src = must_replace(src, 'width="1004" height="282"', 'width="328" height="92"', 3, 'header dims')

# 5. cat_section(): 320w srcset candidate
old_srcset = ("'<a href=\"./%s.html\"><picture><source srcset=\"./%s 200w, ./%s 400w\" "
              "sizes=\"(max-width: 640px) 160px, 200px\" type=\"image/webp\">"
              "<img class=\"cat-img\" src=\"./%s\" srcset=\"./%s 200w, ./%s 400w\" ")
assert src.count(old_srcset) == 1, 'cat_section srcset not found once'
new_srcset = ("'<a href=\"./%s.html\"><picture><source srcset=\"./%s 200w, ./%s 320w, ./%s 400w\" "
              "sizes=\"(max-width: 640px) 160px, 200px\" type=\"image/webp\">"
              "<img class=\"cat-img\" src=\"./%s\" srcset=\"./%s 200w, ./%s 320w, ./%s 400w\" ")
src = src.replace(old_srcset, new_srcset, 1)
# cat_section: add the 320w variables + pass them to the format
old_vars = ("    small = cat['img'].replace('.jpg', '-200.jpg')\n"
            "    webp = cat['img'].replace('.jpg', '.webp')\n"
            "    small_webp = small.replace('.jpg', '.webp')\n")
assert src.count(old_vars) == 1, 'cat_section vars not found once'
new_vars = (old_vars +
            "    mid = cat['img'].replace('.jpg', '-320.jpg')\n"
            "    mid_webp = mid.replace('.jpg', '.webp')\n")
src = src.replace(old_vars, new_vars, 1)
old_args = "cat['page'], small_webp, webp, cat['img'], small, cat['img'], CAT_ALT[cat['img']], cat['page'], cat['name'],"
assert src.count(old_args) == 1, 'cat_section args not found once'
src = src.replace(old_args,
                  "cat['page'], small_webp, mid_webp, webp, cat['img'], small, mid, cat['img'], CAT_ALT[cat['img']], cat['page'], cat['name'],", 1)

# 6. NICHE_TEMPLATE niche-head: 320w placeholders
old_nh = ('srcset="./__IMG200WEBP__ 200w, ./__IMGWEBP__ 400w" sizes="(max-width: 640px) 160px, 200px" type="image/webp">'
          '<img src="./__IMG__" srcset="./__IMG200__ 200w, ./__IMG__ 400w"')
assert src.count(old_nh) == 1, 'niche-head srcset not found once'
new_nh = ('srcset="./__IMG200WEBP__ 200w, ./__IMG320WEBP__ 320w, ./__IMGWEBP__ 400w" sizes="(max-width: 640px) 160px, 200px" type="image/webp">'
          '<img src="./__IMG__" srcset="./__IMG200__ 200w, ./__IMG320__ 320w, ./__IMG__ 400w"')
src = src.replace(old_nh, new_nh, 1)
old_repl = "('__IMG200WEBP__', cat['img'].replace('.jpg', '-200.webp')), ('__IMGALT__', CAT_ALT[cat['img']]),"
assert src.count(old_repl) == 1, 'render_niche_page replacements not found once'
src = src.replace(old_repl,
                  "('__IMG200WEBP__', cat['img'].replace('.jpg', '-200.webp')), "
                  "('__IMG320WEBP__', cat['img'].replace('.jpg', '-320.webp')), "
                  "('__IMG320__', cat['img'].replace('.jpg', '-320.jpg')), "
                  "('__IMGALT__', CAT_ALT[cat['img']]),", 1)

# 7. Template end-of-body home.js -> defer (NICHE_TEMPLATE + ALL_TEMPLATE;
#    the 2 remaining occurrences are string literals in the step-4 builder
#    code and must NOT be touched)
old_homejs = '<script src="./affiliate-cards.js" defer></script>\n<script src="./home.js"></script>'
n_homejs = src.count(old_homejs)
assert n_homejs == 2, f'home.js template tags: {n_homejs}'
src = src.replace(old_homejs,
                  '<script src="./affiliate-cards.js" defer></script>\n<script src="./home.js" defer></script>', 2)

assert src != orig
ast.parse(src)
open(PATH, 'w').write(src)
print('OK: templates updated')
print('loader present:', src.count('__fq3p'))
print('old GTM tags left:', src.count('googletagmanager.com/gtm.js?id=GTM-57RTCVQ8') - src.count('__fq3p'))  # 1 inside loader
print('old AdSense tags left:', src.count('pagead2.googlesyndication.com/pagead/js/adsbygoogle.js') - src.count('__fq3p'))
print('old Impact inline left:', src.count('utt.impactcdn.com') - src.count('__fq3p'))
print('small header refs:', src.count('figurequick-header-light-small'))
print('320w refs:', src.count('320w'))
