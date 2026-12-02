#!/usr/bin/env python3
"""Step 1 edits for the 19-calculator annual-first + Agency anchor protocol.
STAGE ONLY — no deploy. Run from ~/workspace/feepilot-calcvault.
All replacements assert exact before/after counts; any mismatch raises.
"""
import ast
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, 'site')

# --- config values (verified from config.json; do not hardcode elsewhere) ---
PRO_MONTHLY_URL = 'https://pay.figurequick.com/b/00weVcgq89Oacvq896fYY0a'
PRO_ANNUAL_URL = 'https://buy.stripe.com/8x2cN45Lud0mdzuahefYY0b'

MODERN = ['retirement', 'tdee-macro', 'bmi', 'mortgage-payoff', 'profit-margin',
          'compound-interest', 'coast-fire', 'swp', '401k', 'brrrr',
          'rental-cash-flow', 'sba-loan', 'sip', 'mortgage', 'dscr']
HAS_EXPORT = {'brrrr', 'sba-loan', 'sip', 'mortgage', 'dscr'}
HEALTH = {'tdee-macro', 'bmi'}

OLD_BANNER = 'Unlock FigureQuick Pro — Ad-Free Workspace, Unlimited Scenarios &amp; PDF/CSV Exports. 30 Days Free, Then $4.99/mo.'
NEW_BANNER = 'Unlock FigureQuick Pro — ad-free workspace, unlimited saved scenarios, and instant PDF/CSV exports. 30 days free, then $39/yr (Save 35%) or $4.99/mo.'
OLD_PRO499 = 'FigureQuick Pro ($4.99/mo)'
NEW_PRO_ANNUAL = 'FigureQuick Pro ($39/yr — Save 35%, or $4.99/mo)'
OLD_THEN = 'Then $4.99/month • Cancel anytime in 1 click'
NEW_THEN = '30 days free, then $39/yr (Save 35%) or $4.99/mo • Cancel anytime in 1 click'
OLD_EXPORT_LINK = '>Unlock Pro (30 Days Free)</a>'
NEW_EXPORT_LINK = '>Unlock Pro (30 days free, then $39/yr — Save 35%)</a>'

EXPORT_BLOCK = '''      <div id="exportPrompt" class="mt-8 rounded-xl border-2 border-emerald-600 bg-emerald-50 px-5 py-4 text-center">
        <p class="text-sm font-semibold text-slate-900">Export this exact breakdown to Excel/CSV or branded PDF — <a href="/pricing" class="fq-export-prompt-cta font-bold text-emerald-700 underline hover:text-emerald-800">Unlock Pro (30 days free, then $39/yr — Save 35%)</a>.</p>
      </div>
      <script>(function(){var a=document.querySelector('.fq-export-prompt-cta');if(!a){return;}a.addEventListener('click',function(){try{if(window.fqTrack){window.fqTrack('pro_cta_click',{plan:'pro',section:'export_prompt'});}else{window.dataLayer=window.dataLayer||[];window.dataLayer.push({event:'pro_cta_click',plan:'pro',section:'export_prompt'});}}catch(_){}});})();</script>
'''

EMBED_H2_ANCHOR = '''    <h2 class="text-xl md:text-2xl font-extrabold tracking-tight text-slate-900 text-center">Own A Website? Add This Calculator To Your Site</h2>
    <div class="mt-5 flex flex-wrap items-center justify-center gap-2">'''
EMBED_H2_NEW = '''    <h2 class="text-xl md:text-2xl font-extrabold tracking-tight text-slate-900 text-center">Own A Website? Add This Calculator To Your Site</h2>
    <p class="mt-2 text-sm text-slate-600 text-center">Embed free with FigureQuick branding, or white-label all 19 calculators on up to 5 sites with zero FigureQuick branding on our Agency Plan ($790/yr — save $158/yr).</p>
    <div class="mt-5 flex flex-wrap items-center justify-center gap-2">'''

EMBED_BTN_OLD = '''    <div class="mt-7 text-center">
      <button id="embedDemoBtn" type="button" class="inline-flex items-center justify-center rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-base px-8 py-3.5 shadow-md transition-colors">See Embed Demo</button>
    </div>'''
