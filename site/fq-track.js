/* FigureQuick universal calculator-result tracking (fq-track.js).
 *
 * One shared tracker for every calculator page. No per-calculator code.
 * Identity comes from <body data-calculator-*> (emitted by build_catalog.py),
 * with fallbacks for hand-built pages. Every dataLayer push goes through
 * window.fqTrack(), which merges the identity block into the event.
 *
 * Privacy: events carry calculator identity, category, result type and
 * timing only. Input values, emails and query strings are NEVER sent
 * (page_url is origin + pathname, no query string). Every push is wrapped
 * in try/catch so a tracking failure can never break a calculator.
 * This module only READS form fields (to detect interaction); it never
 * writes a form field value.
 *
 * Engine adapter (2026-11-26, Part 1): the calculator.html engine has
 * no #calcForm, no body[data-calculator-slug], no #results and no
 * #fqEmailPdfInput/#emailLeadInput. Identity falls back to
 * window.FQ_CALCULATOR_SLUG / window.FQ_CALCULATOR_CATEGORY (set by
 * the engine) and to the ?slug= param / registry lookup; isCalcPage
 * also matches #inputsContainer; calculation_started arms on
 * #inputsContainer; result_viewed observes #resultsSection and is
 * armed ONLY by a user calculation_completed (never by the auto-load
 * render); lead forms arm on #emailAddr / #workEmail. The engine and
 * modals.js fire the remaining funnel events through window.fqTrack.
 */
