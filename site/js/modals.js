/* ============================================================
   FigureQuick — modals.js
   Shared modals, zero dependencies.
   Plain-CSS hiding guarantee: both modals use the
   "modal-hidden" class (display:none) plus the injected
   .fq-modal-hidden / .hidden plain-CSS rules below, so hiding
   never depends on the Tailwind CDN.
   - #embed-demo-modal : "See It Live On Your Site" (no pricing)
   - #checkout-modal   : FigureQuick Pro checkout (one unified tier),
     state-preserving. Submit saves the calculation to localStorage
     and routes to the Stripe 30-day free trial — there is NO local
     free-PDF/CSV download bypass (removed 2026-11-26, D3).
     Downloads render ONLY after a server-validated Pro code unlock
     (POST /.netlify/functions/validate-code, 2026-11-28 lockdown §1B):
     a valid response sets localStorage 'figurequick_pro_unlocked'
     and switches the modal to the download state.
   Exposes window.FQModals.openEmbed(calculatorTitle, result) and
   window.FQModals.openCheckout({plan, billing, deliverable, slug,
   inputs, result, calculatorTitle}).
   openEmbed also accepts an options object:
   openEmbed({title, slug, accent, result}) — slug defaults to the
   slugified title (sip-calculator for "SIP Calculator"); accent is a
   hex color like "#059669" and defaults to "#2563EB".
   Embed snippet: on submit, the modal shows a ready-to-copy
   <iframe> snippet for <slug>.html?embed=1&accent=<hex>
   (hex without "#"); the snippet updates live as the brand color
   changes. Zero pricing in the embed modal.
   Lazy loading (Task 2): only minimal trigger wiring runs on page
   load (document click delegation for [data-fq-open-checkout],
   [data-fq-open-embed], #embedDemoBtn, [data-fq-close], Escape).
   The modal HTML/CSS is built lazily by ensureInjected() on the
   first openEmbed/openCheckout call; per-modal event wiring runs
   once, right after injection.
   Pricing (Jacob's exact figures, D1/D2 2026-11-26): ONE unified tier —
   FigureQuick Pro $4.99/mo monthly, $3.25/mo billed annually
   ($39/year). The 30-day free trial routes to Stripe Checkout;
   there is no local free-PDF bypass.
   US English, USD only, tabular-nums on all prices.
   No fabricated social proof anywhere.
   ============================================================ */
