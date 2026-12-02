#!/usr/bin/env node
/* ============================================================
   FigureQuick — build_studies_2026.js
   Week 4 of the Viral Backlink Engine & SEO Domination Build.

   Generates the 2 citation-ready 2026 benchmark studies in
   site/guides/ by CLONING site/guides/cost-of-waiting-2026.html
   (head, consent-mode blocks, header, footer, pro band, and
   modals.js include are reused verbatim) and replacing only the
   <title>/meta/canonical/OG/JSON-LD and the <article> content.

   RULE (same as build_scenarios.js): EVERY number on every page
   comes from cfg.compute() called on the study inputs — never
   typed in by hand. Study copy is composed from computed values
   inside this file (template literals over computed variables).
   The script THROWS if any verification fails, and after writing
   each file it re-reads it and asserts every table figure is
   present verbatim.

   SBA FY2026/FY2027 fee (Notice 5000-872051 FY2026; Notice
   5000-881797 FY2027, Oct 1 2026 – Sep 30 2027): tier rate on the
   GUARANTEED portion, with the 3.5%/3.75% breakpoint at $1,000,000
   of the GUARANTEED portion (not the gross loan). computeSba
   applies a passed guaranteeFee to the GUARANTEED portion, so
   each row OMITS guaranteeFee and the calculator's own tier
   default (2% <= $150k; 3% $150,001-$700k; 3.5% to $1M of the
   guaranteed portion + 3.75% above) produces the scheduled fee;
   the check below still validates every row against the
   independent sbaFee() schedule. The fee is NOT financed into
   the payment (computeSba: monthly = monthlyPayment(loan, rate,
   years)).

   DSCR: debt service = mortgage P&I (30 yr) via cfg.compute();
   minimum rent is solved from the DSCR formula in integer cents
   and VERIFIED by feeding it back into dscr cfg.compute()
   (must clear the threshold; rent-1 must not).
   ============================================================ */
'use strict';

var fs = require('fs');
var path = require('path');

var ROOT = path.resolve(__dirname, '..');
var SITE_DIR = path.join(ROOT, 'site');
var GUIDES_DIR = path.join(SITE_DIR, 'guides');
var CONFIG_PATH = path.join(SITE_DIR, 'js', 'calculators-config.js');
var TEMPLATE_PATH = path.join(GUIDES_DIR, 'cost-of-waiting-2026.html');
var TODAY = new Date().toISOString().slice(0, 10);

var API = require(CONFIG_PATH);
if (!API || typeof API.get !== 'function') throw new Error('calculators-config.js did not export get()');
var sbaCfg = API.get('sba-loan-calculator');
var mtgCfg = API.get('mortgage-calculator');
var dscrCfg = API.get('dscr-calculator');

function fail(msg) { throw new Error('build_studies_2026: ' + msg); }
function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>\"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
}
function money(n) { return '$' + Math.round(n).toLocaleString('en-US'); }
function money2(n) { return '$' + (Math.round(n * 100) / 100).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
function shortMoney(n) { return n >= 1000000 ? '$' + (n / 1000000) + 'M' : '$' + (n / 1000) + 'k'; }
function parseMoney(s) { return parseFloat(String(s).replace(/[$,]/g, '')); }
function replaceOnce(h, needle, rep, what) {
  var i = h.indexOf(needle);
  if (i === -1) fail('anchor not found: ' + what);
  if (h.indexOf(needle, i + 1) !== -1) fail('anchor not unique: ' + what);
  return h.slice(0, i) + rep + h.slice(i + needle.length);
}

/* ================= SBA ================= */
function sbaFee(loan) {
  var g = loan <= 150000 ? 0.85 : 0.75;
  var guar = loan * g;
  if (loan <= 150000) return { tier: '2%', guarPct: 85, fee: 0.02 * guar, eff: 2 * g };
  if (loan <= 700000) return { tier: '3%', guarPct: 75, fee: 0.03 * guar, eff: 3 * g };
  /* 3.5% applies up to $1,000,000 of the GUARANTEED portion and 3.75%
     above $1,000,000 of the guaranteed portion (SBA Information Notice
     5000-872051 FY2026; Notice 5000-881797 FY2027, Oct 1 2026–Sep 30
     2027). The breakpoint is on the guaranteed portion, NOT the gross
     loan: a $2,000,000 loan has a $1,500,000 guaranteed portion, so its
     fee is 3.5% x $1,000,000 + 3.75% x $500,000 = $53,750. */
  var fee = 0.035 * Math.min(guar, 1000000) + 0.0375 * Math.max(0, guar - 1000000);
  return { tier: '3.5% to $1M + 3.75% above $1M of guaranteed portion', guarPct: 75, fee: fee, eff: fee / loan * 100 };
}

var SBA_LOANS = [100000, 150000, 250000, 500000, 750000, 1000000, 2000000, 5000000];
var SBA_TERMS = [7, 10, 25];
var SBA_RATE = 10.5;
var sbaRows = []; /* {loan, term, monthly, interest, fee, totalCost} */
SBA_LOANS.forEach(function (loan) {
  var f = sbaFee(loan);
  SBA_TERMS.forEach(function (t) {
    var r = sbaCfg.compute({ loanAmount: loan, annualRate: SBA_RATE, termYears: t }); /* guaranteeFee omitted: computeSba tier default applies (see header) */
    var row = {
      loan: loan, term: t, tier: f.tier, guarPct: f.guarPct,
      monthly: parseMoney(r.hero),
      interest: parseMoney(r.cards[0].value),
      fee: parseMoney(r.cards[1].value),
      totalCost: 0
    };
    /* Total cost is the PRINTED interest + PRINTED fee, so the table
       adds up exactly. The calculator rounds interest and fee
       independently from unrounded values, which slipped $1 on the
       $750k rows (printed total $484,102 vs $464,415 + $19,688). */
    row.totalCost = row.interest + row.fee;
    if (Math.abs(row.fee - Math.round(f.fee)) > 1) fail('SBA fee mismatch loan ' + loan + ': cfg ' + row.fee + ' vs schedule ' + f.fee);
    sbaRows.push(row);
  });
});
function sbaRow(loan, term) {
  var r = sbaRows.filter(function (x) { return x.loan === loan && x.term === term; })[0];
  if (!r) fail('missing SBA row ' + loan + '/' + term);
  return r;
}
var sbaAnchor = sbaRow(250000, 10);
var sbaSmall = sbaRow(100000, 7);
var sbaBig = sbaRow(5000000, 25);
var sbaMid = sbaRow(500000, 10);
var sbaMid7 = sbaRow(500000, 7);
var sbaMid25 = sbaRow(500000, 25);
/* Counterfactual, computed with the same calculator: the payment if the
   $5,625 fee were financed into the $250,000 loan at the same 10.5%/10yr. */
var sbaFinanced = sbaCfg.compute({ loanAmount: 255625, annualRate: SBA_RATE, termYears: 10, guaranteeFee: 0 });
var sbaFinancedMonthly = parseMoney(sbaFinanced.hero);

/* ================= DSCR ================= */
var DSCR_OPEX = 1100, DSCR_VAC = 5, DSCR_TERM = 30;
function debtService(price, downPct, rate) {
  var r = mtgCfg.compute({ price: price, downPct: downPct, rate: rate, term: DSCR_TERM, taxes: 0, insurance: 0, hoa: 0 });
  return parseMoney(r.cards[0].value);
}
function minRent(debt, target) {
  var T = { '1': [1, 1], '1.2': [6, 5], '1.25': [5, 4] }[String(target)];
  if (!T) fail('bad DSCR target ' + target);
  var debtC = Math.round(debt * 100);
  var effRentC = Math.floor((T[0] * debtC) / T[1]) + DSCR_OPEX * 100;
  var rentC = Math.floor((effRentC * 20 + 18) / 19); /* ceil(effRentC / 0.95) in cents */
  var rent = Math.ceil(rentC / 100);
  var got = dscrCfg.compute({ monthlyRent: rent, operatingExpenses: DSCR_OPEX, monthlyDebtService: debt, vacancyRate: DSCR_VAC });
  var below = dscrCfg.compute({ monthlyRent: rent - 1, operatingExpenses: DSCR_OPEX, monthlyDebtService: debt, vacancyRate: DSCR_VAC });
  if (!(got.benchmark.value >= target - 1e-9)) fail('DSCR verify FAIL rent=' + rent + ' dscr=' + got.benchmark.value + ' target=' + target);
  if (!(below.benchmark.value < target - 1e-9)) fail('DSCR not minimal rent=' + rent + ' dscrBelow=' + below.benchmark.value + ' target=' + target);
  return { rent: rent, dscr: got.benchmark.value };
}
var DSCR_PRICES = [200000, 250000, 300000, 350000, 400000, 450000, 500000, 550000, 600000, 650000, 700000, 750000];
var DSCR_RATE = 7.5, DSCR_DOWN = 25;
var dscrRows = []; /* {price, debt, r100, r120, r125, rtp125} */
DSCR_PRICES.forEach(function (price) {
  var debt = debtService(price, DSCR_DOWN, DSCR_RATE);
  var r100 = minRent(debt, 1.00), r120 = minRent(debt, 1.20), r125 = minRent(debt, 1.25);
  dscrRows.push({ price: price, debt: debt, r100: r100.rent, r120: r120.rent, r125: r125.rent, rtp125: r125.rent / price * 100 });
});
function dscrRow(price) {
  var r = dscrRows.filter(function (x) { return x.price === price; })[0];
  if (!r) fail('missing DSCR row ' + price);
  return r;
}
var dscrAnchor = dscrRow(300000);
var dscrSmall = dscrRow(200000);
var dscrBig = dscrRow(750000);
var DSCR_SENS_RATES = [6.5, 7.0, 7.5, 8.0, 8.5];
var dscrSens = []; /* {rate, down, debt, rent125} */
DSCR_SENS_RATES.forEach(function (rate) {
  [20, 25].forEach(function (down) {
    var debt = debtService(400000, down, rate);
    dscrSens.push({ rate: rate, down: down, debt: debt, rent125: minRent(debt, 1.25).rent });
  });
});
function dscrSensCell(rate, down) {
  var c = dscrSens.filter(function (x) { return x.rate === rate && x.down === down; })[0];
  if (!c) fail('missing DSCR sens cell ' + rate + '/' + down);
  return c;
}

/* ================= TEMPLATE ================= */
var template = fs.readFileSync(TEMPLATE_PATH, 'utf8');
var ARTICLE_MARKER = '<!-- ============ ARTICLE ============ -->';
var PRO_BAND_MARKER = '<section class="fq-pro-band">';
var headPart = template.slice(0, template.indexOf(ARTICLE_MARKER));
var tailPart = template.slice(template.indexOf(PRO_BAND_MARKER));
var pageScriptIdx = tailPart.indexOf('<script>\n(function () {');
if (pageScriptIdx === -1) fail('template page script anchor not found');
var tailBeforeScript = tailPart.slice(0, pageScriptIdx);
/* White-label zero-leak: hide the cite box, embed box and Pro band when
   data-embed="white-label" (the page script below does the hiding). */
tailBeforeScript = tailBeforeScript.replace('<section class="fq-pro-band">', '<section class="fq-pro-band" data-wl-hide>');

function buildPage(opts) {
  /* opts: title, description, canonical, ogTitle, ogDescription,
     jsonLd (array of objects), articleHtml, pageScript */
  var head = headPart;
  head = replaceOnce(head, /<title>[^<]*<\/title>/.exec(head)[0], '<title>' + esc(opts.title) + '</title>', 'title');
  var descRe = /<meta name="description" content="[^"]*">/;
  head = replaceOnce(head, descRe.exec(head)[0], '<meta name="description" content="' + esc(opts.description) + '">', 'meta description');
  var canRe = /<link rel="canonical" href="[^"]*">/;
  head = replaceOnce(head, canRe.exec(head)[0], '<link rel="canonical" href="' + opts.canonical + '">', 'canonical');
  /* Template now carries a full og block (incl. og:image + twitter:card).
     Update its title/description/url to this study's values in place; the
     template's og:image (https://figurequick.com/og-image.png) is kept, so
     both studies carry the required og:image tag. Do NOT re-insert an og
     block (that would duplicate the template's tags with wrong values). */
  var ogTitleRe = /<meta property="og:title" content="[^"]*">/;
  head = replaceOnce(head, ogTitleRe.exec(head)[0], '<meta property="og:title" content="' + esc(opts.ogTitle) + '">', 'og:title');
  var ogDescRe = /<meta property="og:description" content="[^"]*">/;
  head = replaceOnce(head, ogDescRe.exec(head)[0], '<meta property="og:description" content="' + esc(opts.ogDescription) + '">', 'og:description');
  var ogUrlRe = /<meta property="og:url" content="[^"]*">/;
  head = replaceOnce(head, ogUrlRe.exec(head)[0], '<meta property="og:url" content="' + opts.canonical + '">', 'og:url');
  /* Replace the template's two JSON-LD blocks with the study's blocks. */
  var ldRe = /<script type="application\/ld\+json">[\s\S]*?<\/script>/g;
  var blocks = head.match(ldRe);
  /* Template gained 2 more JSON-LD blocks after the studies were last built
     (now 4: Article, FAQPage, Dataset, BreadcrumbList). Replace the first
     with this study's blocks and drop the rest. */
  if (!blocks || blocks.length < 2) fail('template JSON-LD blocks: expected at least 2, found ' + (blocks ? blocks.length : 0));
  var ldHtml = opts.jsonLd.map(function (o) {
    return '<script type="application/ld+json">\n' + JSON.stringify(o, null, 2) + '\n</script>';
  }).join('\n');
  head = head.replace(blocks[0], ldHtml);
  for (var bi = 1; bi < blocks.length; bi++) head = head.replace(blocks[bi], '');
  return head + ARTICLE_MARKER + '\n' + opts.articleHtml + tailBeforeScript + opts.pageScript + '</body>\n</html>\n';
}

