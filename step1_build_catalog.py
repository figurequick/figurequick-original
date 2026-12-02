"""Step 1 build_catalog.py edits (D2 modal, D8 legacy receiver, 1.5 tap targets,
AFF_CSS sponsor rule). Uses exact-string replacement with count assertions.
D2: ONLY the PAGE_TEMPLATE modal (first occurrence, line ~1004). The second
occurrence (line ~26779, HOMEPAGE_VIRAL_BAR -> all-calculators.html) is
FORBIDDEN to modify and is intentionally left untouched (reported as a
conflict in the final report).
NOTE: Unicode chars below are written as \\uXXXX escapes (single backslash)
so Python converts them to the literal characters that are in the file.
"""
import ast
import sys

path = 'build_catalog.py'
src = open(path).read()
orig = src

def rep(old, new, count, label, replace_n=None):
    global src
    c = src.count(old)
    assert c == count, f'{label}: expected {count} occurrence(s), found {c}'
    n = replace_n if replace_n is not None else count
    src = src.replace(old, new, n)
    print(f'OK {label}')

# ---------- D2: PAGE_TEMPLATE Pro modal -> annual-first (FIRST occurrence only) ----------
old_head = '<p style="font-size:1.3rem;font-weight:700;margin-bottom:8px;">Unlock Pro (__PRO_MONTHLY_PRICE__)</p>'
new_head = '<p style="font-size:1.3rem;font-weight:700;margin-bottom:8px;">Unlock FigureQuick Pro \u2014 __PRO_ANNUAL_PRICE__ (__PRO_ANNUAL_SAVINGS__)</p>'
rep(old_head, new_head, 2, 'D2 modal headline (first of 2 -> PAGE_TEMPLATE only)', replace_n=1)
assert src.count(old_head) == 1, 'D2: second modal headline occurrence was unexpectedly changed'
print('OK D2 second occurrence (HOMEPAGE_VIRAL_BAR) left untouched as required')

old_cta = """<a id="proCheckoutLink" href="__PRO_MONTHLY_URL__" target="_blank" rel="noopener" class="btn btn-primary" style="width:100%;margin-bottom:18px;padding:13px;">
Subscribe to Pro (__PRO_MONTHLY_PRICE__) \u2192
</a>"""
new_cta = """<a id="proCheckoutLink" href="__PRO_ANNUAL_URL__" target="_blank" rel="noopener" class="btn btn-primary" style="width:100%;margin-bottom:18px;padding:13px;">
Start 30-Day Free Trial \u2014 __PRO_ANNUAL_PRICE__ \u2192
</a>
<p style="text-align:center;font-size:0.85rem;color:#475569;margin:0 0 12px;">Or <a href="__PRO_MONTHLY_URL__" target="_blank" rel="noopener" style="color:#0066cc;">__PRO_MONTHLY_PRICE__ billed monthly</a> \u2022 Cancel anytime in 1 click</p>"""
rep(old_cta, new_cta, 2, 'D2 modal checkout CTA (first of 2 -> PAGE_TEMPLATE only)', replace_n=1)
assert src.count(old_cta) == 1, 'D2: second modal CTA occurrence was unexpectedly changed'
print('OK D2 second CTA occurrence (HOMEPAGE_VIRAL_BAR) left untouched as required')

# ---------- D8: legacy receiver (hideEmbedChrome) — brand/cta passthrough ----------
old_hide = "if(window.location.search.indexOf('embed=1')>-1){var hideEmbedChrome=function(){var q=window.location.search,"
new_hide = ("if(window.location.search.indexOf('embed=1')>-1){var hideEmbedChrome=function(){"
    "var _fqP=null;try{_fqP=new URLSearchParams(window.location.search);}catch(e){_fqP=null;}"
    "if(_fqP){var _fqBrandRaw=_fqP.get('brand');var _fqBrand='';"
    "if(_fqBrandRaw){try{_fqBrand=decodeURIComponent(_fqBrandRaw);}catch(e){_fqBrand=_fqBrandRaw;}_fqBrand=_fqBrand.trim().slice(0,60);}"
    "if(_fqBrand){var _fqBrandEl=document.getElementById('fqEmbedBrand');"
    "if(!_fqBrandEl){_fqBrandEl=document.createElement('div');_fqBrandEl.id='fqEmbedBrand';"
    "_fqBrandEl.style.cssText='text-align:center;font-weight:800;font-size:1.05rem;color:#0f172a;padding:12px 16px 0;';"
    "var _fqMain=document.querySelector('main');"
    "if(_fqMain){_fqMain.insertBefore(_fqBrandEl,_fqMain.firstChild);}else if(document.body){document.body.insertBefore(_fqBrandEl,document.body.firstChild);}}"
    "_fqBrandEl.textContent=_fqBrand;}"
    "var _fqCtaRaw=_fqP.get('cta');var _fqCta='';"
    "if(_fqCtaRaw){try{_fqCta=decodeURIComponent(_fqCtaRaw);}catch(e){_fqCta=_fqCtaRaw;}_fqCta=_fqCta.trim().slice(0,40);}"
    "if(_fqCta){var _fqCtaBtn=document.getElementById('calcBtn');if(_fqCtaBtn)_fqCtaBtn.textContent=_fqCta;}}"
    "var q=window.location.search,")