(function () {
  'use strict';
  /* Idempotency guard (2026-11-29, Phase 3): a double-load must never
   * re-attach listeners or re-arm observers. */
  if (window.__fqTrackLoaded) return; window.__fqTrackLoaded = true;
  try { window.dataLayer = window.dataLayer || []; } catch (_) { return; }

  /* ---------- identity ---------- */
  function cleanTitle(t) {
    return String(t || '').replace(/\s*[—-]\s*FigureQuick\s*$/i, '')
      .replace(/\s*\(2026\)\s*$/i, '').trim();
  }
  function pathnameSlug() {
    try {
      var p = window.location.pathname || '';
      var m = p.match(/\/([^\/]+)\.html$/);
      return m ? m[1] : '';
    } catch (_) { return ''; }
  }
  function querySlug() {
    try {
      if (typeof URLSearchParams === 'function') {
        return new URLSearchParams(window.location.search || '').get('slug') || '';
      }
      var m = (window.location.search || '').match(/[?&]slug=([^&]+)/);
      return m ? decodeURIComponent(m[1]) : '';
    } catch (_) { return ''; }
  }
  function registryEntry(slug) {
    try {
      var reg = window.FIGUREQUICK_CALCULATORS;
      if (!reg || !slug) return null;
      if (typeof reg.get === 'function') return reg.get(slug) || null;
      return reg[slug] || null;
    } catch (_) { return null; }
  }
  function identity() {
    var b = document.body || {};
    var ds = b.dataset || {};
    /* Engine fallback chain: body dataset -> window.FQ_CALCULATOR_SLUG
     * (set by calculator.html) -> ?slug= param -> pathname. */
    var slug = ds.calculatorSlug || ds.calcId || window.FQ_CALCULATOR_SLUG || querySlug() || pathnameSlug() || '';
    var category = ds.calculatorCategory || window.FQ_CALCULATOR_CATEGORY || '';
    if (!category && slug) {
      var entry = registryEntry(slug);
      if (entry) category = entry.category || '';
    }
    var base = ds.calculatorBase || '';
    var q = '';
    try { q = window.location.search || ''; } catch (_) {}
    var embed = 'none';
    try {
      if (document.documentElement.getAttribute('data-embed') === 'white-label') embed = 'white-label';
      else if (q.indexOf('embed=1') > -1) embed = 'free';
    } catch (_) {}
    var test = q.indexOf('cb=') > -1 || q.indexOf('v=paytest') > -1 || q.indexOf('gtm_debug') > -1;
    var mode = 'default';
    try {
      var m = document.getElementById('mode');
      if (m) mode = String(m.value || 'default');
    } catch (_) {}
    var url = '';
    try { url = window.location.origin + window.location.pathname; } catch (_) {}
    return {
      calculator_name: slug,
      calculator_slug: slug,
      calculator_title: ds.calculatorName || window.FQ_CALCULATOR_TITLE || cleanTitle(document.title),
      calculator_category: category,
      calculator_niche: ds.calculatorNiche || ds.niche || '',
      page_url: url,
      page_title: document.title || '',
      embed_mode: embed,
      is_variant: base !== '',
      base_calculator: base,
      calc_mode: mode,
      test_traffic: !!test
    };
  }

  /* ---------- core push ---------- */
  /* Clarity mirror: Clarity's funnel builder only offers Page visits and
   * Smart events — it cannot see the Pro modal (no URL change, no detected
   * click). Mirror the two Pro events to Clarity as custom API events so
   * the Clarity Pro funnel can be built from them. Guarded: if Clarity
   * has not loaded, nothing happens and the dataLayer push still stands. */
  var CLARITY_EVENTS = { pro_cta_click: true, pro_unlocked: true };
  function mirrorClarity(eventName) {
    try {
      if (!CLARITY_EVENTS[eventName]) return;
      if (typeof window.clarity === 'function') window.clarity('event', eventName);
    } catch (_) {}
  }
  function fqTrack(eventName, extra) {
    try {
      var payload = { event: eventName };
      var id = identity();
      for (var k in id) payload[k] = id[k];
      if (extra) for (var k2 in extra) payload[k2] = extra[k2];
      window.dataLayer.push(payload);
      mirrorClarity(eventName);
      /* Canonical event aliases (2026-11-29, Phase 3): separate event
       * names carrying the same payload, so downstream funnels can use
       * either name without double-counting a conversion. */
      if (eventName === 'embed_copy_free') fqTrack('embed_copied', extra);
      if (eventName === 'result_shared' && extra && extra.share_method === 'copy_scenario_link') fqTrack('share_link_copied', extra);
      if (eventName === 'calculation_completed') onCompleted();
    } catch (_) {}
  }
  /* Backwards-compatible helper: template inline scripts and app.js call
   * fqPush(event) / fqPush(event, params). Before fq-track.js loads they
   * define their own local fqPush; once loaded, this global wins.
   * fqLeadSubmitted fires lead_form_submitted for the Section 6 email
   * form (the engine calls it after its own validation passes, so a
   * failed submit is never counted). */
  window.fqTrack = fqTrack;
  window.fqPush = function (eventName, extra) { fqTrack(eventName, extra); };
  window.fqLeadSubmitted = function (leadType) {
    fqTrack('lead_form_submitted', { lead_type: leadType || 'email_results' });
  };

  /* cta_location for white-label / Pro clicks: explicit data-cta-location
   * first, then the nearest labelled ancestor, else 'unknown'. */
  window.fqCtaLocation = function (el) {
    try {
      if (!el) return 'unknown';
      var n = el.closest ? el.closest('[data-cta-location]') : null;
      if (n) return n.getAttribute('data-cta-location') || 'unknown';
      if (el.closest) {
        if (el.closest('.fq-wl-box')) return 'sidebar';
        if (el.closest('footer')) return 'footer';
        if (el.closest('.site-header')) return 'header';
        if (el.closest('.viral-bar')) return 'below_results';
        if (el.closest('.fq-funnel')) return 'below_results';
        if (el.closest('.fq-minibar')) return 'mini_bar';
      }
      return 'unknown';
    } catch (_) { return 'unknown'; }
  };

  var isCalcPage = false;
  try {
    var ds0 = (document.body && document.body.dataset) || {};
    /* Calculator pages have #calcForm or a generated data-calculator-slug.
     * A legacy data-calc-id alone (e.g. about.html) does NOT make a page a
     * calculator — it is only an identity fallback (see identity()).
     * Engine adapter: the calculator.html template has neither; its
     * #inputsContainer marks a calculator page. */
    isCalcPage = !!(document.getElementById('calcForm') || ds0.calculatorSlug || document.getElementById('inputsContainer'));
  } catch (_) {}

  /* ---------- result_viewed: armed per completed calculation ---------- */
  var pendingViews = 0;
  var resultsInView = false;
  var resultsBox = null;
  function tryFireViewed() {
    if (pendingViews > 0 && resultsInView) {
      pendingViews = 0;
      fqTrack('result_viewed');
    }
  }
  function onCompleted() { pendingViews += 1; tryFireViewed(); }
  function armResultObserver() {
    try {
      /* Engine adapter: the new template's results live in
       * #resultsSection (there is no legacy #results element). */
      var section = document.getElementById('resultsSection');
      resultsBox = section || document.getElementById('results');
      if (!resultsBox || !('IntersectionObserver' in window)) return;
      var ob = new IntersectionObserver(function (entries) {
        for (var i = 0; i < entries.length; i++) {
          if (entries[i].isIntersecting) { resultsInView = true; tryFireViewed(); }
          else { resultsInView = false; }
        }
      }, { threshold: 0.5 });
      ob.observe(resultsBox);
      /* Legacy #results pages only: the page-load auto-run already
       * filled #results before this script ran, so count it as one
       * pending view. The engine template (#resultsSection) is armed
       * ONLY by a user calculation_completed — never by auto-load. */
      if (!section && (resultsBox.textContent || '').trim() !== '') pendingViews = 1;
      var clr = document.getElementById('clearBtn');
      if (clr) clr.addEventListener('click', function () { pendingViews = 0; });
    } catch (_) {}
  }

  /* ---------- calculation_started ---------- */
  function armStarted() {
    try {
      /* Engine adapter: the new template renders its inputs into
       * #inputsContainer (no #calcForm). Listeners on the container
       * catch input/change/focus from any descendant field. */
      var fired = false;
      var handler = function (e) {
        if (fired) return;
        fired = true;
        var fid = '';
        try { fid = (e && e.target && e.target.id) || ''; } catch (_) {}
        fqTrack('calculation_started', fid ? { first_field: fid } : {});
      };
      var form = document.getElementById('calcForm');
      if (form) {
        form.addEventListener('input', handler, true);
        form.addEventListener('change', handler, true);
        form.addEventListener('focus', handler, true);
      }
      var container = document.getElementById('inputsContainer');
      if (container) {
        container.addEventListener('input', handler, true);
        container.addEventListener('change', handler, true);
        container.addEventListener('focus', handler, true);
      }
    } catch (_) {}
  }

  /* ---------- Pro CTAs: Section 5 (#plusCta) and Section 7 (#proCta).
   * D1 (2026-11-26): Plus + Pro merged into ONE unified tier
   * "FigureQuick Pro" — both CTAs fire the same event with
   * plan='pro'; section '5'/'7' distinguishes placement. There is
   * deliberately no separate plus_cta_click event. The engine's
   * openCheckout() navigates straight to Stripe, but this listener
   * still runs first: the dataLayer push is synchronous and the
   * dispatch completes before the navigation takes effect. ---------- */
  function armProCtas() {
    try {
      [['plusCta', '5'], ['proCta', '7']].forEach(function (pair) {
        var el = document.getElementById(pair[0]);
        if (!el) return;
        el.addEventListener('click', function () {
          fqTrack('pro_cta_click', { plan: 'pro', section: pair[1] });
        });
      });
    } catch (_) {}
  }

  /* ---------- white-label CTA: Section 8 "See Embed Demo" button.
   * The embed lead-form submission fires the same event from the
   * form's own handler (modals.js / engine), so a failed submit is
   * never counted as a lead. ---------- */
  function armWhitelabel() {
    try {
      var btn = document.getElementById('embedDemoBtn');
      if (!btn) return;
      btn.addEventListener('click', function () {
        fqTrack('whitelabel_cta_click', { source: 'embed_demo_button' });
      });
    } catch (_) {}
  }

  /* ---------- affiliate CTA: Section 11 partner link.
   * partner_name comes from the data-partner-name attribute the
   * engine sets when it renders the category-matched offer. ---------- */
  function armAffiliate() {
    try {
      var cta = document.getElementById('affiliateCta');
      if (!cta) return;
      cta.addEventListener('click', function () {
        var name = '';
        try { name = cta.getAttribute('data-partner-name') || ''; } catch (_) {}
        fqTrack('affiliate_click', { partner_name: name });
      });
    } catch (_) {}
  }

  /* ---------- lead forms: started only (submitted fires on success,
   * from the form's own handler, so a failed send is never counted) ---------- */
  function armLeadStarted(inputId, leadType) {
    try {
      var inp = document.getElementById(inputId);
      if (!inp) return;
      var fired = false;
      var handler = function () {
        if (fired) return;
        fired = true;
        fqTrack('lead_form_started', { lead_type: leadType });
      };
      inp.addEventListener('focus', handler, true);
      inp.addEventListener('input', handler, true);
    } catch (_) {}
  }

  /* ---------- print ---------- */
  function armPrint() {
    try {
      var fired = false;
      window.addEventListener('beforeprint', function () {
        if (fired) return;
        fired = true;
        fqTrack('result_exported', { export_type: 'print' });
      });
    } catch (_) {}
  }

  /* ---------- custom-body fallback: pages that bypass WIRING
   * (height, scientific, graphing, currency-converter). WIRING sets
   * window.__fqWiring on standard pages; only arm the observer when
   * it is absent. Debounced; skips the first second after load so the
   * page's own initial render is not counted as a user calculation. ---------- */
  /* ---------- engine fallback: calculator.html + the 15 per-slug
   * flagships render results into #resultsSection. The engine IIFE
   * fires calculation_completed itself from render(), but the 15
   * per-slug copies never received that wiring (0x fqTrack in any of
   * them), so on the live flagship URLs calculation_completed had NO
   * firing source at all. This observer is the shared fix: it arms
   * only when window.__fqWiring is absent (the engine sets it, so
   * the engine never double-fires) and #resultsSection exists.
   * Trigger discipline matches the engine: the auto-load render
   * already populated #resultsSection during parsing (this script
   * loads deferred), so a populated section at arm time is ONE
   * auto_load completion — unless the "Updated" badge is showing,
   * which only a user render(true) can cause, in which case a user
   * completion already happened before this script arrived. Later
   * mutations (Calculate click, input/slider edit, preset click —
   * all re-render #resultsSection) fire trigger:'user', debounced
   * 800ms trailing like the engine, so drags/keystrokes coalesce. */
  function armEngineFallback(section) {
    try {
      if (!section || !('MutationObserver' in window)) return;
      /* Has the engine IIFE run yet? It builds the input fields into
       * #inputsContainer; before it runs that container is empty.
       * Per-slug IIFEs run on DOMContentLoaded, so on a slow parse
       * (or a first interaction that fires __fq3p early) this
       * deferred script can arrive BEFORE the IIFE: the section then
       * still holds its file placeholders (hero "$0", empty cards),
       * and the IIFE's render(false) rewrite must count as the
       * auto-load completion, not a user one (no user render can
       * precede it — listeners attach in the same IIFE, after which
       * render(false) runs synchronously). So: fire auto_load at arm
       * time only if the IIFE already ran; otherwise wait for the
       * first mutation burst and call it auto_load. */
      var iifeRan = false;
      try {
        var ic = document.getElementById('inputsContainer');
        iifeRan = !!ic && (ic.textContent || '').trim() !== '';
      } catch (_) {}
      var awaitingFirst = !iifeRan;
      var userAlready = false;
      try {
        var badge = document.getElementById('updatedBadge');
        userAlready = !!badge && !badge.classList.contains('hidden');
      } catch (_) {}
      if (!awaitingFirst) {
        fqTrack('calculation_completed', { trigger: userAlready ? 'user' : 'auto_load' });
      }
      var timer = null;
      var ob = new MutationObserver(function () {
        if (timer) clearTimeout(timer);
        timer = setTimeout(function () {
          try {
            /* No text-equality gate here: every burst is a render()
             * (nothing else writes #resultsSection — guide, related,
             * email and embed sections all live outside it, and the
             * badge toggle is an attribute change, which is not
             * observed). A Calculate click with unchanged inputs
             * still re-renders and still counts, exactly like the
             * engine's own trackCalculationCompleted. */
            if (awaitingFirst) {
              awaitingFirst = false;
              fqTrack('calculation_completed', { trigger: 'auto_load' });
            } else {
              fqTrack('calculation_completed', { trigger: 'user' });
            }
          } catch (_) {}
        }, 800);
      });
      ob.observe(section, { childList: true, characterData: true, subtree: true });
    } catch (_) {}
  }

  function armCustomFallback() {
    try {
      if (window.__fqWiring) return;
      /* Engine pages first: #resultsSection is their results root. */
      var section = document.getElementById('resultsSection');
      if (section) { armEngineFallback(section); return; }
      var targets = [];
      ['results', 'sciDisplay', 'resDouble', 'resParents'].forEach(function (id) {
        var el = document.getElementById(id);
        if (el) targets.push(el);
      });
      if (!targets.length || !('MutationObserver' in window)) return;
      var startAt = Date.now();
      var timer = null;
      var lastText = '';
      var ob = new MutationObserver(function () {
        if (Date.now() - startAt < 1000) return;
        if (timer) clearTimeout(timer);
        timer = setTimeout(function () {
          try {
            var txt = '';
            targets.forEach(function (el) { txt += (el.innerText || el.textContent || ''); });
            if (!txt.trim() || txt === lastText) return;
            lastText = txt;
            fqTrack('calculation_completed', {
              result_type: (identity().calculator_name || 'calculator') + '_generated',
              trigger: 'user'
            });
          } catch (_) {}
        }, 300);
      });
      targets.forEach(function (el) {
        ob.observe(el, { childList: true, characterData: true, subtree: true });
      });
    } catch (_) {}
  }

  /* ---------- calculator_view: wait for GTM ----------
   * FIX (2026-11-26): the old code pushed calculator_view at init on
   * the assumption that "GTM drains pre-load pushes when it arrives".
   * That is WRONG: GTM does NOT replay dataLayer event pushes that
   * happened before it loaded for Custom Event triggers. fq-track.js
   * is a deferred script (runs at DOMContentLoaded) while gtm.js is
   * injected later by __fq3p (requestIdleCallback / window.load + 300ms),
   * so the init push ALWAYS landed before GTM's listener existed and
   * the event was lost. The other events fire on user interaction,
   * after GTM is listening, which is why they reach GA4 and this one
   * did not.
   * Fix: push calculator_view only once GTM is ready — detected by
   * window.google_tag_manager['GTM-57RTCVQ8'], which gtm.js creates
   * when it executes (its dataLayer.push override is installed in the
   * same boot sequence, so a push after this signal is intercepted and
   * the Custom Event trigger fires). Poll every 100ms. If GTM has not
   * appeared after 10s (blocked/slow), push anyway: by then GTM has
   * either loaded (push intercepted) or failed (push sits harmlessly
   * in dataLayer). Consent Mode v2 needs no separate wait: its default
   * is an inline head script that runs during parsing, before any
   * deferred script, so it is always applied before this code runs,
   * and GTM reads it from the front of the dataLayer queue on load.
   * __fqViewPushed is set ONLY inside pushView(), so a skipped/early
   * attempt can never consume the one push — the event fires exactly
   * once, and only once GTM is actually ready. */
  var GTM_CONTAINER_ID = 'GTM-57RTCVQ8';
  function gtmReady() {
    try {
      var gtm = window.google_tag_manager;
      return !!(gtm && gtm[GTM_CONTAINER_ID]);
    } catch (_) { return false; }
  }
  function pushView() {
    if (window.__fqViewPushed) return;
    window.__fqViewPushed = true;
    fqTrack('calculator_view');
  }
  function armView() {
    if (gtmReady()) { pushView(); return; }
    var start = Date.now();
    var timer = setInterval(function () {
      try {
        if (gtmReady() || Date.now() - start >= 10000) {
          clearInterval(timer);
          pushView();
        }
      } catch (_) { clearInterval(timer); pushView(); }
    }, 100);
  }

  /* ---------- Clarity consent bridge (non-EEA, deterministic flag) ----------
   * FIX (2026-11-29): TWO defects made Clarity record 0 sessions while
   * GA4 recorded 9. (1) armClarityConsent() was called only inside
   * init() AFTER `if (!isCalcPage) return;`, so it never ran on
   * non-calculator pages (index, pricing, white-label) — and
   * index.html never even loads fq-track.js (its __fq3p loads only
   * GTM + Impact; fixed in site/index.html). The bridge now arms
   * BEFORE the isCalcPage gate, on every page that loads this script.
   * (2) The grant used deprecated V1 clarity('consent', true);
   * Microsoft's Consent API V2 is clarity('consentv2',
   * { ad_Storage, analytics_Storage }) — keys case-sensitive.
   * EEA/UK/CH stay fail-closed: the grant still fires only when
   * deriveNonEeaConsent() reads analytics_storage.default === true.
   * BRIDGE (2026-11-26, reworked): Clarity (zfbn3h2jou) did NOT record the
   * 7:01 PM Nov 26 US test visit (no banner click). The 6:22 PM
   * recording was a banner-click (Accept all) visit. The likely
   * cause: Clarity's project-level Cookies setting still waits for
   * an explicit window.clarity('consent', ...) call, which never
   * fires for visitors who never touch the banner. CookieYes only
   * calls it on a banner interaction, and its Clarity Consent API
   * integration is now OFF, so it does not call it at all.
   * Fix: grant Clarity consent automatically for non-EEA visitors,
   * gated on the deterministic flag window.__fqNonEeaConsent. The
   * head Consent Mode v2 block initializes it to false (fail-closed,
   * EEA/denied); fq-track.js derives it from the Consent Mode v2
   * DEFAULT: google_tag_data.ics.entries.analytics_storage.default
   * === true. That default is true for US/non-EEA (the head inline
   * script grants analytics_storage by default outside the EEA list)
   * and false for EEA/UK/CH (region-scoped default denies it). The
   * region param is evaluated by Google, not by head JS, so reading
   * the default is the only correct way to know the visitor's
   * region-derived default. So EEA visitors still wait for explicit
   * CookieYes opt-in, while US/non-EEA visitors grant Clarity
   * consent without a banner click.
   * WHY NOT THE LITERAL BRANCH PLACEMENT: Jacob's order put
   * __fqNonEeaConsent = false inside the EEA branch and = true
   * inside the global branch, but the v2 block is TWO SEQUENTIAL
   * gtag('consent','default',...) calls, not if/else branches —
   * both execute for every visitor, so a literal false-then-true
   * would leave EVERY visitor (including EEA) with true. The flag
   * is therefore initialized to false in the head and derived here
   * from the region-evaluated default instead. Same flag name and
   * same bridge snippet as specified; only the placement differs,
   * to keep the EEA semantics correct.
   * window.clarity is loaded by GTM Tag 29 (clarity.ms/tag/zfbn3h2jou),
   * which fires after GTM loads, so it may not exist when this
   * deferred script runs — poll every 100ms (same style as armView)
   * until it appears, with a 10s timeout. The call happens EXACTLY
   * ONCE, guarded by window.__fqClarityConsentGranted, set only when
   * the call is actually made. Never call clarity('consentv2', ...) with
   * 'denied' here. If google_tag_data (or any part of the chain) is missing,
   * fail closed: do not call.
   * LIMITATION (flagged, by design): this checks the DEFAULT, not
   * the visitor's later effective choice. If a US visitor clicks
   * "Reject All" on the CookieYes banner AFTER this bridge has
   * already granted consent, there is no consentv2 revocation here,
   * so Clarity would keep recording that visitor.
   * That is the consequence of the .default check Jacob specified;
   * a future effective-state check would be needed to revoke on
   * reject. */
  function deriveNonEeaConsent() {
    try {
      var gtd = window.google_tag_data;
      var d = (gtd && gtd.ics && gtd.ics.entries && gtd.ics.entries.analytics_storage)
        ? gtd.ics.entries.analytics_storage.default : undefined;
      window.__fqNonEeaConsent = (d === true);
    } catch (_) { window.__fqNonEeaConsent = false; }
  }
  function grantClarityConsent() {
    try {
      if (window.__fqClarityConsentGranted) return;
      deriveNonEeaConsent();
      if (typeof window.clarity === 'function' && window.__fqNonEeaConsent === true) {
        /* Consent API V2 (Microsoft deprecated V1 clarity('consent', true)):
         * analytics granted for non-EEA, ads denied (no ad consent given).
         * Keys are case-sensitive: ad_Storage / analytics_Storage. */
        window.clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'granted' });
        window.__fqClarityConsentGranted = true;
      }
    } catch (_) {}
  }
  function armClarityConsent() {
    grantClarityConsent();
    if (window.__fqClarityConsentGranted) return;
    var start = Date.now();
    var timer = setInterval(function () {
      try {
        grantClarityConsent();
        if (window.__fqClarityConsentGranted || Date.now() - start >= 10000) {
          clearInterval(timer);
        }
      } catch (_) { clearInterval(timer); }
    }, 100);
  }

  /* ---------- init ---------- */
  function init() {
    /* Clarity consent runs on EVERY page (2026-11-29 fix): it must NOT
     * sit behind the isCalcPage gate — non-calculator pages (index,
     * pricing, white-label) never reach armClarityConsent() otherwise,
     * so Clarity never gets a consent signal there. Calculator-only
     * arming stays behind the gate below. */
    armClarityConsent();
    if (!isCalcPage) return;
    armView();
    armResultObserver();
    armStarted();
    armProCtas();
    armWhitelabel();
    armAffiliate();
    armLeadStarted('fqEmailPdfInput', 'email_results');
    armLeadStarted('emailLeadInput', 'newsletter');
    /* Engine adapter: Section 6 email capture (#emailAddr) and the
     * Section 8 embed lead form (#workEmail) have no legacy ids. */
    armLeadStarted('emailAddr', 'email_results');
    armLeadStarted('workEmail', 'embed_lead');
    armPrint();
    armCustomFallback();
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