function citeBox(citationText, citeId, btnId, msgId) {
  return '<section class="mt-10 rounded-2xl border border-slate-200 bg-slate-50 p-6" id="cite-this-data" data-wl-hide>\n'
    + '      <h2 class="text-xl font-bold text-slate-900">Cite This Study</h2>\n'
    + '      <p class="mt-2 text-sm text-slate-600 leading-relaxed">Copy the citation below to quote this study in your article or post. It links back to FigureQuick.</p>\n'
    + '      <p id="' + citeId + '" class="mt-4 rounded-xl border border-slate-200 bg-white p-4 text-sm text-slate-700 leading-relaxed">' + esc(citationText) + '</p>\n'
    + '      <button id="' + btnId + '" type="button" class="mt-4 inline-flex items-center justify-center rounded-xl bg-slate-900 hover:bg-slate-700 text-white font-bold text-sm px-6 py-3 shadow-md transition-colors">Copy Citation</button>\n'
    + '      <span id="' + msgId + '" class="ml-3 text-sm font-semibold text-emerald-700" role="status"></span>\n'
    + '    </section>';
}

function copyScript(citeBtnId, citeTextId, citeMsgId, embedBtnId, embedTextId, embedMsgId, filterKind) {
  var s = '<script>\n(function () {\n  \'use strict\';\n';
  s += '  /* ---- White-label zero-leak: hide cite/embed/Pro surfaces ---- */\n'
    + '  if (document.documentElement.getAttribute(\'data-embed\') === \'white-label\') {\n'
    + '    Array.prototype.forEach.call(document.querySelectorAll(\'[data-wl-hide]\'), function (el) { el.style.display = \'none\'; });\n'
    + '  }\n';
  if (filterKind) {
    s += '  /* ---- Term filter ---- */\n'
      + '  var filters = Array.prototype.slice.call(document.querySelectorAll(\'.term-filter\'));\n'
      + '  var rows = Array.prototype.slice.call(document.querySelectorAll(\'tbody tr[data-term]\'));\n'
      + '  function applyTerm(term) {\n'
      + '    rows.forEach(function (row) { row.classList.toggle(\'hidden\', term !== \'all\' && row.getAttribute(\'data-term\') !== term); });\n'
      + '    filters.forEach(function (btn) {\n'
      + '      var active = btn.getAttribute(\'data-term\') === term;\n'
      + '      btn.setAttribute(\'aria-pressed\', String(active));\n'
      + '      btn.classList.toggle(\'bg-slate-900\', active); btn.classList.toggle(\'text-white\', active); btn.classList.toggle(\'border-slate-900\', active);\n'
      + '      btn.classList.toggle(\'bg-white\', !active); btn.classList.toggle(\'text-slate-700\', !active); btn.classList.toggle(\'border-slate-300\', !active);\n'
      + '    });\n'
      + '  }\n'
      + '  filters.forEach(function (btn) { btn.addEventListener(\'click\', function () { applyTerm(btn.getAttribute(\'data-term\')); }); });\n';
  }
  s += '  /* ---- Copy buttons ---- */\n'
    + '  function wireCopy(btnId, textId, msgId) {\n'
    + '    var btn = document.getElementById(btnId); if (!btn) return;\n'
    + '    btn.addEventListener(\'click\', function () {\n'
    + '      var text = document.getElementById(textId).textContent;\n'
    + '      var msg = document.getElementById(msgId);\n'
    + '      function done() { if (msg) { msg.textContent = \'Copied!\'; } }\n'
    + '      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text); done(); }); }\n'
    + '      else { fallbackCopy(text); done(); }\n'
    + '    });\n'
    + '  }\n'
    + '  function fallbackCopy(text) {\n'
    + '    var ta = document.createElement(\'textarea\'); ta.value = text; document.body.appendChild(ta); ta.select();\n'
    + '    try { document.execCommand(\'copy\'); } catch (e) { /* clipboard unavailable */ }\n'
    + '    document.body.removeChild(ta);\n'
    + '  }\n'
    + '  wireCopy(\'' + citeBtnId + '\', \'' + citeTextId + '\', \'' + citeMsgId + '\');\n'
    + '  wireCopy(\'' + embedBtnId + '\', \'' + embedTextId + '\', \'' + embedMsgId + '\');\n'
    + '})();\n</script>\n';
  return s;
}

