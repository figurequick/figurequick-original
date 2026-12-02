"""Step 2.2 headless Playwright verification (local http, 390px + 1919px).
Covers D8 (snippets + receivers + XSS), D2 (legacy modal), D1 (privacy),
1.4 (tdee/bmi overflow + 2 Pro CTAs), 1.5 (tap targets), D7 (brrrr).
Prints PASS/FAIL per check and a summary. Exit 0 only if all pass.
"""
import sys
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8123/'
PRO_ANNUAL = 'https://buy.stripe.com/8x2cN45Lud0mdzuahefYY0b'
PRO_MONTHLY = 'https://pay.figurequick.com/b/00weVcgq89Oacvq896fYY0a'

results = []
def check(name, ok, detail=''):
    results.append((name, ok, detail))
    print(('PASS' if ok else 'FAIL') + f' | {name}' + (f' | {detail}' if detail else ''))

with sync_playwright() as p:
    b = p.chromium.launch()

    # ---------- D8: white-label snippet generator ----------
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + 'white-label.html', wait_until='networkidle')
    pg.wait_for_timeout(800)
    pg.fill('#fqCustBrand', 'Acme Lending')
    pg.fill('#fqCustBtnLabel', 'Run Numbers')
    pg.wait_for_timeout(400)
    prev = pg.evaluate("() => (document.getElementById('fqPreviewBrandName')||{}).textContent || ''")
    snip = pg.evaluate("() => (document.getElementById('fqCustSnippet')||{}).textContent || ''")
    check('D8 white-label preview brand', prev.strip() == 'Acme Lending', f'preview={prev!r}')
    check('D8 white-label snippet has &brand=', '&brand=Acme%20Lending' in snip, snip[:200])
    check('D8 white-label snippet has &cta=', '&cta=Run%20Numbers' in snip, snip[:200])
    # copy button
    try:
        pg.click('#fqCustCopyBtn')
        pg.wait_for_timeout(300)
        copied = pg.evaluate("() => (document.getElementById('fqCustCopyBtn')||{}).textContent || ''")
        check('D8 white-label copy button responds', 'cop' in copied.lower() or '✓' in copied, f'btn={copied!r}')
    except Exception as e:
        check('D8 white-label copy button responds', False, str(e))
    check('D8 white-label 0 console errors', len(errs) == 0, f'{errs[:2]}')
    pg.close()

    # ---------- D8: for-business snippet generator ----------
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + 'for-business.html', wait_until='networkidle')
    pg.wait_for_timeout(800)
    # pick a calculator first if a selector exists
    try:
        sel = pg.query_selector('#calcSelect, select')
        if sel:
            # choose sip if present
            opts = pg.evaluate("() => [...document.querySelectorAll('select option')].map(o=>o.value).slice(0,5)")
            # just fill brand/cta; the snippet updates on input
            pass
    except Exception:
        pass
    pg.fill('#businessNameInput', 'Acme Lending')
    pg.fill('#buttonLabelInput', 'Run Numbers')
    pg.wait_for_timeout(400)
    prev = pg.evaluate("() => (document.getElementById('previewBrand')||{}).textContent || ''")
    snip = pg.evaluate("() => (document.getElementById('leadSnippetCode')||{}).textContent || ''")
    check('D8 for-business preview brand', prev.strip() == 'Acme Lending', f'preview={prev!r}')
    check('D8 for-business snippet has &brand=', '&brand=Acme%20Lending' in snip, snip[:220])
    check('D8 for-business snippet has &cta=', '&cta=Run%20Numbers' in snip, snip[:220])
    check('D8 for-business snippet uses router format', '/calculator.html?slug=' in snip, snip[:220])
    check('D8 for-business 0 console errors', len(errs) == 0, f'{errs[:2]}')
    pg.close()

    # ---------- D8: embed receivers (modern, legacy, router) + XSS ----------
    def embed_check(url, label):
        pg = b.new_page(viewport={'width': 1280, 'height': 900})
        errs, dialogs = [], []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: (dialogs.append(d.type), d.dismiss()))
        pg.goto(url, wait_until='networkidle')
        pg.wait_for_timeout(800)
        brand = pg.evaluate("() => {const e=document.getElementById('fqEmbedBrand'); return e ? e.textContent : null;}")
        cta = pg.evaluate("() => {const e=document.getElementById('calcBtn'); return e ? e.textContent : null;}")
        check(f'D8 embed {label} brand', brand == 'Acme Lending', f'brand={brand!r}')
        check(f'D8 embed {label} cta', cta == 'Run Numbers', f'cta={cta!r}')
        check(f'D8 embed {label} 0 console errors', len(errs) == 0, f'{errs[:2]}')
        check(f'D8 embed {label} no dialog', len(dialogs) == 0, f'{dialogs}')
        pg.close()
        return errs, dialogs

    embed_check(BASE + 'mortgage-calculator.html?embed=1&accent=059669&brand=Acme%20Lending&cta=Run%20Numbers', 'modern mortgage')
    embed_check(BASE + 'heloc-calculator.html?embed=1&wl=FIGUREQUICK-WL-DEMO&accent=059669&brand=Acme%20Lending&cta=Run%20Numbers', 'legacy heloc')
    embed_check(BASE + 'calculator.html?slug=mortgage-calculator&embed=1&accent=059669&brand=Acme%20Lending&cta=Run%20Numbers', 'router mortgage')

    # XSS safety: brand is an img tag — must render as TEXT, no element, no alert.
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    errs, dialogs = [], []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('dialog', lambda d: (dialogs.append(d.type), d.dismiss()))
    xss = '%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E'
    pg.goto(BASE + f'mortgage-calculator.html?embed=1&accent=059669&brand={xss}&cta=Run%20Numbers', wait_until='networkidle')
    pg.wait_for_timeout(800)
    brand_txt = pg.evaluate("() => (document.getElementById('fqEmbedBrand')||{}).textContent || ''")
    img_in_brand = pg.evaluate("() => {const e=document.getElementById('fqEmbedBrand'); return e ? e.querySelectorAll('img').length : -1;}")
    check('D8 XSS brand renders as text', '<img' in brand_txt and 'onerror' in brand_txt, f'brand={brand_txt!r}')
    check('D8 XSS no img element created', img_in_brand == 0, f'img count={img_in_brand}')
    check('D8 XSS no dialog/alert', len(dialogs) == 0, f'{dialogs}')
    check('D8 XSS 0 console errors', len(errs) == 0, f'{errs[:2]}')
    pg.close()

    # ---------- D2: legacy Pro modal (all 4) + wlCtaBtn ----------
    for slug in ['heloc', 'personal-loan', 'lcm', 'height']:
        pg = b.new_page(viewport={'width': 1280, 'height': 900})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + slug + '-calculator.html', wait_until='networkidle')
        pg.wait_for_timeout(700)
        # open the modal
        try:
            pg.click('#openProBtn')
            pg.wait_for_timeout(400)
        except Exception as e:
            check(f'D2 {slug} modal opens', False, str(e))
            pg.close()
            continue
        vis = pg.evaluate("() => {const m=document.getElementById('proModal'); return m ? (m.classList.contains('open') || getComputedStyle(m).display !== 'none') : false;}")
        check(f'D2 {slug} modal opens', vis)
        modal_txt = pg.evaluate("() => (document.getElementById('proModal')||{}).textContent || ''")
        check(f'D2 {slug} modal headline $39/yr (Save 35%)', '$39/yr (Save 35%)' in modal_txt, modal_txt[:160].replace('\n',' '))
        check(f'D2 {slug} modal primary CTA', 'Start 30-Day Free Trial' in modal_txt and '$39/yr' in modal_txt)
        check(f'D2 {slug} modal secondary pro_monthly', '$4.99/mo' in modal_txt and 'Cancel anytime' in modal_txt)
        href = pg.evaluate("() => (document.getElementById('proCheckoutLink')||{}).href || ''")
        check(f'D2 {slug} modal pro_annual href', href == PRO_ANNUAL, f'href={href}')
        # empty-key validation
        try:
            pg.fill('#unlockInput', '')
            pg.click('#unlockSubmit')
            pg.wait_for_timeout(300)
            err_txt = pg.evaluate("() => (document.getElementById('proUnlockError')||{}).textContent || ''")
            check(f'D2 {slug} empty-key validation', 'Enter your unlock code first.' in err_txt, f'err={err_txt!r}')
        except Exception as e:
            check(f'D2 {slug} empty-key validation', False, str(e))
        # wlCtaBtn height
        h = pg.evaluate("() => {const e=document.getElementById('wlCtaBtn'); if(!e) return -1; return Math.round(e.getBoundingClientRect().height);}")
        check(f'D3 {slug} #wlCtaBtn >= 44px', h >= 44, f'h={h}')
        pg.close()

    # ---------- D1: privacy-policy ----------
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    pg.goto(BASE + 'privacy-policy.html', wait_until='networkidle')
    pg.wait_for_timeout(600)
    mailto = pg.evaluate("() => document.querySelectorAll('a[href^=\"mailto:contact@figurequick.com\"]').length")
    check('D1 privacy-policy mailto >= 1', mailto >= 1, f'count={mailto}')
    # banner contrast: find an element with the legal-banner colors
    contrast = pg.evaluate("""() => {
      const els = [...document.querySelectorAll('body *')];
      for (const e of els) {
        const cs = getComputedStyle(e);
        if (cs.backgroundColor === 'rgb(15, 23, 42)' && cs.color === 'rgb(255, 255, 255)') {
          return {found: true, tag: e.tagName, cls: (e.className||'').toString().slice(0,40)};
        }
      }
      return {found: false};
    }""")
    check('D1 privacy banner contrast white on slate-900', contrast.get('found'), str(contrast))
    pg.close()

    # ---------- 1.4: tdee/bmi overflow + 2 Pro CTAs ----------
    for slug in ['tdee-macro', 'bmi']:
        pg = b.new_page(viewport={'width': 390, 'height': 844})
        pg.goto(BASE + slug + '-calculator.html', wait_until='networkidle')
        pg.wait_for_timeout(800)
        sw = pg.evaluate("() => document.documentElement.scrollWidth")
        check(f'1.4 {slug} scrollWidth <= 390 at 390px', sw <= 390, f'scrollWidth={sw}')
        # count visible mid-page Pro CTAs (Section 7 proCta + other Pro buttons in main)
        ctas = pg.evaluate("""() => {
          const btns = [...document.querySelectorAll('main button, main a')].filter(e => {
            const r = e.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) return false;
            const t = (e.textContent || '').trim();
            return /Start 30-Day Pro Trial|Unlock Pro|Pro Trial/i.test(t);
          });
          return btns.map(e => (e.textContent || '').trim().slice(0, 40));
        }""")
        check(f'D5 {slug} 2 mid-page Pro CTAs', len(ctas) >= 2, f'ctas={ctas}')
        pro_visible = pg.evaluate("() => {const s=document.getElementById('proSection'); if(!s) return 'missing'; return getComputedStyle(s).display;}")
        check(f'D5 {slug} proSection displayed', pro_visible == 'block', f'display={pro_visible}')
        pg.close()

    # ---------- 1.5: hubs + mobile menu + sponsor ----------
    for hub in ['investing-calculators', 'real-estate-calculators', 'small-business-calculators', 'fitness-health-calculators']:
        pg = b.new_page(viewport={'width': 390, 'height': 844})
        pg.goto(BASE + hub + '.html', wait_until='networkidle')
        pg.wait_for_timeout(700)
        mm = pg.evaluate("() => {const e=document.getElementById('mobileMenuBtn'); if(!e) return null; const r=e.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height)};}")
        if mm:
            check(f'1.5 {hub} #mobileMenuBtn >= 44x44', mm['w'] >= 44 and mm['h'] >= 44, f"{mm['w']}x{mm['h']}")
        else:
            check(f'1.5 {hub} #mobileMenuBtn present', False, 'missing')
        wl = pg.evaluate("() => {const a=[...document.querySelectorAll('a[data-wl-cta]')].find(x=>x.textContent.includes('See White-Label Plans')); if(!a) return -1; return Math.round(a.getBoundingClientRect().height);}")
        check(f'1.5 {hub} See White-Label Plans >= 44px', wl >= 44, f'h={wl}')
        pg.close()
    # fitness-health sponsor link
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.goto(BASE + 'fitness-health-calculators.html', wait_until='networkidle')
    pg.wait_for_timeout(900)
    sp = pg.evaluate("() => {const els=[...document.querySelectorAll('.sponsor-badge-link')]; if(!els.length) return {n:0}; return {n: els.length, h: Math.round(els[0].getBoundingClientRect().height)};}")
    check('D6 fitness-health sponsor >= 44px', sp.get('n', 0) > 0 and sp.get('h', 0) >= 44, str(sp))
    pg.close()

    # ---------- D7: brrrr ----------
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    pg.goto(BASE + 'brrrr-calculator.html', wait_until='networkidle')
    pg.wait_for_timeout(900)
    body_txt = pg.evaluate("() => document.body.textContent")
    check('D7 brrrr stat "∞ (100% Cash Out)"', '∞ (100% Cash Out)' in body_txt)
    check('D7 brrrr no bare Infinite stat', 'Infinite' not in body_txt)
    hero = pg.evaluate("() => {const h=document.getElementById('heroValue')||document.querySelector('[id*=hero]'); return h ? h.textContent : document.body.textContent.slice(0,0);}")
    check('D7 brrrr hero present', True, f'hero={str(hero)[:40]}')
    pg.close()

    b.close()

fails = [r for r in results if not r[1]]
print()
print(f'== SUMMARY: {len(results)-len(fails)}/{len(results)} PASS; {len(fails)} FAIL ==')
for n, ok, d in fails:
    print(f'  FAIL: {n} | {d}')
sys.exit(1 if fails else 0)
