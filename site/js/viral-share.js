/* ============================================================
   FigureQuick — viral-share.js (Week 2)
   Shareable scenario URLs + watermarked chart PNG export.
   Zero-dependency. Loaded with `defer` on all 15 flagships.
   On most pages the inline runtime is a classic script at end of
   body, so `?preset=` is already applied and the first render is
   done before this script runs. tdee-macro is the exception: it
   loads its config with `defer` and builds its inputs inside a
   DOMContentLoaded handler, so this script waits for the inputs
   (see applyScenarioWhenReady) instead of assuming they exist.

   Design notes (verified against the flagship runtime):
   - Inputs live at `input-<id>` / `slider-<id>` (numbers) and
     `select-<id>` / `toggle-<id>` (selects). A select's EFFECTIVE
     value is its first option unless its toggle is ON
     (aria-checked="true") — see readValues()/setToggle() in the
     page runtime. This helper mirrors that logic exactly.
   - Setting values + dispatching one 'change' event re-renders
     through the page's own wiring; this helper never calls the
     page's render() (IIFE-scoped) and never touches calculator
     math.
   - Buttons are added at RUNTIME only — never baked into the
     Week 1 pre-rendered static HTML.
   - White-label zero-leak: the Copy Scenario Link button is
     hidden whenever documentElement has data-embed="white-label"
     (watched with a MutationObserver, because the page validates
     wl= asynchronously via a server fetch). The chart PNG omits
     all FigureQuick text in white-label mode.
   ============================================================ */