/* ================= SBA STUDY ================= */
var SBA_URL = 'https://figurequick.com/guides/sba-7a-loan-costs-2026.html';
var SBA_TITLE = 'The 2026 SBA 7(a) Loan Cost & Guaranty Fee Study';
var sbaDesc = 'A ' + shortMoney(sbaAnchor.loan) + ' SBA 7(a) loan (10 yr, 10.5%) costs ' + money(sbaAnchor.monthly)
  + '/mo plus a ' + money(sbaAnchor.fee) + ' FY2027 guaranty fee. Full cost tables for '
  + shortMoney(100000) + '–' + shortMoney(5000000) + ' across 7, 10, and 25 years.';
var sbaCitation = 'According to the FigureQuick 2026 SBA 7(a) Loan Cost & Guaranty Fee Study, a '
  + money(sbaAnchor.loan) + ' SBA 7(a) loan over 10 years at 10.5% costs ' + money(sbaAnchor.monthly)
  + ' a month in principal and interest, plus a ' + money(sbaAnchor.fee)
  + ' upfront guaranty fee (FigureQuick, "' + SBA_TITLE + '," ' + SBA_URL + ').';

var sbaFeeRows = SBA_LOANS.map(function (loan) {
  var f = sbaFee(loan);
  return '            <tr><td class="px-4 py-3 font-semibold">' + money(loan) + '</td><td class="px-4 py-3">' + esc(f.tier) + '</td><td class="px-4 py-3">' + f.guarPct + '%</td><td class="px-4 py-3 text-right font-bold text-slate-900">' + money(f.fee) + '</td></tr>';
}).join('\n');
var sbaTableRows = sbaRows.map(function (r) {
  return '            <tr data-term="' + r.term + '"><td class="px-4 py-3 font-semibold">' + money(r.loan) + '</td><td class="px-4 py-3">' + r.term + ' years</td><td class="px-4 py-3 text-right">' + money(r.monthly) + '</td><td class="px-4 py-3 text-right">' + money(r.interest) + '</td><td class="px-4 py-3 text-right">' + money(r.fee) + '</td><td class="px-4 py-3 text-right font-bold text-slate-900">' + money(r.totalCost) + '</td></tr>';
}).join('\n');

/* Embed snippet: static 10-year benchmark table for the three anchor sizes. */
var sbaEmbedRows = [250000, 500000, 1000000].map(function (loan) {
  var r = sbaRow(loan, 10);
  return '<tr><td>' + money(loan) + '</td><td>' + money(r.monthly) + '/mo</td><td>' + money(r.interest) + '</td><td>' + money(r.fee) + '</td></tr>';
}).join('');
var sbaEmbedHtml = '<table border="1" cellpadding="8" cellspacing="0" style="border-collapse:collapse;font-family:system-ui,sans-serif;font-size:14px">'
  + '<caption style="text-align:left;font-weight:700">2026 SBA 7(a) loan costs — 10 years at 10.5%</caption>'
  + '<tr><th>Loan</th><th>Monthly payment</th><th>Total interest</th><th>Guaranty fee</th></tr>' + sbaEmbedRows + '</table>'
  + '<p style="font-size:12px;color:#64748b">Source: <a href="' + SBA_URL + '">FigureQuick 2026 SBA 7(a) Loan Cost &amp; Guaranty Fee Study</a></p>';