(function (root) {
  'use strict';

  var DOCUMENT = root.document;
  var WINDOW = root.window || root;

  /* D1/D2 (2026-11-26): Plus + Pro merged into ONE unified tier,
     FigureQuick Pro — $4.99/mo monthly, $3.25/mo billed annually
     ($39/year). 'plus' is kept as an alias so older callers that
     pass plan:'plus' resolve to the same tier and price. */
  var PLANS = {
    pro: {
      key: 'pro', name: 'Pro', title: 'FigureQuick Pro',
      monthly: 4.99, annualMonthly: 3.25,
      blurb: 'Instant PDF report and editable Excel/CSV export, unlimited saved scenarios (browser-local), side-by-side scenario comparison, and an ad-free workspace across all 19 calculators.'
    }
  };
  PLANS.plus = PLANS.pro;

  /* D3 (2026-11-26): the Pro trial lives on Stripe Checkout. The
     modal saves the calculation to localStorage (same key the
     engine uses, so inputs auto-restore post-checkout) and routes
     there directly — no local free download. */
  /* Single source of truth (Phase 1.5): Stripe Pro URLs come from
     config.json via window.FIGUREQUICK_CONFIG (site/config.js). The
     hardcoded values below are ONLY a fallback if the config is missing. */
  var STRIPE_PRO_TRIAL_URL = (root.FIGUREQUICK_CONFIG && root.FIGUREQUICK_CONFIG.proCheckoutUrl) || 'https://pay.figurequick.com/b/00weVcgq89Oacvq896fYY0a';
  var STRIPE_PRO_ANNUAL_URL = (root.FIGUREQUICK_CONFIG && root.FIGUREQUICK_CONFIG.proAnnualCheckoutUrl) || 'https://buy.stripe.com/8x2cN45Lud0mdzuahefYY0b';
  var PENDING_CHECKOUT_KEY = 'fqPendingCheckout';

  var BRAND_COLORS = [
    { name: 'Blue', value: '#2563EB' },
    { name: 'Emerald', value: '#059669' },
    { name: 'Violet', value: '#7C3AED' },
    { name: 'Slate', value: '#0F172A' }
  ];

  var injected = false;
  var triggersWired = false;
  var modalEventsWired = false;
  var openModalEl = null;
  var checkoutState = { plan: 'pro', billing: 'annual', format: 'PDF', deliverable: null, slug: null, inputs: null, result: null, calculatorTitle: null };
  var embedState = { slug: 'sip-calculator', title: 'SIP Calculator', accent: '#2563EB', result: null };

  /* ---------- embed snippet (backlink engine) ---------- */
  function slugFromTitle(t) {
    var s = String(t || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
    return s || 'sip-calculator';
  }
  function accentHex(color) {
    var h = String(color || '#2563EB').replace(/^#/, '').toUpperCase();
    return /^[0-9A-F]{6}$/.test(h) ? h : '2563EB';
  }
  function buildEmbedSnippet(slug, accent, title) {
    var s = String(slug || 'sip-calculator');
    var hex = accentHex(accent);
    var t = String(title || 'SIP Calculator');
    return '<iframe src="https://figurequick.com/' + encodeURIComponent(s) + '.html?embed=1&accent=' + hex + '" width="100%" height="600" style="border:0" title="' + esc(t) + ' — FigureQuick" loading="lazy"></iframe>'
      + '\n<p style="font-size:12px;margin-top:6px;text-align:center;color:#64748b;">Interactive <a href="https://figurequick.com/' + encodeURIComponent(s) + '.html" target="_blank" rel="noopener">' + esc(t) + '</a> by FigureQuick</p>';
  }
  function updateEmbedSnippet() {
    var code = $('embed-demo-snippet-code');
    if (code) code.textContent = buildEmbedSnippet(embedState.slug, embedState.accent, embedState.title);
  }
  function copyTextToClipboard(text, feedbackEl) {
    function done(ok) {
      if (feedbackEl) feedbackEl.classList.toggle('hidden', !ok);
    }
    try {
      if (root.navigator && root.navigator.clipboard && root.navigator.clipboard.writeText) {
        var p = root.navigator.clipboard.writeText(text);
        if (p && typeof p.then === 'function') { p.then(function () { done(true); }, function () { done(fallbackCopy(text)); }); return; }
        done(true); return;
      }
    } catch (e) { /* fall through to fallback */ }
    done(fallbackCopy(text));
  }
  function fallbackCopy(text) {
    try {
      var ta = DOCUMENT.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'absolute';
      ta.style.left = '-9999px';
      DOCUMENT.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = DOCUMENT.execCommand ? DOCUMENT.execCommand('copy') : false; } catch (e2) { ok = false; }
      DOCUMENT.body.removeChild(ta);
      return !!ok;
    } catch (e) { return false; }
  }

  function money(n) { return '$' + n.toFixed(2); }
  function $(id) { return DOCUMENT.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function validEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(String(v).trim()); }
  function validUrl(v) {
    var t = String(v).trim();
    return /^https?:\/\/.+\..+/.test(t) || /^[a-z0-9-]+(\.[a-z0-9-]+)+(\/\S*)?$/i.test(t);
  }
  function displayUrl(v) {
    var t = String(v || '').trim().replace(/^https?:\/\//i, '').replace(/\/$/, '');
    return t || 'yourwebsite.com/calculators';
  }

  /* ---------- injected plain-CSS (hiding never depends on Tailwind) ---------- */
  var CSS = '.fq-modal-hidden{display:none!important}'
    + '.fq-modal{display:flex}'
    + '#embed-demo-modal.hidden,#checkout-modal.hidden,#embed-demo-error.hidden,#embed-demo-success.hidden,#checkout-unlocked.hidden,#checkout-unlock-form.hidden,#checkout-unlock-message.hidden,#checkout-error.hidden,#checkout-calculation.hidden,#checkout-deliverable.hidden,#checkout-annual-total.hidden,#embed-demo-copy-feedback.hidden{display:none!important}'
    + '.fq-modal .fq-num{font-variant-numeric:tabular-nums}'
    + '.fq-swatch{width:32px;height:32px;border-radius:9999px;border:2px solid #e2e8f0;cursor:pointer;padding:0}'
    + '.fq-swatch[aria-pressed="true"]{border-color:#0f172a;box-shadow:0 0 0 2px #fff,0 0 0 4px #0f172a}'
    /* Addition B (2026-11-26): checkout-modal list marker guarantee,
       same latent pattern as the Section 5/6/7 checkmark lists - the
       deliverable <ul> relied on Tailwind preflight to hide disc
       markers. list-none on the <ul>s + these rules keep the markers
       off and each deliverable <li> as checkmark + text on one clean
       line even if the Tailwind CDN does not load. Injected once via
       #fq-modals-style in ensureInjected() (guarded, see below). */
    + '#checkout-deliverable-lines,#checkout-calculation-lines{list-style:none;margin:0;padding-left:0}'
    + '#checkout-deliverable-lines li{display:flex;align-items:flex-start;gap:0.5rem}';

  /* ---------- embed demo modal ---------- */
  function embedModalHtml() {
    var swatches = BRAND_COLORS.map(function (c, i) {
      return '<button type="button" class="fq-swatch" data-brand-color="' + c.value + '" style="background:' + c.value + '" aria-label="Brand color ' + c.name + '" aria-pressed="' + (i === 0 ? 'true' : 'false') + '" title="' + c.name + '"></button>';
    }).join('');
    return '<div id="embed-demo-modal" class="fq-modal-hidden modal-hidden fixed inset-0 z-50 items-center justify-center p-4" role="dialog" aria-modal="true" aria-labelledby="embed-demo-title">'
      + '<div class="fq-backdrop absolute inset-0 bg-slate-900/60" data-fq-close></div>'
      + '<div class="relative bg-white rounded-2xl shadow-2xl max-w-lg w-full p-6 md:p-8 max-h-[90vh] overflow-y-auto" style="font-family:Inter,system-ui,-apple-system,\'Segoe UI\',sans-serif;color:#0f172a">'
      + '<button type="button" class="absolute top-4 right-4 inline-flex items-center justify-center w-9 h-9 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-600 font-bold" data-fq-close aria-label="Close">✕</button>'
      + '<h3 id="embed-demo-title" class="text-xl font-extrabold tracking-tight pr-10">See It Live On Your Site</h3>'
      + '<p class="mt-1 text-sm text-slate-600">This is how the <span id="embed-demo-calc-name">SIP Calculator</span> looks embedded on a partner website — your branding, your colors, your visitors staying put.</p>'
      + '<div class="mt-5"><p class="text-sm font-bold">Your brand color</p>'
      + '<div class="mt-2 flex items-center gap-2">' + swatches
      + '<label class="ml-1 inline-flex items-center gap-2 text-xs font-medium text-slate-600">Custom <input id="embed-demo-color-input" type="color" value="#2563EB" aria-label="Custom brand color" style="width:32px;height:32px;border:1px solid #e2e8f0;border-radius:9999px;padding:2px;background:#fff;cursor:pointer"></label>'
      + '</div></div>'
      + '<div class="mt-5 rounded-xl border border-slate-200 overflow-hidden">'
      + '<div class="bg-slate-100 border-b border-slate-200 px-3 py-2 flex items-center gap-1.5"><span style="width:10px;height:10px;border-radius:9999px;background:#f87171;display:inline-block"></span><span style="width:10px;height:10px;border-radius:9999px;background:#fbbf24;display:inline-block"></span><span style="width:10px;height:10px;border-radius:9999px;background:#34d399;display:inline-block"></span><span id="embed-demo-url-bar" class="ml-2 text-xs text-slate-500 fq-num" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">yourwebsite.com/calculators</span></div>'
      + '<div id="embed-demo-preview-header" class="px-5 py-3 text-white font-bold text-sm" style="background:#2563EB">Your Website</div>'
      + '<div class="p-5 bg-white"><p class="text-sm font-bold" id="embed-demo-preview-title">SIP Calculator</p>'
      + '<p class="text-xs text-slate-500 mt-0.5">Estimate your future portfolio growth in seconds.</p>'
      + '<div class="mt-4 text-center"><div class="rounded-lg bg-slate-50 border border-slate-200 p-3"><p class="text-xs font-semibold uppercase text-slate-500">Projected Value</p><p id="embed-demo-preview-result" class="font-extrabold text-emerald-600 fq-num">$499,574</p></div></div>'
      + '<button type="button" id="embed-demo-preview-cta" class="mt-4 w-full rounded-xl text-white font-bold text-sm py-3 px-6" style="background:#2563EB">Calculate My Returns</button>'
      + '<p class="mt-3 text-center text-xs text-slate-400">Powered by your brand — no FigureQuick logos.</p></div></div>'
      + '<div id="embed-demo-snippet-wrap" class="mt-5"><p class="text-sm font-bold">Your embed snippet</p>'
      + '<p class="mt-1 text-xs text-slate-500">Paste this into any page on your site — it updates live as you change your brand color, and links back to FigureQuick.</p>'
      + '<pre class="mt-2 rounded-lg bg-slate-900 text-slate-100 text-xs p-3 overflow-x-auto whitespace-pre-wrap break-all"><code id="embed-demo-snippet-code"></code></pre>'
      + '<button type="button" id="embed-demo-copy-snippet" class="mt-2 w-full rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-slate-900 font-bold text-sm py-2.5 px-6">Copy Embed Snippet</button>'
      + '<p id="embed-demo-copy-feedback" class="hidden mt-2 text-xs font-medium text-center" style="color:#059669">Copied to clipboard.</p></div>'
      + '<form id="embed-demo-form" class="mt-6" novalidate>'
      + '<h4 class="text-sm font-bold">Want zero FigureQuick branding? Request a custom White-Label preview</h4>'
      + '<label for="embed-demo-email" class="sr-only">Work Email</label>'
      + '<input id="embed-demo-email" type="email" placeholder="Work Email" autocomplete="email" required class="mt-3 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-sm outline-none" style="color:#0f172a">'
      + '<label for="embed-demo-website" class="sr-only">Website URL</label>'
      + '<input id="embed-demo-website" type="text" placeholder="Your website URL" autocomplete="url" required value="yourwebsite.com/calculators" class="mt-3 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-sm outline-none fq-num" style="color:#0f172a">'
      + '<p id="embed-demo-error" class="hidden mt-2 text-xs font-medium" style="color:#dc2626">Please enter a valid work email and website URL.</p>'
      + '<button type="submit" class="mt-3 w-full rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm py-3 px-6">Request White-Label Preview</button>'
      + '</form>'
      + '<p class="mt-2 text-xs text-slate-500 text-center">We only use your email to support your embed and never sell your data.</p>'
      + '<div id="embed-demo-success" class="hidden text-center py-6"><p class="text-2xl font-bold" style="color:#059669">✓</p><p class="mt-2 text-base font-bold">✓ Thanks — request received!</p><p class="mt-1 text-sm text-slate-600">Your embed snippet is ready to copy above. We have logged your request and will follow up at the email you entered if you need a white-label key.</p></div>'
      + '</div></div>';
  }

  /* ---------- checkout modal ---------- */
  function checkoutModalHtml() {
    return '<div id="checkout-modal" class="fq-modal-hidden modal-hidden fixed inset-0 z-50 items-center justify-center p-4" role="dialog" aria-modal="true" aria-labelledby="checkout-title">'
      + '<div class="fq-backdrop absolute inset-0 bg-slate-900/60" data-fq-close></div>'
      + '<div class="relative bg-white rounded-2xl shadow-2xl max-w-lg w-full p-6 md:p-8 max-h-[90vh] overflow-y-auto" style="font-family:Inter,system-ui,-apple-system,\'Segoe UI\',sans-serif;color:#0f172a">'
      + '<button type="button" class="absolute top-4 right-4 inline-flex items-center justify-center w-9 h-9 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-600 font-bold" data-fq-close aria-label="Close">✕</button>'
      + '<h3 id="checkout-title" class="text-xl font-extrabold tracking-tight pr-10">FigureQuick Pro</h3>'
      + '<p id="checkout-blurb" class="mt-1 text-sm text-slate-600"></p>'
      + '<div id="checkout-calculation" class="hidden mt-4 rounded-xl bg-slate-50 border border-slate-200 p-4"><p class="text-sm font-bold">Your calculation</p><p id="checkout-calculation-result" class="mt-1 text-lg font-extrabold fq-num"></p><ul id="checkout-calculation-lines" class="mt-2 space-y-1 text-sm text-slate-600 list-none"></ul></div>'
      + '<div id="checkout-deliverable" class="mt-4 rounded-xl bg-slate-50 border border-slate-200 p-4"><p id="checkout-deliverable-title" class="text-sm font-bold"></p><ul id="checkout-deliverable-lines" class="mt-2 space-y-1 text-sm text-slate-600 list-none"></ul></div>'
      + '<div id="checkout-billing-wrap" class="mt-5" role="group" aria-label="Billing period">'
      + '<div class="grid grid-cols-2 gap-2 rounded-xl bg-slate-100 p-1">'
      + '<button type="button" id="checkout-billing-monthly" class="rounded-lg py-2 text-sm font-bold text-slate-600" aria-pressed="false">Monthly</button>'
      + '<button type="button" id="checkout-billing-annual" class="rounded-lg py-2 text-sm font-bold bg-white shadow-sm" aria-pressed="true">Annual (Save 35%)</button>'
      + '</div>'
      + '<p id="checkout-price-line" class="mt-3 text-center text-lg font-extrabold fq-num">$3.25<span class="text-sm font-semibold text-slate-500"> / month (billed annually)</span></p>'
      + '<p id="checkout-annual-total" class="text-center text-xs text-slate-500 fq-num">Annual total: $39.00 per year</p></div>'
      + '<fieldset id="checkout-format-wrap" class="mt-5"><legend class="text-sm font-bold">Report format</legend>'
      + '<div class="mt-2 flex gap-4 text-sm font-medium"><label class="inline-flex items-center gap-2"><input type="radio" name="checkout-format" value="PDF" checked> PDF Report</label>'
      + '<label class="inline-flex items-center gap-2"><input type="radio" name="checkout-format" value="CSV"> Excel / CSV</label></div></fieldset>'
      + '<p id="checkout-error" class="hidden mt-3 text-xs font-medium" style="color:#dc2626">Please choose a report format before checking out.</p>'
      + '<button type="button" id="checkout-submit" class="mt-5 w-full rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-base py-3.5 px-6 fq-num">Start 30-Day Pro Trial</button>'
      + '<p id="checkout-after-trial" class="mt-3 text-center text-xs text-slate-500">Then $39/year \u2022 Cancel anytime in 1 click</p>'
      + '<div id="checkout-unlocked" class="hidden mt-5 rounded-xl bg-emerald-50 border border-emerald-200 p-4">'
      + '<p class="text-base font-extrabold" style="color:#047857">Pro Unlocked \u2014 Download Your Report</p>'
      + '<p class="mt-1 text-sm text-slate-600">Your Pro code is unlocked on this browser. Download your report now \u2014 no checkout needed.</p>'
      + '<button type="button" id="checkout-download-pdf" class="mt-4 w-full rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-base py-3.5 px-6">Download PDF</button>'
      + '<button type="button" id="checkout-download-csv" class="mt-2 w-full rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-slate-900 font-bold text-base py-3.5 px-6">Download Excel / CSV</button>'
      + '</div>'
      + '<div id="checkout-unlock-wrap" class="mt-5 border-t border-slate-200 pt-4">'
      + '<button type="button" id="checkout-unlock-toggle" class="w-full rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-slate-900 font-bold text-sm py-3 px-6" aria-expanded="false" aria-controls="checkout-unlock-form">Already have a Pro code? Unlock here</button>'
      + '<div id="checkout-unlock-form" class="hidden mt-3">'
      + '<label for="checkout-pro-code" class="text-sm font-bold">Pro code</label>'
      + '<input id="checkout-pro-code" type="text" placeholder="FIGUREQUICK-PRO-2026-XXXXXXXX" autocomplete="off" autocapitalize="characters" spellcheck="false" class="mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-sm outline-none" style="color:#0f172a">'
      + '<button type="button" id="checkout-unlock-submit" class="mt-2 w-full rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-bold text-sm py-3 px-6">Unlock</button>'
      + '<p id="checkout-unlock-message" class="hidden mt-2 text-xs font-medium" style="color:#dc2626"></p>'
      + '</div></div>'
      + '</div></div>';
  }

  /* ---------- open / close ---------- */
  function lockScroll() { DOCUMENT.body.style.overflow = 'hidden'; }
  function unlockScroll() { DOCUMENT.body.style.overflow = ''; }
  function openModal(el) {
    if (openModalEl && openModalEl !== el) closeModal(openModalEl);
    el.classList.remove('fq-modal-hidden');
    el.classList.remove('modal-hidden');
    el.classList.add('fq-modal');
    openModalEl = el;
    lockScroll();
  }
  function closeModal(el) {
    el = el || openModalEl;
    if (!el) return;
    el.classList.add('fq-modal-hidden');
    el.classList.add('modal-hidden');
    el.classList.remove('fq-modal');
    if (openModalEl === el) openModalEl = null;
    unlockScroll();
  }

  /* ---------- embed wiring ---------- */
  function applyBrandColor(color) {
    embedState.accent = color;
    updateEmbedSnippet();
    var header = $('embed-demo-preview-header');
    var cta = $('embed-demo-preview-cta');
    if (header) header.style.background = color;
    if (cta) cta.style.background = color;
    var swatches = DOCUMENT.querySelectorAll('#embed-demo-modal .fq-swatch');
    for (var i = 0; i < swatches.length; i++) {
      swatches[i].setAttribute('aria-pressed', String(swatches[i].getAttribute('data-brand-color').toLowerCase() === String(color).toLowerCase()));
    }
    var input = $('embed-demo-color-input');
    if (input) input.value = color;
  }

  function openEmbed(calculatorTitle, result, slug) {
    ensureInjected();
    var modal = $('embed-demo-modal');
    if (!modal) return false;
    var accent = null;
    if (calculatorTitle && typeof calculatorTitle === 'object') {
      var opts = calculatorTitle;
      accent = opts.accent || opts.color || opts.brandColor || null;
      slug = opts.slug || opts.calculatorSlug || slug || null;
      result = opts.result || opts.formattedResult || result || null;
      calculatorTitle = opts.title || opts.calculatorTitle || 'SIP Calculator';
    }
    var name = calculatorTitle || 'SIP Calculator';
    embedState.title = name;
    embedState.slug = slug || slugFromTitle(name);
    embedState.result = result || null;
    if (accent) embedState.accent = accent;
    var resultEl = $('embed-demo-preview-result');
    if (resultEl) { var r = result && typeof result === 'object' ? (result.formattedResult || result.result || null) : result; if (r) resultEl.textContent = String(r); }
    var nameEl = $('embed-demo-calc-name');
    if (nameEl) nameEl.textContent = name;
    var titleEl = $('embed-demo-preview-title');
    if (titleEl) titleEl.textContent = name;
    applyBrandColor(embedState.accent);
    updateEmbedSnippet();
    var form = $('embed-demo-form');
    if (form) form.classList.remove('hidden');
    var success = $('embed-demo-success');
    if (success) success.classList.add('hidden');
    var err = $('embed-demo-error');
    if (err) err.classList.add('hidden');
    var copyFeedback = $('embed-demo-copy-feedback');
    if (copyFeedback) copyFeedback.classList.add('hidden');
    openModal(modal);
    return true;
  }

  /* ---------- checkout wiring ---------- */
  /* ---------- Pro unlock (2026-11-28 lockdown, §1B) ----------
     The download buttons render ONLY when this flag is set, and the
     flag is set ONLY by a server-validated validate-code response
     (or a pre-existing flag from a prior valid unlock). There is no
     client-side-only unlock path. */
  var PRO_UNLOCKED_KEY = 'figurequick_pro_unlocked';
  var PRO_CODE_KEY = 'figurequick_pro_code';
  var PRO_CHECKED_AT_KEY = 'figurequick_pro_checked_at';
  var PRO_RECHECK_MS = 86400000;
  function isProUnlocked() {
    try {
      return root.localStorage && root.localStorage.getItem(PRO_UNLOCKED_KEY) === 'true';
    } catch (e) { return false; }
  }
  function setProUnlocked() {
    try {
      if (root.localStorage) root.localStorage.setItem(PRO_UNLOCKED_KEY, 'true');
    } catch (e) { /* storage unavailable — unlock cannot persist */ }
  }
  /* 24h re-check (QA Stage 2): a stored Pro code is re-validated in the
     background on checkout open once it is older than 24h; an invalidated
     code revokes the unlock. A failed or unreachable re-check never
     blocks checkout. */
  function revalidateProCode() {
    try {
      if (!isProUnlocked() || !root.localStorage) return;
      var checkedAt = Number(root.localStorage.getItem(PRO_CHECKED_AT_KEY) || 0);
      if (!checkedAt || Date.now() - checkedAt <= PRO_RECHECK_MS) return;
      var code = root.localStorage.getItem(PRO_CODE_KEY) || '';
      if (!code) return;
      fetch('/.netlify/functions/validate-code', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: code })
      }).then(function (res) { return res.json(); }).then(function (data) {
        if (data && data.valid === false) {
          try { root.localStorage.removeItem(PRO_UNLOCKED_KEY); } catch (e) { /* storage unavailable */ }
          renderCheckout();
        }
      }).catch(function () { /* background re-check must never break checkout */ });
    } catch (e) { /* background re-check must never break checkout */ }
  }
  function currentPrice() {
    var plan = PLANS[checkoutState.plan] || PLANS.plus;
    return checkoutState.billing === 'annual' ? plan.annualMonthly : plan.monthly;
  }
  function currentTotal() {
    return checkoutState.billing === 'annual' ? currentPrice() * 12 : currentPrice();
  }
  function renderCheckout() {
    var plan = PLANS[checkoutState.plan] || PLANS.plus;
    var title = $('checkout-title');
    if (title) title.textContent = plan.title;
    var blurb = $('checkout-blurb');
    if (blurb) blurb.textContent = plan.blurb;
    var calcWrap = $('checkout-calculation');
    var calcResult = $('checkout-calculation-result');
    var calcLines = $('checkout-calculation-lines');
    if (checkoutState.result) {
      if (calcWrap) calcWrap.classList.remove('hidden');
      if (calcResult) calcResult.textContent = String(checkoutState.result);
      if (calcLines) {
        var lines = [];
        if (checkoutState.slug) lines.push('Calculator: ' + checkoutState.slug);
        if (checkoutState.inputs) {
          Object.keys(checkoutState.inputs).forEach(function (k) { lines.push(k + ': ' + checkoutState.inputs[k]); });
        }
        calcLines.innerHTML = lines.map(function (line) { return '<li>' + esc(line) + '</li>'; }).join('');
      }
    } else if (calcWrap) { calcWrap.classList.add('hidden'); }
    if ((!checkoutState.deliverable || !checkoutState.deliverable.title) && checkoutState.result) {
      var shortName = String(checkoutState.calculatorTitle || 'SIP Calculator').replace(/ Calculator$/i, '');
      checkoutState.deliverable = { title: 'Unlock Your ' + String(checkoutState.result) + ' ' + shortName + ' PDF & Editable Excel Model', lines: ['Full PDF report of your calculation', 'Editable Excel model with your inputs and result'] };
    }
    var dTitle = $('checkout-deliverable-title');
    var dLines = $('checkout-deliverable-lines');
    var dWrap = $('checkout-deliverable');
    if (checkoutState.deliverable && checkoutState.deliverable.title) {
      if (dWrap) dWrap.classList.remove('hidden');
      if (dTitle) dTitle.textContent = checkoutState.deliverable.title;
      if (dLines) {
        dLines.innerHTML = (checkoutState.deliverable.lines || []).map(function (line) {
          return '<li class="flex items-start gap-2"><span style="color:#059669;font-weight:700">✓</span><span>' + esc(line) + '</span></li>';
        }).join('');
      }
    } else if (dWrap) { dWrap.classList.add('hidden'); }
    var monthlyBtn = $('checkout-billing-monthly');
    var annualBtn = $('checkout-billing-annual');
    var isAnnual = checkoutState.billing === 'annual';
    if (monthlyBtn) { monthlyBtn.setAttribute('aria-pressed', String(!isAnnual)); monthlyBtn.className = 'rounded-lg py-2 text-sm font-bold ' + (isAnnual ? 'text-slate-600' : 'bg-white shadow-sm'); }
    if (annualBtn) { annualBtn.setAttribute('aria-pressed', String(isAnnual)); annualBtn.className = 'rounded-lg py-2 text-sm font-bold ' + (isAnnual ? 'bg-white shadow-sm' : 'text-slate-600'); }
    var priceLine = $('checkout-price-line');
    if (priceLine) priceLine.innerHTML = '<span class="fq-num">' + money(currentPrice()) + '</span><span class="text-sm font-semibold text-slate-500"> / month' + (isAnnual ? ' (billed annually)' : '') + '</span>';
    var totalEl = $('checkout-annual-total');
    if (totalEl) {
      if (isAnnual) { totalEl.classList.remove('hidden'); totalEl.textContent = 'Annual total: ' + money(currentTotal()) + ' per year'; }
      else { totalEl.classList.add('hidden'); totalEl.textContent = ''; }
    }
    var afterTrial = $('checkout-after-trial');
    if (afterTrial) afterTrial.textContent = isAnnual ? 'Then $39/year \u2022 Cancel anytime in 1 click' : 'Then $4.99/month \u2022 Cancel anytime in 1 click';
    var submit = $('checkout-submit');
    if (submit) submit.textContent = 'Start 30-Day Pro Trial';
    var err = $('checkout-error');
    if (err) err.classList.add('hidden');
    /* §1B: unlocked state — download buttons only, no Stripe CTA,
       no unlock form. Locked state — checkout CTA + unlock toggle. */
    var unlocked = isProUnlocked();
    var unlockedEl = $('checkout-unlocked');
    if (unlockedEl) unlockedEl.classList.toggle('hidden', !unlocked);
    var billingWrap = $('checkout-billing-wrap');
    if (billingWrap) billingWrap.classList.toggle('hidden', unlocked);
    var formatWrap = $('checkout-format-wrap');
    if (formatWrap) formatWrap.classList.toggle('hidden', unlocked);
    if (submit) submit.classList.toggle('hidden', unlocked);
    if (afterTrial) afterTrial.classList.toggle('hidden', unlocked);
    var unlockWrap = $('checkout-unlock-wrap');
    if (unlockWrap) unlockWrap.classList.toggle('hidden', unlocked);
  }

  function openCheckout(opts) {
    opts = opts || {};
    ensureInjected();
    var modal = $('checkout-modal');
    if (!modal) return false;
    /* D1: every plan resolves to the single unified FigureQuick Pro
       tier — an older caller passing plan:'plus' gets Pro pricing. */
    checkoutState.plan = 'pro';
    checkoutState.billing = (opts.billing === 'annual' || opts.billing === 'monthly') ? opts.billing : 'annual';
    checkoutState.deliverable = opts.deliverable || null;
    checkoutState.slug = opts.slug || null;
    checkoutState.inputs = opts.inputs || null;
    checkoutState.result = opts.result || opts.formattedResult || opts.hero || null;
    checkoutState.calculatorTitle = opts.calculatorTitle || opts.title || null;
    checkoutState.format = 'PDF';
    var radios = DOCUMENT.querySelectorAll('#checkout-modal input[name="checkout-format"]');
    for (var i = 0; i < radios.length; i++) { radios[i].checked = radios[i].value === 'PDF'; }
    var unlockMsg = $('checkout-unlock-message');
    if (unlockMsg) { unlockMsg.classList.add('hidden'); unlockMsg.textContent = ''; }
    revalidateProCode();
    renderCheckout();
    openModal(modal);
    return true;
  }

  /* ---------- report downloads (post-purchase export) ----------
     downloadReport builds the PDF/CSV locally. It is NO LONGER
     called from the checkout submit (D3 removed that free bypass);
     it remains the export implementation, and every download fires
     result_exported through fqTrack. ---------- */
  function reportFileBase() {
    var slug = checkoutState.slug || 'figurequick-report';
    return String(slug).replace(/[^a-z0-9-]+/gi, '-').toLowerCase();
  }
  function reportRows() {
    var rows = [];
    var plan = PLANS[checkoutState.plan] || PLANS.plus;
    rows.push(['Plan', plan.name]);
    rows.push(['Billing', checkoutState.billing === 'annual' ? 'Annual — ' + money(currentPrice()) + ' / month (' + money(currentTotal()) + ' per year)' : 'Monthly — ' + money(currentPrice()) + ' / month']);
    if (checkoutState.calculatorTitle) rows.push(['Calculator', checkoutState.calculatorTitle]);
    if (checkoutState.slug) rows.push(['Calculator slug', checkoutState.slug]);
    if (checkoutState.inputs) {
      Object.keys(checkoutState.inputs).forEach(function (k) { rows.push([k, String(checkoutState.inputs[k])]); });
    }
    if (checkoutState.result) rows.push(['Result', String(checkoutState.result)]);
    if (checkoutState.deliverable && checkoutState.deliverable.title) rows.push(['Deliverable', checkoutState.deliverable.title]);
    return rows;
  }
  function buildCsv() {
    return reportRows().map(function (r) {
      return r.map(function (c) { return '"' + String(c).replace(/"/g, '""') + '"'; }).join(',');
    }).join('\r\n');
  }
  function escPdf(s) { return String(s).replace(/[^\x20-\x7E]/g, '-').replace(/\\/g, '\\\\').replace(/\(/g, '\\(').replace(/\)/g, '\\)'); }
  function buildPdf() {
    var lines = reportRows().map(function (r) { return r[1] ? r[0] + ': ' + r[1] : r[0]; });
    var pdfTitle = (checkoutState.calculatorTitle || 'Calculation') + ' Report';
    var content = 'BT /F1 16 Tf 56 760 Td (' + escPdf(pdfTitle) + ') Tj ET';
    var y = 730;
    lines.forEach(function (line) {
      content += ' BT /F1 11 Tf 56 ' + y + ' Td (' + escPdf(line.slice(0, 110)) + ') Tj ET';
      y -= 18;
    });
    var objects = ['<< /Type /Catalog /Pages 2 0 R >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>', '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>', '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>', '<< /Length ' + content.length + ' >>\nstream\n' + content + '\nendstream'];
    var pdf = '%PDF-1.4\n';
    var offsets = [0];
    objects.forEach(function (obj, i) {
      offsets.push(pdf.length);
      pdf += (i + 1) + ' 0 obj\n' + obj + '\nendobj\n';
    });
    var xrefPos = pdf.length;
    pdf += 'xref\n0 ' + (objects.length + 1) + '\n0000000000 65535 f \n';
    for (var i = 1; i <= objects.length; i++) {
      pdf += ('0000000000' + offsets[i]).slice(-10) + ' 00000 n \n';
    }
    pdf += 'trailer\n<< /Size ' + (objects.length + 1) + ' /Root 1 0 R >>\nstartxref\n' + xrefPos + '\n%%EOF';
    return pdf;
  }
  function triggerDownload(filename, content, mime) {
    try {
      var blob = new Blob([content], { type: mime });
      var url = URL.createObjectURL(blob);
      var a = DOCUMENT.createElement('a');
      a.href = url;
      a.download = filename;
      DOCUMENT.body.appendChild(a);
      a.click();
      DOCUMENT.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      return true;
    } catch (e) { return false; }
  }
  function downloadReport(format) {
    /* §1B.4: no free download bypass — downloads run ONLY after a
       server-validated Pro unlock (figurequick_pro_unlocked flag). */
    if (!isProUnlocked()) return false;
    try {
      if (typeof root.fqTrack === 'function') root.fqTrack('result_exported', { export_type: format === 'CSV' ? 'CSV' : 'PDF' });
    } catch (e) { /* tracking must never break the export */ }
    var base = reportFileBase();
    if (format === 'CSV') return triggerDownload(base + '.csv', buildCsv(), 'text/csv');
    return triggerDownload(base + '.pdf', buildPdf(), 'application/pdf');
  }

  /* ---------- trial checkout (D3): save state, route to Stripe ---------- */
  function savePendingCheckout() {
    try {
      if (!root.localStorage) return;
      root.localStorage.setItem(PENDING_CHECKOUT_KEY, JSON.stringify({
        plan: 'pro', billing: checkoutState.billing, format: checkoutState.format,
        slug: checkoutState.slug, inputs: checkoutState.inputs, result: checkoutState.result,
        calculatorTitle: checkoutState.calculatorTitle, savedAt: new Date().toISOString()
      }));
    } catch (e) { /* storage unavailable — checkout still proceeds */ }
  }

  /* ---------- minimal trigger wiring (runs on page load) ----------
     Only document-level delegation: no modal HTML is built here.
     The first openEmbed/openCheckout call lazily injects the modals
     (ensureInjected) and then wires the per-modal events once. */
  function wireTriggers() {
    if (triggersWired || !DOCUMENT || !DOCUMENT.addEventListener) return;
    triggersWired = true;
    DOCUMENT.addEventListener('click', function (e) {
      var closer = e.target && e.target.closest ? e.target.closest('[data-fq-close]') : null;
      if (closer) { var modal = closer.closest('#embed-demo-modal, #checkout-modal'); closeModal(modal); }
      var opener = e.target && e.target.closest ? e.target.closest('[data-fq-open-embed]') : null;
      if (opener) { openEmbed(opener.getAttribute('data-fq-open-embed') || opener.getAttribute('data-calculator-title') || 'SIP Calculator', opener.getAttribute('data-result') || null, opener.getAttribute('data-calculator-slug') || opener.getAttribute('data-slug') || null); }
      var embedBtn = e.target && e.target.closest ? e.target.closest('#embedDemoBtn') : null;
      if (embedBtn) { openEmbed({ title: embedBtn.getAttribute('data-calculator-title') || 'SIP Calculator', result: embedBtn.getAttribute('data-result') || null, slug: embedBtn.getAttribute('data-calculator-slug') || embedBtn.getAttribute('data-slug') || null, accent: embedBtn.getAttribute('data-accent') || null }); }
      var checkoutBtn = e.target && e.target.closest ? e.target.closest('[data-fq-open-checkout]') : null;
      if (checkoutBtn) {
        openCheckout({
          plan: checkoutBtn.getAttribute('data-plan') || 'plus',
          billing: checkoutBtn.getAttribute('data-billing') || 'annual',
          slug: checkoutBtn.getAttribute('data-calculator-slug') || checkoutBtn.getAttribute('data-slug') || null,
          result: checkoutBtn.getAttribute('data-result') || null,
          calculatorTitle: checkoutBtn.getAttribute('data-calculator-title') || null
        });
      }
    });
    DOCUMENT.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeModal();
    });
  }

  /* ---------- per-modal wiring (runs once, after lazy injection) ---------- */
  function wireModalEvents() {
    if (modalEventsWired) return;
    modalEventsWired = true;

    var embedModal = $('embed-demo-modal');
    if (embedModal) {
      var swatches = embedModal.querySelectorAll('.fq-swatch');
      for (var i = 0; i < swatches.length; i++) {
        swatches[i].addEventListener('click', function () { applyBrandColor(this.getAttribute('data-brand-color')); });
      }
      var colorInput = $('embed-demo-color-input');
      if (colorInput) colorInput.addEventListener('input', function () { applyBrandColor(this.value); });
      var website = $('embed-demo-website');
      var urlBar = $('embed-demo-url-bar');
      if (website && urlBar) {
        website.addEventListener('input', function () { urlBar.textContent = displayUrl(this.value); });
        urlBar.textContent = displayUrl(website.value);
      }
      var form = $('embed-demo-form');
      if (form) form.addEventListener('submit', function (e) {
        e.preventDefault();
        var emailOk = validEmail($('embed-demo-email').value);
        var urlOk = validUrl($('embed-demo-website').value);
        var err = $('embed-demo-error');
        if (err) err.classList.toggle('hidden', emailOk && urlOk);
        if (!emailOk || !urlOk) return;
        updateEmbedSnippet();
        /* White-label lead submitted (Section 8): same funnel event
           as the "See Embed Demo" click, with the lead action. */
        try {
          if (typeof root.fqTrack === 'function') root.fqTrack('whitelabel_cta_click', { source: 'embed_lead_form', action: 'lead_submitted' });
        } catch (e2) { /* tracking must never break the form */ }
        /* Embed lead ping: POST the lead to notify-engagement so Jacob
           is emailed (throttled server-side, 1 per slug per 5 min).
           Fire-and-forget — the success message never depends on the
           network result, and a failed ping must never break the form. */
        try {
          var leadPayload = {
            event: 'embed_lead',
            slug: embedState.slug,
            referrer: DOCUMENT.referrer || '',
            pageTitle: DOCUMENT.title || '',
            email: $('embed-demo-email').value,
            website: $('embed-demo-website').value
          };
          fetch('/.netlify/functions/notify-engagement', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(leadPayload),
            keepalive: true
          }).catch(function () { /* success UI must not depend on the ping */ });
        } catch (e3) { /* lead ping must never break the form */ }
        form.classList.add('hidden');
        var success = $('embed-demo-success');
        if (success) success.classList.remove('hidden');
      });
      var copyBtn = $('embed-demo-copy-snippet');
      if (copyBtn) copyBtn.addEventListener('click', function () {
        updateEmbedSnippet();
        copyTextToClipboard(buildEmbedSnippet(embedState.slug, embedState.accent, embedState.title), $('embed-demo-copy-feedback'));
        /* Free embed copy tracking (Week 1 1B.4): fire-and-forget —
           a failed track/ping must never break the copy. */
        try {
          if (typeof root.fqTrack === 'function') root.fqTrack('embed_copy_free', { calculator_slug: embedState.slug });
        } catch (e) { /* tracking must never break the copy */ }
        try {
          fetch('/.netlify/functions/notify-engagement', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ event: 'embed_copy_free', slug: embedState.slug, referrer: DOCUMENT.referrer || '' }),
            keepalive: true
          }).catch(function () { /* copy must not depend on the ping */ });
        } catch (e2) { /* copy must not depend on the ping */ }
      });
      updateEmbedSnippet();
    }

    var checkoutModal = $('checkout-modal');
    if (checkoutModal) {
      var monthlyBtn = $('checkout-billing-monthly');
      var annualBtn = $('checkout-billing-annual');
      if (monthlyBtn) monthlyBtn.addEventListener('click', function () { checkoutState.billing = 'monthly'; renderCheckout(); });
      if (annualBtn) annualBtn.addEventListener('click', function () { checkoutState.billing = 'annual'; renderCheckout(); });
      var radios = checkoutModal.querySelectorAll('input[name="checkout-format"]');
      for (var j = 0; j < radios.length; j++) {
        radios[j].addEventListener('change', function () { checkoutState.format = this.value; });
      }
      var submit = $('checkout-submit');
      if (submit) submit.addEventListener('click', function () {
        var checked = checkoutModal.querySelector('input[name="checkout-format"]:checked');
        var err = $('checkout-error');
        if (!checked) { if (err) err.classList.remove('hidden'); return; }
        if (err) err.classList.add('hidden');
        checkoutState.format = checked.value;
        /* D3: no free download — save the calculation and route
           directly to the Stripe 30-day free trial. */
        savePendingCheckout();
        root.location.href = checkoutState.billing === 'annual' ? STRIPE_PRO_ANNUAL_URL : STRIPE_PRO_TRIAL_URL;
      });
      /* §1B: Pro code unlock — server-validated only. */
      var unlockToggle = $('checkout-unlock-toggle');
      var unlockForm = $('checkout-unlock-form');
      if (unlockToggle && unlockForm) unlockToggle.addEventListener('click', function () {
        var showing = unlockForm.classList.toggle('hidden');
        unlockToggle.setAttribute('aria-expanded', String(!showing));
      });
      var unlockSubmit = $('checkout-unlock-submit');
      if (unlockSubmit) unlockSubmit.addEventListener('click', function () {
        var codeInput = $('checkout-pro-code');
        var msg = $('checkout-unlock-message');
        var code = codeInput ? String(codeInput.value || '').trim() : '';
        function showUnlockMessage(text, isError) {
          if (!msg) return;
          msg.textContent = text;
          msg.classList.remove('hidden');
          msg.style.color = isError ? '#dc2626' : '#047857';
        }
        if (!code) { showUnlockMessage('Enter your Pro code first.', true); return; }
        unlockSubmit.disabled = true;
        unlockSubmit.textContent = 'Checking…';
        /* 8-second timeout (Phase 1.5): a hung validation must fail visibly
           with a retry message instead of spinning forever. */
        var validateController = null;
        var validateTimer = null;
        try {
          validateController = new AbortController();
          validateTimer = setTimeout(function () { try { validateController.abort(); } catch (e2) { /* already settled */ } }, 8000);
        } catch (e2) { validateController = null; }
        fetch('/.netlify/functions/validate-code', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ code: code }),
          signal: validateController ? validateController.signal : undefined
        }).then(function (res) { return res.json(); }).then(function (data) {
          if (data && data.valid === true) {
            setProUnlocked();
            try { if (root.localStorage) { root.localStorage.setItem(PRO_CODE_KEY, code); root.localStorage.setItem(PRO_CHECKED_AT_KEY, String(Date.now())); } } catch (e) { /* storage unavailable — code cannot persist */ }
            try { if (typeof root.fqTrack === 'function') root.fqTrack('pro_unlocked'); } catch (e) { /* tracking must never break the unlock */ }
            if (msg) { msg.classList.add('hidden'); msg.textContent = ''; }
            renderCheckout();
          } else if (data && data.reason === 'trial_expired') {
            /* Both Monthly ($4.99/mo) and Annual ($39/yr) stay selectable —
               never force annual-only. The billing toggle above stays live. */
            showUnlockMessage('Your 30-day Pro trial has ended. Choose Annual ($39/yr — Save 35%) or Monthly ($4.99/mo) above to reactivate Pro.', true);
            renderCheckout();
          } else {
            showUnlockMessage('That code didn\u2019t work \u2014 check it and try again.', true);
          }
        }).catch(function (err) {
          if (err && err.name === 'AbortError') {
            showUnlockMessage('Validation timed out — please try again.', true);
          } else {
            showUnlockMessage('That code didn\u2019t work \u2014 check it and try again.', true);
          }
        }).then(function () {
          if (validateTimer) clearTimeout(validateTimer);
          unlockSubmit.disabled = false;
          unlockSubmit.textContent = 'Unlock';
        });
      });
      var downloadPdf = $('checkout-download-pdf');
      if (downloadPdf) downloadPdf.addEventListener('click', function () { if (isProUnlocked()) downloadReport('PDF'); });
      var downloadCsv = $('checkout-download-csv');
      if (downloadCsv) downloadCsv.addEventListener('click', function () { if (isProUnlocked()) downloadReport('CSV'); });
    }
  }

  /* ---------- injection ---------- */
  function ensureInjected() {
    if (injected || !DOCUMENT || !DOCUMENT.body) return injected;
    if (!$('fq-modals-style')) {
      var style = DOCUMENT.createElement('style');
      style.id = 'fq-modals-style';
      style.textContent = CSS;
      DOCUMENT.head.appendChild(style);
    }
    if (!$('embed-demo-modal')) {
      var wrap1 = DOCUMENT.createElement('div');
      wrap1.innerHTML = embedModalHtml();
      DOCUMENT.body.appendChild(wrap1.firstChild);
    }
    if (!$('checkout-modal')) {
      var wrap2 = DOCUMENT.createElement('div');
      wrap2.innerHTML = checkoutModalHtml();
      DOCUMENT.body.appendChild(wrap2.firstChild);
    }
    injected = true;
    wireModalEvents();
    return true;
  }

  function init() { wireTriggers(); }
  if (DOCUMENT) {
    if (DOCUMENT.readyState === 'loading') {
      DOCUMENT.addEventListener('DOMContentLoaded', init);
    } else {
      init();
    }
  }

  var API = {
    openEmbed: openEmbed,
    openCheckout: openCheckout,
    close: closeModal,
    embedSnippet: buildEmbedSnippet,
    plans: PLANS
  };
  WINDOW.FQModals = API;
  if (typeof module !== 'undefined' && module.exports) { module.exports = API; }
})(typeof window !== 'undefined' ? window : (typeof globalThis !== 'undefined' ? globalThis : {}));

