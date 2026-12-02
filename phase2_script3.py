#!/usr/bin/env python3
"""Phase 2 Script 3: direct-patch flagships, root pages, all-calculators, orphan
guides, modals.js, about.html copy, styles.min.css.
The build skips flagships and never writes guides; these files are patched
directly (same as the Consent-v2 rollout). Run from ~/workspace/feepilot-calcvault.
"""
import re, os

SITE = 'site'
NEW_HEADER = open('/tmp/new_header.html').read()
NEW_FOOTER = open('/tmp/new_footer.html').read()

# PRO_BAND from build_catalog.py HOMEPAGE_PRO_BAND constant.
bc = open('build_catalog.py').read()
m = re.search(r'HOMEPAGE_PRO_BAND = """(.*?)"""', bc, re.S)
assert m, 'HOMEPAGE_PRO_BAND not found'
PRO_BAND = m.group(1).rstrip('\n')

# V2 consent block from sip (comment + script, through first </script>).
sip = open(f'{SITE}/sip-calculator.html').read()
vs = sip.find('<!-- Google Consent Mode default v2')
ve = sip.find('</script>', vs) + len('</script>')
V2_BLOCK = sip[vs:ve]
assert 'window.__fqNonEeaConsent = false' in V2_BLOCK

# .fq-pro-band CSS (minified, from the HOMEPAGE_* CSS constant).
PRO_CSS = ('.fq-pro-band{background:#0F172A;color:#fff;border-radius:16px;'
           'padding:28px 24px;text-align:center;max-width:760px;margin:0 auto 28px}'
           '.fq-pro-band p{margin:0 0 16px;font-size:1.1rem;font-weight:700}'
           '.fq-pro-band a{display:inline-flex;align-items:center;justify-content:center;'
           'min-height:44px;background:#059669;color:#fff;font-weight:700;padding:12px 24px;'
           'border-radius:9999px;text-decoration:none}'
           '.fq-pro-band a:hover{background:#047857}')

FLAGSHIPS = ['sip-calculator', 'compound-interest-calculator', 'swp-calculator',
    '401k-calculator', 'coast-fire-calculator', 'retirement-calculator',
    'mortgage-calculator', 'mortgage-payoff-calculator', 'dscr-calculator',
    'brrrr-calculator', 'rental-cash-flow-calculator', 'sba-loan-calculator',
    'profit-margin-calculator', 'tdee-macro-calculator', 'bmi-calculator',
    'heloc-calculator', 'personal-loan-calculator', 'lcm-calculator',
    'height-calculator']

ROOT_PAGES = ['404', 'about', 'advertise', 'affiliate-disclosure', 'calculator',
    'calculators', 'contact', 'cookie-policy', 'for-business', 'guides',
    'login', 'media-kit', 'methodology', 'pricing', 'privacy-policy', 'privacy',
    'product-hunt', 'terms-of-service', 'terms', 'thank-you', 'white-label']

GUIDES = ['auto-loan-guide', 'construction-costs-guide', 'ecommerce-fees-guide',
    'everyday-calculators-guide', 'fitness-health-guide', 'freelance-income-guide',
    'insurance-guide', 'investing-guide', 'math-guide', 'mortgage-costs-guide',
    'personal-finance-guide', 'retirement-savings-guide',
    'small-business-finance-guide', 'tax-guide']

log = []
def patch(path, fn, label):
    p = os.path.join(SITE, path)
    if not os.path.exists(p):
        log.append(f'{path}: MISSING')
        return
    src = open(p, encoding='utf-8').read()
    orig = src
    src, note = fn(src)
    if src != orig:
        open(p, 'w', encoding='utf-8').write(src)
        log.append(f'{path}: {label} [{note}]')
    else:
        log.append(f'{path}: no change [{note}]')