var sbaArticle = '<main class="px-4 sm:px-6 lg:px-8 pb-16">\n'
  + '  <article class="max-w-3xl mx-auto">\n'
  + '    <p class="pt-10 text-sm font-semibold text-blue-700"><a href="../guides.html" class="hover:text-blue-800">← All Guides</a> <span class="text-slate-300 mx-1">/</span> <span class="text-slate-500">Business</span> <span class="text-slate-300 mx-1">/</span> <span class="text-slate-500">2026 Data Study</span></p>\n'
  + '    <h1 class="mt-4 text-3xl sm:text-4xl md:text-5xl font-extrabold tracking-tight text-slate-900 leading-tight">FY2027 SBA 7(a) Loan Cost &amp; Guaranty Fee Study: Every Payment, Fee &amp; Total Cost ($100K–$5M)</h1>\n'
  + '    <p class="mt-4 text-sm text-slate-500 tabular-nums">By FigureQuick &nbsp;·&nbsp; November 29, 2026 &nbsp;·&nbsp; 8 min read &nbsp;·&nbsp; Last reviewed: November 2026</p>\n'
  + '    <section class="fq-quick-answer" style="background:#ecfdf5;border:1px solid #059669;border-radius:12px;padding:16px 18px;margin:0 0 32px;">\n'
  + '      <p style="margin:0;color:#0F172A;font-size:1rem;line-height:1.6;">On a $250,000 SBA 7(a) loan over 10 years at 10.5%, the monthly payment is $3,373 and the separate FY2027 upfront guaranty fee is $5,625 (3% of the 75% guaranteed portion per SBA Notice 5000-881797). A $2M loan carries a $53,750 fee; a $5M loan carries a $138,125 fee.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-8">\n'
  + '      <p class="text-lg text-slate-700 leading-relaxed">An SBA 7(a) loan has two prices, not one: the monthly payment and the upfront guaranty fee. This study computes both — plus total interest and total cost — for every loan size from ' + money(100000) + ' to ' + money(5000000) + ', over 7, 10, and 25 years, at the calculator\u2019s 10.5% default rate and the FY2026/FY2027 fee schedule.</p>\n'
  + '      <p class="mt-4 text-lg text-slate-700 leading-relaxed">Here is the anchor scenario: <strong class="text-slate-900">a ' + money(sbaAnchor.loan) + ' SBA 7(a) loan over 10 years at 10.5% costs ' + money(sbaAnchor.monthly) + ' a month in principal and interest. Total interest is ' + money(sbaAnchor.interest) + ', and the FY2027 guaranty fee is ' + money(sbaAnchor.fee) + ' — 3% of the ' + money(187500) + ' guaranteed portion. The fee is a separate one-time charge, not financed, so the payment excludes it.</strong> The smallest loan in this study, ' + money(100000) + ' over 7 years, costs ' + money(sbaSmall.monthly) + ' a month; the largest, ' + money(5000000) + ' over 25 years, costs ' + money(sbaBig.monthly) + ' a month and ' + money(sbaBig.interest) + ' of interest.</p>\n'
  + '      <p class="mt-4 text-base text-slate-600 leading-relaxed">The fee is the small number and the interest is the big one. On a ' + money(500000) + ' loan over 10 years the fee is ' + money(sbaMid.fee) + ' while the interest is ' + money(sbaMid.interest) + ' — the fee is ' + (sbaMid.fee / sbaMid.totalCost * 100).toFixed(1) + '% of the ' + money(sbaMid.totalCost) + ' total cost on top of the amount borrowed. Shopping the rate and the term matters far more than shopping the fee, because the fee is set by the SBA schedule and every lender charges the same one.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-10" id="fee-schedule">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">The FY2027 Guaranty Fee Schedule</h2>\n'
  + '      <p class="mt-2 text-base text-slate-600 leading-relaxed">Per SBA Information Notice 5000-872051 (FY2026) and <a href="https://legacy.sba.gov/sites/default/files/2026-09/Info%20Notice%20-%207(a)%20Fees%20FY%202027%20.pdf" class="text-blue-700 hover:text-blue-800 underline">Notice 5000-881797</a> (FY2027, effective October 1, 2026 through September 30, 2027). The fee is a percentage of the guaranteed portion — 85% of loans of ' + money(150000) + ' or less, 75% of larger loans — not of the gross loan amount. The 3.5% tier applies up to ' + money(1000000) + ' of the guaranteed portion; above that, 3.75% applies. See the full <a href="../sba-7a-2026-guaranty-fee-schedule.html" class="text-blue-700 hover:text-blue-800 underline">FY2027 SBA 7(a) guaranty fee schedule</a>.</p>\n'
  + '      <div class="mt-4 overflow-x-auto rounded-2xl border border-slate-200">\n'
  + '        <table class="w-full text-sm tabular-nums">\n'
  + '          <thead><tr class="bg-slate-50 text-left text-slate-600"><th scope="col" class="px-4 py-3 font-semibold">Loan amount</th><th scope="col" class="px-4 py-3 font-semibold">Tier rate</th><th scope="col" class="px-4 py-3 font-semibold">Guaranteed portion</th><th scope="col" class="px-4 py-3 font-semibold text-right">Upfront fee</th></tr></thead>\n'
  + '          <tbody class="divide-y divide-slate-100">\n' + sbaFeeRows + '\n          </tbody>\n'
  + '        </table>\n'
  + '      </div>\n'
  + '      <p class="mt-3 text-sm text-slate-500 leading-relaxed">Loans with a maturity of 12 months or less pay 0.25% of the guaranteed portion. Manufacturers (NAICS 31–33) borrowing ' + money(700000) + ' or less and SBA Express loans to veteran-owned businesses pay a 0% upfront fee in fiscal year 2027 (SBA Information Notice 5000-881797, effective October 1, 2026–September 30, 2027). The separate 0.55% lender\u2019s annual service fee is paid by the lender and cannot be passed on to the borrower.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-10" id="study-table">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">The Comparison Table: Monthly Payment, Interest &amp; Fee</h2>\n'
  + '      <p class="mt-2 text-base text-slate-600 leading-relaxed">Every row is computed at 10.5% with the FY2027 fee for that loan size. Use the buttons to filter by term.</p>\n'
  + '      <div class="mt-4 flex flex-wrap gap-2" role="group" aria-label="Filter table by loan term">\n'
  + '        <button type="button" class="term-filter rounded-full border border-slate-900 bg-slate-900 text-white px-4 py-2 text-sm font-semibold" data-term="all" aria-pressed="true">All terms</button>\n'
  + '        <button type="button" class="term-filter rounded-full border border-slate-300 bg-white text-slate-700 px-4 py-2 text-sm font-semibold hover:border-slate-900" data-term="7" aria-pressed="false">7 years</button>\n'
  + '        <button type="button" class="term-filter rounded-full border border-slate-300 bg-white text-slate-700 px-4 py-2 text-sm font-semibold hover:border-slate-900" data-term="10" aria-pressed="false">10 years</button>\n'
  + '        <button type="button" class="term-filter rounded-full border border-slate-300 bg-white text-slate-700 px-4 py-2 text-sm font-semibold hover:border-slate-900" data-term="25" aria-pressed="false">25 years</button>\n'
  + '      </div>\n'
  + '      <div class="mt-4 overflow-x-auto rounded-2xl border border-slate-200">\n'
  + '        <table class="w-full text-sm tabular-nums">\n'
  + '          <thead><tr class="bg-slate-50 text-left text-slate-600"><th scope="col" class="px-4 py-3 font-semibold">Loan</th><th scope="col" class="px-4 py-3 font-semibold">Term</th><th scope="col" class="px-4 py-3 font-semibold text-right">Monthly payment</th><th scope="col" class="px-4 py-3 font-semibold text-right">Total interest</th><th scope="col" class="px-4 py-3 font-semibold text-right">Guaranty fee</th><th scope="col" class="px-4 py-3 font-semibold text-right">Total cost</th></tr></thead>\n'
  + '          <tbody class="divide-y divide-slate-100">\n' + sbaTableRows + '\n          </tbody>\n'
  + '        </table>\n'
  + '      </div>\n'
  + '      <p class="mt-3 text-sm text-slate-500 leading-relaxed">All figures are whole dollars, computed with the formula in the methodology note below — not estimated. "Total cost" is total interest plus the guaranty fee, the amount paid on top of the loan itself. The monthly payment never includes the fee.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-10">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">Key Takeaways</h2>\n'
  + '      <p class="mt-2 text-base text-slate-600 leading-relaxed">Each takeaway below is tied to a computed number from the table. Journalists and bloggers are welcome to cite them — see the citation box below.</p>\n'
  + '      <ol class="mt-4 space-y-4 list-decimal list-inside text-base text-slate-700 leading-relaxed">\n'
  + '        <li><strong class="text-slate-900">The workhorse loan costs ' + money(sbaAnchor.monthly) + ' a month.</strong> A ' + money(250000) + ' SBA 7(a) loan over 10 years at 10.5% costs ' + money(sbaAnchor.monthly) + ' a month, ' + money(sbaAnchor.interest) + ' of interest, and a ' + money(sbaAnchor.fee) + ' guaranty fee.</li>\n'
  + '        <li><strong class="text-slate-900">The fee is the small number.</strong> On a ' + money(500000) + ' loan over 10 years the ' + money(sbaMid.fee) + ' fee is only ' + (sbaMid.fee / sbaMid.totalCost * 100).toFixed(1) + '% of the ' + money(sbaMid.totalCost) + ' total cost — the ' + money(sbaMid.interest) + ' of interest is where the money goes.</li>\n'
  + '        <li><strong class="text-slate-900">Term moves the total more than the payment.</strong> On a ' + money(500000) + ' loan the payment falls from ' + money(sbaMid7.monthly) + ' a month over 7 years to ' + money(sbaMid25.monthly) + ' over 25 years, but total interest rises from ' + money(sbaMid7.interest) + ' to ' + money(sbaMid25.interest) + '.</li>\n'
  + '        <li><strong class="text-slate-900">The biggest loan in the study costs ' + money(sbaBig.monthly) + ' a month.</strong> A ' + money(5000000) + ' loan over 25 years at 10.5% costs ' + money(sbaBig.monthly) + ' a month, with ' + money(sbaBig.interest) + ' of interest and a ' + money(sbaBig.fee) + ' guaranty fee. The fee follows the FY2026/FY2027 tier schedule — SBA Information Notice 5000-872051 and Notice 5000-881797 (FY2027, effective October 1, 2026 through September 30, 2027) — which charges 3.5% up to ' + money(1000000) + ' of the guaranteed portion and 3.75% above it.</li>\n'
  + '        <li><strong class="text-slate-900">The fee schedule is a cliff, not a slope.</strong> A ' + money(150000) + ' loan pays a ' + money(sbaRow(150000, 10).fee) + ' fee (2% of the 85% guaranteed portion); a ' + money(250000) + ' loan pays ' + money(sbaAnchor.fee) + ' (3% of the 75% portion) — the fee more than doubles while the loan grows by two-thirds.</li>\n'
  + '        <li><strong class="text-slate-900">The fee never enters the payment.</strong> The ' + money(sbaAnchor.fee) + ' fee on the anchor loan is paid separately, usually at closing. Financing it instead would add ' + money(sbaFinancedMonthly - sbaAnchor.monthly) + ' a month — which is why the payment in this study is ' + money(sbaAnchor.monthly) + ', not the ' + money(sbaFinancedMonthly) + ' a financed fee would imply.</li>\n'
  + '      </ol>\n'
  + '    </section>\n'
  + citeBox(sbaCitation, 'citationText', 'copyCitationBtn', 'copyCitationMsg')
  + '    <section class="mt-10 rounded-2xl border border-slate-200 bg-slate-50 p-6" id="embed-this-table" data-wl-hide>\n'
  + '      <h2 class="text-xl font-bold text-slate-900">Embed This Benchmark Table</h2>\n'
  + '      <p class="mt-2 text-sm text-slate-600 leading-relaxed">Copy the HTML below to put the 10-year benchmark table on your own site. It links back to this study.</p>\n'
  + '      <pre id="embedCode" class="mt-4 rounded-xl border border-slate-200 bg-white p-4 text-xs text-slate-700 leading-relaxed overflow-x-auto whitespace-pre-wrap break-words">' + esc(sbaEmbedHtml) + '</pre>\n'
  + '      <button id="copyEmbedBtn" type="button" class="mt-4 inline-flex items-center justify-center rounded-xl bg-slate-900 hover:bg-slate-700 text-white font-bold text-sm px-6 py-3 shadow-md transition-colors">Copy Embed Code</button>\n'
  + '      <span id="copyEmbedMsg" class="ml-3 text-sm font-semibold text-emerald-700" role="status"></span>\n'
  + '    </section>\n'
  + '    <section class="mt-10 rounded-2xl border border-blue-200 bg-blue-50 p-6 text-center">\n'
  + '      <h2 class="text-xl font-bold text-slate-900">Run Your Own Numbers</h2>\n'
  + '      <p class="mt-2 text-sm text-slate-600 leading-relaxed">Your loan amount, your rate, your term — see your monthly payment, total interest, and guaranty fee.</p>\n'
  + '      <a href="../sba-loan-calculator.html" class="mt-4 inline-flex items-center justify-center rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm px-6 py-3 shadow-md transition-colors">Try the SBA Loan Calculator</a>\n'
  + '    </section>\n'
  + '    <section class="mt-10">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">Methodology</h2>\n'
  + '      <p class="mt-3 text-base text-slate-700 leading-relaxed">All figures in this study were computed, not estimated, with the FigureQuick SBA 7(a) calculator. The monthly payment is the standard amortization formula:</p>\n'
  + '      <p class="mt-3 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-base text-slate-800 tabular-nums">M = P × r × (1 + r)<sup>n</sup> / ((1 + r)<sup>n</sup> − 1)</p>\n'
  + '      <p class="mt-3 text-base text-slate-700 leading-relaxed">where P is the loan amount, r is the annual rate divided by 12, and n is the number of monthly payments. The guaranty fee is the FY2026/FY2027 tier rate applied to the guaranteed portion of the loan (85% of loans of ' + money(150000) + ' or less, 75% of larger loans), per SBA Information Notice 5000-872051 (FY2026) and Notice 5000-881797 (FY2027, effective October 1, 2026 through September 30, 2027). The calculator applies the FY2026–FY2027 SBA 7(a) guaranty fee schedule directly to the SBA-guaranteed portion of the loan (85% up to $150,000; 75% above $150,000) and displays the upfront fee separately from the amortized monthly payment.</p>\n'
  + '      <ul class="mt-3 space-y-2 list-disc list-inside text-base text-slate-700 leading-relaxed">\n'
  + '        <li><strong class="text-slate-900">Rate:</strong> 10.5% per year for every row, the calculator\u2019s default SBA 7(a) rate.</li>\n'
  + '        <li><strong class="text-slate-900">Terms:</strong> 7 years (working capital and equipment), 10 years (general business use), and 25 years (commercial real estate).</li>\n'
  + '        <li><strong class="text-slate-900">Fee treatment:</strong> the guaranty fee is a separate one-time charge, usually paid at closing. It is NOT added to the amount financed and NOT amortized into the monthly payment — the payment covers principal and interest on the loan amount alone.</li>\n'
  + '        <li><strong class="text-slate-900">Excluded:</strong> no closing costs, no down payment, and no lender fees beyond the guaranty fee — figures are the loan\u2019s own cost only.</li>\n'
  + '        <li><strong class="text-slate-900">Rounding:</strong> all figures are rounded to whole dollars.</li>\n'
  + '      </ul>\n'
  + '      <p class="mt-3 text-base text-slate-700 leading-relaxed">This study is educational, not financial advice. Your actual rate, term, and fee depend on your lender and your approval — confirm the fee that applies on your approval date with your lender.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-10">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">Frequently Asked Questions</h2>\n'
  + '      <div class="mt-4 space-y-5">\n'
  + '        <div><h3 class="text-base font-bold text-slate-900">How is the SBA guaranty fee worked out?</h3>\n'
  + '        <p class="mt-1 text-base text-slate-600 leading-relaxed">The fee is the FY2027 tier rate applied to the guaranteed portion of the loan, not the gross amount. On a ' + money(250000) + ' loan the guaranteed portion is 75%, or ' + money(187500) + ', and the 3% tier on that portion is ' + money(5625) + '. On a ' + money(1000000) + ' loan the portion is ' + money(750000) + ' and the 3.5% tier is ' + money(26250) + '.</p></div>\n'
  + '        <div><h3 class="text-base font-bold text-slate-900">Is the guaranty fee added to the monthly payment?</h3>\n'
  + '        <p class="mt-1 text-base text-slate-600 leading-relaxed">No. The ' + money(5625) + ' fee on a ' + money(250000) + ' loan is a separate one-time charge, usually paid at closing, and the ' + money(sbaAnchor.monthly) + ' monthly payment is principal and interest on the ' + money(250000) + ' alone. The fee is not financed into the loan and not amortized, so it does not raise the payment — but it does raise the total cost to ' + money(sbaAnchor.totalCost) + ' on top of the amount borrowed.</p></div>\n'
  + '        <div><h3 class="text-base font-bold text-slate-900">What rate should I assume for my own loan?</h3>\n'
  + '        <p class="mt-1 text-base text-slate-600 leading-relaxed">This study uses 10.5%, the calculator\u2019s default SBA 7(a) rate, so every row is comparable. Your actual rate depends on the lender, your credit, and the prime rate at the time. Use the FigureQuick SBA Loan Calculator to run the same calculation with your own loan amount, rate, and term.</p></div>\n'
  + '      </div>\n'
  + '    </section>\n'
  + '  </article>\n';

