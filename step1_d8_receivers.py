"""D8 receiver: extend the embed block in the 15 modern calculator files +
calculator.html (the /calculator.html?slug= router) to read ?brand= (max 60)
and ?cta= (max 40) and apply them via .textContent only (never innerHTML).
Inserts the brand/cta block immediately after the identical accent block.
Anchor is verified identical (1 occurrence) in all 16 files.
"""
import sys

FILES = [
    'site/sip-calculator.html', 'site/swp-calculator.html',
    'site/compound-interest-calculator.html', 'site/coast-fire-calculator.html',
    'site/401k-calculator.html', 'site/retirement-calculator.html',
    'site/mortgage-calculator.html', 'site/mortgage-payoff-calculator.html',
    'site/dscr-calculator.html', 'site/brrrr-calculator.html',
    'site/rental-cash-flow-calculator.html', 'site/sba-loan-calculator.html',
    'site/profit-margin-calculator.html', 'site/tdee-macro-calculator.html',
    'site/bmi-calculator.html', 'site/calculator.html',
]

ACCENT_BLOCK = """    var accent = params.get('accent');
    if (accent && /^[0-9a-fA-F]{3,6}$/.test(accent)) {
      var accentHex = '#' + accent;
      document.documentElement.style.setProperty('--fq-accent', accentHex);
      var calcBtnEl = $('calcBtn');
      if (calcBtnEl) calcBtnEl.style.backgroundColor = accentHex;
    }"""

BRAND_CTA_BLOCK = """
    /* D8 (2026-11-28): white-label brand + CTA passthrough. Reads ?brand=
       (max 60 chars) and ?cta= (max 40 chars) and applies them via
       textContent only (never innerHTML), so a malicious value renders as
       harmless text. A malformed % sequence must not throw. */
    var _fqBrandRaw = params.get('brand');
    var _fqBrand = '';
    if (_fqBrandRaw) {
      try { _fqBrand = decodeURIComponent(_fqBrandRaw); } catch (e) { _fqBrand = _fqBrandRaw; }
      _fqBrand = _fqBrand.trim().slice(0, 60);
    }
    if (_fqBrand) {
      var _fqBrandEl = document.getElementById('fqEmbedBrand');
      if (!_fqBrandEl) {
        _fqBrandEl = document.createElement('div');
        _fqBrandEl.id = 'fqEmbedBrand';
        _fqBrandEl.style.cssText = 'text-align:center;font-weight:800;font-size:1.05rem;color:#0f172a;padding:12px 16px 0;';
        var _fqHero = document.getElementById('heroSection');
        if (_fqHero && _fqHero.parentNode) { _fqHero.parentNode.insertBefore(_fqBrandEl, _fqHero); }
        else { var _fqMain = document.querySelector('main'); if (_fqMain) { _fqMain.insertBefore(_fqBrandEl, _fqMain.firstChild); } else if (document.body) { document.body.insertBefore(_fqBrandEl, document.body.firstChild); } }
      }
      _fqBrandEl.textContent = _fqBrand;
    }
    var _fqCtaRaw = params.get('cta');
    var _fqCta = '';
    if (_fqCtaRaw) {
      try { _fqCta = decodeURIComponent(_fqCtaRaw); } catch (e) { _fqCta = _fqCtaRaw; }
      _fqCta = _fqCta.trim().slice(0, 40);
    }
    if (_fqCta) {
      var _fqCtaBtn = document.getElementById('calcBtn');
      if (_fqCtaBtn) _fqCtaBtn.textContent = _fqCta;
    }"""

changed = []
for path in FILES:
    src = open(path).read()
    assert src.count(ACCENT_BLOCK) == 1, f'{path}: accent block count != 1 ({src.count(ACCENT_BLOCK)})'
    assert 'fqEmbedBrand' not in src, f'{path}: already has fqEmbedBrand'
    assert '_fqBrandRaw' not in src, f'{path}: already has _fqBrandRaw'
    new = src.replace(ACCENT_BLOCK, ACCENT_BLOCK + BRAND_CTA_BLOCK, 1)
    open(path, 'w').write(new)
    changed.append(path)
    print(f'OK {path}')

print(f'\n{len(changed)} files updated.')
