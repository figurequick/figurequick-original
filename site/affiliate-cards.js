// affiliate-cards.js — renders affiliate placements on the simple-style pages
// (new calculators, homepage, niche pages, All Calculators) using the SAME
// config.js data and formula as the original calculator pages (app.js):
//   featured card = affiliates[category] (fallback: shopify)
//   top 3        = top3Matrix[category] (NO fallback: missing category
//                  returns null and the container is hidden — never serve
//                  another category's matrix, e.g. ecommerce, to an
//                  unrelated category such as mortgage/retirement/fitness)
//   ZIP box      = zipLeadOffers[category], shown only where an offer exists
// Slots in the HTML: <div class="aff-slot" data-aff-card="key"></div>,
// <div class="aff-slot" data-aff-top3="key"></div>,
// <div class="aff-slot" data-aff-zip="key"></div>.
(function () {
  var CAT_NAMES = {
    'real-estate': 'Mortgages & Loans',
    'small-business': 'Small Business Finance',
    'insurance': 'Insurance',
    'ecommerce': 'E-Commerce & Seller Tools',
    'freelance': 'Freelance & Gig Work',
    'construction': 'Construction & Home Improvement',
    'tax': 'Tax & S-Corp Strategy',
    'retirement': 'Personal Finance & Retirement',
    'investing': 'Investing & Wealth',
    'health': 'Health & Fitness',
    'auto': 'Auto Loan & Lease'
  };

  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  // Top-3 matrix lookup: no cross-category fallback. A missing category
  // returns null and the slot is hidden (see render() below).
  function getTop3Rows(cfg, category) {
    if (!cfg || !cfg.top3Matrix) return null;
    var rows = cfg.top3Matrix[category];
    if (!rows || !rows.length) return null;
    return rows;
  }

  function render() {
    var cfg = window.FIGUREQUICK_CONFIG;
    if (!cfg || !cfg.affiliates) return;
    var affs = cfg.affiliates;

    // Featured card (one per slot)
    Array.prototype.forEach.call(document.querySelectorAll('[data-aff-card]'), function (slot) {
      var key = slot.getAttribute('data-aff-card') || 'ecommerce';
      var a = affs[key] || affs.shopify;
      if (!a) return;
      slot.innerHTML =
        '<div class="affiliate-card"><div>' +
        '<span class="aff-badge">' + esc(a.badge) + '</span>' +
        '<div class="aff-title">' + esc(a.headline) + '</div>' +
        '<div class="aff-desc">' + esc(a.OfferText) + '</div>' +
        '</div>' +
        '<a href="' + esc(a.url) + '" target="_blank" rel="noopener sponsored" class="btn btn-emerald">' + esc(a.ctaText) + '</a>' +
        '</div>' +
        '<div class="ftc-inline-notice" role="note"><strong>FTC Affiliate Disclosure:</strong>' +
        '<span>We may earn a commission when you click partner links or sign up — at no extra cost to you. ' +
        'Partner relationships never change our math. ' +
        '<a href="./affiliate-disclosure.html">Read full disclosure &rarr;</a></span></div>';
      var cardLink = slot.querySelector('a.btn');
      if (cardLink) cardLink.addEventListener('click', function () {
        if (window.fqTrack) window.fqTrack('affiliate_click', { partner_name: a.name });
      });
    });

    // Top 3 provider list (one per slot)
    Array.prototype.forEach.call(document.querySelectorAll('[data-aff-top3]'), function (slot) {
      var key = slot.getAttribute('data-aff-top3') || '';
      var rows = getTop3Rows(cfg, key);
      if (!rows) { slot.style.display = 'none'; return; }
      var name = CAT_NAMES[key] || 'this category';
      var html = '<section class="provider-matrix-card"><div class="matrix-header"><div>' +
        '<span class="matrix-eyebrow">Partner Comparison (Sponsored / Affiliate Links)</span>' +
        '<h2>Featured Partner for ' + esc(name) + '</h2></div>' +
        '<a href="./advertise.html" class="sponsor-badge-link">Sponsor This Calculator (' + esc(cfg.sponsorPrice || '$99/mo') + ')</a></div>' +
        '<div class="provider-list">';
      rows.forEach(function (t) {
        var link = (affs[t.urlKey] || affs.shopify || {}).url || '#';
        html += '<div class="provider-row"><div><span class="provider-rank">' + esc(t.rank) + '</span>' +
          '<div class="provider-name">' + esc(t.name) + '</div>' +
          '<div class="provider-rating">' + esc(t.rating) + '</div></div>' +
          '<div class="provider-highlight">' + esc(t.highlight) + '</div>' +
          '<a href="' + esc(link) + '" target="_blank" rel="noopener sponsored" class="btn btn-emerald">' + esc(t.cta) + '</a></div>';
      });
      html += '</div></section>';
      slot.innerHTML = html;
      Array.prototype.forEach.call(slot.querySelectorAll('.provider-row a.btn'), function (link, idx) {
        link.addEventListener('click', function () {
          if (window.fqTrack) window.fqTrack('affiliate_click', { partner_name: (rows[idx] && rows[idx].name) || '' });
        });
      });
    });

    // ZIP lead box (only where the category has an offer — mirrors app.js)
    Array.prototype.forEach.call(document.querySelectorAll('[data-aff-zip]'), function (slot) {
      var key = slot.getAttribute('data-aff-zip') || 'ecommerce';
      var offer = cfg.zipLeadOffers && cfg.zipLeadOffers[key];
      if (!offer) return;
      slot.innerHTML =
        '<div class="zip-lead-box"><div>' +
        '<strong class="zip-lead-title">' + esc(offer.title) + '</strong>' +
        '<div class="zip-lead-sub">Enter your 5-digit ZIP to compare pre-screened local providers with zero obligation.</div>' +
        '<div class="zip-lead-note">Clicking the button opens our partner directory in a new tab. We do not store your ZIP code on our servers.</div>' +
        '</div>' +
        '<div class="zip-form"><input type="text" class="zip-lead-input" placeholder="Enter 5-digit ZIP" maxlength="10" aria-label="5-Digit ZIP Code" />' +
        '<button type="button" class="btn btn-primary zip-lead-btn">' + esc(offer.btn) + '</button></div>' +
        '<div class="zip-lead-error" role="alert" style="display:none;color:#be123c;font-size:.85rem;margin-top:8px;">Please enter a valid 5-digit ZIP code.</div></div>';
      var btn = slot.querySelector('.zip-lead-btn');
      var input = slot.querySelector('.zip-lead-input');
      var err = slot.querySelector('.zip-lead-error');
      if (btn) btn.addEventListener('click', function () {
        var zip = (input && input.value || '').trim();
        if (!/^\d{5}$/.test(zip)) {
          if (err) err.style.display = 'block';
          if (input) input.focus();
          return;
        }
        if (err) err.style.display = 'none';
        window.open(offer.baseUrl + encodeURIComponent(zip), '_blank', 'noopener');
      });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', render);
  } else {
    render();
  }
})();