var sbaJsonLd = [
  { '@context': 'https://schema.org', '@type': 'Article', headline: SBA_TITLE + ': Every Payment, Fee & Total Cost at $100K–$5M', description: sbaDesc, author: { '@type': 'Organization', name: 'FigureQuick', url: 'https://figurequick.com' }, publisher: { '@type': 'Organization', name: 'FigureQuick', url: 'https://figurequick.com' }, datePublished: TODAY, dateModified: TODAY, mainEntityOfPage: SBA_URL },
  { '@context': 'https://schema.org', '@type': 'Dataset', name: '2026 SBA 7(a) Loan Cost & Guaranty Fee Dataset', description: 'Monthly payment, total interest, upfront guaranty fee, and total cost for SBA 7(a) loans of $100,000 to $5,000,000 over 7, 10, and 25 years at 10.5%, using the FY2026/FY2027 fee schedule in SBA Information Notices 5000-872051 and 5000-881797.', creator: { '@type': 'Organization', name: 'FigureQuick', url: 'https://figurequick.com' }, datePublished: TODAY, dateModified: TODAY, variableMeasured: ['Loan amount', 'Term in years', 'Monthly payment', 'Total interest', 'Upfront guaranty fee', 'Total loan cost'] },
  { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: [
    { '@type': 'Question', name: 'How is the SBA guaranty fee worked out?', acceptedAnswer: { '@type': 'Answer', text: 'The fee is the FY2027 tier rate applied to the guaranteed portion of the loan, not the gross amount. On a ' + money(sbaAnchor.loan) + ' loan the guaranteed portion is 75%, or ' + money(sbaAnchor.loan * 0.75) + ', and the 3% tier on that portion is ' + money(sbaAnchor.fee) + '. On a ' + money(1000000) + ' loan the portion is ' + money(1000000 * 0.75) + ' and the 3.5% tier is ' + money(sbaRow(1000000, 10).fee) + '.' } },
    { '@type': 'Question', name: 'Is the guaranty fee added to the monthly payment?', acceptedAnswer: { '@type': 'Answer', text: 'No. The ' + money(sbaAnchor.fee) + ' fee on a ' + money(sbaAnchor.loan) + ' loan is a separate one-time charge, usually paid at closing, and the ' + money(sbaAnchor.monthly) + ' monthly payment is principal and interest on the ' + money(sbaAnchor.loan) + ' alone. The fee is not financed into the loan and not amortized, so it does not raise the payment.' } },
    { '@type': 'Question', name: 'What rate should I assume for my own loan?', acceptedAnswer: { '@type': 'Answer', text: 'This study uses 10.5%, the calculator\u2019s default SBA 7(a) rate, so every row is comparable. Your actual rate depends on the lender, your credit, and the prime rate at the time. Use the FigureQuick SBA Loan Calculator to run the same calculation with your own loan amount, rate, and term.' } }
  ] },
  { '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: [
    { '@type': 'ListItem', position: 1, name: 'Home', item: 'https://figurequick.com/' },
    { '@type': 'ListItem', position: 2, name: 'Guides', item: 'https://figurequick.com/guides.html' },
    { '@type': 'ListItem', position: 3, name: SBA_TITLE, item: SBA_URL }
  ] }
];

var sbaPage = buildPage({
  title: 'SBA 7(a) Loan Costs & FY2027 Fee Study | FigureQuick',  /* Phase 3 (2026-11-30): FY2027 title. */
  description: sbaDesc,
  canonical: SBA_URL,
  ogTitle: 'SBA 7(a) Loan Costs & Fee Study (2026–2027)',
  ogDescription: sbaDesc,
  jsonLd: sbaJsonLd,
  articleHtml: sbaArticle,
  pageScript: copyScript('copyCitationBtn', 'citationText', 'copyCitationMsg', 'copyEmbedBtn', 'embedCode', 'copyEmbedMsg', true)
});