rep(old_hide, new_hide, 1, 'D8 legacy hideEmbedChrome brand/cta receiver')

# ---------- 1.5: step 2b — #wlCtaBtn min-height:44px (scoped to the 4 legacy files) ----------
old_2b_anchor = "        # Annual-first Pro card (2026-11-27, 19-calculator conversion): the"
new_2b = ("        # Tap-target fix (2026-11-28, D3): #wlCtaBtn is an <a>, so the\n"
          "        # injected button/input min-height rule does not cover it. Give it\n"
          "        # an inline min-height so heloc/lcm/height measure >= 44px like\n"
          "        # personal-loan (44px). Scoped to these 4 files only.\n"
          "        _s = _s.replace('id=\"wlCtaBtn\" data-cta-location=\"sidebar\" style=\"display:inline-block;',\n"
          "                        'id=\"wlCtaBtn\" data-cta-location=\"sidebar\" style=\"display:inline-block;min-height:44px;', 1)\n"
          "        # Annual-first Pro card (2026-11-27, 19-calculator conversion): the")
rep(old_2b_anchor, new_2b, 1, '1.5 step 2b wlCtaBtn min-height')

# ---------- 1.5: niche_funnel_html "See White-Label Plans" min-height:44px (both branches) ----------
old_wl = "'<a data-wl-cta href=\"./white-label.html\" style=\"display:inline-block;background:#157a13;color:#ffffff;font-weight:700;padding:10px 18px;border-radius:8px;text-decoration:none;\">See White-Label Plans &rarr;</a></div></div>')"
new_wl = "'<a data-wl-cta href=\"./white-label.html\" style=\"display:inline-block;min-height:44px;background:#157a13;color:#ffffff;font-weight:700;padding:10px 18px;border-radius:8px;text-decoration:none;\">See White-Label Plans &rarr;</a></div></div>')"
c = src.count(old_wl)
assert c == 2, f'1.5 niche_funnel wl link: expected 2, found {c}'
src = src.replace(old_wl, new_wl)
print('OK 1.5 niche_funnel "See White-Label Plans" min-height (2 branches)')

# ---------- 1.5: NICHE_TEMPLATE #mobileMenuBtn min-width/min-height 44px ----------
old_mm = '<button id="mobileMenuBtn" type="button" class="md:hidden inline-flex items-center justify-center w-10 h-10 rounded-lg border border-slate-200 text-slate-700" aria-label="Open menu" aria-expanded="false">'
new_mm = '<button id="mobileMenuBtn" type="button" class="md:hidden inline-flex items-center justify-center w-10 h-10 rounded-lg border border-slate-200 text-slate-700" style="min-width:44px;min-height:44px;" aria-label="Open menu" aria-expanded="false">'
rep(old_mm, new_mm, 1, '1.5 NICHE_TEMPLATE mobileMenuBtn 44x44')

# ---------- 1.5: AFF_CSS .sponsor-badge-link min-height:44px ----------
old_sp = ".sponsor-badge-link{font-size:.75rem;font-weight:700;color:#8a6100;background:rgba(242,193,78,.16);border:1px dashed rgba(138,97,0,.45);padding:4px 10px;border-radius:99px;text-decoration:none}"
new_sp = ".sponsor-badge-link{font-size:.75rem;font-weight:700;color:#8a6100;background:rgba(242,193,78,.16);border:1px dashed rgba(138,97,0,.45);padding:4px 10px;border-radius:99px;text-decoration:none;min-height:44px;display:inline-flex;align-items:center}"
rep(old_sp, new_sp, 1, '1.5 AFF_CSS sponsor-badge-link min-height')

# ---------- verify + write ----------
assert src != orig, 'no changes applied!'
ast.parse(src)
print('ast.parse OK')
open(path, 'w').write(src)
print('build_catalog.py written.')
import hashlib
print('New md5:', hashlib.md5(open(path, 'rb').read()).hexdigest())