def swap_header(src):
    """Replace any old header block with NEW_HEADER. Returns (src, note)."""
    notes = []
    # Variant A: id=siteHeader (flagships + most root pages)
    m = re.search(r'<header id="siteHeader".*?</header>', src, re.S)
    if m and m.group(0) != NEW_HEADER:
        src = src[:m.start()] + NEW_HEADER + src[m.end():]
        notes.append('header A->new')
    elif m:
        notes.append('header already new')
    # Variant B: legacy site-header (all-calculators + guides)
    m2 = re.search(r'<header class="site-header">.*?</header>', src, re.S)
    if m2:
        src = src[:m2.start()] + NEW_HEADER + src[m2.end():]
        notes.append('header B->new')
    return src, '; '.join(notes) if notes else 'no header found'

def swap_footer(src):
    """Replace legacy site-footer with NEW_FOOTER. Returns (src, note)."""
    m = re.search(r'<footer class="site-footer">.*?</footer>', src, re.S)
    if m:
        src = src[:m.start()] + NEW_FOOTER + src[m.end():]
        return src, 'footer B->new'
    if '<footer id="siteFooter"' in src:
        return src, 'footer already new'
    return src, 'no footer found'

def add_proband(src):
    if 'fq-pro-band' in src:
        return src, 'proband present'
    if '</main>' in src:
        src = src.replace('</main>', PRO_BAND + '\n</main>', 1)
        return src, 'proband before </main>'
    if '<footer' in src:
        i = src.find('<footer')
        src = src[:i] + PRO_BAND + '\n' + src[i:]
        return src, 'proband before <footer>'
    if '</body>' in src:
        src = src.replace('</body>', PRO_BAND + '\n</body>', 1)
        return src, 'proband before </body>'
    return src, 'NO insertion point'

def rename_buttons(src):
    n = src.count('Start Free 30-Day Trial')
    src = src.replace('Start Free 30-Day Trial', 'Start 30-Day Pro Trial')
    n2 = src.count('Start Free')
    src = src.replace('Start Free', 'Start 30-Day Pro Trial')
    return src, f'buttons {n}, pills {n2}'

def ensure_styles(src):
    if 'styles.min.css' in src:
        return src, 'styles.min.css present'
    # insert after the first stylesheet link, else before </head>
    m = re.search(r'<link[^>]*stylesheet[^>]*>', src)
    if m:
        ins = m.end()
        src = src[:ins] + '\n<link rel="stylesheet" href="/css/styles.min.css">' + src[ins:]
        return src, 'styles.min.css added after first stylesheet'
    if '</head>' in src:
        src = src.replace('</head>', '<link rel="stylesheet" href="/css/styles.min.css">\n</head>', 1)
        return src, 'styles.min.css added before </head>'
    return src, 'NO head for styles'

def add_noindex(src):
    if 'noindex, follow' in src:
        return src, 'noindex present'
    if '<head>' in src:
        src = src.replace('<head>', '<head>\n<meta name="robots" content="noindex, follow">', 1)
        return src, 'noindex injected after <head>'
    return src, 'NO <head> for noindex'

def upgrade_consent_v2(src):
    """Replace the OLD 2026-11-25 deny-all consent block with V2. Guides only."""
    if 'Google Consent Mode default v2' in src:
        return src, 'v2 present'
    m = re.search(r'<!-- Google Consent Mode default \(2026-11-25\):.*?-->.*?</script>', src, re.S)
    if m:
        src = src[:m.start()] + V2_BLOCK + src[m.end():]
        return src, 'old consent -> v2'
    return src, 'NO old consent block found'

def add_fqtrack_loader(src):
    """Add l('/fq-track.js') to the guide __fq3p loader (matches flagships)."""
    if "l('/fq-track.js')" in src:
        return src, 'fq-track loader present'
    if "impactStat('trackImpression');}" in src:
        src = src.replace("impactStat('trackImpression');}",
                          "impactStat('trackImpression');l('/fq-track.js');}", 1)
        return src, 'fq-track added to __fq3p'
    return src, 'NO __fq3p to patch'