EMBED_BTN_NEW = '''    <div class="mt-7 flex flex-wrap items-center justify-center gap-3">
      <button id="embedDemoBtn" type="button" class="inline-flex items-center justify-center rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-base px-8 py-3.5 shadow-md transition-colors">See Embed Demo</button>
      <a href="/white-label.html" class="inline-flex items-center justify-center rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base px-8 py-3.5 shadow-md transition-colors">Get Agency — $790/yr</a>
    </div>'''

EXPORT_ANCHOR = '''      <div id="benchmarkWrap" class="mt-8 text-left hidden"></div>
      <p id="saveExportLink"'''


def rep(src, old, new, expect, label, slug):
    n = src.count(old)
    if n != expect:
        raise SystemExit(f'{slug}: {label}: expected {expect}x {old[:60]!r}, found {n}x')
    return src.replace(old, new)


def main():
    summary = []
    # ---------- Part A: 15 modern calculator HTML files (build never overwrites) ----------
    for slug in MODERN:
        path = os.path.join(SITE, slug + '-calculator.html')
        src = open(path, encoding='utf-8').read()
        orig = src
        # 1. bottom Pro banner text
        src = rep(src, OLD_BANNER, NEW_BANNER, 1, 'banner-old', slug)
        # 2. banner CTA href monthly -> annual (Rule 2)
        src = rep(src, PRO_MONTHLY_URL, PRO_ANNUAL_URL, 1, 'banner-cta', slug)
        # 3. Pro price mentions (Get More card + Create Client-Ready card where present)
        exp499 = 1 if slug in HEALTH else 2
        src = rep(src, OLD_PRO499, NEW_PRO_ANNUAL, exp499, 'pro499', slug)
        # 4. trial line (Get More card + Create Client-Ready card where present)
        src = rep(src, OLD_THEN, NEW_THEN, exp499, 'then499', slug)
        # 5. export CTA
        if slug in HAS_EXPORT:
            src = rep(src, OLD_EXPORT_LINK, NEW_EXPORT_LINK, 1, 'export-link', slug)
        else:
            if src.count('id="exportPrompt"') != 0:
                raise SystemExit(f'{slug}: expected 0 exportPrompt, found {src.count(chr(105)+chr(100)+chr(61))}')
            src = rep(src, EXPORT_ANCHOR, EXPORT_ANCHOR.replace(
                '      <p id="saveExportLink"',
                EXPORT_BLOCK + '      <p id="saveExportLink"'), 1, 'export-insert-anchor', slug)
        # 6. embed CTA: subcopy + Agency CTA
        src = rep(src, EMBED_H2_ANCHOR, EMBED_H2_NEW, 1, 'embed-subcopy', slug)
        src = rep(src, EMBED_BTN_OLD, EMBED_BTN_NEW, 1, 'embed-agency-cta', slug)
        # 7. health copy (tdee/bmi only)
        if slug in HEALTH:
            src = rep(src, 'advisor-ready branding', 'coach-ready branding', 1, 'advisor->coach', slug)
            src = rep(src, 'Built for Financial Accuracy', 'Built for Scientific Accuracy', 1, 'financial->scientific', slug)
            src = rep(src, 'transparent, industry-standard financial math',
                      'transparent, peer-reviewed nutrition and health formulas', 1, 'financial-math', slug)
        if src == orig:
            raise SystemExit(f'{slug}: no changes applied (unexpected)')
        open(path, 'w', encoding='utf-8').write(src)
        summary.append(f'{slug}: banner 1, cta 1, pro499 {exp499}, then499 {exp499}, '
                       f'export {"updated" if slug in HAS_EXPORT else "added"}, embed subcopy+agency 1'
                       + (', health copy 3' if slug in HEALTH else ''))

    # ---------- Part B: build_catalog.py ----------
    bc_path = os.path.join(ROOT, 'build_catalog.py')
    bc = open(bc_path, encoding='utf-8').read()
    orig_bc = bc

    # B1. wl_line override for lcm + height specs (NOT the global default)
    wl = (" 'wl_line': 'Publishers, educators, and site owners keep visitors "
          "on their own site instead of sending them away.',\n")
    lcm_anchor = "SPECS.append({\n 'slug': 'lcm-calculator',\n"
    if bc.count(lcm_anchor) != 1:
        raise SystemExit(f'lcm spec anchor count != 1: {bc.count(lcm_anchor)}')
    bc = bc.replace(lcm_anchor, lcm_anchor + wl, 1)
    height_anchor = " 'slug': 'height-calculator', 'title': 'Height Calculator',\n"
    if bc.count(height_anchor) != 1:
        raise SystemExit(f'height spec anchor count != 1: {bc.count(height_anchor)}')
    bc = bc.replace(height_anchor, height_anchor + wl, 1)

    # B2. step 2b legacy post-processing: annual-first Pro card + Shopify removal + sponsor link
    step2b_anchor = """        if 'min-height: 44px; min-width: 44px' not in _s and '</head>' in _s:
            _s = _s.replace('</head>', '<style>button, input:not([type="range"]), select, textarea, [role="button"] { min-height: 44px; min-width: 44px; }</style>\\n</head>', 1)
        open(_p, 'w').write(_s)"""
    if bc.count(step2b_anchor) != 1:
        raise SystemExit(f'step2b anchor count != 1: {bc.count(step2b_anchor)}')
    step2b_new = """        if 'min-height: 44px; min-width: 44px' not in _s and '</head>' in _s:
            _s = _s.replace('</head>', '<style>button, input:not([type="range"]), select, textarea, [role="button"] { min-height: 44px; min-width: 44px; }</style>\\n</head>', 1)
        # Annual-first Pro card (2026-11-27, 19-calculator conversion): the
        # mid-page "Unlock Pro — $4.99/mo" card becomes annual-first.
        # Prices sourced from config.json via the module variables (never
        # hardcoded). The Pro modal ("Unlock Pro ($4.99/mo)") is untouched.
        _pro_annual = PRO_ANNUAL_PRICE + ' (' + PRO_ANNUAL_SAVINGS + ')'
        _s = _s.replace('Unlock Pro — ' + PRO_MONTHLY_PRICE,
                        'Unlock Pro — ' + _pro_annual)
        _s = _s.replace('Export unlimited client-ready PDF/CSV reports across all 19 calculators. ' + PRO_MONTHLY_PRICE + ', cancel anytime.',
                        'Export unlimited client-ready PDF/CSV reports across all 19 calculators. 30 days free, then ' + _pro_annual + ' or ' + PRO_MONTHLY_PRICE + '. Cancel anytime.')
        # Misplaced Shopify affiliate blocks (2026-11-27): remove the three
        # aff-slot placeholders (card/zip/top3) so affiliate-cards.js renders
        # no Shopify content on these non-ecommerce calculators. The sponsor
        # slot is preserved as a standalone link in place of the top3 slot.
        _catkey = SLUG_TO_CATKEY.get(_slug, 'ecommerce')
        _s = _s.replace('<div class="aff-slot" data-aff-card="%s"></div>\\n' % _catkey, '')
        _s = _s.replace('<div class="aff-slot " data-aff-zip="%s"></div>\\n' % _catkey, '')
        _s = _s.replace('<div class="aff-slot" data-aff-top3="%s"></div>\\n' % _catkey,
                        '<div style="display:flex;justify-content:center;margin:16px 0;"><a href="./advertise.html" class="sponsor-badge-link">Sponsor This Calculator ($99/mo)</a></div>\\n')
        open(_p, 'w').write(_s)"""
    bc = bc.replace(step2b_anchor, step2b_new, 1)

    # Safety: parse before writing (AGENTS.md lesson — never write unparsed)
    ast.parse(bc)
    if bc == orig_bc:
        raise SystemExit('build_catalog.py: no changes applied (unexpected)')
    open(bc_path, 'w', encoding='utf-8').write(bc)
    summary.append('build_catalog.py: wl_line added to lcm + height specs; step 2b legacy post-processing added')

    print('STEP 1 EDITS APPLIED:')
    for line in summary:
        print(' -', line)


if __name__ == '__main__':
    main()