/* ============================================================
   Phase 2 M4/M6 (2026-11-30): "Swipe table ->" mobile hint.
   For every table inside a horizontal-scroll wrapper
   (.overflow-x-auto, or #guideSections which scrolls its guide
   tables internally), insert a subtle hint directly above the
   table (above the wrapper for .overflow-x-auto) and show it
   only while that table actually overflows its wrapper at
   <=640px. Re-checked on resize. Read-only: creates one <div>
   per table, sets textContent once, toggles a class. Never
   touches calculator inputs (no .value assignment anywhere).
   ============================================================ */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  function applyHints() {
    var tables = document.querySelectorAll('table');
    for (var i = 0; i < tables.length; i++) {
      var t = tables[i];
      var w = t.closest('.overflow-x-auto') || t.closest('#guideSections');
      if (!w) continue;
      var anchor = (w.id === 'guideSections') ? t : w;
      var hint = anchor.previousElementSibling;
      if (!hint || !hint.classList || !hint.classList.contains('fq-table-hint')) {
        hint = document.createElement('div');
        hint.className = 'fq-table-hint';
        hint.textContent = 'Swipe table \u2192';
        if (anchor.parentNode) anchor.parentNode.insertBefore(hint, anchor);
      }
      var overflow = false;
      try { overflow = t.scrollWidth > w.clientWidth + 1; } catch (e) { overflow = false; }
      var show = overflow && window.innerWidth <= 640;
      if (show) { hint.classList.add('fq-show'); }
      else { hint.classList.remove('fq-show'); }
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', applyHints);
  } else {
    applyHints();
  }
  window.addEventListener('load', applyHints);
  window.addEventListener('resize', applyHints);
})();