# ---- 1. Flagships + legacy winners (19 calculator files) ----
for slug in FLAGSHIPS:
    def _f(src, _slug=slug):
        notes = []
        src, n = swap_header(src); notes.append(n)
        src, n = rename_buttons(src); notes.append(n)
        src, n = add_proband(src); notes.append(n)
        return src, '; '.join(notes)
    patch(f'{slug}.html', _f, 'flagship/winner patch')

# ---- 2. Root pages ----
for page in ROOT_PAGES:
    def _r(src, _page=page):
        notes = []
        src, n = swap_header(src); notes.append(n)
        src, n = rename_buttons(src); notes.append(n)
        src, n = swap_footer(src); notes.append(n)
        src, n = add_proband(src); notes.append(n)
        src, n = ensure_styles(src); notes.append(n)
        return src, '; '.join(notes)
    patch(f'{page}.html', _r, 'root patch')
# guides/cost-of-waiting-2026.html (../ paths)
def _cow(src):
    notes = []
    src, n = swap_header(src); notes.append(n)
    src, n = rename_buttons(src); notes.append(n)
    src, n = swap_footer(src); notes.append(n)
    src, n = add_proband(src); notes.append(n)
    src, n = ensure_styles(src); notes.append(n)
    return src, '; '.join(notes)
patch('guides/cost-of-waiting-2026.html', _cow, 'cost-of-waiting patch')

# ---- 3. all-calculators.html ----
def _ac(src):
    notes = []
    src, n = swap_header(src); notes.append(n)
    src, n = swap_footer(src); notes.append(n)
    src, n = rename_buttons(src); notes.append(n)
    src, n = add_proband(src); notes.append(n)
    src, n = ensure_styles(src); notes.append(n)
    return src, '; '.join(notes)
patch('all-calculators.html', _ac, 'all-calculators patch')

# ---- 4. Orphan guides (14): noindex + v2 + header/footer + proband + styles + fq-track ----
for g in GUIDES:
    def _g(src, _g=g):
        notes = []
        src, n = add_noindex(src); notes.append(n)
        src, n = upgrade_consent_v2(src); notes.append(n)
        src, n = swap_header(src); notes.append(n)
        src, n = swap_footer(src); notes.append(n)
        src, n = add_proband(src); notes.append(n)
        src, n = ensure_styles(src); notes.append(n)
        src, n = add_fqtrack_loader(src); notes.append(n)
        return src, '; '.join(notes)
    patch(f'{g}.html', _g, 'guide patch')

# ---- 5. about.html embed-all copy fix ----
def _about(src):
    if 'embed all 6 across 5 categories' in src:
        src = src.replace('Pick one calculator, or embed all 6 across 5 categories.',
                          'Pick one calculator, or embed calculators across 5 categories.')
        return src, 'embed-all copy fixed'
    return src, 'embed-all copy not found'
patch('about.html', _about, 'about copy')

# ---- 6. js/modals.js: Pro modal button text (loaded by 28 HTML files) ----
mp = os.path.join(SITE, 'js', 'modals.js')
if os.path.exists(mp):
    s = open(mp, encoding='utf-8').read()
    n = s.count('Start Free 30-Day Trial')
    if n:
        s = s.replace('Start Free 30-Day Trial', 'Start 30-Day Pro Trial')
        open(mp, 'w', encoding='utf-8').write(s)
        log.append(f'js/modals.js: renamed {n} Start Free 30-Day Trial -> Start 30-Day Pro Trial')
    else:
        log.append('js/modals.js: no Start Free found')
else:
    log.append('js/modals.js: MISSING')

# ---- 7. styles.min.css: append .fq-pro-band rules ----
cp = os.path.join(SITE, 'css', 'styles.min.css')
css = open(cp, encoding='utf-8').read()
if '.fq-pro-band{' in css:
    log.append('css/styles.min.css: .fq-pro-band already present')
else:
    css = css.rstrip('\n') + '\n' + PRO_CSS + '\n'
    open(cp, 'w', encoding='utf-8').write(css)
    log.append(f'css/styles.min.css: appended .fq-pro-band rules ({len(css)} bytes)')

print('\n'.join(log))
print(f'\nTOTAL: {len(log)} entries')