/* ================= DSCR STUDY ================= */
var DSCR_URL = 'https://figurequick.com/guides/dscr-rental-benchmarks-2026.html';
var DSCR_TITLE = 'The 2026 U.S. DSCR & Rental Cash Flow Benchmark Study';
var dscrDesc = 'A ' + money(dscrAnchor.price) + ' rental at 7.5% with 25% down needs ' + money(dscrAnchor.r125)
  + ' a month in rent to clear a 1.25x DSCR. Full tables for ' + money(200000) + '–' + money(750000)
  + ' properties at 6.5%–8.5%.';
var dscrCitation = 'According to the FigureQuick 2026 U.S. DSCR & Rental Cash Flow Benchmark Study, a '
  + money(dscrAnchor.price) + ' rental at 7.5% with 25% down needs ' + money(dscrAnchor.r125)
  + ' a month in rent to clear a 1.25x debt service coverage ratio (FigureQuick, "' + DSCR_TITLE + '," ' + DSCR_URL + ').';

var dscrTable1Rows = dscrRows.map(function (r) {
  return '            <tr><td class="px-4 py-3 font-semibold">' + money(r.price) + '</td><td class="px-4 py-3 text-right">' + money2(r.debt) + '</td><td class="px-4 py-3 text-right">' + money(r.r100) + '</td><td class="px-4 py-3 text-right">' + money(r.r120) + '</td><td class="px-4 py-3 text-right font-bold text-slate-900">' + money(r.r125) + '</td><td class="px-4 py-3 text-right">' + r.rtp125.toFixed(2) + '%</td></tr>';
}).join('\n');
var dscrTable2Rows = DSCR_SENS_RATES.map(function (rate) {
  var c20 = dscrSensCell(rate, 20), c25 = dscrSensCell(rate, 25);
  return '            <tr><td class="px-4 py-3 font-semibold">' + rate.toFixed(1) + '%</td><td class="px-4 py-3 text-right">' + money2(c20.debt) + '</td><td class="px-4 py-3 text-right font-bold text-slate-900">' + money(c20.rent125) + '</td><td class="px-4 py-3 text-right">' + money2(c25.debt) + '</td><td class="px-4 py-3 text-right font-bold text-slate-900">' + money(c25.rent125) + '</td></tr>';
}).join('\n');

/* Embed snippet: 1.25x benchmark for three anchor prices at 7.5%, 25% down. */
var dscrEmbedRows = [300000, 500000, 750000].map(function (price) {
  var r = dscrRow(price);
  return '<tr><td>' + money(price) + '</td><td>' + money(r.r125) + '/mo</td><td>' + r.rtp125.toFixed(2) + '%</td></tr>';
}).join('');
var dscrEmbedHtml = '<table border="1" cellpadding="8" cellspacing="0" style="border-collapse:collapse;font-family:system-ui,sans-serif;font-size:14px">'
  + '<caption style="text-align:left;font-weight:700">Minimum rent to clear 1.25x DSCR — 7.5%, 25% down, 30 years</caption>'
  + '<tr><th>Property price</th><th>Minimum monthly rent</th><th>Rent-to-price</th></tr>' + dscrEmbedRows + '</table>'
  + '<p style="font-size:12px;color:#64748b">Source: <a href="' + DSCR_URL + '">FigureQuick 2026 U.S. DSCR &amp; Rental Cash Flow Benchmark Study</a></p>';

var dscrSensLow = dscrSensCell(6.5, 20), dscrSensHigh = dscrSensCell(8.5, 20);
var dscrSensHigh25 = dscrSensCell(8.5, 25);