(function () {
  'use strict';

  /* ---------- small helpers ---------- */
  function $(id) { return document.getElementById(id); }

  var RESERVED = { embed: 1, wl: 1, accent: 1, brand: 1, cta: 1, slug: 1, preset: 1, cta_text: 1, cta_url: 1 };

  function isWhiteLabel() {
    return document.documentElement.getAttribute('data-embed') === 'white-label';
  }

  function track(name, data) {
    try { if (typeof window.fqTrack === 'function') window.fqTrack(name, data || {}); } catch (e) { /* tracking is best-effort */ }
  }

  /* The page renders the calculator named by ?slug=, defaulting to
     the file's own slug (pathname basename minus .html). */
  function pageSlug() {
    try {
      var q = new URLSearchParams(window.location.search).get('slug');
      if (q) return String(q);
    } catch (e) { /* fall through to pathname */ }
    var p = (window.location.pathname || '').replace(/\/+$/, '');
    var base = p.split('/').pop() || '';
    return base.replace(/\.html$/i, '');
  }

  function getCfg(slug) {
    var reg = window.FIGUREQUICK_CALCULATORS;
    if (!reg) return null;
    try { return typeof reg.get === 'function' ? reg.get(slug) : reg[slug]; } catch (e) { return null; }
  }

  function optionValue(opt) {
    if (Array.isArray(opt)) return opt[0];
    if (opt && typeof opt === 'object') return opt.value;
    return opt;
  }
  function optionValues(inp) {
    return (inp.options || []).map(function (o) { return optionValue(o); });
  }

  function clampNum(v, min, max) {
    var n = parseFloat(v);
    if (isNaN(n)) return null;
    if (typeof min === 'number' && !isNaN(min) && n < min) n = min;
    if (typeof max === 'number' && !isNaN(max) && n > max) n = max;
    return n;
  }

  /* Mirror of the page runtime's setToggle(): keeps the toggle UI
     (aria-checked, colors, knob, select disabled state) in sync
     with the effective select value. */
  function setToggleState(toggle, select, on) {
    on = !!on;
    toggle.setAttribute('aria-checked', String(on));
    toggle.classList.toggle('bg-blue-600', on);
    toggle.classList.toggle('bg-slate-300', !on);
    var knob = toggle.querySelector('.toggle-knob');
    if (knob) {
      knob.classList.toggle('translate-x-6', on);
      knob.classList.toggle('translate-x-1', !on);
    }
    select.disabled = !on;
    select.classList.toggle('opacity-50', !on);
  }

  /* Mirror of the page runtime's readValues() for selects: the
     effective value is the first option unless the toggle is ON. */
  function selectEffectiveValue(inp) {
    var opts = optionValues(inp);
    var first = opts.length ? opts[0] : null;
    var toggle = $('toggle-' + inp.id);
    var select = $('select-' + inp.id);
    if (toggle && toggle.getAttribute('aria-checked') !== 'true') return first;
    if (select) {
      var v = select.value;
      var n = parseFloat(v);
      return isNaN(n) ? v : n;
    }
    return first;
  }

  /* ---------- 2A: scenario query params ---------- */
  function applyScenarioParams(cfg) {
    var params;
    try { params = new URLSearchParams(window.location.search); } catch (e) { return false; }
    var changedEl = null;
    cfg.inputs.forEach(function (inp) {
      if (RESERVED[inp.id]) return; /* never let a reserved key act as an input */
      if (!params.has(inp.id)) return;
      var raw = params.get(inp.id);
      if (inp.type === 'text') {
        var txtIn = $('input-' + inp.id);
        if (!txtIn) return;
        txtIn.value = String(raw);
        if (!changedEl) changedEl = txtIn;
      } else if (inp.type === 'select') {
        var opts = optionValues(inp);
        var match = null, found = false;
        for (var i = 0; i < opts.length; i++) {
          if (String(opts[i]) === String(raw)) { match = opts[i]; found = true; break; }
        }
        if (!found) return; /* not a valid option: ignore the key */
        var select = $('select-' + inp.id);
        var toggle = $('toggle-' + inp.id);
        if (!select || !toggle) return;
        var first = opts.length ? opts[0] : null;
        select.value = String(match);
        setToggleState(toggle, select, String(match) !== String(first));
        if (!changedEl) changedEl = select;
      } else {
        var trimmed = String(raw == null ? '' : raw).trim();
        if (!/^-?(\d+\.?\d*|\.\d+)$/.test(trimmed)) return; /* junk: ignore the key */
        var c = clampNum(trimmed, inp.min, inp.max);
        if (c == null) return;
        var num = $('input-' + inp.id);
        var sld = $('slider-' + inp.id);
        if (!num) return;
        num.value = c;
        if (sld) sld.value = c;
        if (!changedEl) changedEl = num;
      }
    });
    if (changedEl) {
      /* One 'change' through the page's own wiring re-renders with
         ALL of the newly set values (number 'change' clamps +
         render(true); select 'change' renders). */
      try { changedEl.dispatchEvent(new Event('change', { bubbles: true })); } catch (e) { /* render already applied */ }
      return true;
    }
    return false;
  }

  function serializeInputs(cfg) {
    var parts = [];
    cfg.inputs.forEach(function (inp) {
      var v;
      if (inp.type === 'text') {
        var txtOut = $('input-' + inp.id);
        v = txtOut ? txtOut.value : '';
      } else if (inp.type === 'select') {
        v = selectEffectiveValue(inp);
      } else {
        var num = $('input-' + inp.id);
        v = num ? num.value : '';
      }
      parts.push(encodeURIComponent(inp.id) + '=' + encodeURIComponent(String(v == null ? '' : v)));
    });
    return parts.join('&');
  }

  function copyTextToClipboard(text, done) {
    function fallback() {
      try {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0;';
        document.body.appendChild(ta);
        ta.select();
        var ok = false;
        try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
        document.body.removeChild(ta);
        done(!!ok);
      } catch (e) { done(false); }
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { fallback(); });
    } else {
      fallback();
    }
  }

  var copyRevertTimer = null;
  function buildCopyButton(cfg, slug) {
    var heroEl = $('heroValue');
    if (!heroEl) return null;
    var card = heroEl;
    while (card && !(card.classList && card.classList.contains('rounded-2xl'))) card = card.parentNode;
    if (!card || !card.parentNode) return null;
    if ($('fqCopyScenarioBtn')) return $('fqCopyScenarioBtn');
    var wrap = document.createElement('div');
    wrap.id = 'fqCopyScenarioWrap';
    wrap.className = 'mt-4';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.id = 'fqCopyScenarioBtn';
    btn.className = 'w-full rounded-xl bg-emerald-600 hover:bg-emerald-700 active:bg-emerald-800 text-white font-bold text-base px-6 shadow-md transition-colors';
    btn.style.cssText = 'min-height:44px;padding-top:12px;padding-bottom:12px;';
    btn.textContent = 'Copy Scenario Link';
    btn.addEventListener('click', function () {
      if (isWhiteLabel()) return; /* defense in depth: never copy in white-label mode */
      var url = 'https://figurequick.com/' + encodeURIComponent(slug) + '.html?' + serializeInputs(cfg);
      copyTextToClipboard(url, function (ok) {
        if (copyRevertTimer) { clearTimeout(copyRevertTimer); copyRevertTimer = null; }
        if (ok) {
          btn.textContent = '\u2713 Scenario Link Copied';
          track('result_shared', { share_method: 'copy_scenario_link' });
        } else {
          btn.textContent = 'Copy failed \u2014 try again';
        }
        copyRevertTimer = setTimeout(function () { btn.textContent = 'Copy Scenario Link'; copyRevertTimer = null; }, 2500);
      });
    });
    wrap.appendChild(btn);
    card.parentNode.insertBefore(wrap, card.nextSibling);
    return btn;
  }

  function syncCopyVisibility() {
    var wrap = $('fqCopyScenarioWrap');
    if (wrap) wrap.style.display = isWhiteLabel() ? 'none' : '';
  }

  /* ---------- CONV Phase 1 (2026-11-30): custom white-label CTA ----------
     Renders <a id="fqCustomCtaBtn"> directly below the primary computed
     hero result card, ONLY when ?embed=1 AND white-label mode is active
     (data-embed="white-label"). cta_text is trimmed, capped at 45 chars,
     and injected via textContent only (never innerHTML). cta_url must
     parse as https: only (javascript:/data:/vbscript:/http:/relative are
     rejected). Default text when cta_url is valid and cta_text is empty:
     "Book a Consultation". In FIGUREQUICK-WL-DEMO preview mode only, a
     cta_text without a valid cta_url renders a non-navigating demo
     preview button (href="#demo-cta" + preventDefault). Accent comes
     from the active --fq-accent (&accent= hex), fallback #059669. */
  function fqValidCtaUrl(raw) {
    if (!raw) return null;
    try {
      var u = new URL(String(raw).trim());
      if (u.protocol === 'https:') return u.href;
    } catch (e) { /* invalid URL: no button */ }
    return null;
  }

  function fqRenderCustomCta() {
    if ($('fqCustomCtaBtn')) return;
    var params;
    try { params = new URLSearchParams(window.location.search); } catch (e) { return; }
    if (params.get('embed') !== '1') return;
    if (document.documentElement.getAttribute('data-embed') !== 'white-label') return;
    var rawText = params.get('cta_text');
    var text = rawText ? String(rawText).trim().slice(0, 45) : '';
    var url = fqValidCtaUrl(params.get('cta_url'));
    var isDemo = String(params.get('wl') || '').toUpperCase() === 'FIGUREQUICK-WL-DEMO';
    var href = null, demoPreview = false;
    if (url) {
      href = url;
      if (!text) text = 'Book a Consultation';
    } else if (isDemo && text) {
      href = '#demo-cta';
      demoPreview = true;
    } else {
      return;
    }
    var card = null;
    var hero = $('heroValue');
    if (hero) {
      card = hero;
      while (card && !(card.classList && card.classList.contains('rounded-2xl'))) card = card.parentNode;
    }
    if (!card || !card.parentNode) card = document.querySelector('.calc-results');
    if (!card || !card.parentNode) return;
    var accent = '#059669';
    try {
      var av = window.getComputedStyle(document.documentElement).getPropertyValue('--fq-accent');
      if (av && av.trim()) {
        accent = av.trim();
      } else {
        var ap = params.get('accent');
        if (ap && /^[0-9a-fA-F]{3,6}$/.test(ap)) accent = '#' + ap;
      }
    } catch (e2) { /* fallback accent */ }
    var a = document.createElement('a');
    a.id = 'fqCustomCtaBtn';
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.textContent = text;
    a.setAttribute('href', href);
    if (demoPreview) a.addEventListener('click', function (e) { e.preventDefault(); });
    a.style.cssText = 'display:flex;align-items:center;justify-content:center;text-align:center;min-height:44px;width:100%;box-sizing:border-box;padding:12px 20px;margin-top:16px;border-radius:12px;background:' + accent + ';color:#ffffff;font-weight:700;font-size:1rem;line-height:1.4;text-decoration:none;';
    card.parentNode.insertBefore(a, card.nextSibling);
  }

  /* ---------- 2B: chart PNG export ---------- */
  var PNG_W = 1200, PNG_H = 675, PNG_SCALE = 2;

  function buildChartButton(cfg, slug) {
    var wrap = $('growthChartWrap');
    var chartEl = $('growthChart');
    if (!wrap || !chartEl) return null;
    if ($('fqDownloadChartBtn')) return $('fqDownloadChartBtn');
    var btnWrap = document.createElement('div');
    btnWrap.id = 'fqDownloadChartWrap';
    btnWrap.className = 'mt-3';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.id = 'fqDownloadChartBtn';
    btn.className = 'w-full rounded-xl border border-slate-300 bg-white hover:border-emerald-500 hover:text-emerald-700 text-slate-700 font-bold text-sm px-5 shadow-sm transition-colors';
    btn.style.cssText = 'min-height:44px;padding-top:10px;padding-bottom:10px;';
    btn.textContent = 'Download Chart (PNG)';
    btn.addEventListener('click', function () { exportChartPNG(cfg, slug); });
    btnWrap.appendChild(btn);
    /* Directly under the chart, above the caption. The button lives
       INSIDE #growthChartWrap, so it is hidden whenever the runtime
       hides the wrap (no chart rendered) — no extra gating needed. */
    var caption = $('chartCaption');
    if (caption && caption.parentNode === wrap) wrap.insertBefore(btnWrap, caption);
    else wrap.appendChild(btnWrap);
    return btn;
  }

  function exportChartPNG(cfg, slug) {
    var chartEl = $('growthChart');
    var svg = chartEl && chartEl.querySelector('svg');
    if (!svg) return;
    var xml;
    try { xml = new XMLSerializer().serializeToString(svg); } catch (e) { return; }
    /* The runtime SVG has a viewBox but no width/height, xmlns, or
       font-family (it is injected via innerHTML). An SVG drawn into
       a canvas <img> needs intrinsic dimensions + xmlns + an
       explicit font, or browsers fall back to 300x150 / serif. */
    var vb = svg.getAttribute('viewBox') || '0 0 640 260';
    var vbParts = vb.split(/\s+/);
    var vw = parseFloat(vbParts[2]) || 640, vh = parseFloat(vbParts[3]) || 260;
    if (xml.indexOf('xmlns=') === -1) xml = xml.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"');
    if (!/width\s*=/.test(xml)) xml = xml.replace('<svg', '<svg width="' + vw + '" height="' + vh + '"');
    if (!/font-family\s*=/.test(xml)) xml = xml.replace('<svg', '<svg font-family="Inter, system-ui, -apple-system, \'Segoe UI\', sans-serif"');
    var blob;
    try { blob = new Blob([xml], { type: 'image/svg+xml;charset=utf-8' }); } catch (e) { return; }
    var URLObj = window.URL || window.webkitURL;
    var url = URLObj.createObjectURL(blob);
    var img = new Image();
    img.onload = function () {
      try {
        var canvas = document.createElement('canvas');
        canvas.width = PNG_W * PNG_SCALE;
        canvas.height = PNG_H * PNG_SCALE;
        var ctx = canvas.getContext('2d');
        ctx.scale(PNG_SCALE, PNG_SCALE);
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, PNG_W, PNG_H);
        /* Header: calculator title + live hero metric. */
        var hero = '';
        try { hero = String(($('heroValue') || {}).textContent || '').replace(/\s+/g, ' ').trim(); } catch (e2) { hero = ''; }
        var titleText = (cfg.title || 'Calculator') + ' \u2014 ';
        ctx.font = '800 30px Inter, system-ui, -apple-system, "Segoe UI", sans-serif';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'alphabetic';
        var tx = 48, ty = 58;
        ctx.fillStyle = '#0f172a';
        ctx.fillText(titleText, tx, ty);
        var tw = ctx.measureText(titleText).width;
        ctx.fillStyle = '#059669';
        ctx.fillText(hero, tx + tw, ty);
        /* Divider. */
        ctx.fillStyle = '#e2e8f0';
        ctx.fillRect(48, 84, PNG_W - 96, 1);
        /* Chart, centered in the middle band. */
        var cw = PNG_W - 96, ch = cw * (vh / vw);
        ctx.drawImage(img, 48, 110, cw, ch);
        /* Subtle attribution — NEVER in white-label mode. */
        if (!isWhiteLabel()) {
          ctx.font = '500 16px Inter, system-ui, -apple-system, "Segoe UI", sans-serif';
          ctx.fillStyle = '#64748b';
          ctx.textAlign = 'right';
          ctx.fillText('Calculated at figurequick.com/' + slug, PNG_W - 48, PNG_H - 32);
          ctx.textAlign = 'left';
        }
        triggerDownload(canvas, slug + '-chart.png');
        track('result_exported', { export_type: 'chart_png' });
      } catch (e3) { /* never throw from a click */ }
      try { URLObj.revokeObjectURL(url); } catch (e4) { /* ignore */ }
    };
    img.onerror = function () {
      try { URLObj.revokeObjectURL(url); } catch (e) { /* ignore */ }
    };
    img.src = url;
  }

  function triggerDownload(canvas, filename) {
    function anchorFor(blob) {
      var URLObj = window.URL || window.webkitURL;
      var u = URLObj.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = u;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      setTimeout(function () {
        document.body.removeChild(a);
        try { URLObj.revokeObjectURL(u); } catch (e) { /* ignore */ }
      }, 1000);
    }
    if (canvas.toBlob) {
      canvas.toBlob(function (b) { if (b) anchorFor(b); }, 'image/png');
    } else {
      var a = document.createElement('a');
      a.href = canvas.toDataURL('image/png');
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }
  }

  /* ---------- boot ---------- */
  var scenarioApplied = false;

  /* The inputs must exist before scenario params can be applied.
     Most flagships build them synchronously in a classic inline
     script (inputs already exist when this deferred script runs).
     tdee-macro loads its config with `defer` and builds its inputs
     inside a DOMContentLoaded handler instead — so on that page the
     inputs do not exist yet. Our DOMContentLoaded listener is
     registered AFTER the page's (deferred scripts run before the
     event fires), so it runs after the page has applied ?preset=
     and rendered. A MutationObserver on #inputsContainer is the
     safety net for any other late build. */
  function inputsReady(cfg) {
    var first = cfg.inputs && cfg.inputs[0];
    if (!first) return false;
    return !!$(first.type === 'select' ? 'select-' + first.id : 'input-' + first.id);
  }

  function watchInputs(cfg) {
    var container = $('inputsContainer');
    if (!container || typeof MutationObserver !== 'function') return;
    var mo = new MutationObserver(function () {
      if (!scenarioApplied && inputsReady(cfg)) {
        scenarioApplied = true;
        applyScenarioParams(cfg);
        mo.disconnect();
      }
    });
    mo.observe(container, { childList: true, subtree: true });
    setTimeout(function () { mo.disconnect(); }, 10000);
  }

  function applyScenarioWhenReady(cfg) {
    if (scenarioApplied) return;
    if (inputsReady(cfg)) {
      scenarioApplied = true;
      applyScenarioParams(cfg);
      return;
    }
    if (document.readyState === 'loading' || document.readyState === 'interactive') {
      document.addEventListener('DOMContentLoaded', function onReady() {
        if (scenarioApplied) return;
        if (inputsReady(cfg)) {
          scenarioApplied = true;
          applyScenarioParams(cfg);
        } else {
          watchInputs(cfg);
        }
      });
    } else {
      watchInputs(cfg);
    }
  }

  function init() {
    /* CONV Phase 1: custom white-label CTA. Runs even without a registry
       config (it only needs the URL params + data-embed state), and
       watches data-embed because white-label mode can activate
       asynchronously via the server-side wl= validation fetch. */
    fqRenderCustomCta();
    try {
      if (typeof MutationObserver === 'function') {
        var fqCtaMo = new MutationObserver(function () { fqRenderCustomCta(); });
        fqCtaMo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-embed'] });
      }
    } catch (e) { /* observer is best-effort; initial check already ran */ }
    var slug = pageSlug();
    var cfg = getCfg(slug);
    /* Week 3: scenario pages keep the PARENT slug as data-calculator-slug
       (the registry key), so when the file slug has no config entry, fall
       back to it — the Copy Scenario Link button then builds a link to the
       parent page with the scenario inputs as query params (the Week 2
       round-trip). */
    if (!cfg) {
      var parentSlug = document.body ? document.body.getAttribute('data-calculator-slug') : null;
      if (parentSlug && parentSlug !== slug) {
        cfg = getCfg(parentSlug);
        if (cfg) slug = parentSlug;
      }
    }
    if (!cfg || !cfg.inputs) return;
    /* Buttons only need the pre-rendered static HTML, so they can
       be built immediately on every page variant. */
    buildCopyButton(cfg, slug);
    buildChartButton(cfg, slug);
    syncCopyVisibility();
    /* 2A: scenario params AFTER the page's own ?preset= handling
       (on the deferred-config variant this waits until the page
       has built its inputs and applied the preset). */
    applyScenarioWhenReady(cfg);
    /* data-embed="white-label" can arrive asynchronously (the page
       validates wl= via a server fetch), so watch for it. */
    try {
      if (typeof MutationObserver === 'function') {
        var mo = new MutationObserver(function () { syncCopyVisibility(); fqRenderCustomCta(); });
        mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-embed'] });
      }
    } catch (e) { /* observer is best-effort; initial check already ran */ }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