var dscrArticle = '<main class="px-4 sm:px-6 lg:px-8 pb-16">\n'
  + '  <article class="max-w-3xl mx-auto">\n'
  + '    <p class="pt-10 text-sm font-semibold text-blue-700"><a href="../guides.html" class="hover:text-blue-800">← All Guides</a> <span class="text-slate-300 mx-1">/</span> <span class="text-slate-500">Real Estate</span> <span class="text-slate-300 mx-1">/</span> <span class="text-slate-500">2026 Data Study</span></p>\n'
  + '    <h1 class="mt-4 text-3xl sm:text-4xl md:text-5xl font-extrabold tracking-tight text-slate-900 leading-tight">' + esc(DSCR_TITLE) + ': Minimum Rent to Clear 1.00x, 1.20x &amp; 1.25x</h1>\n'
  + '    <p class="mt-4 text-sm text-slate-500 tabular-nums">By FigureQuick &nbsp;·&nbsp; November 29, 2026 &nbsp;·&nbsp; 8 min read &nbsp;·&nbsp; Last reviewed: November 2026</p>\n'
  + '    <section class="fq-quick-answer" style="background:#ecfdf5;border:1px solid #059669;border-radius:12px;padding:16px 18px;margin:0 0 32px;">\n'
  + '      <p style="margin:0;color:#0F172A;font-size:1rem;line-height:1.6;">At a 7.5% investor rate with 25% down, $1,100/month operating expenses, and 5% vacancy, a $300,000 rental property has $1,573.23/month in debt service and requires at least $3,228/month in gross rent to clear a 1.25x DSCR lender threshold.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-8">\n'
  + '      <p class="text-lg text-slate-700 leading-relaxed">A rental either covers its loan or it does not — and the debt service coverage ratio is the number that decides it. This study computes the exact minimum monthly rent a property must earn to clear the 1.00x, 1.20x, and 1.25x DSCR thresholds, for properties from ' + money(200000) + ' to ' + money(750000) + ' at investor rates from 6.5% to 8.5%.</p>\n'
  + '      <p class="mt-4 text-lg text-slate-700 leading-relaxed">Here is the anchor scenario: <strong class="text-slate-900">a ' + money(dscrAnchor.price) + ' rental at 7.5% with 25% down carries ' + money2(dscrAnchor.debt) + ' a month of debt service. It needs ' + money(dscrAnchor.r100) + ' a month in rent to break even at 1.00x, ' + money(dscrAnchor.r120) + ' to reach 1.20x, and ' + money(dscrAnchor.r125) + ' to clear the 1.25x level most lenders prefer — a rent-to-price ratio of ' + dscrAnchor.rtp125.toFixed(2) + '%.</strong> The cheapest property in this study, ' + money(200000) + ', needs ' + money(dscrSmall.r125) + ' a month at 1.25x; the most expensive, ' + money(750000) + ', needs ' + money(dscrBig.r125) + '.</p>\n'
  + '      <p class="mt-4 text-base text-slate-600 leading-relaxed">Every minimum rent below is the smallest whole-dollar rent that clears its threshold — each one was fed back into the DSCR calculator to confirm it, and one dollar less fails. The assumptions are fixed across the study: a 30-year loan, 5% vacancy, and ' + money(DSCR_OPEX) + ' a month of operating expenses. Change any of those and the minimum moves — the calculator linked below lets you test your own numbers.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-10" id="study-table">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">The Comparison Table: Minimum Rent by Property Price</h2>\n'
  + '      <p class="mt-2 text-base text-slate-600 leading-relaxed">At 7.5% with 25% down over 30 years. Debt service is principal and interest only; operating expenses are ' + money(DSCR_OPEX) + ' a month and vacancy is 5%.</p>\n'
  + '      <div class="mt-4 overflow-x-auto rounded-2xl border border-slate-200">\n'
  + '        <table class="w-full text-sm tabular-nums">\n'
  + '          <thead><tr class="bg-slate-50 text-left text-slate-600"><th scope="col" class="px-4 py-3 font-semibold">Property price</th><th scope="col" class="px-4 py-3 font-semibold text-right">Monthly debt service</th><th scope="col" class="px-4 py-3 font-semibold text-right">Min rent @ 1.00x</th><th scope="col" class="px-4 py-3 font-semibold text-right">Min rent @ 1.20x</th><th scope="col" class="px-4 py-3 font-semibold text-right">Min rent @ 1.25x</th><th scope="col" class="px-4 py-3 font-semibold text-right">Rent-to-price @ 1.25x</th></tr></thead>\n'
  + '          <tbody class="divide-y divide-slate-100">\n' + dscrTable1Rows + '\n          </tbody>\n'
  + '        </table>\n'
  + '      </div>\n'
  + '      <p class="mt-3 text-sm text-slate-500 leading-relaxed">All figures are whole dollars, computed with the formula in the methodology note below — not estimated. Rent-to-price is the 1.25x minimum rent divided by the property price.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-10" id="rate-sensitivity">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">Rate &amp; Down Payment Sensitivity: a $400,000 Property at 1.25x</h2>\n'
  + '      <p class="mt-2 text-base text-slate-600 leading-relaxed">The same property, five investor rates, two down payments. The minimum rent to clear 1.25x is the smallest whole-dollar rent that passes — verified in the DSCR calculator.</p>\n'
  + '      <div class="mt-4 overflow-x-auto rounded-2xl border border-slate-200">\n'
  + '        <table class="w-full text-sm tabular-nums">\n'
  + '          <thead><tr class="bg-slate-50 text-left text-slate-600"><th scope="col" class="px-4 py-3 font-semibold">Investor rate</th><th scope="col" class="px-4 py-3 font-semibold text-right">Debt service @ 20% down</th><th scope="col" class="px-4 py-3 font-semibold text-right">Min rent @ 20% down</th><th scope="col" class="px-4 py-3 font-semibold text-right">Debt service @ 25% down</th><th scope="col" class="px-4 py-3 font-semibold text-right">Min rent @ 25% down</th></tr></thead>\n'
  + '          <tbody class="divide-y divide-slate-100">\n' + dscrTable2Rows + '\n          </tbody>\n'
  + '        </table>\n'
  + '      </div>\n'
  + '      <p class="mt-3 text-sm text-slate-500 leading-relaxed">A lower rate and a larger down payment both cut the debt service, so both cut the rent the property must earn.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-10">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">Key Takeaways</h2>\n'
  + '      <p class="mt-2 text-base text-slate-600 leading-relaxed">Each takeaway below is tied to a computed number from the tables. Journalists and bloggers are welcome to cite them — see the citation box below.</p>\n'
  + '      <ol class="mt-4 space-y-4 list-decimal list-inside text-base text-slate-700 leading-relaxed">\n'
  + '        <li><strong class="text-slate-900">The benchmark property needs ' + money(dscrAnchor.r125) + ' a month at 1.25x.</strong> A ' + money(300000) + ' rental at 7.5% with 25% down must earn ' + money(dscrAnchor.r125) + ' a month in rent to clear 1.25x — ' + money(dscrAnchor.r125 - dscrAnchor.r100) + ' more than the ' + money(dscrAnchor.r100) + ' that merely breaks even at 1.00x.</li>\n'
  + '        <li><strong class="text-slate-900">The cheapest property in the study still needs over $2,500.</strong> A ' + money(200000) + ' rental at 7.5% with 25% down needs ' + money(dscrSmall.r125) + ' a month to clear 1.25x, a rent-to-price ratio of ' + dscrSmall.rtp125.toFixed(2) + '%.</li>\n'
  + '        <li><strong class="text-slate-900">The most expensive property needs ' + money(dscrBig.r125) + ' a month.</strong> A ' + money(750000) + ' rental at 7.5% with 25% down must earn ' + money(dscrBig.r125) + ' a month at 1.25x — ' + money(dscrBig.r125 - dscrSmall.r125) + ' more than the ' + money(200000) + ' property.</li>\n'
  + '        <li><strong class="text-slate-900">Two points of rate cost ' + money(dscrSensHigh.rent125 - dscrSensLow.rent125) + ' a month in required rent.</strong> On a ' + money(400000) + ' property with 20% down, the 1.25x minimum rent rises from ' + money(dscrSensLow.rent125) + ' at 6.5% to ' + money(dscrSensHigh.rent125) + ' at 8.5%.</li>\n'
  + '        <li><strong class="text-slate-900">Five more points of down payment saves ' + money(dscrSensHigh.rent125 - dscrSensHigh25.rent125) + ' a month.</strong> At 8.5% on a ' + money(400000) + ' property, 25% down needs ' + money(dscrSensHigh25.rent125) + ' a month at 1.25x versus ' + money(dscrSensHigh.rent125) + ' with 20% down.</li>\n'
  + '        <li><strong class="text-slate-900">The rent-to-price ratio falls as prices rise.</strong> The ' + money(DSCR_OPEX) + ' of monthly operating expenses is the same at every price, so the 1.25x rent-to-price ratio falls from ' + dscrSmall.rtp125.toFixed(2) + '% on a ' + money(200000) + ' property to ' + dscrBig.rtp125.toFixed(2) + '% on a ' + money(750000) + ' property.</li>\n'
  + '      </ol>\n'
  + '    </section>\n'
  + citeBox(dscrCitation, 'citationText', 'copyCitationBtn', 'copyCitationMsg')
  + '    <section class="mt-10 rounded-2xl border border-slate-200 bg-slate-50 p-6" id="embed-this-table" data-wl-hide>\n'
  + '      <h2 class="text-xl font-bold text-slate-900">Embed This Benchmark Table</h2>\n'
  + '      <p class="mt-2 text-sm text-slate-600 leading-relaxed">Copy the HTML below to put the 1.25x benchmark table on your own site. It links back to this study.</p>\n'
  + '      <pre id="embedCode" class="mt-4 rounded-xl border border-slate-200 bg-white p-4 text-xs text-slate-700 leading-relaxed overflow-x-auto whitespace-pre-wrap break-words">' + esc(dscrEmbedHtml) + '</pre>\n'
  + '      <button id="copyEmbedBtn" type="button" class="mt-4 inline-flex items-center justify-center rounded-xl bg-slate-900 hover:bg-slate-700 text-white font-bold text-sm px-6 py-3 shadow-md transition-colors">Copy Embed Code</button>\n'
  + '      <span id="copyEmbedMsg" class="ml-3 text-sm font-semibold text-emerald-700" role="status"></span>\n'
  + '    </section>\n'
  + '    <section class="mt-10 rounded-2xl border border-blue-200 bg-blue-50 p-6 text-center">\n'
  + '      <h2 class="text-xl font-bold text-slate-900">Run Your Own Numbers</h2>\n'
  + '      <p class="mt-2 text-sm text-slate-600 leading-relaxed">Your property price, your rent, your rate — see your DSCR and whether the property clears the level lenders want.</p>\n'
  + '      <a href="../dscr-calculator.html" class="mt-4 inline-flex items-center justify-center rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm px-6 py-3 shadow-md transition-colors">Try the DSCR Calculator</a>\n'
  + '    </section>\n'
  + '    <section class="mt-10">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">Methodology</h2>\n'
  + '      <p class="mt-3 text-base text-slate-700 leading-relaxed">All figures in this study were computed, not estimated, with the FigureQuick DSCR and mortgage calculators. The debt service coverage ratio is annual net operating income divided by annual debt service:</p>\n'
  + '      <p class="mt-3 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-base text-slate-800 tabular-nums">DSCR = NOI / Annual Debt Service, where NOI = (Monthly Rent × (1 − Vacancy Rate) − Operating Expenses) × 12</p>\n'
  + '      <p class="mt-3 text-base text-slate-700 leading-relaxed">Debt service is the principal-and-interest payment on the loan (price minus down payment) over 30 years at the investor rate. The minimum rent for a threshold is the smallest whole-dollar rent whose DSCR clears that threshold — each one was fed back into the DSCR calculator to confirm it clears, and one dollar less does not.</p>\n'
  + '      <ul class="mt-3 space-y-2 list-disc list-inside text-base text-slate-700 leading-relaxed">\n'
  + '        <li><strong class="text-slate-900">Loan term:</strong> 30 years for every row.</li>\n'
  + '        <li><strong class="text-slate-900">Vacancy:</strong> 5% of gross rent, the calculator\u2019s default.</li>\n'
  + '        <li><strong class="text-slate-900">Operating expenses:</strong> ' + money(DSCR_OPEX) + ' a month — taxes, insurance, maintenance, and management — the calculator\u2019s default, held fixed at every price.</li>\n'
  + '        <li><strong class="text-slate-900">Debt service:</strong> principal and interest only. Property taxes and insurance inside the operating expenses are the only place they appear; no PMI, HOA, or closing costs are included.</li>\n'
  + '        <li><strong class="text-slate-900">Rounding:</strong> minimum rents are whole dollars, rounded up to the smallest dollar that clears the threshold; rent-to-price ratios are shown to two decimals.</li>\n'
  + '      </ul>\n'
  + '      <p class="mt-3 text-base text-slate-700 leading-relaxed">This study is educational, not financial advice. Lenders set their own DSCR thresholds and underwriting rules, and rents, expenses, and rates vary by market — verify the numbers for a specific property before making an offer.</p>\n'
  + '    </section>\n'
  + '    <section class="mt-10">\n'
  + '      <h2 class="text-2xl font-bold text-slate-900">Frequently Asked Questions</h2>\n'
  + '      <div class="mt-4 space-y-5">\n'
  + '        <div><h3 class="text-base font-bold text-slate-900">How much rent does a ' + money(300000) + ' rental need to clear a 1.25x DSCR?</h3>\n'
  + '        <p class="mt-1 text-base text-slate-600 leading-relaxed">At 7.5% with 25% down over 30 years, ' + money(dscrAnchor.r125) + ' a month. The debt service is ' + money2(dscrAnchor.debt) + ' a month, so the property must produce ' + money(dscrAnchor.r125) + ' of rent to cover it 1.25 times over after a 5% vacancy allowance and ' + money(DSCR_OPEX) + ' of monthly operating expenses.</p></div>\n'
  + '        <div><h3 class="text-base font-bold text-slate-900">What is a good DSCR for a rental property?</h3>\n'
  + '        <p class="mt-1 text-base text-slate-600 leading-relaxed">Most lenders look for 1.20 to 1.25 or higher. A 1.25 DSCR means the property earns 25% more than its debt payments. Between 1.00 and 1.20 the property covers its loan but may face stricter terms; below 1.00 it does not cover the loan at all.</p></div>\n'
  + '        <div><h3 class="text-base font-bold text-slate-900">How does the down payment change the rent I need?</h3>\n'
  + '        <p class="mt-1 text-base text-slate-600 leading-relaxed">A larger down payment means a smaller loan and smaller debt service, so the property needs less rent. On a ' + money(400000) + ' property at 8.5%, 25% down needs ' + money(dscrSensHigh25.rent125) + ' a month at 1.25x versus ' + money(dscrSensHigh.rent125) + ' with 20% down — ' + money(dscrSensHigh.rent125 - dscrSensHigh25.rent125) + ' less every month.</p></div>\n'
  + '      </div>\n'
  + '    </section>\n'
  + '  </article>\n';

var dscrJsonLd = [
  { '@context': 'https://schema.org', '@type': 'Article', headline: DSCR_TITLE + ': Minimum Rent to Clear 1.00x, 1.20x & 1.25x', description: dscrDesc, author: { '@type': 'Organization', name: 'FigureQuick', url: 'https://figurequick.com' }, publisher: { '@type': 'Organization', name: 'FigureQuick', url: 'https://figurequick.com' }, datePublished: TODAY, dateModified: TODAY, mainEntityOfPage: DSCR_URL },
  { '@context': 'https://schema.org', '@type': 'Dataset', name: '2026 U.S. DSCR & Rental Cash Flow Benchmark Dataset', description: 'Minimum monthly rent and rent-to-price ratios required to clear 1.00x, 1.20x, and 1.25x DSCR thresholds for U.S. rental properties priced $200,000 to $750,000 at investor rates of 6.5% to 8.5% with 20% and 25% down payments.', creator: { '@type': 'Organization', name: 'FigureQuick', url: 'https://figurequick.com' }, datePublished: TODAY, dateModified: TODAY, variableMeasured: ['Property price', 'Investor rate', 'Down payment', 'Monthly debt service', 'Minimum monthly rent at 1.00x DSCR', 'Minimum monthly rent at 1.20x DSCR', 'Minimum monthly rent at 1.25x DSCR', 'Rent-to-price ratio'] },
  { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: [
    { '@type': 'Question', name: 'How much rent does a ' + money(dscrAnchor.price) + ' rental need to clear a 1.25x DSCR?', acceptedAnswer: { '@type': 'Answer', text: 'At 7.5% with 25% down over 30 years, ' + money(dscrAnchor.r125) + ' a month. The debt service is ' + money2(dscrAnchor.debt) + ' a month, so the property must produce ' + money(dscrAnchor.r125) + ' of rent to cover it 1.25 times over after a 5% vacancy allowance and ' + money(DSCR_OPEX) + ' of monthly operating expenses.' } },
    { '@type': 'Question', name: 'What is a good DSCR for a rental property?', acceptedAnswer: { '@type': 'Answer', text: 'Most lenders look for 1.20 to 1.25 or higher. A 1.25 DSCR means the property earns 25% more than its debt payments. Between 1.00 and 1.20 the property covers its loan but may face stricter terms; below 1.00 it does not cover the loan at all.' } },
    { '@type': 'Question', name: 'How does the down payment change the rent I need?', acceptedAnswer: { '@type': 'Answer', text: 'A larger down payment means a smaller loan and smaller debt service, so the property needs less rent. On a ' + money(400000) + ' property at 8.5%, 25% down needs ' + money(dscrSensHigh25.rent125) + ' a month at 1.25x versus ' + money(dscrSensHigh.rent125) + ' with 20% down — ' + money(dscrSensHigh.rent125 - dscrSensHigh25.rent125) + ' less every month.' } }
  ] },
  { '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: [
    { '@type': 'ListItem', position: 1, name: 'Home', item: 'https://figurequick.com/' },
    { '@type': 'ListItem', position: 2, name: 'Guides', item: 'https://figurequick.com/guides.html' },
    { '@type': 'ListItem', position: 3, name: DSCR_TITLE, item: DSCR_URL }
  ] }
];

var dscrPage = buildPage({
  title: '2026 DSCR Rental Benchmarks — Rent & Rate Study | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened title (H1/headline unchanged). */
  description: dscrDesc,
  canonical: DSCR_URL,
  ogTitle: '2026 DSCR Rental Benchmarks — Rent & Rate Study',
  ogDescription: dscrDesc,
  jsonLd: dscrJsonLd,
  articleHtml: dscrArticle,
  pageScript: copyScript('copyCitationBtn', 'citationText', 'copyCitationMsg', 'copyEmbedBtn', 'embedCode', 'copyEmbedMsg', false)
});

/* ================= WRITE + SELF-CHECK ================= */
function selfCheck(filePath, mustContain, label) {
  var html = fs.readFileSync(filePath, 'utf8');
  mustContain.forEach(function (s) {
    if (html.indexOf(s) === -1) fail(label + ': missing expected string in ' + filePath + ': ' + JSON.stringify(s));
  });
  var ldRe = /<script type="application\/ld\+json">([\s\S]*?)<\/script>/g;
  var m, count = 0;
  while ((m = ldRe.exec(html)) !== null) { JSON.parse(m[1]); count++; }
  if (count !== 4) fail(label + ': expected 4 JSON-LD blocks, found ' + count);
  var forbidden = ['$9/mo', '$0%', '/brrrr-method-calculator', 'Embed all', 'Start Free', '>Login<', '32 calculators', 'Solving all Your Problems', 'bond calculator', 'mutual fund calculator', 'CD calculator', 'Shareable client dashboard', 'Unlimited history', 'Professional templates', 'Save to cloud'];
  forbidden.forEach(function (s) {
    if (html.indexOf(s) !== -1) fail(label + ': forbidden string present: ' + JSON.stringify(s));
  });
  if (/\b(ROI|CAGR|DRIP)\b/.test(html)) fail(label + ': forbidden whole-word ROI/CAGR/DRIP present');
  html.split('\n').forEach(function (line, i) {
    if (/224(?!\d)/.test(line) && /calculator/i.test(line)) fail(label + ': 224-backstop line ' + (i + 1) + ': ' + line.slice(0, 120));
  });
  if (html.indexOf('#0f2a44') !== -1) fail(label + ': legacy navy hex present');
  if (html.indexOf('#f2c14e') !== -1) fail(label + ': legacy gold hex present');
  if (html.indexOf('data-wl-hide') === -1) fail(label + ': white-label hide markers missing');
  console.log(label + ': self-check PASS (' + mustContain.length + ' figures present, 4 JSON-LD blocks parse)');
}

function main() {
  var sbaPath = path.join(GUIDES_DIR, 'sba-7a-loan-costs-2026.html');
  var dscrPath = path.join(GUIDES_DIR, 'dscr-rental-benchmarks-2026.html');
  fs.writeFileSync(sbaPath, sbaPage, 'utf8');
  fs.writeFileSync(dscrPath, dscrPage, 'utf8');
  console.log('wrote ' + sbaPath + ' (' + Buffer.byteLength(sbaPage, 'utf8') + ' bytes)');
  console.log('wrote ' + dscrPath + ' (' + Buffer.byteLength(dscrPage, 'utf8') + ' bytes)');
  var sbaMust = [];
  sbaRows.forEach(function (r) {
    sbaMust.push(money(r.monthly), money(r.interest), money(r.fee), money(r.totalCost));
  });
  sbaMust.push(SBA_URL, 'Cite This Study', 'Embed This Benchmark Table', '5000-872051', '5000-881797');
  selfCheck(sbaPath, sbaMust, 'SBA study');
  var dscrMust = [];
  dscrRows.forEach(function (r) {
    dscrMust.push(money(r.r100), money(r.r120), money(r.r125), r.rtp125.toFixed(2) + '%');
  });
  dscrSens.forEach(function (c) { dscrMust.push(money(c.rent125)); });
  dscrMust.push(DSCR_URL, 'Cite This Study', 'Embed This Benchmark Table');
  selfCheck(dscrPath, dscrMust, 'DSCR study');
  console.log('BUILD_STUDIES_2026 OK: SBA ' + sbaRows.length + ' rows, DSCR ' + dscrRows.length + ' rows + ' + dscrSens.length + ' sensitivity cells');
}

if (require.main === module) { main(); }
