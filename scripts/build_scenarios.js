#!/usr/bin/env node
/* ============================================================
   FigureQuick — build_scenarios.js
   Week 3 of the Viral Backlink Engine & SEO Domination Build.

   Generates 18 pre-rendered static scenario pages in site/ by
   CLONING the parent flagship's HTML and patching it. The parent
   slug stays the registry key (so cfg, compute, hero, charts, the
   injectSchema guard and viral-share.js all work); only the
   display title/subtitle and the input values/defaults are
   overridden at runtime, before the inputs are built.

   RULE 1 (anti-thin-content): EVERY output number on every page
   (hero, stat cards, insight, chart caption, sensitivity table,
   quick answer, worked example, FAQ figures) comes from
   cfg.compute() called on the scenario inputs — never typed in
   by hand. Scenario INPUTS are definitions chosen here and
   documented; derived values (effective rent, guaranteed
   portion, total paid) are arithmetic on those inputs, computed
   in this file. The verification script
   (scripts/verify_scenarios.js) recomputes every number on every
   page from these definitions and diffs it.

   SBA FY2027 guaranty fee: computeSba applies a passed
   guaranteeFee to the GUARANTEED portion (fee = guaranteed
   portion * feePct / 100), defaulting to the FY2027 tier when
   omitted. The verified FY2027 schedule (SBA Information Notice
   5000-881797, effective Oct 1, 2026 – Sep 30, 2027) charges the
   tier rate on the GUARANTEED portion (85% of the loan up to
   $150k, 75% above). Each SBA scenario therefore sets
   guaranteeFee to the NOMINAL tier rate so cfg.compute() outputs
   the exact verified FY2027 fee amount:
     $250,000: 3% of $187,500 -> fee $5,625 (2.25% effective)
     $500,000: 3% of $375,000 -> fee $11,250 (2.25% effective)
     $1,000,000: 3.5% of $750,000 -> fee $26,250 (2.625% effective)
   The copy states the effective rate (fee / gross loan) in the
   captions and FAQ answers; that rate is derived in sbaSections
   from the computed fee, and is listed in each SBA scenario's
   `constants` so the verifier's allowed set still covers it.
   The fee is NOT financed into the loan and NOT amortised
   (monthly = monthlyPayment(loan, rate, years)); the page copy
   states this explicitly. Do NOT copy the methodology.html
   claim that the fee is financed (it contradicts computeSba).

   Per scenario page the generator:
     1. Replaces <title>, meta description, canonical, OG tags.
     2. Replaces static hero (heroValue/heroSub), statCards,
        chartCaption, insight with cfg.compute() outputs, and
        inserts a 40-60 word #scenarioAnswer above the fold.
     3. Replaces the static guide (#guideTitle, #guideToc,
        #guideSections with a #fqQuickAnswer box, #guideFaqs)
        with scenario-specific copy + a sensitivity table.
     4. Replaces the static JSON-LD block with the scenario's
        own @graph (FAQPage + BreadcrumbList),
        BreadcrumbList), data-fq-static-schema="1".
     5. Patches the inline script: scenario override right after
        cfg resolution (cfg.title/subtitle + input values and
        defaults), self-canonical line, and a freeze on
        renderGuide() so the baked guide/FAQs are never
        overwritten by the parent's guide.
     6. Keeps the parent slug as data-calculator-slug and as the
        registry key, so the Copy Scenario Link button (Week 2)
        builds a link to the PARENT page with the scenario
        inputs as query params.

   Zero-dependency. Idempotent: re-running regenerates the same
   18 files byte-identically (parent files are read, never
   written). Usage: node scripts/build_scenarios.js
   ============================================================ */
'use strict';

var fs = require('fs');
var path = require('path');

var ROOT = path.resolve(__dirname, '..');
var SITE_DIR = path.join(ROOT, 'site');
var CONFIG_PATH = path.join(SITE_DIR, 'js', 'calculators-config.js');
var BASE_URL = 'https://figurequick.com';
var TODAY = '2026-11-29';

var API = require(CONFIG_PATH);
if (!API || typeof API.get !== 'function') throw new Error('calculators-config.js did not export get()');

/* ---------- helpers (mirroring the flagship runtime exactly) ---------- */

/* Flagship inline esc() — escapes & < > " ' (single quote -> &#39;). */
function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
}
function fmt(n) { return '$' + Math.round(n).toLocaleString('en-US'); }
function stripTags(s) { return String(s).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim(); }
function wordCount(s) { return String(s || '').trim().split(/\s+/).filter(Boolean).length; }

function fail(msg) { throw new Error('build_scenarios: ' + msg); }

function replaceOnce(html, needle, replacement, what) {
  var first = html.indexOf(needle);
  if (first === -1) fail('anchor not found for ' + what + ': ' + JSON.stringify(needle.slice(0, 80)));
  if (html.indexOf(needle, first + 1) !== -1) fail('anchor not unique for ' + what + ': ' + JSON.stringify(needle.slice(0, 80)));
  return html.slice(0, first) + replacement + html.slice(first + needle.length);
}

function replaceRegexOnce(html, re, replacement, what) {
  var m = html.match(re);
  if (!m) fail('regex anchor not found for ' + what + ': ' + re);
  var count = (html.match(new RegExp(re.source, re.flags.indexOf('g') === -1 ? re.flags + 'g' : re.flags)) || []).length;
  if (count !== 1) fail('regex anchor not unique for ' + what + ': ' + re + ' (found ' + count + ')');
  return html.replace(re, replacement);
}

/* Replace the inner HTML of the element with the given id, using
   depth counting so nested elements with the same tag name are
   handled. Copied pattern from scripts/prerender_flagships.js. */
function replaceInnerById(html, id, newInner) {
  var safeId = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  var openRe = new RegExp('<([a-zA-Z][a-zA-Z0-9]*)\\b[^>]*\\bid="' + safeId + '"[^>]*>', 'i');
  var m = openRe.exec(html);
  if (!m) fail('replaceInnerById: id not found: ' + id);
  var tag = m[1].toLowerCase();
  var openEnd = m.index + m[0].length;
  var scanRe = new RegExp('<(/?)' + tag + '(\\s[^>]*)?>', 'gi');
  scanRe.lastIndex = openEnd;
  var depth = 1, match;
  while ((match = scanRe.exec(html)) !== null) {
    if (match[1] === '/') {
      depth--;
      if (depth === 0) return html.slice(0, openEnd) + newInner + html.slice(match.index);
    } else depth++;
  }
  fail('replaceInnerById: no closing tag for id: ' + id);
  return html;
}

/* Insert markup immediately after the closing tag of the element
   with the given id. */
function insertAfterById(html, id, insertion) {
  var safeId = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  var openRe = new RegExp('<([a-zA-Z][a-zA-Z0-9]*)\\b[^>]*\\bid="' + safeId + '"[^>]*>', 'i');
  var m = openRe.exec(html);
  if (!m) fail('insertAfterById: id not found: ' + id);
  var tag = m[1].toLowerCase();
  var openEnd = m.index + m[0].length;
  var scanRe = new RegExp('<(/?)' + tag + '(\\s[^>]*)?>', 'gi');
  scanRe.lastIndex = openEnd;
  var depth = 1, match;
  while ((match = scanRe.exec(html)) !== null) {
    if (match[1] === '/') {
      depth--;
      if (depth === 0) {
        var closeEnd = match.index + match[0].length;
        return html.slice(0, closeEnd) + insertion + html.slice(closeEnd);
      }
    } else depth++;
  }
  fail('insertAfterById: no closing tag for id: ' + id);
  return html;
}

/* Flagship render() cardToneClass() — exact classes from the pages. */
function cardToneClass(tone) {
  var t = String(tone || '').toLowerCase();
  if (t === 'positive' || t === 'good' || t === 'emerald' || t === 'green') {
    return { box: 'rounded-xl bg-emerald-50 border border-emerald-200 p-4', label: 'text-xs font-semibold uppercase tracking-wide text-emerald-700', value: 'mt-1 text-xl font-extrabold text-emerald-600 tabular-nums' };
  }
  if (t === 'negative' || t === 'bad' || t === 'red' || t === 'rose') {
    return { box: 'rounded-xl bg-rose-50 border border-rose-200 p-4', label: 'text-xs font-semibold uppercase tracking-wide text-rose-700', value: 'mt-1 text-xl font-extrabold text-rose-600 tabular-nums' };
  }
  return { box: 'rounded-xl bg-slate-50 border border-slate-200 p-4', label: 'text-xs font-semibold uppercase tracking-wide text-slate-500', value: 'mt-1 text-xl font-extrabold text-slate-900 tabular-nums' };
}

function buildStatCards(result) {
  return (result.cards || []).map(function (c) {
    var cls = cardToneClass(c.tone);
    return '<div class="' + cls.box + '"><p class="' + cls.label + '">' + esc(c.label) + '</p>'
      + '<p class="' + cls.value + '">' + esc(c.value) + '</p></div>';
  }).join('');
}

function cardValue(result, label) {
  var cards = result.cards || [];
  for (var i = 0; i < cards.length; i++) if (cards[i].label === label) return cards[i].value;
  return null;
}

/* ---------- parent metadata ---------- */

var HUBS = {
  'real-estate': { slug: 'real-estate-calculators', name: 'Real Estate Calculators' },
  'business': { slug: 'small-business-calculators', name: 'Small Business Calculators' },
  'investing': { slug: 'investing-calculators', name: 'Investing Calculators' },
};

/* ---------- derived values (arithmetic on the scenario INPUTS) ----------
   These are definitions, not outputs: effective rent, NOI, the
   guaranteed portion, total paid. Every one is recomputed by the
   verifier from the same inputs. */
function dscrDerived(I) {
  var effRent = I.monthlyRent * (1 - I.vacancyRate / 100);
  var monthlyNOI = effRent - I.operatingExpenses;
  var annualDebt = I.monthlyDebtService * 12;
  return {
    effRent: effRent,
    monthlyNOI: monthlyNOI,
    annualNOI: monthlyNOI * 12,
    annualDebt: annualDebt,
    monthlyCF: monthlyNOI - I.monthlyDebtService,
    cfYr: (monthlyNOI - I.monthlyDebtService) * 12,
    vacancyLoss: I.monthlyRent - effRent,
    vacFactor: 1 - I.vacancyRate / 100,
    vacancyNights: Math.round(I.vacancyRate / 100 * 365),
    noiAt125: annualDebt * 1.25,
    monthlyNoiAt125: (annualDebt * 1.25) / 12,
    effRentAt125: ((annualDebt * 1.25) / 12) + I.operatingExpenses,
    rentAt125: Math.ceil((((annualDebt * 1.25) / 12) + I.operatingExpenses) / (1 - I.vacancyRate / 100)),
    rentGapAt125: Math.ceil((((annualDebt * 1.25) / 12) + I.operatingExpenses) / (1 - I.vacancyRate / 100)) - I.monthlyRent,
  };
}
function brrrrDerived(I) {
  var totalCost = I.purchasePrice + I.rehabCost;
  var refiLoan = I.afterRepairValue * I.refiLtv / 100;
  var cfMo = I.monthlyRent - I.monthlyExpenses;
  var arvAtZero = Math.ceil(totalCost / (I.refiLtv / 100) / 1000) * 1000;
  return {
    totalCost: totalCost,
    refiLoan: refiLoan,
    cashLeft: totalCost - refiLoan,
    recoveredPct: totalCost > 0 ? (refiLoan / totalCost) * 100 : 0,
    cfMo: cfMo,
    cfYr: cfMo * 12,
    cocAt100k: totalCost > 0 ? (cfMo * 12 / 100000) * 100 : 0,
    arvAtZero: arvAtZero,
    arvGap: arvAtZero - I.afterRepairValue,
  };
}
function sbaDerived(I) {
  /* Guaranteed portion: 85% of the loan for <= $150k, 75% above. */
  var pct = I.loanAmount <= 150000 ? 0.85 : 0.75;
  return {
    guaranteedPct: pct,
    guaranteed: I.loanAmount * pct,
    payments: I.termYears * 12,
  };
}
function coastDerived(I, R) {
  var years = Math.max(1, I.retirementAge - I.currentAge);
  var last = (R.yearly && R.yearly.length) ? R.yearly[R.yearly.length - 1] : null;
  return {
    years: years,
    atRetirement: last ? last.value : null,
    growthBase: 1 + I.annualReturn / 100,
    growthFactor: Math.pow(1 + I.annualReturn / 100, years),
  };
}
function swpDerived(I) {
  var firstYearGrowth = I.startingPortfolio * I.annualReturn / 100;
  var withdrawnYr = I.monthlyWithdrawal * 12;
  return {
    withdrawnYr: withdrawnYr,
    months: I.durationYears * 12,
    wdrRate: I.startingPortfolio > 0 ? (I.monthlyWithdrawal * 12 / I.startingPortfolio) * 100 : 0,
    firstYearGrowth: firstYearGrowth,
    firstYearNet: firstYearGrowth - withdrawnYr,
    annualAt4pct: I.startingPortfolio * 0.04,
  };
}

/* ---------- shared guide fragments ---------- */

function quickAnswerBox(defText, formulaLines) {
  var formulas = (formulaLines || []).map(function (f) {
    return '<p class="formula">' + esc(f) + '</p>';
  }).join('');
  return '<div id="fqQuickAnswer" class="not-prose rounded-xl border border-emerald-200 bg-emerald-50 px-5 py-4 my-6">'
    + '<p class="text-sm font-bold text-emerald-800">Quick Answer &amp; Formula</p>'
    + '<p class="mt-2 text-sm text-slate-700 leading-relaxed">' + esc(defText) + '</p>'
    + formulas + '</div>';
}

function h2(id, n, heading) {
  return '<h2 id="' + esc(id) + '" class="text-xl md:text-2xl font-bold tracking-tight text-slate-900 mt-10">' + n + '. ' + esc(heading) + '</h2>';
}
function p(text) { return '<p>' + text + '</p>'; }
function formula(text) { return '<p class="formula">' + esc(text) + '</p>'; }

function sensTable(caption, headers, rows) {
  var thead = '<thead><tr>' + headers.map(function (h) { return '<th>' + esc(h) + '</th>'; }).join('') + '</tr></thead>';
  var tbody = '<tbody>' + rows.map(function (r) {
    return '<tr>' + r.map(function (c) { return '<td>' + c + '</td>'; }).join('') + '</tr>';
  }).join('') + '</tbody>';
  return '<table><caption>' + esc(caption) + '</caption>' + thead + tbody + '</table>';
}

/* Sensitivity rows: each row is {label, inputs}; every value in the
   table comes from cfg.compute(rowInputs). `cols` maps a column
   header to a value extractor ('hero' or 'card:<label>'). */
function buildSensRows(parentCfg, rows, cols) {
  return rows.map(function (row) {
    var r = parentCfg.compute(row.inputs);
    var cells = [esc(row.label)];
    cols.forEach(function (col) {
      var v = col === 'hero' ? r.hero : cardValue(r, col.slice(5));
      cells.push(esc(v == null ? '' : v));
    });
    return cells;
  });
}

function tocItems(items) {
  return items.map(function (it) {
    return '<li><a href="#' + esc(it.id) + '" class="hover:text-blue-700">' + esc(it.label) + '</a></li>';
  }).join('');
}

function faqBlock(faqs) {
  return faqs.map(function (f) {
    return '<div><h3 class="text-base font-bold text-slate-900">' + esc(f.q) + '</h3>'
      + '<p class="text-slate-600 leading-relaxed mt-1">' + esc(f.a) + '</p></div>';
  }).join('');
}

function parentLink(parentSlug, parentTitle) {
  return '<p>Use the full calculator with your own numbers: <a href="/' + esc(parentSlug) + '.html">' + esc(parentTitle) + ' →</a></p>';
}

/* Phase 3 (2026-11-30, rem §3.3e): "Related Scenarios" row — links a scenario
   page to its same-family siblings (same parent calculator), so inbound
   rises from 1 (the parent link) to 3–4. Appended inside the sensitivity
   section's HTML, never as a numbered section (the FAQ heading must stay
   section 5). Labels are digit-free (relLabel): guideSections is
   number-scanned by verify_scenarios.js and sibling figures are not in a
   page's allowed set. */
function relatedScenariosRow(S) {
  var sibs = SCENARIOS.filter(function (o) { return o.parent === S.parent && o.file !== S.file; });
  if (!sibs.length) return '';
  var links = sibs.map(function (o) { return '<a href="/' + o.file + '">' + esc(o.relLabel) + '</a>'; }).join(' \u00b7 ');
  return '<p>Related Scenarios: ' + links + '</p>';
}

/* ---------- JSON-LD ---------- */

function buildJsonLd(S, parentCfg, faqs, title, subtitle, seoTitle) {
  var hub = HUBS[parentCfg.category] || HUBS.investing;
  var canonical = BASE_URL + '/' + S.file;
  var graph = [
    {
      '@type': 'WebPage',
      '@id': canonical + '#webpage',
      url: canonical,
      name: seoTitle,
      description: subtitle,
      isPartOf: {
        '@type': 'WebSite',
        '@id': 'https://figurequick.com/#website',
        name: 'FigureQuick',
        url: 'https://figurequick.com/',
      },
    },
    {
      '@type': 'FAQPage',
      mainEntity: faqs.map(function (f) {
        return {
          '@type': 'Question',
          name: f.q,
          acceptedAnswer: { '@type': 'Answer', text: stripTags(f.a) },
        };
      }),
    },
    {
      '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Home', item: BASE_URL + '/' },
        { '@type': 'ListItem', position: 2, name: hub.name, item: BASE_URL + '/' + hub.slug + '.html' },
        { '@type': 'ListItem', position: 3, name: parentCfg.title, item: BASE_URL + '/' + S.parent + '.html' },
        { '@type': 'ListItem', position: 4, name: title, item: BASE_URL + '/' + S.file },
      ],
    },
  ];
  return '<script type="application/ld+json" data-fq-static-schema="1">'
    + JSON.stringify({ '@context': 'https://schema.org', '@graph': graph }, null, 2)
    + '</script>';
}

/* Plain-text paragraph (escapes the whole string). */
function pt(s) { return '<p>' + esc(s) + '</p>'; }

/* Sensitivity column spec: 'hero' | 'card:<label>' | 'cardN:<index>'. */
function sensCell(result, col) {
  if (col === 'hero') return result.hero;
  if (col.slice(0, 5) === 'card:') return cardValue(result, col.slice(5));
  if (col.slice(0, 6) === 'cardN:') {
    var c = (result.cards || [])[parseInt(col.slice(6), 10)];
    return c ? c.value : null;
  }
  return null;
}

function sensTableHtml(S, sens) {
  var rows = sens.map(function (row) {
    var cells = [esc(row.label)];
    S.sensitivity.cols.forEach(function (col) {
      var v = sensCell(row.result, col);
      cells.push(esc(v == null ? '' : v));
    });
    return cells;
  });
  return sensTable(S.sensitivity.caption, S.sensitivity.headers, rows);
}

/* ---------- DSCR shared copy ---------- */

function dscrSections(S, I, R, D, C, sens) {
  var vac = I.vacancyRate;
  var vacFactor = D.vacFactor.toFixed(2).replace(/0$/, '');
  return [
    {
      id: S.slug + '-what',
      heading: 'What It Is',
      html:
        pt(S.s1intro)
        + pt('DSCR stands for debt service coverage ratio. It measures whether a rental property earns enough income to cover its mortgage payments. Lenders use it as the single most important test for investment-property loans, because it answers the question that matters most to them: if the borrower stops paying out of pocket, can the property pay for itself?')
        + pt('The ratio compares net operating income (NOI) \u2014 the rent left after operating expenses \u2014 with the annual debt service, the total of the year\u2019s mortgage payments. A DSCR of ' + R.hero + ' means the property earns $' + R.hero + ' for every $1.00 of debt payments. A DSCR below 1.00 means the rent does not cover the loan, and the owner must add cash every month.'),
    },
    {
      id: S.slug + '-formula',
      heading: 'The Formula',
      html:
        pt('DSCR is calculated in three steps. First, the vacancy-adjusted rent:')
        + formula('Effective Rent = Monthly Rent \u00d7 (1 \u2212 Vacancy Rate)')
        + pt('Second, net operating income:')
        + formula('NOI = (Effective Rent \u2212 Monthly Expenses) \u00d7 12')
        + pt('Third, the ratio itself:')
        + formula('DSCR = NOI / Annual Debt Service')
        + pt('With this scenario\u2019s inputs, effective rent is ' + fmt(I.monthlyRent) + ' \u00d7 ' + vacFactor + ' = ' + fmt(D.effRent) + ' a month. NOI is (' + fmt(D.effRent) + ' \u2212 ' + fmt(I.operatingExpenses) + ') \u00d7 12 = ' + fmt(D.annualNOI) + ' per year. Annual debt service is ' + fmt(I.monthlyDebtService) + ' \u00d7 12 = ' + fmt(D.annualDebt) + '. DSCR is ' + fmt(D.annualNOI) + ' / ' + fmt(D.annualDebt) + ' = ' + R.hero + '. Net cash flow is ' + fmt(D.monthlyNOI) + ' \u2212 ' + fmt(I.monthlyDebtService) + ' = ' + fmt(D.monthlyCF) + ' a month, or ' + fmt(D.cfYr) + ' a year.'),
    },
    {
      id: S.slug + '-example',
      heading: 'Worked Example',
      html: S.s3html(I, R, D, C, sens) + pt(R.insight),
    },
    {
      id: S.slug + '-sensitivity',
      heading: 'What Changes the Answer',
      html:
        pt(resolveText(S.s4intro, I, R, D, C, sens))
        + sensTableHtml(S, sens)
        + pt(resolveText(S.s4outro, I, R, D, C, sens))
        + parentLink(S.parent, S.parentTitle)
        + relatedScenariosRow(S),
    },
  ];
}

function dscrToc(S) {
  return tocItems([
    { id: S.slug + '-what', label: 'What It Is' },
    { id: S.slug + '-formula', label: 'The Formula' },
    { id: S.slug + '-example', label: 'Worked Example' },
    { id: S.slug + '-sensitivity', label: 'What Changes the Answer' },
    { id: 'guideFaqHeading', label: 'Frequently Asked Questions' },
  ]);
}

var DSCR_SENS_COLS = ['hero', 'card:Net Operating Income', 'card:Net Cash Flow'];
var DSCR_SENS_HEADERS = ['Variation', 'DSCR', 'NOI / Year', 'Cash Flow / Month'];

/* ---------- BRRRR shared copy ---------- */

function brrrrSections(S, I, R, D, C, sens) {
  return [
    {
      id: S.slug + '-what',
      heading: 'What It Is',
      html:
        pt(S.s1intro)
        + pt('BRRRR stands for Buy, Rehab, Rent, Refinance, Repeat. You buy a distressed property below market value, renovate it, rent it out, refinance it at the new appraised value to pull your cash back out, and repeat the process with the next property. The goal is to build a rental portfolio while recycling the same capital.')
        + pt('The refinance is the moment of truth: the new loan is based on the after-repair value, not on what you paid. If the refinance returns the full all-in cost, you have a property that pays you every month with none of your own money left in it. If it returns less, the cash left in the deal still earns the monthly cash flow \u2014 and the cash-on-cash return measures how hard that leftover money works.'),
    },
    {
      id: S.slug + '-formula',
      heading: 'The Formula',
      html:
        pt('BRRRR is calculated in four steps. First, the all-in cost:')
        + formula('All-in Cost = Purchase Price + Rehab Cost')
        + pt('Second, the refinance loan:')
        + formula('Refinance Loan = After-Repair Value \u00d7 Refinance LTV')
        + pt('Third, the cash left in the deal:')
        + formula('Cash Left in Deal = All-in Cost \u2212 Refinance Loan')
        + pt('Fourth, the return on the cash left in:')
        + formula('Cash-on-Cash Return = Annual Cash Flow / Cash Left in Deal')
        + pt('With this scenario\u2019s inputs, the all-in cost is ' + fmt(I.purchasePrice) + ' + ' + fmt(I.rehabCost) + ' = ' + fmt(D.totalCost) + '. The refinance loan is ' + fmt(I.afterRepairValue) + ' \u00d7 ' + I.refiLtv + '% = ' + fmt(D.refiLoan) + '. Cash left in the deal is ' + fmt(D.totalCost) + ' \u2212 ' + fmt(D.refiLoan) + ' = ' + R.hero + '. Annual cash flow is ' + fmt(D.cfMo) + ' \u00d7 12 = ' + fmt(D.cfYr) + ', so the cash-on-cash return is ' + cardValue(R, 'Cash-on-Cash Return') + '.'),
    },
    {
      id: S.slug + '-example',
      heading: 'Worked Example',
      html: S.s3html(I, R, D, C, sens) + pt(R.insight),
    },
    {
      id: S.slug + '-sensitivity',
      heading: 'What Changes the Answer',
      html:
        pt(resolveText(S.s4intro, I, R, D, C, sens))
        + sensTableHtml(S, sens)
        + pt(resolveText(S.s4outro, I, R, D, C, sens))
        + parentLink(S.parent, S.parentTitle)
        + relatedScenariosRow(S),
    },
  ];
}

function brrrrToc(S) {
  return tocItems([
    { id: S.slug + '-what', label: 'What It Is' },
    { id: S.slug + '-formula', label: 'The Formula' },
    { id: S.slug + '-example', label: 'Worked Example' },
    { id: S.slug + '-sensitivity', label: 'What Changes the Answer' },
    { id: 'guideFaqHeading', label: 'Frequently Asked Questions' },
  ]);
}

var BRRRR_SENS_COLS = ['hero', 'card:Cash-on-Cash Return', 'card:Monthly Cash Flow'];
var BRRRR_SENS_HEADERS = ['Variation', 'Cash Left in Deal', 'Cash-on-Cash Return', 'Monthly Cash Flow'];

/* ==================================================================
   SCENARIO DEFINITIONS
   title / subtitle / quickAnswer / sections / faqs are functions of
   (I, R, D, C, sens) so every number is interpolated from
   cfg.compute() or from the scenario inputs. `constants` lists the
   guidance numbers the copy is allowed to state that are neither
   inputs nor compute outputs (tier rates, lender thresholds, the
   year 2026). The verifier checks every $ / % / decimal figure
   against inputs + compute outputs + sensitivity rows + extras +
   these constants.
   ================================================================== */

var SCENARIOS = [
  /* ---------------- DSCR: Airbnb STR ---------------- */
  {
    file: 'dscr-calculator-airbnb-str.html',
    slug: 'dscr-airbnb-str',
    relLabel: 'Airbnb & Short-Term Rental DSCR',
    parent: 'dscr-calculator',
    parentTitle: 'DSCR Calculator',
    inputs: { monthlyRent: 4500, operatingExpenses: 1300, monthlyDebtService: 1900, vacancyRate: 15 },
    constants: [1.2, 1.25, 5, 8, 10, 15, 20, 25, 2026],
    title: function () { return 'Airbnb & Short-Term Rental DSCR Example: 1.33x on $4,500 Rent'; },
    seoTitle: 'Airbnb & STR DSCR Example — 1.33x Short-Term | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'Check whether a short-term rental covers its mortgage \u2014 DSCR ' + R.hero + ' on ' + fmt(I.monthlyRent) + ' of Airbnb rent with ' + I.vacancyRate + '% vacancy.'; },
    quickAnswer: function (I, R, D) {
      return 'An Airbnb earning ' + fmt(I.monthlyRent) + ' a month with ' + I.vacancyRate + '% vacancy keeps ' + fmt(D.effRent) + ' of effective rent. After ' + fmt(I.operatingExpenses) + ' of monthly expenses, net operating income is ' + fmt(D.annualNOI) + ' a year. Against ' + fmt(D.annualDebt) + ' of annual debt service, the DSCR is ' + R.hero + ' \u2014 above the 1.25 level lenders prefer, with ' + fmt(D.monthlyCF) + ' a month of cash flow.';
    },
    guideTitle: function () { return 'The Complete Guide to DSCR for Airbnb & Short-Term Rentals'; },
    s1intro: 'A short-term rental earns more per night than a long-term rental, but it also costs more to run and sits empty more often. Cleaning, restocking, platform fees, and higher turnover all land in operating expenses, and the nights between guests land in the vacancy rate. That is why this scenario uses a 15% vacancy allowance instead of the 5% a long-term rental would use \u2014 and why the DSCR that comes out is the honest number, not the optimistic one.',
    s3html: function (I, R, D) {
      return pt('The Airbnb grosses ' + fmt(I.monthlyRent) + ' a month, well above a long-term rent for the same property. But 15% vacancy takes ' + fmt(D.vacancyLoss) + ' off the top, leaving effective rent of ' + fmt(D.effRent) + '. After ' + fmt(I.operatingExpenses) + ' of monthly expenses \u2014 cleaning, supplies, platform fees, maintenance, taxes, and insurance \u2014 monthly NOI is ' + fmt(D.monthlyNOI) + ', or ' + fmt(D.annualNOI) + ' a year. Against ' + fmt(D.annualDebt) + ' of annual debt service, the DSCR is ' + R.hero + ', and the property cash-flows ' + fmt(D.monthlyCF) + ' a month before taxes and reserves.')
        + pt('The short-term rental premium is real but fragile: the same property on a long-term lease at ' + fmt(I.monthlyRent) + ' with a 5% vacancy allowance would show a higher DSCR, yet earn less in a good month. What the 15% allowance buys is honesty \u2014 the ratio already assumes the slow season, so a lender reading it sees a property that covers its loan even when the calendar has gaps.');
    },
    s4intro: 'Vacancy is the lever that matters most for a short-term rental. The table below holds rent, expenses, and debt service fixed and moves only the vacancy rate:',
    s4outro: 'Even at 15% vacancy the property clears 1.25, and at 10% it is comfortably strong. The risk is a bad season, not the average month: if vacancy stayed well above 15% for a full year, the DSCR would fall toward 1.00 and the owner would be adding cash every month. That is why short-term rental lenders want to see a reserve fund alongside the ratio.',
    sensitivity: {
      caption: 'DSCR by vacancy rate \u2014 $4,500 rent, $1,300 expenses, $1,900 debt service',
      headers: DSCR_SENS_HEADERS,
      cols: DSCR_SENS_COLS,
      rows: [
        { label: 'Vacancy 0%', inputs: { monthlyRent: 4500, operatingExpenses: 1300, monthlyDebtService: 1900, vacancyRate: 0 } },
        { label: 'Vacancy 5%', inputs: { monthlyRent: 4500, operatingExpenses: 1300, monthlyDebtService: 1900, vacancyRate: 5 } },
        { label: 'Vacancy 10%', inputs: { monthlyRent: 4500, operatingExpenses: 1300, monthlyDebtService: 1900, vacancyRate: 10 } },
        { label: 'Vacancy 15% (this scenario)', inputs: { monthlyRent: 4500, operatingExpenses: 1300, monthlyDebtService: 1900, vacancyRate: 15 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return dscrSections(this, I, R, D, C, sens); },
    toc: function () { return dscrToc(this); },
    faqs: function (I, R, D, C, sens) {
      var at5 = sens[1].result;
      return [
        { q: 'Is a DSCR of ' + R.hero + ' good for an Airbnb?',
          a: 'Yes. Most lenders prefer 1.25 or higher, and ' + R.hero + ' clears that bar with ' + fmt(D.monthlyCF) + ' a month of cash flow. Short-term rentals are judged on the same ratio, but lenders often apply a higher vacancy allowance to Airbnb income, so the 15% vacancy used here is the honest way to underwrite one.' },
        { q: 'Why is the vacancy rate 15% for a short-term rental?',
          a: 'Airbnb income is seasonal and nights go unbooked between guests, so 15% is a realistic allowance \u2014 roughly ' + D.vacancyNights + ' nights a year empty. A long-term rental is usually underwritten at 5% to 8%. Using 15% here keeps the ' + R.hero + ' honest: at 5% vacancy the same property would show a DSCR of ' + at5.hero + ', which overstates what an Airbnb reliably earns.' },
        { q: 'Do lenders count Airbnb income the same as long-term rent?',
          a: 'Not always. Many DSCR lenders accept short-term rental income but underwrite it with a vacancy allowance of 10% to 20% or by averaging the last 12 months of actual Airbnb payouts. Some require a 12-month operating history on the property. The rent figure here should be the average actually collected, not the nightly rate times 30.' },
      ];
    },
  },

  /* ---------------- DSCR: Duplex / Multifamily ---------------- */
  {
    file: 'dscr-calculator-duplex-multifamily.html',
    slug: 'dscr-duplex-multifamily',
    relLabel: 'Duplex & Multifamily DSCR',
    parent: 'dscr-calculator',
    parentTitle: 'DSCR Calculator',
    inputs: { monthlyRent: 4800, operatingExpenses: 1400, monthlyDebtService: 2400, vacancyRate: 5 },
    constants: [1.2, 1.25, 5, 8, 10, 25, 2026],
    title: function () { return 'Duplex & Multifamily DSCR Example: 1.32x on $4,800 Rent'; },
    seoTitle: 'Duplex DSCR Calculator Example — 1.32x Ratio | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'Check whether a duplex covers its mortgage \u2014 DSCR ' + R.hero + ' on ' + fmt(I.monthlyRent) + ' of rent across two units.'; },
    quickAnswer: function (I, R, D) {
      return 'A duplex collecting ' + fmt(I.monthlyRent) + ' a month with ' + I.vacancyRate + '% vacancy keeps ' + fmt(D.effRent) + ' of effective rent. After ' + fmt(I.operatingExpenses) + ' of monthly expenses, net operating income is ' + fmt(D.annualNOI) + ' a year. Against ' + fmt(D.annualDebt) + ' of annual debt service, the DSCR is ' + R.hero + ' \u2014 above the 1.25 level lenders prefer, with ' + fmt(D.monthlyCF) + ' a month of cash flow.';
    },
    guideTitle: function () { return 'The Complete Guide to DSCR for Duplex & Multifamily Properties'; },
    s1intro: 'A duplex earns two rents under one roof, and that changes the risk in a way a single-family rental cannot match. When one side is empty, the other still pays \u2014 so the effective vacancy is lower than on a single unit, and the shared roof, taxes, and insurance cost less per unit than two separate houses. Lenders know this, which is why small multifamily properties are often the easiest first investment to qualify for.',
    s3html: function (I, R, D) {
      return pt('The two units together collect ' + fmt(I.monthlyRent) + ' a month \u2014 ' + fmt(I.monthlyRent / 2) + ' per side. A 5% vacancy allowance leaves effective rent of ' + fmt(D.effRent) + '. After ' + fmt(I.operatingExpenses) + ' of monthly expenses, NOI is ' + fmt(D.annualNOI) + ' a year. Against ' + fmt(D.annualDebt) + ' of annual debt service, the DSCR is ' + R.hero + ', and the property cash-flows ' + fmt(D.monthlyCF) + ' a month before taxes and reserves.')
        + pt('The duplex advantage shows up in the expenses as well: ' + fmt(I.operatingExpenses) + ' a month covers taxes, insurance, maintenance, and management for two doors, where two separate single-family rentals would cost materially more to run. That shared overhead is part of why the ratio clears 1.25 here while a single unit at the same price often does not.');
    },
    s4intro: 'Vacancy is the lever that matters most for a duplex, because one empty unit is half the income. The table below holds rent, expenses, and debt service fixed and moves only the vacancy rate:',
    s4outro: 'Even at 15% vacancy \u2014 roughly one unit empty for more than three months of the year \u2014 the property still covers its loan. The cushion comes from the second rent: a single-family rental at the same vacancy rate would be far closer to 1.00. That diversification is the core reason lenders treat small multifamily more kindly than single units.',
    sensitivity: {
      caption: 'DSCR by vacancy rate \u2014 $4,800 rent, $1,400 expenses, $2,400 debt service',
      headers: DSCR_SENS_HEADERS,
      cols: DSCR_SENS_COLS,
      rows: [
        { label: 'Vacancy 0%', inputs: { monthlyRent: 4800, operatingExpenses: 1400, monthlyDebtService: 2400, vacancyRate: 0 } },
        { label: 'Vacancy 5% (this scenario)', inputs: { monthlyRent: 4800, operatingExpenses: 1400, monthlyDebtService: 2400, vacancyRate: 5 } },
        { label: 'Vacancy 10%', inputs: { monthlyRent: 4800, operatingExpenses: 1400, monthlyDebtService: 2400, vacancyRate: 10 } },
        { label: 'Vacancy 15%', inputs: { monthlyRent: 4800, operatingExpenses: 1400, monthlyDebtService: 2400, vacancyRate: 15 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return dscrSections(this, I, R, D, C, sens); },
    toc: function () { return dscrToc(this); },
    faqs: function (I, R, D) {
      return [
        { q: 'Is a DSCR of ' + R.hero + ' good for a duplex?',
          a: 'Yes \u2014 ' + R.hero + ' is above the 1.25 level most lenders prefer, and the ' + fmt(D.monthlyCF) + ' a month of cash flow gives room for a vacancy in one unit. A duplex has an advantage over a single-family rental: when one side is empty, the other still pays, so the effective vacancy is lower than on a single unit.' },
        { q: 'How does a duplex reach a DSCR of ' + R.hero + '?',
          a: fmt(I.monthlyRent) + ' of combined rent, a 5% vacancy allowance, and ' + fmt(I.operatingExpenses) + ' of expenses leave NOI of ' + fmt(D.annualNOI) + ' a year. Against ' + fmt(D.annualDebt) + ' of annual debt service, that is a DSCR of ' + R.hero + '. The two rents do the work: each unit contributes ' + fmt(I.monthlyRent / 2) + ', and the shared roof, taxes, and insurance cost less per unit than two separate houses.' },
        { q: 'What happens if one unit sits empty?',
          a: 'If one ' + fmt(I.monthlyRent / 2) + ' unit sits empty for a month, that month\u2019s collected rent is roughly half, and the property briefly runs at a loss \u2014 but the annual ratio is what the lender judges, and one empty month a year is already inside the 5% vacancy allowance. Two empty units at once is the real risk, which is why the cash reserve matters.' },
      ];
    },
  },

  /* ---------------- DSCR: 1.25 Ratio Example ---------------- */
  {
    file: 'dscr-calculator-1-25-ratio-example.html',
    slug: 'dscr-1-25-ratio-example',
    relLabel: 'The 1.25 DSCR Example',
    parent: 'dscr-calculator',
    parentTitle: 'DSCR Calculator',
    inputs: { monthlyRent: 4000, operatingExpenses: 800, monthlyDebtService: 2400, vacancyRate: 5 },
    constants: [1.2, 1.25, 5, 8, 10, 25, 2026],
    title: function () { return 'What a 1.25 DSCR Looks Like: $36,000 NOI vs $28,800 Debt'; },
    seoTitle: '1.25 DSCR Ratio Example — Rental NOI & Cash Flow | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R, D) { return 'See exactly what a 1.25 DSCR looks like \u2014 ' + fmt(D.annualNOI) + ' NOI against ' + fmt(D.annualDebt) + ' of annual debt service.'; },
    quickAnswer: function (I, R, D) {
      return 'A property renting for ' + fmt(I.monthlyRent) + ' a month with ' + I.vacancyRate + '% vacancy keeps ' + fmt(D.effRent) + ' of effective rent. After ' + fmt(I.operatingExpenses) + ' of monthly expenses, net operating income is ' + fmt(D.annualNOI) + ' a year. Against ' + fmt(D.annualDebt) + ' of annual debt service, the DSCR is exactly ' + R.hero + ' \u2014 the level most lenders prefer \u2014 with ' + fmt(D.monthlyCF) + ' a month of cash flow.';
    },
    guideTitle: function () { return 'The Complete Guide to a 1.25 DSCR: The Ratio Lenders Prefer'; },
    s1intro: '1.25 is the number every investment-property borrower hears first, and this page shows exactly what it looks like in dollars. It is not an abstract threshold: it is a specific property, with a specific rent, specific expenses, and a specific mortgage payment, where the income is exactly 25% higher than the debt. Every other DSCR on this site can be judged against this one.',
    s3html: function (I, R, D) {
      return pt('Monthly rent of ' + fmt(I.monthlyRent) + ' with a 5% vacancy allowance gives effective rent of ' + fmt(D.effRent) + '. Subtract ' + fmt(I.operatingExpenses) + ' of monthly expenses and monthly NOI is ' + fmt(D.monthlyNOI) + ', or ' + fmt(D.annualNOI) + ' a year. Annual debt service is ' + fmt(I.monthlyDebtService) + ' \u00d7 12 = ' + fmt(D.annualDebt) + '. Divide ' + fmt(D.annualNOI) + ' by ' + fmt(D.annualDebt) + ' and the answer is exactly ' + R.hero + ' \u2014 no rounding, no approximation.')
        + pt('That exactness is the point. At 1.25 the property earns 25% more than its debt payments: ' + fmt(D.monthlyCF) + ' a month of cushion before taxes and reserves. One dollar less of rent, or one dollar more of expenses, and the ratio slips below the line lenders prefer. This is the boundary, drawn in real numbers.');
    },
    s4intro: 'Rent is the lever that moves this example across the 1.25 line. The table below holds expenses, debt service, and vacancy fixed and moves only the monthly rent:',
    s4outro: 'The step from $3,600 to $4,000 of rent is the step from 1.09 to exactly 1.25, and $4,800 of rent lifts the ratio to 1.57. That is why small rent increases are the fastest way to improve a DSCR \u2014 and why a property that cannot raise its rent is stuck below the threshold no matter how the loan is structured.',
    sensitivity: {
      caption: 'DSCR by monthly rent \u2014 $800 expenses, $2,400 debt service, 5% vacancy',
      headers: DSCR_SENS_HEADERS,
      cols: DSCR_SENS_COLS,
      rows: [
        { label: 'Rent $3,600/mo', inputs: { monthlyRent: 3600, operatingExpenses: 800, monthlyDebtService: 2400, vacancyRate: 5 } },
        { label: 'Rent $4,000/mo (this scenario)', inputs: { monthlyRent: 4000, operatingExpenses: 800, monthlyDebtService: 2400, vacancyRate: 5 } },
        { label: 'Rent $4,400/mo', inputs: { monthlyRent: 4400, operatingExpenses: 800, monthlyDebtService: 2400, vacancyRate: 5 } },
        { label: 'Rent $4,800/mo', inputs: { monthlyRent: 4800, operatingExpenses: 800, monthlyDebtService: 2400, vacancyRate: 5 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return dscrSections(this, I, R, D, C, sens); },
    toc: function () { return dscrToc(this); },
    faqs: function (I, R, D) {
      return [
        { q: 'Why is 1.25 the number lenders want?',
          a: 'At 1.25 the property earns 25% more than its debt payments, which gives the lender a cushion against a vacancy, a repair, or a rate rise. Below 1.25 many lenders still approve the loan but charge a higher rate or require a larger down payment; at 1.25 or above the borrower usually gets the best terms.' },
        { q: 'What inputs produce exactly 1.25 here?',
          a: fmt(I.monthlyRent) + ' of monthly rent, a 5% vacancy allowance, ' + fmt(I.operatingExpenses) + ' of monthly expenses, and ' + fmt(I.monthlyDebtService) + ' of monthly debt service. Effective rent is ' + fmt(D.effRent) + ', NOI is ' + fmt(D.annualNOI) + ' a year, and annual debt service is ' + fmt(D.annualDebt) + ' \u2014 ' + fmt(D.annualNOI) + ' divided by ' + fmt(D.annualDebt) + ' is exactly ' + R.hero + '.' },
        { q: 'Is a DSCR of exactly 1.25 safe?',
          a: 'It qualifies, but only just. The property cash-flows ' + fmt(D.monthlyCF) + ' a month before taxes and reserves, and a single vacancy or a major repair can erase months of that cushion. A DSCR of 1.25 is the lender\u2019s minimum for preferred terms, not a recommendation to borrow to the maximum.' },
      ];
    },
  },

  /* ---------------- DSCR: $300K Rental ---------------- */
  {
    file: 'dscr-calculator-300k-rental.html',
    slug: 'dscr-300k-rental',
    relLabel: 'Rental Property DSCR Example',
    parent: 'dscr-calculator',
    parentTitle: 'DSCR Calculator',
    inputs: { monthlyRent: 2600, operatingExpenses: 700, monthlyDebtService: 1600, vacancyRate: 5 },
    constants: [1.2, 1.25, 5, 8, 10, 25, 2026, 300000, 300],  /* 300 = $300k in seoTitle */
    title: function () { return '$300K Rental Property DSCR Example: 1.11x (Below 1.25x)'; },
    seoTitle: 'DSCR on a $300k Rental Property — 1.11x Example | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'Check whether a $300,000 rental covers its mortgage \u2014 DSCR ' + R.hero + ', below the 1.25 lenders prefer.'; },
    quickAnswer: function (I, R, D) {
      return 'A $300,000 rental collecting ' + fmt(I.monthlyRent) + ' a month with ' + I.vacancyRate + '% vacancy keeps ' + fmt(D.effRent) + ' of effective rent. After ' + fmt(I.operatingExpenses) + ' of monthly expenses, net operating income is ' + fmt(D.annualNOI) + ' a year. Against ' + fmt(D.annualDebt) + ' of annual debt service, the DSCR is ' + R.hero + ' \u2014 below the 1.25 lenders prefer \u2014 with only ' + fmt(D.monthlyCF) + ' a month of cash flow.';
    },
    guideTitle: function () { return 'The Complete Guide to DSCR on a $300,000 Rental Property'; },
    s1intro: 'A $300,000 rental is the most common first investment property in America \u2014 and it is also the price point where the DSCR math gets uncomfortable. The rent here is $2,600 a month against a $1,600 mortgage payment, which looks fine until $700 of expenses and 5% vacancy come out, and then the ratio lands where this scenario lands: above 1.00, below 1.25, in the marginal zone.',
    s3html: function (I, R, D) {
      return pt('Monthly rent of ' + fmt(I.monthlyRent) + ' with a 5% vacancy allowance gives effective rent of ' + fmt(D.effRent) + '. After ' + fmt(I.operatingExpenses) + ' of monthly expenses, NOI is ' + fmt(D.annualNOI) + ' a year. Annual debt service is ' + fmt(D.annualDebt) + ', so the DSCR is ' + R.hero + ' \u2014 the property covers its loan, but the ' + fmt(D.monthlyCF) + ' a month of cash flow is thin for a $300,000 asset.')
        + pt('The gap to 1.25 is a rent problem, not a loan problem. A 1.25 DSCR needs NOI of ' + fmt(D.noiAt125) + ' a year, or ' + fmt(D.monthlyNoiAt125) + ' a month \u2014 with ' + fmt(I.operatingExpenses) + ' of expenses, effective rent must be ' + fmt(D.effRentAt125) + ' a month, which at a 5% vacancy allowance means gross rent of about ' + fmt(D.rentAt125) + ' a month, roughly ' + fmt(D.rentGapAt125) + ' more than the current ' + fmt(I.monthlyRent) + '.');
    },
    s4intro: 'Rent is the lever that closes the gap to 1.25. The table below holds expenses, debt service, and vacancy fixed and moves only the monthly rent:',
    s4outro: function (I, R, D) { return 'At $2,800 of rent the ratio is still below 1.25, and it takes about ' + fmt(D.rentAt125) + ' to reach the line. That ' + fmt(D.rentGapAt125) + ' gap is the whole story of the $300,000 rental: the price is fair, the loan is ordinary, and the rent is just short. The fixes are a lower purchase price, a larger down payment, or a property where the rent is stronger for the price.'; },
    sensitivity: {
      caption: 'DSCR by monthly rent \u2014 $700 expenses, $1,600 debt service, 5% vacancy',
      headers: DSCR_SENS_HEADERS,
      cols: DSCR_SENS_COLS,
      rows: [
        { label: 'Rent $2,600/mo (this scenario)', inputs: { monthlyRent: 2600, operatingExpenses: 700, monthlyDebtService: 1600, vacancyRate: 5 } },
        { label: 'Rent $2,800/mo', inputs: { monthlyRent: 2800, operatingExpenses: 700, monthlyDebtService: 1600, vacancyRate: 5 } },
        { label: 'Rent $3,000/mo', inputs: { monthlyRent: 3000, operatingExpenses: 700, monthlyDebtService: 1600, vacancyRate: 5 } },
        { label: 'Rent $3,200/mo', inputs: { monthlyRent: 3200, operatingExpenses: 700, monthlyDebtService: 1600, vacancyRate: 5 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return dscrSections(this, I, R, D, C, sens); },
    toc: function () { return dscrToc(this); },
    faqs: function (I, R, D) {
      return [
        { q: 'Why is the DSCR only ' + R.hero + ' on a $300,000 rental?',
          a: 'The rent is the constraint: ' + fmt(I.monthlyRent) + ' a month against a ' + fmt(I.monthlyDebtService) + ' payment leaves NOI of ' + fmt(D.annualNOI) + ' a year, and ' + fmt(D.annualNOI) + ' divided by ' + fmt(D.annualDebt) + ' of annual debt service is ' + R.hero + '. The property covers its loan, but only just \u2014 the ' + fmt(D.monthlyCF) + ' a month of cash flow is thin for a $300,000 asset.' },
        { q: 'What rent would this property need for a 1.25 DSCR?',
          a: 'Annual debt service is ' + fmt(D.annualDebt) + ', so a 1.25 DSCR needs NOI of ' + fmt(D.noiAt125) + ' a year, or ' + fmt(D.monthlyNoiAt125) + ' a month. With ' + fmt(I.operatingExpenses) + ' of expenses, effective rent must be ' + fmt(D.effRentAt125) + ' a month \u2014 at a 5% vacancy allowance, that means gross rent of about ' + fmt(D.rentAt125) + ' a month, roughly ' + fmt(D.rentGapAt125) + ' more than the current ' + fmt(I.monthlyRent) + '.' },
        { q: 'Can I still buy a rental with a DSCR of ' + R.hero + '?',
          a: 'Yes, sometimes \u2014 some lenders approve down to 1.00 \u2014 but expect stricter terms: a higher rate, a larger down payment, or extra cash reserves. The stronger move is usually to negotiate the price down or find a property where the rent covers the payment with more room.' },
      ];
    },
  },

  /* ---------------- BRRRR: $200K Deal ---------------- */
  {
    file: 'brrrr-calculator-200k-deal.html',
    slug: 'brrrr-200k-deal',
    relLabel: 'BRRRR Deal Example',
    parent: 'brrrr-calculator',
    parentTitle: 'BRRRR Method Calculator',
    inputs: { purchasePrice: 200000, rehabCost: 40000, afterRepairValue: 300000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 },
    constants: [6, 10, 12, 75, 85, 100, 100000, 2026, 200],  /* 200 = $200k in seoTitle */
    title: function () { return '$200K BRRRR Deal Example: $15,000 Left In After 75% Refi'; },
    seoTitle: 'BRRRR $200k Deal Example — Cash Left & 52% CoC | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R, D) { return 'See how much cash a $200,000 BRRRR deal leaves in \u2014 ' + R.hero + ' left after a 75% refinance.'; },
    quickAnswer: function (I, R, D) {
      return 'A ' + fmt(I.purchasePrice) + ' purchase plus ' + fmt(I.rehabCost) + ' of rehab is ' + fmt(D.totalCost) + ' all-in. A 75% refinance on a ' + fmt(I.afterRepairValue) + ' after-repair value returns ' + fmt(D.refiLoan) + ' \u2014 ' + D.recoveredPct.toFixed(0) + '% of the cost \u2014 leaving ' + R.hero + ' in the deal. The property then cash-flows ' + fmt(D.cfMo) + ' a month, a ' + cardValue(R, 'Cash-on-Cash Return') + ' cash-on-cash return on the money left in.';
    },
    guideTitle: function () { return 'The Complete Guide to a $200,000 BRRRR Deal'; },
    s1intro: 'A $200,000 distressed purchase with a $40,000 rehab is the classic first BRRRR deal: big enough to matter, small enough to fund, and a realistic test of whether the strategy works for you. The purchase price is low because the property needs work; the rehab is what creates the value the refinance pays for. If the after-repair value holds at $300,000, the refinance returns almost everything you put in.',
    s3html: function (I, R, D) {
      return pt('Purchase ' + fmt(I.purchasePrice) + ' plus rehab ' + fmt(I.rehabCost) + ' is ' + fmt(D.totalCost) + ' all-in. The renovated property appraises at ' + fmt(I.afterRepairValue) + ', and a 75% refinance returns ' + fmt(D.refiLoan) + ' \u2014 ' + D.recoveredPct.toFixed(0) + '% of the all-in cost. That leaves ' + R.hero + ' in the deal. The property rents for ' + fmt(I.monthlyRent) + ' a month against ' + fmt(I.monthlyExpenses) + ' of expenses and refinance principal and interest, so it cash-flows ' + fmt(D.cfMo) + ' a month, or ' + fmt(D.cfYr) + ' a year.')
        + pt('The return is high precisely because so little cash is left in: ' + fmt(D.cfYr) + ' a year on ' + R.hero + ' left in is a ' + cardValue(R, 'Cash-on-Cash Return') + ' cash-on-cash return. The same ' + fmt(D.cfMo) + ' a month on ' + fmt(100000) + ' left in would be only ' + D.cocAt100k.toFixed(1) + '% \u2014 the strategy works by shrinking the denominator, not by raising the rent.');
    },
    s4intro: 'The after-repair value is the lever that decides how much cash stays in. The table below holds the purchase, rehab, LTV, rent, and expenses fixed and moves only the appraised value:',
    s4outro: 'At a $275,000 appraisal the deal leaves $33,750 in \u2014 still a workable deal, but the cash-on-cash return falls and the capital is tied up longer. At $350,000 the refinance returns $262,500, more than the $240,000 all-in cost, and the deal becomes a full cash-out. The appraisal, not the rehab budget, decides how much cash stays in.',
    sensitivity: {
      caption: 'Cash left by after-repair value \u2014 $200,000 purchase, $40,000 rehab, 75% LTV',
      headers: BRRRR_SENS_HEADERS,
      cols: BRRRR_SENS_COLS,
      rows: [
        { label: 'ARV $275,000', inputs: { purchasePrice: 200000, rehabCost: 40000, afterRepairValue: 275000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 } },
        { label: 'ARV $300,000 (this scenario)', inputs: { purchasePrice: 200000, rehabCost: 40000, afterRepairValue: 300000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 } },
        { label: 'ARV $325,000', inputs: { purchasePrice: 200000, rehabCost: 40000, afterRepairValue: 325000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 } },
        { label: 'ARV $350,000', inputs: { purchasePrice: 200000, rehabCost: 40000, afterRepairValue: 350000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return brrrrSections(this, I, R, D, C, sens); },
    toc: function () { return brrrrToc(this); },
    faqs: function (I, R, D) {
      return [
        { q: 'Is leaving ' + R.hero + ' in a BRRRR deal good?',
          a: 'Yes \u2014 ' + R.hero + ' left in on a ' + fmt(D.totalCost) + ' all-in cost is a ' + cardValue(R, 'Cash-on-Cash Return') + ' cash-on-cash return at ' + fmt(D.cfMo) + ' a month, and the refinance recovered ' + D.recoveredPct.toFixed(0) + '% of the cost. The ideal is $0 left in, but anything under 10% of the all-in cost with strong cash flow is a good deal.' },
        { q: 'What would it take to leave $0 in this deal?',
          a: 'The refinance would need to return the full ' + fmt(D.totalCost) + ', which at 75% LTV needs an after-repair value of ' + fmt(D.arvAtZero) + ' instead of ' + fmt(I.afterRepairValue) + '. That is ' + fmt(D.arvGap) + ' more appraised value \u2014 a realistic stretch if the rehab adds a bedroom or the comparables support it.' },
        { q: 'Why is the cash-on-cash return ' + cardValue(R, 'Cash-on-Cash Return') + '?',
          a: 'Annual cash flow is ' + fmt(D.cfMo) + ' a month times 12, or ' + fmt(D.cfYr) + ' a year. Divide that by the ' + R.hero + ' left in the deal and the return is ' + cardValue(R, 'Cash-on-Cash Return') + ' a year. The return is high precisely because so little cash is left in \u2014 the same ' + fmt(D.cfMo) + ' a month on ' + fmt(100000) + ' left in would be only ' + D.cocAt100k.toFixed(1) + '%.' },
      ];
    },
  },

  /* ---------------- BRRRR: 75% LTV Refinance ---------------- */
  {
    file: 'brrrr-calculator-75-ltv-refinance.html',
    slug: 'brrrr-75-ltv-refinance',
    relLabel: 'BRRRR LTV Refinance Example',
    parent: 'brrrr-calculator',
    parentTitle: 'BRRRR Method Calculator',
    inputs: { purchasePrice: 180000, rehabCost: 45000, afterRepairValue: 300000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 },
    constants: [6, 10, 12, 75, 85, 100, 2026],
    title: function () { return 'BRRRR 75% LTV Refinance Example: $0 Cash Left In'; },
    seoTitle: 'BRRRR 75% LTV Refinance Example ($0 Left In) | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R, D) { return 'See a 75% LTV refinance return every dollar \u2014 ' + R.hero + ' left in the deal on a ' + fmt(D.totalCost) + ' all-in cost.'; },
    quickAnswer: function (I, R, D) {
      return 'A ' + fmt(I.purchasePrice) + ' purchase plus ' + fmt(I.rehabCost) + ' of rehab is ' + fmt(D.totalCost) + ' all-in. A 75% refinance on a ' + fmt(I.afterRepairValue) + ' after-repair value returns the full ' + fmt(D.refiLoan) + ' \u2014 ' + D.recoveredPct.toFixed(0) + '% of the cost \u2014 leaving ' + R.hero + ' in the deal. The property then cash-flows ' + fmt(D.cfMo) + ' a month on none of your own money left in.';
    },
    guideTitle: function () { return 'The Complete Guide to a 75% LTV BRRRR Refinance'; },
    s1intro: '75% loan-to-value is the standard refinance for an investment property, and this page shows the canonical case: the refinance at 75% returns exactly the all-in cost, down to the dollar. It is the textbook BRRRR outcome \u2014 the one every investor sketches on a napkin before their first deal \u2014 and it is worth studying precisely because the numbers line up so cleanly.',
    s3html: function (I, R, D, C) {
      var at275 = C.compute({ purchasePrice: 180000, rehabCost: 45000, afterRepairValue: 275000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 });
      return pt('Purchase ' + fmt(I.purchasePrice) + ' plus rehab ' + fmt(I.rehabCost) + ' is ' + fmt(D.totalCost) + ' all-in. The renovated property appraises at ' + fmt(I.afterRepairValue) + ', and 75% of that is ' + fmt(D.refiLoan) + ' \u2014 exactly the all-in cost. The refinance returns 100% of the money, leaving ' + R.hero + ' in the deal. The property rents for ' + fmt(I.monthlyRent) + ' against ' + fmt(I.monthlyExpenses) + ' of expenses and refinance principal and interest, so it cash-flows ' + fmt(D.cfMo) + ' a month on none of your own money left in.')
        + pt('The exactness is not a coincidence: ' + fmt(I.afterRepairValue) + ' times 75% is ' + fmt(D.refiLoan) + ', and the all-in cost is also ' + fmt(D.totalCost) + '. Change either number and the deal stops being exact \u2014 at a ' + fmt(275000) + ' appraisal, 75% returns ' + fmt(at275.donut.b) + ' and leaves ' + at275.hero + ' in the deal. The 75% LTV is doing exactly what the strategy promises when the appraisal holds.');
    },
    s4intro: 'The refinance LTV is the lever: the loan is a percentage of the $300,000 appraisal, so every point of LTV moves the loan. The table below holds the purchase, rehab, appraisal, rent, and expenses fixed and moves only the LTV:',
    s4outro: 'At 70% the deal leaves $15,000 in; at 80% it pulls $15,000 out beyond the cost; at 85% it pulls $30,000 out. A higher LTV returns more cash but raises the monthly payment, which cuts the $650 cash flow \u2014 the trade is always cash now against cash flow later. Most lenders cap investment refinances at 75% to 80%, so the top rows are the exception, not the rule.',
    sensitivity: {
      caption: 'Cash left by refinance LTV \u2014 $180,000 purchase, $45,000 rehab, $300,000 ARV',
      headers: BRRRR_SENS_HEADERS,
      cols: BRRRR_SENS_COLS,
      rows: [
        { label: 'LTV 70%', inputs: { purchasePrice: 180000, rehabCost: 45000, afterRepairValue: 300000, refiLtv: 70, monthlyRent: 2600, monthlyExpenses: 1950 } },
        { label: 'LTV 75% (this scenario)', inputs: { purchasePrice: 180000, rehabCost: 45000, afterRepairValue: 300000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 } },
        { label: 'LTV 80%', inputs: { purchasePrice: 180000, rehabCost: 45000, afterRepairValue: 300000, refiLtv: 80, monthlyRent: 2600, monthlyExpenses: 1950 } },
        { label: 'LTV 85%', inputs: { purchasePrice: 180000, rehabCost: 45000, afterRepairValue: 300000, refiLtv: 85, monthlyRent: 2600, monthlyExpenses: 1950 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return brrrrSections(this, I, R, D, C, sens); },
    toc: function () { return brrrrToc(this); },
    faqs: function (I, R, D, C) {
      var at275 = C.compute({ purchasePrice: 180000, rehabCost: 45000, afterRepairValue: 275000, refiLtv: 75, monthlyRent: 2600, monthlyExpenses: 1950 });
      return [
        { q: 'What does 100% cash out mean?',
          a: 'The refinance returned every dollar of the ' + fmt(D.totalCost) + ' all-in cost, so ' + R.hero + ' of your own money is left in the deal. The property still pays ' + fmt(D.cfMo) + ' a month, which is an infinite cash-on-cash return \u2014 every dollar of that cash flow is return on no remaining investment.' },
        { q: 'Is a 75% LTV refinance standard?',
          a: 'Yes \u2014 75% is the most common loan-to-value for an investment-property refinance, and it is the rate used in this example. Some lenders offer 80% on a strong property, which would return more cash but raises the monthly payment; the sensitivity table shows what 70%, 80%, and 85% would do here.' },
        { q: 'What if the appraisal comes in below ' + fmt(I.afterRepairValue) + '?',
          a: 'The refinance loan shrinks with the appraisal: at a ' + fmt(275000) + ' value, 75% returns ' + fmt(at275.donut.b) + ' and leaves ' + at275.hero + ' in the deal. The deal still works \u2014 the rent covers the smaller loan \u2014 but the cash-on-cash return falls. Run the appraised value through the calculator to check before you commit to the refinance.' },
      ];
    },
  },

  /* ---------------- BRRRR: 100% Cash-Out ---------------- */
  {
    file: 'brrrr-calculator-100-cash-out.html',
    slug: 'brrrr-100-cash-out',
    relLabel: 'BRRRR Cash-Out Refinance Example',
    parent: 'brrrr-calculator',
    parentTitle: 'BRRRR Method Calculator',
    inputs: { purchasePrice: 140000, rehabCost: 40000, afterRepairValue: 250000, refiLtv: 75, monthlyRent: 2200, monthlyExpenses: 1600 },
    constants: [6, 10, 12, 75, 85, 100, 2026, 7.5],  /* 7.5 = $7.5k in seoTitle */
    title: function () { return 'BRRRR 100% Cash-Out Refinance Example: $7,500 Out Beyond Cost'; },
    seoTitle: 'BRRRR 100% Cash-Out Refinance Example ($7.5k Out) | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R, D) { return 'See a BRRRR refinance return more than you put in \u2014 ' + fmt(Math.abs(D.cashLeft)) + ' out beyond full recovery.'; },
    quickAnswer: function (I, R, D) {
      return 'A ' + fmt(I.purchasePrice) + ' purchase plus ' + fmt(I.rehabCost) + ' of rehab is ' + fmt(D.totalCost) + ' all-in. A 75% refinance on a ' + fmt(I.afterRepairValue) + ' after-repair value returns ' + fmt(D.refiLoan) + ' \u2014 ' + D.recoveredPct.toFixed(0) + '% of the cost \u2014 leaving negative ' + fmt(Math.abs(D.cashLeft)) + ' in the deal, which means ' + fmt(Math.abs(D.cashLeft)) + ' comes out beyond full recovery. The property then cash-flows ' + fmt(D.cfMo) + ' a month.';
    },
    guideTitle: function () { return 'The Complete Guide to a 100% Cash-Out BRRRR Refinance'; },
    s1intro: 'A 100% cash-out is the outcome every BRRRR investor hopes for and few achieve: the refinance returns not just the money put in, but more. It happens when the purchase price is well below market and the rehab adds real value \u2014 a distressed property bought right, renovated well, and appraised fairly. The extra cash is profit pulled out at closing, on top of the monthly cash flow that follows.',
    s3html: function (I, R, D) {
      return pt('Purchase ' + fmt(I.purchasePrice) + ' plus rehab ' + fmt(I.rehabCost) + ' is ' + fmt(D.totalCost) + ' all-in. The renovated property appraises at ' + fmt(I.afterRepairValue) + ', and a 75% refinance returns ' + fmt(D.refiLoan) + ' \u2014 ' + D.recoveredPct.toFixed(0) + '% of the all-in cost. That is ' + fmt(Math.abs(D.cashLeft)) + ' more than the cost, so the cash left in the deal is ' + R.hero + ': the deal returns everything and pays ' + fmt(Math.abs(D.cashLeft)) + ' of profit at closing. The property rents for ' + fmt(I.monthlyRent) + ' against ' + fmt(I.monthlyExpenses) + ' of expenses and refinance principal and interest, so it cash-flows ' + fmt(D.cfMo) + ' a month afterward.')
        + pt('The cash-on-cash return is infinite, because there is no cash left in to divide by \u2014 the property pays ' + fmt(D.cfMo) + ' a month on none of your own money remaining in the deal. That is the definition of a complete cash-out: the capital is free to fund the next property while this one keeps paying.');
    },
    s4intro: 'The after-repair value is the lever: every dollar of appraisal moves the loan by 75 cents. The table below holds the purchase, rehab, LTV, rent, and expenses fixed and moves only the appraised value:',
    s4outro: 'At a $225,000 appraisal the deal recovers 94% and leaves $11,250 in \u2014 still a strong deal. At $250,000 it crosses 100% and starts paying profit out. At $300,000 it returns $225,000 and pulls $45,000 out beyond the cost. The lesson is that the appraisal, not the rehab budget, decides whether a BRRRR deal cashes out completely.',
    sensitivity: {
      caption: 'Cash left by after-repair value \u2014 $140,000 purchase, $40,000 rehab, 75% LTV',
      headers: BRRRR_SENS_HEADERS,
      cols: BRRRR_SENS_COLS,
      rows: [
        { label: 'ARV $225,000', inputs: { purchasePrice: 140000, rehabCost: 40000, afterRepairValue: 225000, refiLtv: 75, monthlyRent: 2200, monthlyExpenses: 1600 } },
        { label: 'ARV $250,000 (this scenario)', inputs: { purchasePrice: 140000, rehabCost: 40000, afterRepairValue: 250000, refiLtv: 75, monthlyRent: 2200, monthlyExpenses: 1600 } },
        { label: 'ARV $275,000', inputs: { purchasePrice: 140000, rehabCost: 40000, afterRepairValue: 275000, refiLtv: 75, monthlyRent: 2200, monthlyExpenses: 1600 } },
        { label: 'ARV $300,000', inputs: { purchasePrice: 140000, rehabCost: 40000, afterRepairValue: 300000, refiLtv: 75, monthlyRent: 2200, monthlyExpenses: 1600 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return brrrrSections(this, I, R, D, C, sens); },
    toc: function () { return brrrrToc(this); },
    faqs: function (I, R, D) {
      return [
        { q: 'How can a refinance return more than you put in?',
          a: 'The after-repair value is ' + fmt(I.afterRepairValue) + ' and the refinance is 75% of that, or ' + fmt(D.refiLoan) + ' \u2014 ' + fmt(Math.abs(D.cashLeft)) + ' more than the ' + fmt(D.totalCost) + ' all-in cost. The extra ' + fmt(Math.abs(D.cashLeft)) + ' is profit pulled out at closing, on top of the ' + fmt(D.cfMo) + ' a month the property pays afterward. The deal bought well and rehabbed into real value.' },
        { q: 'Is ' + D.recoveredPct.toFixed(0) + '% recovery realistic?',
          a: 'It happens when the purchase price is well below market and the rehab adds real value \u2014 a ' + fmt(I.purchasePrice) + ' distressed purchase renovated into a ' + fmt(I.afterRepairValue) + ' home. Most BRRRR deals recover 85% to 100%; above 100% means the deal created equity beyond the cash invested, which is the goal, not the norm.' },
        { q: 'What do I do with the ' + fmt(Math.abs(D.cashLeft)) + ' that comes out?',
          a: 'It is your capital back plus profit, so it can fund the next deal\u2019s down payment or sit as a reserve against the property. It is not free money in the tax sense \u2014 talk with a tax professional about how a cash-out refinance is treated \u2014 but as capital, it is yours to redeploy.' },
      ];
    },
  },
];

/* ---------- SBA shared copy ---------- */

function sbaSections(S, I, R, D, C, sens) {
  var fee = cardValue(R, 'SBA Guarantee Fee');
  var totalInterest = cardValue(R, 'Total Interest');
  var totalCost = cardValue(R, 'Total Loan Cost');
  var totalPaid = I.loanAmount + parseInt(String(totalInterest).replace(/[^0-9]/g, ''), 10);
  /* Effective rate (fee / gross loan) derived from the COMPUTED fee,
     not from the input: guaranteeFee is now the NOMINAL tier rate
     (3% of the guaranteed portion), so String(I.guaranteeFee) would
     render the wrong rate here ("$250,000 x 3% = $5,625"). Rounded
     to 3dp: 2.25 / 2.625 / 1.7 exactly. */
  var feeNum = parseFloat(String(fee).replace(/[^0-9.]/g, ''));
  var effRate = String(Math.round(feeNum / I.loanAmount * 100 * 1000) / 1000);
  return [
    {
      id: S.slug + '-what',
      heading: 'What It Is',
      html:
        pt(S.s1intro)
        + pt('The SBA 7(a) program is the Small Business Administration\u2019s main loan program. The SBA guarantees a portion of a loan made by a bank or other lender, which lets the lender offer larger amounts, longer terms, and lower down payments than a conventional business loan. Loan amounts run up to $5 million, and the funds can be used for working capital, equipment, inventory, real estate, or buying a business.')
        + pt('The FY2027 guaranty fee (SBA Notice 5000-881797) is ' + S.tierRate + '% of the guaranteed portion. The guaranteed portion is ' + (D.guaranteedPct * 100) + '% of the ' + fmt(I.loanAmount) + ' loan, or ' + fmt(D.guaranteed) + ', and ' + S.tierRate + '% of that is ' + fee + '. The calculator applies the FY2026–FY2027 SBA 7(a) guaranty fee schedule directly to the SBA-guaranteed portion of the loan (85% up to $150,000; 75% above $150,000) and displays the upfront fee separately from the amortized monthly payment. The fee is a separate one-time charge, not financed into the loan and not amortised: the monthly payment covers principal and interest on the ' + fmt(I.loanAmount) + ' alone.'),
    },
    {
      id: S.slug + '-formula',
      heading: 'The Formula',
      html:
        pt('The monthly payment is the standard amortisation formula, where r is the monthly rate and n is the number of monthly payments:')
        + formula('Monthly Payment = Loan \u00d7 [r(1 + r)^n] / [(1 + r)^n \u2212 1]')
        + pt('The guaranty fee and the total cost are separate line items:')
        + formula('Guarantee Fee = Loan \u00d7 Effective Fee Rate')
        + formula('Total Loan Cost = Total Interest + Guarantee Fee')
        + pt('With this scenario\u2019s inputs, the monthly payment is ' + R.hero + '. Total interest over the term is ' + totalInterest + ', so principal and interest together total ' + fmt(totalPaid) + '. The guaranty fee is ' + fmt(I.loanAmount) + ' \u00d7 ' + effRate + '% = ' + fee + ', and the total loan cost on top of the amount borrowed is ' + totalInterest + ' + ' + fee + ' = ' + totalCost + '.'),
    },
    {
      id: S.slug + '-example',
      heading: 'Worked Example',
      html: S.s3html(I, R, D, C, sens) + pt(R.insight),
    },
    {
      id: S.slug + '-sensitivity',
      heading: 'What Changes the Answer',
      html:
        pt(resolveText(S.s4intro, I, R, D, C, sens))
        + sensTableHtml(S, sens)
        + pt(resolveText(S.s4outro, I, R, D, C, sens))
        + parentLink(S.parent, S.parentTitle)
        + relatedScenariosRow(S),
    },
  ];
}

function sbaToc(S) {
  return tocItems([
    { id: S.slug + '-what', label: 'What It Is' },
    { id: S.slug + '-formula', label: 'The Formula' },
    { id: S.slug + '-example', label: 'Worked Example' },
    { id: S.slug + '-sensitivity', label: 'What Changes the Answer' },
    { id: 'guideFaqHeading', label: 'Frequently Asked Questions' },
  ]);
}

var SBA_SENS_COLS = ['hero', 'card:Total Interest', 'card:SBA Guarantee Fee'];
var SBA_SENS_HEADERS = ['Variation', 'Monthly Payment', 'Total Interest', 'Guarantee Fee'];

/* ---------- Coast FIRE shared copy ---------- */

function coastSections(S, I, R, D, C, sens) {
  var target = cardValue(R, 'Target FIRE Number');
  var gap = (R.cards || [])[2] ? (R.cards || [])[2].value : '';
  var bench = R.benchmark || {};
  return [
    {
      id: S.slug + '-what',
      heading: 'What It Is',
      html:
        pt(S.s1intro)
        + pt('Coast FIRE means you have saved enough that your investments will grow into your full retirement number on their own, with no further contributions. Once you reach your Coast FIRE number, you can stop saving for retirement and let compounding finish the job. You still work and earn, but the retirement plan is already funded.')
        + pt('It is different from regular FIRE. Regular FIRE means you have saved the full target \u2014 25 times annual spending \u2014 and can retire now. Coast FIRE means you have saved the smaller amount that will grow into the target by your retirement age. Coast FIRE comes years earlier, but you keep working; regular FIRE is the point where work becomes fully optional.'),
    },
    {
      id: S.slug + '-formula',
      heading: 'The Formula',
      html:
        pt('First, the FIRE number \u2014 the portfolio that funds retirement at your safe withdrawal rate:')
        + formula('FIRE Number = Annual Spending / Safe Withdrawal Rate')
        + pt('Second, the Coast FIRE number \u2014 the amount that grows into the FIRE number by retirement age:')
        + formula('Coast FIRE Number = FIRE Number / (1 + Annual Return)^Years to Retirement')
        + pt('With this scenario\u2019s inputs, the FIRE number is ' + fmt(I.annualSpending) + ' / ' + I.withdrawalRate + '% = ' + target + '. There are ' + D.years + ' years to retirement, so the Coast FIRE number is ' + target + ' / (' + D.growthBase.toFixed(2) + ')^' + D.years + ' = ' + R.hero + '. In other words, ' + R.hero + ' invested today at ' + I.annualReturn + '% grows to ' + target + ' by age ' + I.retirementAge + ' with no new contributions.'),
    },
    {
      id: S.slug + '-example',
      heading: 'Worked Example',
      html: S.s3html(I, R, D, C, sens) + pt(R.insight)
        + (bench.monthlyIncome != null
          ? pt('The 4% benchmark: if your ' + fmt(I.currentInvested) + ' grows untouched at ' + I.annualReturn + '% to age ' + I.retirementAge + ', it reaches ' + fmt(D.atRetirement) + ', and the 4% rule pays ' + fmt(bench.monthlyIncome) + ' a month from that, against a target of ' + fmt(bench.targetMonthly) + ' a month.')
          : ''),
    },
    {
      id: S.slug + '-sensitivity',
      heading: 'What Changes the Answer',
      html:
        pt(resolveText(S.s4intro, I, R, D, C, sens))
        + sensTableHtml(S, sens)
        + pt(resolveText(S.s4outro, I, R, D, C, sens))
        + parentLink(S.parent, S.parentTitle)
        + relatedScenariosRow(S),
    },
  ];
}

function coastToc(S) {
  return tocItems([
    { id: S.slug + '-what', label: 'What It Is' },
    { id: S.slug + '-formula', label: 'The Formula' },
    { id: S.slug + '-example', label: 'Worked Example' },
    { id: S.slug + '-sensitivity', label: 'What Changes the Answer' },
    { id: 'guideFaqHeading', label: 'Frequently Asked Questions' },
  ]);
}

var COAST_SENS_COLS = ['hero', 'cardN:0', 'cardN:2'];
var COAST_SENS_HEADERS = ['Variation', 'Coast FIRE Number', 'Target FIRE Number', 'Gap / Surplus'];

/* ---------- SWP shared copy ---------- */

function swpSections(S, I, R, D, C, sens) {
  var withdrawn = cardValue(R, 'Total Withdrawn');
  var rate = cardValue(R, 'Withdrawal Rate');
  return [
    {
      id: S.slug + '-what',
      heading: 'What It Is',
      html:
        pt(S.s1intro)
        + pt('A Systematic Withdrawal Plan (SWP) is a method of taking regular, planned withdrawals \u2014 usually monthly \u2014 from an investment portfolio, most often in retirement. Instead of selling investments whenever cash is needed, you set a fixed withdrawal amount and the portfolio funds it on a schedule. The plan\u2019s job is to make the money last as long as you need it.')
        + pt('Whether the money lasts comes down to one comparison: the withdrawal rate against the return. If the withdrawal rate exceeds the return, the balance falls every year and eventually reaches zero. If the return exceeds the withdrawal rate, the balance grows even while you withdraw. This calculator shows the ending balance for your inputs \u2014 if it is zero, the withdrawal is too high for the horizon you entered.'),
    },
    {
      id: S.slug + '-formula',
      heading: 'The Formula',
      html:
        pt('First, the withdrawal rate \u2014 the share of the portfolio you take each year:')
        + formula('Withdrawal Rate = Monthly Withdrawal \u00d7 12 / Starting Portfolio')
        + pt('Second, the ending balance \u2014 the portfolio compounded monthly, minus the withdrawal each month, repeated for the full duration:')
        + formula('Ending Balance = Starting Portfolio grown at the annual return, less one monthly withdrawal per month')
        + pt('With this scenario\u2019s inputs, the withdrawal rate is ' + fmt(I.monthlyWithdrawal) + ' \u00d7 12 / ' + fmt(I.startingPortfolio) + ' = ' + rate + '. Over ' + I.durationYears + ' years you withdraw ' + withdrawn + ' in total, and the balance ends at ' + R.hero + '.'),
    },
    {
      id: S.slug + '-example',
      heading: 'Worked Example',
      html: S.s3html(I, R, D, C, sens) + pt(R.insight),
    },
    {
      id: S.slug + '-sensitivity',
      heading: 'What Changes the Answer',
      html:
        pt(resolveText(S.s4intro, I, R, D, C, sens))
        + sensTableHtml(S, sens)
        + pt(resolveText(S.s4outro, I, R, D, C, sens))
        + parentLink(S.parent, S.parentTitle)
        + relatedScenariosRow(S),
    },
  ];
}

function swpToc(S) {
  return tocItems([
    { id: S.slug + '-what', label: 'What It Is' },
    { id: S.slug + '-formula', label: 'The Formula' },
    { id: S.slug + '-example', label: 'Worked Example' },
    { id: S.slug + '-sensitivity', label: 'What Changes the Answer' },
    { id: 'guideFaqHeading', label: 'Frequently Asked Questions' },
  ]);
}

var SWP_SENS_COLS = ['hero', 'card:Total Withdrawn', 'card:Withdrawal Rate'];
var SWP_SENS_HEADERS = ['Variation', 'Ending Balance', 'Total Withdrawn', 'Withdrawal Rate'];

/* ---------- SBA fee-schedule page (custom sections) ---------- */

var SBA_FEE_TIERS = [
  ['Up to $150,000 (maturity over 12 months)', '2% of the guaranteed portion'],
  ['$150,001 \u2013 $700,000 (maturity over 12 months)', '3% of the guaranteed portion'],
  ['$700,001 \u2013 $1,000,000 (maturity over 12 months)', '3.5% of the guaranteed portion'],
  ['Over $1,000,000 (maturity over 12 months)', '3.5% of the guaranteed portion up to $1,000,000, plus 3.75% of the guaranteed portion over $1,000,000'],
  ['12 months or less (any loan size)', '0.25% of the guaranteed portion'],
  ['Manufacturers (NAICS 31\u201333), $700,000 or less', '0%'],
  ['Veteran-owned SBA Express', '$0'],
];

function sbaFeeSections(S, I, R, D, C, sens) {
  var fee = cardValue(R, 'SBA Guarantee Fee');
  var tierTable = '<table><caption>FY2027 SBA 7(a) guaranty fee by loan size and maturity</caption><thead><tr><th>Loan Size / Maturity</th><th>Guaranty Fee</th></tr></thead><tbody>'
    + SBA_FEE_TIERS.map(function (row) { return '<tr><td>' + esc(row[0]) + '</td><td>' + esc(row[1]) + '</td></tr>'; }).join('')
    + '</tbody></table>';
  return [
    {
      id: S.slug + '-what',
      heading: 'What the FY2027 Fee Schedule Is',
      html:
        pt('The SBA 7(a) guaranty fee is the one-time charge the lender pays the Small Business Administration for guaranteeing part of the loan \u2014 and passes on to the borrower. The FY2027 schedule is set by SBA Information Notice 5000-881797, effective October 1, 2026 through September 30, 2027. The fee is charged on the guaranteed portion of the loan, not on the full loan amount: 85% of the loan for loans up to $150,000, and 75% for larger loans.')
        + pt('The schedule below is the full FY2027 tier table. The worked example underneath it runs a $500,000 loan through the calculator, so every dollar in the example comes from the same math as the payment pages. The fee is a separate one-time charge, not financed into the loan and not amortised \u2014 the monthly payment covers principal and interest on the loan amount alone.')
        + '<p>Source: <a href="https://www.sba.gov/">SBA Information Notice 5000-881797</a> (FY2027, effective October 1, 2026 through September 30, 2027). See the full <a href="./guides/sba-7a-loan-costs-2026.html">FY2027 SBA 7(a) loan cost study</a>.</p>',
    },
    {
      id: S.slug + '-tiers',
      heading: 'The FY2027 Tier Table',
      html:
        tierTable
        + pt('Two further charges sit outside this table. The lender pays an annual service fee of 0.55% of the guaranteed outstanding balance for the life of the loan. And loans of 12 months or less pay only 0.25% of the guaranteed portion, however large they are \u2014 short-term working capital is deliberately cheap to guarantee.'),
    },
    {
      id: S.slug + '-example',
      heading: 'Worked Example: A $500,000 Loan',
      html: S.s3html(I, R, D, C, sens) + pt(R.insight),
    },
    {
      id: S.slug + '-sensitivity',
      heading: 'What Changes the Fee',
      html:
        pt(resolveText(S.s4intro, I, R, D, C, sens))
        + sensTableHtml(S, sens)
        + pt(resolveText(S.s4outro, I, R, D, C, sens))
        + parentLink(S.parent, S.parentTitle)
        + relatedScenariosRow(S),
    },
  ];
}

function sbaFeeToc(S) {
  return tocItems([
    { id: S.slug + '-what', label: 'What the FY2027 Fee Schedule Is' },
    { id: S.slug + '-tiers', label: 'The FY2027 Tier Table' },
    { id: S.slug + '-example', label: 'Worked Example: A $500,000 Loan' },
    { id: S.slug + '-sensitivity', label: 'What Changes the Fee' },
    { id: 'guideFaqHeading', label: 'Frequently Asked Questions' },
  ]);
}

/* Append the remaining scenarios (SBA, Coast FIRE, SWP). */
SCENARIOS.push(
  /* ---------------- SBA 7(a): $250K ---------------- */
  {
    file: 'sba-7a-loan-payment-250k.html',
    slug: 'sba-7a-250k',
    relLabel: 'SBA 7(a) loan payment — quarter-million loan',
    parent: 'sba-loan-calculator',
    parentTitle: 'SBA 7(a) Business Loan Calculator',
    tierRate: '3',
    inputs: { loanAmount: 250000, annualRate: 10.5, termYears: 10, guaranteeFee: 3 },
    constants: [2, 2.25, 3, 3.5, 3.75, 75, 85, 0.25, 150000, 150001, 700000, 2025, 2026, 2027, 250],  /* 250 = $250k in seoTitle; 2.25 = effective fee rate stated in copy; 150000 = $150k guaranteed-portion threshold stated in copy */
    title: function () { return '$250K SBA 7(a) Loan Payment: $3,373/mo + $5,625 FY2027 Fee'; },
    seoTitle: '$250k SBA 7(a) Loan Payment — $3,373/mo & Fee | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return fmt(I.loanAmount) + ' SBA 7(a) loan over ' + I.termYears + ' years at ' + I.annualRate + '% costs ' + R.hero + '/month, plus a ' + cardValue(R, 'SBA Guarantee Fee') + ' FY2027 guaranty fee (3% of 75%).'; },
    quickAnswer: function (I, R, D) {
      return 'A ' + fmt(I.loanAmount) + ' SBA 7(a) loan over ' + I.termYears + ' years at ' + I.annualRate + '% costs ' + R.hero + ' a month in principal and interest. Total interest is ' + cardValue(R, 'Total Interest') + ', and the FY2027 guaranty fee (SBA Notice 5000-881797) is ' + cardValue(R, 'SBA Guarantee Fee') + ' \u2014 3% of the ' + fmt(D.guaranteed) + ' guaranteed portion. The fee is a separate line item, not financed, so the payment excludes it.';
    },
    guideTitle: function () { return 'The Complete Guide to an SBA 7(a) Loan Payment on $250,000'; },
    s1intro: 'A $250,000 SBA 7(a) loan is the workhorse size for a small business: enough to buy equipment, fund a build-out, or acquire a small business, and small enough that the 10-year term keeps the payment manageable. At this size the loan sits squarely in the middle FY2027 fee tier, so the guaranty fee is 3% of the guaranteed portion \u2014 the rate most borrowers will actually pay.',
    s3html: function (I, R, D) {
      var totalInterest = cardValue(R, 'Total Interest');
      var fee = cardValue(R, 'SBA Guarantee Fee');
      var totalCost = cardValue(R, 'Total Loan Cost');
      return pt('Borrow ' + fmt(I.loanAmount) + ' for ' + I.termYears + ' years at ' + I.annualRate + '% and the monthly principal and interest payment is ' + R.hero + '. Over ' + D.payments + ' payments you pay ' + fmt(I.loanAmount + parseInt(totalInterest.replace(/[^0-9]/g, ''), 10)) + ' of principal and interest \u2014 ' + totalInterest + ' of interest on top of the ' + fmt(I.loanAmount) + ' borrowed. The FY2027 guaranty fee (SBA Notice 5000-881797) adds ' + fee + ', so the total cost on top of the amount borrowed is ' + totalCost + '.')
        + pt('The fee math: the guaranteed portion is 75% of ' + fmt(I.loanAmount) + ', or ' + fmt(D.guaranteed) + ', and the 3% tier on that portion is ' + fee + '. Because the fee is not financed, the ' + R.hero + ' payment never includes it \u2014 it is due as a separate one-time charge, usually at closing.');
    },
    s4intro: 'The interest rate is the lever. The table below holds the loan, term, and fee fixed and moves only the rate:',
    s4outro: function (I, R, D, C, sens) { return 'At 9% the payment is ' + sens[0].result.hero + ' and total interest is ' + cardValue(sens[0].result, 'Total Interest') + '; at 12% the payment is ' + sens[2].result.hero + ' and total interest is ' + cardValue(sens[2].result, 'Total Interest') + '. The guaranty fee does not move with the rate \u2014 it is set by the loan size and the FY2027 tier, so it stays at $5,625 in every row. Rate shopping is where the money is on a loan this size.'; },
    sensitivity: {
      caption: 'Monthly payment by interest rate \u2014 $250,000 loan, 10 years, 2.25% effective fee',
      headers: SBA_SENS_HEADERS,
      cols: SBA_SENS_COLS,
      rows: [
        { label: 'Rate 9%', inputs: { loanAmount: 250000, annualRate: 9, termYears: 10, guaranteeFee: 3 } },
        { label: 'Rate 10.5% (this scenario)', inputs: { loanAmount: 250000, annualRate: 10.5, termYears: 10, guaranteeFee: 3 } },
        { label: 'Rate 12%', inputs: { loanAmount: 250000, annualRate: 12, termYears: 10, guaranteeFee: 3 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return sbaSections(this, I, R, D, C, sens); },
    toc: function () { return sbaToc(this); },
    faqs: function (I, R, D) {
      var fee = cardValue(R, 'SBA Guarantee Fee');
      return [
        { q: 'How is the ' + fee + ' guaranty fee worked out?',
          a: 'Under the FY2027 schedule, a loan between $150,001 and $700,000 pays 3% of the guaranteed portion. The guaranteed portion is 75% of the ' + fmt(I.loanAmount) + ' loan, or ' + fmt(D.guaranteed) + ', and 3% of that is ' + fee + '. The calculator applies the FY2026–FY2027 SBA 7(a) guaranty fee schedule directly to the SBA-guaranteed portion of the loan (85% up to $150,000; 75% above $150,000) and displays the upfront fee separately from the amortized monthly payment.' },
        { q: 'Is the guaranty fee added to the monthly payment?',
          a: 'No. The ' + fee + ' is a separate one-time fee, usually paid at closing, and the ' + R.hero + ' monthly payment is principal and interest on the ' + fmt(I.loanAmount) + ' alone. The fee is not financed into the loan and not amortised, so it does not raise the payment \u2014 but it does raise the total cost to ' + cardValue(R, 'Total Loan Cost') + '.' },
        { q: 'Why is the rate 10.5%?',
          a: '10.5% is the calculator\u2019s default SBA 7(a) rate \u2014 a typical rate for a small business loan of this size. Your actual rate depends on the lender, your credit, and the prime rate at the time. The sensitivity table shows what the payment would be at 9% and 12%.' },
      ];
    },
  },

  /* ---------------- SBA 7(a): $500K ---------------- */
  {
    file: 'sba-7a-loan-payment-500k.html',
    slug: 'sba-7a-500k',
    relLabel: 'SBA 7(a) loan payment — half-million loan',
    parent: 'sba-loan-calculator',
    parentTitle: 'SBA 7(a) Business Loan Calculator',
    tierRate: '3',
    inputs: { loanAmount: 500000, annualRate: 10.5, termYears: 10, guaranteeFee: 3 },
    constants: [2, 2.25, 3, 3.5, 3.75, 75, 85, 0.25, 150000, 150001, 700000, 2025, 2026, 2027, 500],  /* 500 = $500k in seoTitle; 2.25 = effective fee rate stated in copy; 150000 = $150k guaranteed-portion threshold stated in copy */
    title: function () { return '$500K SBA 7(a) Loan Payment: $6,747/mo + $11,250 FY2027 Fee'; },
    seoTitle: '$500k SBA 7(a) Loan Payment — $6,747/mo & Fee | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return fmt(I.loanAmount) + ' SBA 7(a) loan over ' + I.termYears + ' years at ' + I.annualRate + '% costs ' + R.hero + '/month, plus an ' + cardValue(R, 'SBA Guarantee Fee') + ' FY2027 guaranty fee (3% of 75%).'; },
    quickAnswer: function (I, R, D) {
      return 'A ' + fmt(I.loanAmount) + ' SBA 7(a) loan over ' + I.termYears + ' years at ' + I.annualRate + '% costs ' + R.hero + ' a month in principal and interest. Total interest is ' + cardValue(R, 'Total Interest') + ', and the FY2027 guaranty fee (SBA Notice 5000-881797) is ' + cardValue(R, 'SBA Guarantee Fee') + ' \u2014 3% of the ' + fmt(D.guaranteed) + ' guaranteed portion. The fee is a separate line item, not financed, so the payment excludes it.';
    },
    guideTitle: function () { return 'The Complete Guide to an SBA 7(a) Loan Payment on $500,000'; },
    s1intro: 'A $500,000 SBA 7(a) loan is the most common size for buying a business or funding a major expansion, and it is the calculator\u2019s default loan. At this size the loan sits in the middle FY2027 fee tier, so the guaranty fee is 3% of the guaranteed portion \u2014 and the 10-year term is the standard working-capital term, which is why the payment, the interest, and the fee on this page are the numbers most borrowers will recognise.',
    s3html: function (I, R, D) {
      var totalInterest = cardValue(R, 'Total Interest');
      var fee = cardValue(R, 'SBA Guarantee Fee');
      var totalCost = cardValue(R, 'Total Loan Cost');
      return pt('Borrow ' + fmt(I.loanAmount) + ' for ' + I.termYears + ' years at ' + I.annualRate + '% and the monthly principal and interest payment is ' + R.hero + '. Over ' + D.payments + ' payments you pay ' + fmt(I.loanAmount + parseInt(totalInterest.replace(/[^0-9]/g, ''), 10)) + ' of principal and interest \u2014 ' + totalInterest + ' of interest on top of the ' + fmt(I.loanAmount) + ' borrowed. The FY2027 guaranty fee (SBA Notice 5000-881797) adds ' + fee + ', so the total cost on top of the amount borrowed is ' + totalCost + '.')
        + pt('The fee math: the guaranteed portion is 75% of ' + fmt(I.loanAmount) + ', or ' + fmt(D.guaranteed) + ', and the 3% tier on that portion is ' + fee + '. Because the fee is not financed, the ' + R.hero + ' payment never includes it \u2014 it is due as a separate one-time charge, usually at closing.');
    },
    s4intro: 'The term is the lever: stretching the loan cuts the payment but adds years of interest. The table below holds the loan, rate, and fee fixed and moves only the term:',
    s4outro: 'A 7-year term raises the payment but saves a large amount of interest; a 25-year term cuts the payment by roughly a third but more than doubles the total interest. The guaranty fee does not move with the term \u2014 it is set by the loan size and the FY2027 tier, so it stays at $11,250 in every row. The term choice is a trade between monthly cash flow and total cost.',
    sensitivity: {
      caption: 'Monthly payment by loan term \u2014 $500,000 loan, 10.5%, 2.25% effective fee',
      headers: SBA_SENS_HEADERS,
      cols: SBA_SENS_COLS,
      rows: [
        { label: 'Term 7 years', inputs: { loanAmount: 500000, annualRate: 10.5, termYears: 7, guaranteeFee: 3 } },
        { label: 'Term 10 years (this scenario)', inputs: { loanAmount: 500000, annualRate: 10.5, termYears: 10, guaranteeFee: 3 } },
        { label: 'Term 15 years', inputs: { loanAmount: 500000, annualRate: 10.5, termYears: 15, guaranteeFee: 3 } },
        { label: 'Term 25 years', inputs: { loanAmount: 500000, annualRate: 10.5, termYears: 25, guaranteeFee: 3 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return sbaSections(this, I, R, D, C, sens); },
    toc: function () { return sbaToc(this); },
    faqs: function (I, R, D, C, sens) {
      var fee = cardValue(R, 'SBA Guarantee Fee');
      var totalInterest = cardValue(R, 'Total Interest');
      var totalPaid = fmt(I.loanAmount + parseInt(totalInterest.replace(/[^0-9]/g, ''), 10));
      var row25 = sens[3].result;
      return [
        { q: 'How is the ' + fee + ' guaranty fee worked out?',
          a: 'Under the FY2027 schedule, a loan between $150,001 and $700,000 pays 3% of the guaranteed portion. The guaranteed portion is 75% of the ' + fmt(I.loanAmount) + ' loan, or ' + fmt(D.guaranteed) + ', and 3% of that is ' + fee + '. The calculator applies the FY2026–FY2027 SBA 7(a) guaranty fee schedule directly to the SBA-guaranteed portion of the loan (85% up to $150,000; 75% above $150,000) and displays the upfront fee separately from the amortized monthly payment.' },
        { q: 'What does a ' + fmt(I.loanAmount) + ' SBA loan cost in total?',
          a: 'Principal and interest over ' + I.termYears + ' years total ' + totalPaid + ' \u2014 ' + fmt(I.loanAmount) + ' of principal plus ' + totalInterest + ' of interest \u2014 and the ' + fee + ' guaranty fee brings the total cost on top of the amount borrowed to ' + cardValue(R, 'Total Loan Cost') + '. The monthly payment is ' + R.hero + '.' },
        { q: 'How long would a ' + fmt(I.loanAmount) + ' SBA loan take to repay?',
          a: I.termYears + ' years at ' + R.hero + ' a month, with the balance falling to $0 in year ' + I.termYears + '. A 25-year term would cut the payment to ' + row25.hero + ' a month but add far more interest \u2014 the sensitivity table shows the 7, 15, and 25-year payments.' },
      ];
    },
  },

  /* ---------------- SBA 7(a): $1M ---------------- */
  {
    file: 'sba-7a-loan-payment-1m.html',
    slug: 'sba-7a-1m',
    relLabel: 'SBA 7(a) loan payment — million-dollar loan',
    parent: 'sba-loan-calculator',
    parentTitle: 'SBA 7(a) Business Loan Calculator',
    tierRate: '3.5',
    inputs: { loanAmount: 1000000, annualRate: 10.5, termYears: 25, guaranteeFee: 3.5 },
    constants: [2, 2.625, 3, 3.5, 3.75, 75, 85, 0.25, 150000, 2025, 2026, 2027],  /* 2.625 = effective fee rate stated in copy; 150000 = $150k guaranteed-portion threshold stated in copy */
    title: function () { return '$1M SBA 7(a) Loan (25-Yr): $9,442/mo + $26,250 FY2027 Fee'; },
    seoTitle: '$1M SBA 7(a) Loan (25-Yr) — $9,442/mo & Fee | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return fmt(I.loanAmount) + ' SBA 7(a) loan over ' + I.termYears + ' years at ' + I.annualRate + '% costs ' + R.hero + '/month, plus a ' + cardValue(R, 'SBA Guarantee Fee') + ' FY2027 guaranty fee (3.5% of 75%).'; },
    quickAnswer: function (I, R, D) {
      return 'A ' + fmt(I.loanAmount) + ' SBA 7(a) loan over ' + I.termYears + ' years at ' + I.annualRate + '% costs ' + R.hero + ' a month in principal and interest. Total interest is ' + cardValue(R, 'Total Interest') + ', and the FY2027 guaranty fee (SBA Notice 5000-881797) is ' + cardValue(R, 'SBA Guarantee Fee') + ' \u2014 3.5% of the ' + fmt(D.guaranteed) + ' guaranteed portion. The fee is a separate line item, not financed, so the payment excludes it.';
    },
    guideTitle: function () { return 'The Complete Guide to an SBA 7(a) Loan Payment on $1,000,000'; },
    s1intro: 'A $1,000,000 SBA 7(a) loan is usually for commercial real estate or a substantial business acquisition, which is why the term here is 25 years \u2014 the longest the program allows, and the term the SBA reserves for real-estate-backed loans. At this size the loan crosses into the top FY2027 fee tier, so the guaranty fee is 3.5% of the guaranteed portion, and the 25-year term is what keeps the payment under five figures a month.',
    s3html: function (I, R, D) {
      var totalInterest = cardValue(R, 'Total Interest');
      var fee = cardValue(R, 'SBA Guarantee Fee');
      var totalCost = cardValue(R, 'Total Loan Cost');
      return pt('Borrow ' + fmt(I.loanAmount) + ' for ' + I.termYears + ' years at ' + I.annualRate + '% and the monthly principal and interest payment is ' + R.hero + '. Over ' + D.payments + ' payments you pay ' + fmt(I.loanAmount + parseInt(totalInterest.replace(/[^0-9]/g, ''), 10)) + ' of principal and interest \u2014 ' + totalInterest + ' of interest on top of the ' + fmt(I.loanAmount) + ' borrowed. The FY2027 guaranty fee (SBA Notice 5000-881797) adds ' + fee + ', so the total cost on top of the amount borrowed is ' + totalCost + '.')
        + pt('The fee math: the guaranteed portion is 75% of ' + fmt(I.loanAmount) + ', or ' + fmt(D.guaranteed) + ', and the 3.5% tier on that portion is ' + fee + '. Because the fee is not financed, the ' + R.hero + ' payment never includes it \u2014 it is due as a separate one-time charge, usually at closing. Note the 25-year term is only available when the loan is for real estate; a working-capital loan of this size would be capped at 10 years.');
    },
    s4intro: 'The interest rate is the lever: on a loan this size every point of rate moves the payment by hundreds of dollars a month. The table below holds the loan, term, and fee fixed and moves only the rate:',
    s4outro: function (I, R, D, C, sens) { return 'At 9% the payment is ' + sens[0].result.hero + '; at 12% it is ' + sens[2].result.hero + '. The guaranty fee does not move with the rate \u2014 it is set by the loan size and the FY2027 tier, so it stays at $26,250 in every row. On a million-dollar loan, rate shopping is worth more than any other single decision.'; },
    sensitivity: {
      caption: 'Monthly payment by interest rate \u2014 $1,000,000 loan, 25 years, 2.625% effective fee',
      headers: SBA_SENS_HEADERS,
      cols: SBA_SENS_COLS,
      rows: [
        { label: 'Rate 9%', inputs: { loanAmount: 1000000, annualRate: 9, termYears: 25, guaranteeFee: 3.5 } },
        { label: 'Rate 10.5% (this scenario)', inputs: { loanAmount: 1000000, annualRate: 10.5, termYears: 25, guaranteeFee: 3.5 } },
        { label: 'Rate 12%', inputs: { loanAmount: 1000000, annualRate: 12, termYears: 25, guaranteeFee: 3.5 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return sbaSections(this, I, R, D, C, sens); },
    toc: function () { return sbaToc(this); },
    faqs: function (I, R, D, C) {
      var fee = cardValue(R, 'SBA Guarantee Fee');
      var totalInterest = cardValue(R, 'Total Interest');
      var totalPaid = fmt(I.loanAmount + parseInt(totalInterest.replace(/[^0-9]/g, ''), 10));
      var tenYear = C.compute({ loanAmount: 1000000, annualRate: 10.5, termYears: 10, guaranteeFee: 3.5 });
      return [
        { q: 'How is the ' + fee + ' guaranty fee worked out?',
          a: 'Under the FY2027 schedule, a ' + fmt(I.loanAmount) + ' loan pays 3.5% of the guaranteed portion up to $1,000,000. The guaranteed portion is 75% of the loan, or ' + fmt(D.guaranteed) + ', and 3.5% of that is ' + fee + '. The calculator applies the FY2026–FY2027 SBA 7(a) guaranty fee schedule directly to the SBA-guaranteed portion of the loan (85% up to $150,000; 75% above $150,000) and displays the upfront fee separately from the amortized monthly payment.' },
        { q: 'Why is the term 25 years on a ' + fmt(I.loanAmount) + ' loan?',
          a: 'SBA 7(a) allows up to 25 years when the loan is for real estate, and a 25-year term keeps the payment at ' + R.hero + ' a month. On a 10-year term the same loan would cost ' + tenYear.hero + ' a month \u2014 the shorter term saves interest but demands far more cash flow every month.' },
        { q: 'What does a ' + fmt(I.loanAmount) + ' SBA loan cost in total?',
          a: 'Principal and interest over ' + I.termYears + ' years total ' + totalPaid + ' \u2014 ' + fmt(I.loanAmount) + ' of principal plus ' + totalInterest + ' of interest \u2014 and the ' + fee + ' guaranty fee brings the total cost on top of the amount borrowed to ' + cardValue(R, 'Total Loan Cost') + '. The monthly payment is ' + R.hero + '.' },
      ];
    },
  },

  /* ---------------- SBA 7(a): 2026 Guaranty Fee Schedule ---------------- */
  {
    file: 'sba-7a-2026-guaranty-fee-schedule.html',
    slug: 'sba-7a-2026-guaranty-fee-schedule',
    relLabel: 'SBA 7(a) guaranty fee schedule',
    parent: 'sba-loan-calculator',
    parentTitle: 'SBA 7(a) Business Loan Calculator',
    tierRate: '3',
    inputs: { loanAmount: 500000, annualRate: 10.5, termYears: 10, guaranteeFee: 3 },
    constants: [0, 2, 2.25, 3, 3.5, 3.75, 0.25, 0.55, 75, 85, 150000, 150001, 700000, 700001, 1000000, 5000000, 950000, 12, 2025, 2026, 2027],  /* 2.25 = effective fee rate stated in copy */
    title: function () { return 'SBA 7(a) FY2027 Guaranty Fee Schedule'; },
    seoTitle: 'SBA 7(a) Guaranty Fee Schedule (FY2027 Tiers) | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'Official FY2027 SBA 7(a) guaranty fee tiers (2% to 3.75% of the guaranteed portion per SBA Notice 5000-881797) with a worked ' + fmt(I.loanAmount) + ' loan example.'; },
    quickAnswer: function (I, R, D) {
      return 'Under the FY2027 SBA 7(a) fee schedule, a ' + fmt(I.loanAmount) + ' loan over ' + I.termYears + ' years at ' + I.annualRate + '% costs ' + R.hero + ' a month, and the guaranty fee is ' + cardValue(R, 'SBA Guarantee Fee') + ' \u2014 3% of the ' + fmt(D.guaranteed) + ' guaranteed portion. Loans up to $150,000 pay 2%, larger loans pay 3% to 3.75%, and the fee is never financed into the loan.';
    },
    guideTitle: function () { return 'The Complete Guide to the SBA 7(a) 2026 Guaranty Fee Schedule'; },
    s1intro: '',
    s3html: function (I, R, D) {
      var totalInterest = cardValue(R, 'Total Interest');
      var fee = cardValue(R, 'SBA Guarantee Fee');
      var totalCost = cardValue(R, 'Total Loan Cost');
      return pt('Take a ' + fmt(I.loanAmount) + ' loan over ' + I.termYears + ' years at ' + I.annualRate + '%. The monthly principal and interest payment is ' + R.hero + ', total interest is ' + totalInterest + ', and the total cost on top of the amount borrowed is ' + totalCost + '. The guaranty fee inside that total is ' + fee + ' \u2014 and here is exactly how it is worked out.')
        + pt('The loan is over $150,000, so the guaranteed portion is 75% of ' + fmt(I.loanAmount) + ', or ' + fmt(D.guaranteed) + '. The loan is between $150,001 and $700,000, so the tier is 3%, and 3% of ' + fmt(D.guaranteed) + ' is ' + fee + '. The calculator applies the FY2026–FY2027 SBA 7(a) guaranty fee schedule directly to the SBA-guaranteed portion of the loan (85% up to $150,000; 75% above $150,000) and displays the upfront fee separately from the amortized monthly payment. The fee is a separate one-time charge, not financed and not amortised, so the ' + R.hero + ' payment never includes it.');
    },
    s4intro: 'The fee is set by the loan size, so the table below holds the rate, term, and tier logic fixed and moves only the loan amount \u2014 each row uses that size\u2019s correct FY2027 tier and effective rate:',
    s4outro: 'The fee grows with the loan but not in proportion: a $100,000 loan pays $1,700, a $250,000 loan pays $5,625, a $500,000 loan pays $11,250, and a $1,000,000 loan pays $26,250. The jump at $1,000,000 is the 3.5% tier taking over from the 3% tier. Above $1,000,000 the fee is 3.5% of the guaranteed portion up to $1,000,000 plus 3.75% of the guaranteed portion over $1,000,000.',
    sensitivity: {
      caption: 'Guaranty fee by loan size \u2014 10.5%, 10 years, each row at its FY2027 tier',
      headers: SBA_SENS_HEADERS,
      cols: SBA_SENS_COLS,
      rows: [
        { label: 'Loan $100,000 \u2014 2% tier', inputs: { loanAmount: 100000, annualRate: 10.5, termYears: 10, guaranteeFee: 2 } },
        { label: 'Loan $250,000 \u2014 3% tier', inputs: { loanAmount: 250000, annualRate: 10.5, termYears: 10, guaranteeFee: 3 } },
        { label: 'Loan $500,000 \u2014 3% tier (worked example)', inputs: { loanAmount: 500000, annualRate: 10.5, termYears: 10, guaranteeFee: 3 } },
        { label: 'Loan $1,000,000 \u2014 3.5% tier', inputs: { loanAmount: 1000000, annualRate: 10.5, termYears: 10, guaranteeFee: 3.5 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return sbaFeeSections(this, I, R, D, C, sens); },
    toc: function () { return sbaFeeToc(this); },
    faqs: function (I, R, D) {
      return [
        { q: 'What changed in the FY2027 SBA guaranty fee schedule?',
          a: 'The FY2027 schedule, effective October 1, 2026 through September 30, 2027 under SBA Information Notice 5000-881797, charges 2% of the guaranteed portion on loans up to $150,000, 3% on loans from $150,001 to $700,000, and 3.5% up to $1,000,000 plus 3.75% above $1,000,000. Short-term loans of 12 months or less pay 0.25%.' },
        { q: 'What is the guaranteed portion?',
          a: 'It is the share of the loan the SBA guarantees the lender: 85% for loans up to $150,000 and 75% for larger loans. The fee is charged on that portion only, not on the full loan \u2014 so a 3% tier on a ' + fmt(I.loanAmount) + ' loan is 3% of ' + fmt(D.guaranteed) + ', or ' + cardValue(R, 'SBA Guarantee Fee') + '.' },
        { q: 'Is the guaranty fee financed into the loan?',
          a: 'No \u2014 not in this calculator. The fee is a separate one-time charge, usually paid at closing. The monthly payment covers principal and interest on the loan amount alone; the fee appears as its own line in the total cost. Some lenders describe the fee differently in their own paperwork, so always confirm with your lender whether it is due at closing or added to the amount financed.' },
      ];
    },
  },
);

SCENARIOS.push(
  /* ---------------- Coast FIRE: Age 30 ---------------- */
  {
    file: 'coast-fire-at-age-30.html',
    slug: 'coast-fire-30',
    relLabel: 'Coast FIRE at thirty',
    parent: 'coast-fire-calculator',
    parentTitle: 'Coast FIRE Calculator',
    inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 },
    constants: [25, 4, 6, 7, 2026, 1.625],  /* 1.625 = $1.625M in title() */
    title: function () { return 'Coast FIRE at Age 30: $161,488 Target ($1.625M by 60)'; },
    seoTitle: 'Coast FIRE at Age 30 — $161,488 Target Example | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'Find your Coast FIRE number at 30 \u2014 ' + R.hero + ' invested today grows to your ' + cardValue(R, 'Target FIRE Number') + ' target by 60.'; },
    quickAnswer: function (I, R, D) {
      return 'At 30, with ' + fmt(I.currentInvested) + ' invested and ' + fmt(I.annualSpending) + ' of annual spending, your FIRE number is ' + cardValue(R, 'Target FIRE Number') + ' \u2014 25 times spending at a 4% withdrawal rate. The Coast FIRE number is ' + R.hero + ': invested today at ' + I.annualReturn + '%, it grows to the target by age ' + I.retirementAge + ' with no new contributions. You are ' + fmt(Math.abs(parseInt(cardValue(R, 'Gap to Coast FIRE').replace(/[^0-9]/g, ''), 10))) + ' short of coasting.';
    },
    guideTitle: function () { return 'The Complete Guide to Coast FIRE at Age 30'; },
    s1intro: 'At 30, time is the biggest asset in the plan. Thirty years of compounding at 8% turns every dollar invested today into about $10.06 by age 60 \u2014 so the Coast FIRE number is far smaller than the FIRE number itself. The trade is patience: the money has to sit untouched for three decades, through every market fall, to do that work.',
    s3html: function (I, R, D) {
      var target = cardValue(R, 'Target FIRE Number');
      var gap = (R.cards || [])[2] ? (R.cards || [])[2].value : '';
      return pt('You have ' + fmt(I.currentInvested) + ' invested and need ' + R.hero + ' to coast \u2014 a gap of ' + fmt(Math.abs(parseInt(gap.replace(/[^0-9]/g, ''), 10))) + '. Your target is ' + target + ', which is 25 times your ' + fmt(I.annualSpending) + ' of annual spending at a 4% withdrawal rate. The Coast FIRE number is what that target is worth today: ' + target + ' discounted at 8% over ' + D.years + ' years is ' + R.hero + '.')
        + pt('The gap is closable in a way the full target is not. ' + fmt(Math.abs(parseInt(gap.replace(/[^0-9]/g, ''), 10))) + ' is roughly a year of serious saving for many households \u2014 and once it is closed, the plan runs on autopilot. Your ' + fmt(I.currentInvested) + ' grows to ' + fmt(D.atRetirement) + ' by age ' + I.retirementAge + ' on its own, without another dollar contributed.');
    },
    s4intro: 'The return assumption is the lever: the Coast FIRE number is very sensitive to it, because 30 years of compounding magnifies small differences. The table below holds age, savings, spending, and withdrawal rate fixed and moves only the return:',
    s4outro: function (I, R, D, C, sens) {
      return 'At 6% the number is ' + sens[0].result.hero + ' and at 9% it is ' + sens[3].result.hero + '. That spread is the whole argument for planning conservatively: assume 6% and the plan survives a bad decade; assume 8% and get 6%, and the plan fails. Test your own number at two or three rates before deciding you are coasting.';
    },
    sensitivity: {
      caption: 'Coast FIRE number by expected return \u2014 age 30, $120,000 invested, $65,000 spending',
      headers: COAST_SENS_HEADERS,
      cols: COAST_SENS_COLS,
      rows: [
        { label: 'Return 6%', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 65000, annualReturn: 6, withdrawalRate: 4 } },
        { label: 'Return 7%', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 65000, annualReturn: 7, withdrawalRate: 4 } },
        { label: 'Return 8% (this scenario)', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 } },
        { label: 'Return 9%', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 65000, annualReturn: 9, withdrawalRate: 4 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return coastSections(this, I, R, D, C, sens); },
    toc: function () { return coastToc(this); },
    faqs: function (I, R, D, C, sens) {
      return [
        { q: 'What does a Coast FIRE number of ' + R.hero + ' mean?',
          a: 'It means ' + R.hero + ' invested today, growing at ' + I.annualReturn + '% with no new contributions, reaches your ' + cardValue(R, 'Target FIRE Number') + ' FIRE number by age ' + I.retirementAge + '. Once you hold that amount, retirement saving becomes optional \u2014 compounding finishes the job over the next ' + D.years + ' years.' },
        { q: 'Why is the gap ' + (R.cards[2] ? R.cards[2].value : '') + '?',
          a: 'You have ' + fmt(I.currentInvested) + ' invested and need ' + R.hero + ' to coast, so the gap is ' + (R.cards[2] ? R.cards[2].value : '') + '. Closing it once \u2014 a lump sum, or a year or two of contributions \u2014 puts the plan on autopilot. The gap shrinks every year the portfolio grows and every year closer to ' + I.retirementAge + '.' },
        { q: 'What if returns are 6% instead of 8%?',
          a: 'The Coast FIRE number rises sharply, because ' + D.years + ' years of compounding at 6% does far less work than at 8%. The sensitivity table shows the number at 6%, 7%, 8%, and 9% \u2014 at 6% it is ' + sens[0].result.hero + '.' },
      ];
    },
  },

  /* ---------------- Coast FIRE: Age 35 ---------------- */
  {
    file: 'coast-fire-at-age-35.html',
    slug: 'coast-fire-35',
    relLabel: 'Coast FIRE at thirty-five',
    parent: 'coast-fire-calculator',
    parentTitle: 'Coast FIRE Calculator',
    inputs: { currentAge: 35, retirementAge: 60, currentInvested: 150000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 },
    constants: [25, 4, 6, 7, 65, 2026, 1.625],  /* 1.625 = $1.625M in title() */
    title: function () { return 'Coast FIRE at Age 35: $237,279 Target ($1.625M by 60)'; },
    seoTitle: 'Coast FIRE at Age 35 — $237,279 Target Example | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'Find your Coast FIRE number at 35 \u2014 ' + R.hero + ' invested today grows to your ' + cardValue(R, 'Target FIRE Number') + ' target by 60.'; },
    quickAnswer: function (I, R, D) {
      return 'At 35, with ' + fmt(I.currentInvested) + ' invested and ' + fmt(I.annualSpending) + ' of annual spending, your FIRE number is ' + cardValue(R, 'Target FIRE Number') + ' \u2014 25 times spending at a 4% withdrawal rate. The Coast FIRE number is ' + R.hero + ': invested today at ' + I.annualReturn + '%, it grows to the target by age ' + I.retirementAge + ' with no new contributions. You are ' + fmt(Math.abs(parseInt(cardValue(R, 'Gap to Coast FIRE').replace(/[^0-9]/g, ''), 10))) + ' short of coasting.';
    },
    guideTitle: function () { return 'The Complete Guide to Coast FIRE at Age 35'; },
    s1intro: 'At 35, the compounding window is 25 years, not 30 \u2014 and five fewer years makes the Coast FIRE number much larger. The money has less time to grow, so more of it has to be there today. The good news is that 25 years is still a long runway: the same 8% return turns every dollar into about $6.85 by age 60.',
    s3html: function (I, R, D) {
      var target = cardValue(R, 'Target FIRE Number');
      var gap = (R.cards || [])[2] ? (R.cards || [])[2].value : '';
      return pt('You have ' + fmt(I.currentInvested) + ' invested and need ' + R.hero + ' to coast \u2014 a gap of ' + fmt(Math.abs(parseInt(gap.replace(/[^0-9]/g, ''), 10))) + '. Your target is ' + target + ', which is 25 times your ' + fmt(I.annualSpending) + ' of annual spending at a 4% withdrawal rate. The Coast FIRE number is what that target is worth today: ' + target + ' discounted at 8% over ' + D.years + ' years is ' + R.hero + '.')
        + pt('Five years makes a large difference. At 30 the same target needed only $161,488 to coast; at 35 it needs ' + R.hero + '. That is the cost of the five years between 30 and 35 \u2014 five years of compounding that will never happen. The gap is still closable, but it is closable only by saving, not by waiting.');
    },
    s4intro: 'The starting age is the lever: every year you wait, the Coast FIRE number climbs, because the money has one less year to compound. The table below holds savings, spending, return, and withdrawal rate fixed and moves only the starting age:',
    s4outro: function (I, R, D, C, sens) {
      return 'Starting at 30 instead of 35 would cut the number to ' + sens[0].result.hero + '; waiting until 45 raises it to ' + sens[3].result.hero + '. The cost of waiting is not linear \u2014 it compounds, just like the money. Every year of delay costs more than the year before it.';
    },
    sensitivity: {
      caption: 'Coast FIRE number by starting age \u2014 $150,000 invested, $65,000 spending, 8% return',
      headers: COAST_SENS_HEADERS,
      cols: COAST_SENS_COLS,
      rows: [
        { label: 'Age 30', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 150000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 } },
        { label: 'Age 35 (this scenario)', inputs: { currentAge: 35, retirementAge: 60, currentInvested: 150000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 } },
        { label: 'Age 40', inputs: { currentAge: 40, retirementAge: 60, currentInvested: 150000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 } },
        { label: 'Age 45', inputs: { currentAge: 45, retirementAge: 60, currentInvested: 150000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return coastSections(this, I, R, D, C, sens); },
    toc: function () { return coastToc(this); },
    faqs: function (I, R, D, C, sens) {
      var bench = R.benchmark || {};
      return [
        { q: 'Why is the Coast FIRE number higher at 35 than at 30?',
          a: 'Five fewer years of compounding. At 30 the money has 30 years to grow; at 35 it has 25, so you need ' + R.hero + ' instead of ' + sens[0].result.hero + ' to reach the same ' + cardValue(R, 'Target FIRE Number') + ' target. Every year you wait, the number climbs \u2014 the sensitivity table shows it at 30, 35, 40, and 45.' },
        { q: 'I have ' + fmt(I.currentInvested) + ' \u2014 am I coasting?',
          a: 'Not yet. You need ' + R.hero + ', so the gap is ' + (R.cards[2] ? R.cards[2].value : '') + '. But you are closer than the gap suggests: your ' + fmt(I.currentInvested) + ' grows to ' + fmt(D.atRetirement) + ' by age ' + I.retirementAge + ' on its own, and the 4% rule would pay ' + fmt(bench.monthlyIncome) + ' a month from that \u2014 short of the ' + fmt(bench.targetMonthly) + ' target, but more than halfway there.' },
        { q: 'What if I retire at 65 instead of 60?',
          a: 'Five more years of compounding lowers the Coast FIRE number substantially, because the money grows longer and the target stays the same. The calculator\u2019s retirement-age input lets you test it \u2014 change 60 to 65 and watch the number fall.' },
      ];
    },
  },

  /* ---------------- Coast FIRE: Age 40 ---------------- */
  {
    file: 'coast-fire-at-age-40.html',
    slug: 'coast-fire-40',
    relLabel: 'Coast FIRE at forty',
    parent: 'coast-fire-calculator',
    parentTitle: 'Coast FIRE Calculator',
    inputs: { currentAge: 40, retirementAge: 60, currentInvested: 250000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 },
    constants: [25, 4, 6, 7, 2026, 1.625],  /* 1.625 = $1.625M in title() */
    title: function () { return 'Coast FIRE at Age 40: $348,641 Target ($1.625M by 60)'; },
    seoTitle: 'Coast FIRE at Age 40 — $348,641 Target Example | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'Find your Coast FIRE number at 40 \u2014 ' + R.hero + ' invested today grows to your ' + cardValue(R, 'Target FIRE Number') + ' target by 60.'; },
    quickAnswer: function (I, R, D) {
      return 'At 40, with ' + fmt(I.currentInvested) + ' invested and ' + fmt(I.annualSpending) + ' of annual spending, your FIRE number is ' + cardValue(R, 'Target FIRE Number') + ' \u2014 25 times spending at a 4% withdrawal rate. The Coast FIRE number is ' + R.hero + ': invested today at ' + I.annualReturn + '%, it grows to the target by age ' + I.retirementAge + ' with no new contributions. You are ' + fmt(Math.abs(parseInt(cardValue(R, 'Gap to Coast FIRE').replace(/[^0-9]/g, ''), 10))) + ' short of coasting.';
    },
    guideTitle: function () { return 'The Complete Guide to Coast FIRE at Age 40'; },
    s1intro: 'At 40, the window is 20 years \u2014 long enough for compounding to do serious work, short enough that the Coast FIRE number is substantial. Twenty years at 8% turns every dollar into about $4.66 by age 60, so the number is far smaller than the $1,625,000 target, but far larger than it was at 30. Forty is not too late to coast; it is simply more expensive than thirty was.',
    s3html: function (I, R, D) {
      var target = cardValue(R, 'Target FIRE Number');
      var gap = (R.cards || [])[2] ? (R.cards || [])[2].value : '';
      return pt('You have ' + fmt(I.currentInvested) + ' invested and need ' + R.hero + ' to coast \u2014 a gap of ' + fmt(Math.abs(parseInt(gap.replace(/[^0-9]/g, ''), 10))) + '. Your target is ' + target + ', which is 25 times your ' + fmt(I.annualSpending) + ' of annual spending at a 4% withdrawal rate. The Coast FIRE number is what that target is worth today: ' + target + ' discounted at 8% over ' + D.years + ' years is ' + R.hero + '.')
        + pt('The gap is ' + fmt(Math.abs(parseInt(gap.replace(/[^0-9]/g, ''), 10))) + ', and closing it over the next few years still leaves compounding 20 years to work. Your ' + fmt(I.currentInvested) + ' grows to ' + fmt(D.atRetirement) + ' by age ' + I.retirementAge + ' on its own \u2014 and every dollar you add now is worth about $4.66 at retirement, so the saving you do in your forties is the most valuable saving you will ever do.');
    },
    s4intro: 'The return assumption is the lever, and it matters more the shorter the window: with 20 years instead of 30, a lower return leaves less time to recover. The table below holds age, savings, spending, and withdrawal rate fixed and moves only the return:',
    s4outro: function (I, R, D, C, sens) {
      return 'At 6% the number is ' + sens[0].result.hero + ' and at 9% it is ' + sens[3].result.hero + '. Plan at 6% to 7% if you want a margin of safety \u2014 the 8% figure is optimistic for a 20-year horizon, and the difference between assuming 8% and getting 6% is the difference between coasting and working five more years.';
    },
    sensitivity: {
      caption: 'Coast FIRE number by expected return \u2014 age 40, $250,000 invested, $65,000 spending',
      headers: COAST_SENS_HEADERS,
      cols: COAST_SENS_COLS,
      rows: [
        { label: 'Return 6%', inputs: { currentAge: 40, retirementAge: 60, currentInvested: 250000, annualSpending: 65000, annualReturn: 6, withdrawalRate: 4 } },
        { label: 'Return 7%', inputs: { currentAge: 40, retirementAge: 60, currentInvested: 250000, annualSpending: 65000, annualReturn: 7, withdrawalRate: 4 } },
        { label: 'Return 8% (this scenario)', inputs: { currentAge: 40, retirementAge: 60, currentInvested: 250000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 } },
        { label: 'Return 9%', inputs: { currentAge: 40, retirementAge: 60, currentInvested: 250000, annualSpending: 65000, annualReturn: 9, withdrawalRate: 4 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return coastSections(this, I, R, D, C, sens); },
    toc: function () { return coastToc(this); },
    faqs: function (I, R, D, C, sens) {
      var bench = R.benchmark || {};
      return [
        { q: 'Is 40 too late to coast?',
          a: 'No \u2014 but the number is bigger. With ' + D.years + ' years to ' + I.retirementAge + ', you need ' + R.hero + ' invested today to reach ' + cardValue(R, 'Target FIRE Number') + ', and you already have ' + fmt(I.currentInvested) + ' of it. The gap is ' + (R.cards[2] ? R.cards[2].value : '') + ', and closing it over the next few years still leaves compounding ' + D.years + ' years to work.' },
        { q: 'How does the Coast FIRE number change with the return?',
          a: 'Sharply. At 8% the number is ' + R.hero + '; the sensitivity table shows it at 6%, 7%, 8%, and 9%. A lower assumed return raises the number a lot, because ' + D.years + ' years of compounding is where the return assumption does its work \u2014 plan at 6% to 7% if you want a margin of safety.' },
        { q: 'What monthly income does coasting give me at 60?',
          a: 'If your ' + fmt(I.currentInvested) + ' grows untouched at ' + I.annualReturn + '% to age ' + I.retirementAge + ', it reaches ' + fmt(D.atRetirement) + ', and the 4% rule pays ' + fmt(bench.monthlyIncome) + ' a month from that. That is short of the ' + fmt(bench.targetMonthly) + ' a month your ' + fmt(I.annualSpending) + ' of spending needs \u2014 which is exactly why the Coast FIRE number is ' + R.hero + ', not ' + fmt(I.currentInvested) + '.' },
      ];
    },
  },

  /* ---------------- Coast FIRE: $1M Target ---------------- */
  {
    file: 'coast-fire-1-million-target.html',
    slug: 'coast-fire-1-million-target',
    relLabel: 'Coast FIRE for a million-dollar target',
    parent: 'coast-fire-calculator',
    parentTitle: 'Coast FIRE Calculator',
    inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 40000, annualReturn: 8, withdrawalRate: 4 },
    constants: [25, 4, 6, 7, 1000, 25000, 2026, 1],  /* 1 = $1 Million in title() */
    title: function () { return 'Coast FIRE $1 Million Target: $99,377 at Age 30 (by 60)'; },
    seoTitle: 'Coast FIRE $1M Target — Number & Age Breakdown | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'Reach a $1,000,000 FIRE number by 60 \u2014 ' + R.hero + ' invested today at 30 is already enough to coast.'; },
    quickAnswer: function (I, R, D) {
      return 'At 30, with ' + fmt(I.currentInvested) + ' invested and ' + fmt(I.annualSpending) + ' of annual spending, your FIRE number is ' + cardValue(R, 'Target FIRE Number') + ' \u2014 25 times spending at a 4% withdrawal rate. The Coast FIRE number is ' + R.hero + ': invested today at ' + I.annualReturn + '%, it grows to the target by age ' + I.retirementAge + ' with no new contributions. You are already coasting, with ' + fmt(parseInt(cardValue(R, 'Surplus \u2014 Already Coasting').replace(/[^0-9]/g, ''), 10)) + ' to spare.';
    },
    guideTitle: function () { return 'The Complete Guide to Coast FIRE with a $1,000,000 Target'; },
    s1intro: 'A $1,000,000 target is the Coast FIRE number for $40,000 of annual spending \u2014 the 4% rule in reverse. It is the target for a lean retirement, or for a retirement where Social Security covers part of the spending and the portfolio covers the rest. At 30, with $120,000 already invested, the math is unusually kind: the Coast FIRE number is smaller than what you already have.',
    s3html: function (I, R, D) {
      var target = cardValue(R, 'Target FIRE Number');
      var surplus = (R.cards || [])[2] ? (R.cards || [])[2].value : '';
      return pt('Your target is ' + target + ', which is 25 times your ' + fmt(I.annualSpending) + ' of annual spending at a 4% withdrawal rate. The Coast FIRE number is ' + R.hero + ' \u2014 ' + target + ' discounted at 8% over ' + D.years + ' years. You already have ' + fmt(I.currentInvested) + ', which is ' + fmt(parseInt(surplus.replace(/[^0-9]/g, ''), 10)) + ' more than the Coast FIRE number, so you are already coasting.')
        + pt('Already coasting does not mean already retired. It means the retirement plan is funded and the saving is optional: your ' + fmt(I.currentInvested) + ' grows to ' + fmt(D.atRetirement) + ' by age ' + I.retirementAge + ' without another dollar contributed. The money you earn from here can go to the present \u2014 a home, a family, a business \u2014 instead of to a retirement account.');
    },
    s4intro: 'Spending is the lever: the target is 25 times annual spending, so every dollar of spending moves the target by $25. The table below holds age, savings, return, and withdrawal rate fixed and moves only the spending:',
    s4outro: function (I, R, D, C, sens) {
      return 'At ' + fmt(30000) + ' of spending the number is ' + sens[0].result.hero + '; at ' + fmt(65000) + ' it is ' + sens[3].result.hero + '. Spending is the one lever you control completely \u2014 and it moves both the target and the Coast FIRE number at once, which is why living on less is the fastest route to coasting.';
    },
    sensitivity: {
      caption: 'Coast FIRE number by annual spending \u2014 age 30, $120,000 invested, 8% return',
      headers: COAST_SENS_HEADERS,
      cols: COAST_SENS_COLS,
      rows: [
        { label: 'Spending $30,000/yr', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 30000, annualReturn: 8, withdrawalRate: 4 } },
        { label: 'Spending $40,000/yr (this scenario)', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 40000, annualReturn: 8, withdrawalRate: 4 } },
        { label: 'Spending $50,000/yr', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 50000, annualReturn: 8, withdrawalRate: 4 } },
        { label: 'Spending $65,000/yr', inputs: { currentAge: 30, retirementAge: 60, currentInvested: 120000, annualSpending: 65000, annualReturn: 8, withdrawalRate: 4 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return coastSections(this, I, R, D, C, sens); },
    toc: function () { return coastToc(this); },
    faqs: function (I, R, D, C, sens) {
      var bench = R.benchmark || {};
      return [
        { q: 'Why is the target $1,000,000 and not $1,625,000?',
          a: 'The target is 25 times annual spending at a 4% withdrawal rate. At ' + fmt(I.annualSpending) + ' of spending, 25 times is ' + cardValue(R, 'Target FIRE Number') + '. The same saver spending $65,000 needs $1,625,000 \u2014 the target follows spending, not income.' },
        { q: 'Am I really already coasting?',
          a: 'Yes, on these inputs: you need ' + R.hero + ' invested today to reach ' + cardValue(R, 'Target FIRE Number') + ' by ' + I.retirementAge + ' at ' + I.annualReturn + '%, and you already have ' + fmt(I.currentInvested) + ' \u2014 a surplus of ' + (R.cards[2] ? R.cards[2].value : '') + '. Your money grows to ' + fmt(D.atRetirement) + ' by ' + I.retirementAge + ' without another dollar contributed, which the 4% rule turns into ' + fmt(bench.monthlyIncome) + ' a month against a ' + fmt(bench.targetMonthly) + ' target.' },
        { q: 'What if my spending is higher than ' + fmt(I.annualSpending) + '?',
          a: 'The target rises $25,000 for every $1,000 of annual spending, so $50,000 of spending needs a $1,250,000 target and a higher Coast FIRE number. The sensitivity table shows the number at $30,000, $40,000, $50,000, and $65,000 of spending.' },
      ];
    },
  },

  /* ---------------- SWP: $500K Portfolio ---------------- */
  {
    file: 'swp-calculator-500k-portfolio.html',
    slug: 'swp-500k-portfolio',
    relLabel: 'SWP — half-million portfolio',
    parent: 'swp-calculator',
    parentTitle: 'SWP (Systematic Withdrawal Plan) Calculator',
    inputs: { startingPortfolio: 500000, monthlyWithdrawal: 2500, annualReturn: 7, durationYears: 25 },
    constants: [4, 6, 7, 8.4, 42000, 2026, 500],  /* 500 = $500k in seoTitle */
    title: function () { return '$500K Portfolio SWP: $2,500/mo for 25 Years ($837,530 Left)'; },
    seoTitle: '$500k Portfolio SWP Example — $2,500/mo Plan | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'See how a ' + fmt(I.startingPortfolio) + ' portfolio holds up withdrawing ' + fmt(I.monthlyWithdrawal) + ' a month \u2014 ' + R.hero + ' left after ' + I.durationYears + ' years.'; },
    quickAnswer: function (I, R, D) {
      return 'Withdrawing ' + fmt(I.monthlyWithdrawal) + ' a month from a ' + fmt(I.startingPortfolio) + ' portfolio at ' + I.annualReturn + '% return leaves ' + R.hero + ' after ' + I.durationYears + ' years. You take out ' + cardValue(R, 'Total Withdrawn') + ' in total \u2014 a ' + cardValue(R, 'Withdrawal Rate') + ' annual withdrawal rate \u2014 and growth still outpaces the withdrawals, so the balance ends higher than where it started.';
    },
    guideTitle: function () { return 'The Complete Guide to an SWP on a $500,000 Portfolio'; },
    s1intro: 'A $500,000 portfolio withdrawing $2,500 a month is a 6.0% withdrawal rate \u2014 above the classic 4% safe level, but below the 7% return. That ordering is everything: because the return beats the withdrawal rate, the balance grows even while you take money out. The risk is not the average year but the bad decade, when returns fall below the withdrawal rate and the balance starts to shrink.',
    s3html: function (I, R, D) {
      return pt('You take ' + fmt(I.monthlyWithdrawal) + ' a month for ' + I.durationYears + ' years \u2014 ' + cardValue(R, 'Total Withdrawn') + ' in total \u2014 and the balance ends at ' + R.hero + ', more than the ' + fmt(I.startingPortfolio) + ' you started with. The first year sets the pattern: the portfolio earns about ' + fmt(D.firstYearGrowth) + ' and pays out ' + fmt(D.withdrawnYr) + ', so the balance rises. That surplus compounds year after year, which is why the ending balance is higher than the starting one despite ' + cardValue(R, 'Total Withdrawn') + ' of withdrawals.')
        + pt('The margin is thin, and that is the point of this scenario. A 6.0% withdrawal rate works at a 7% return and fails at a 5% return \u2014 the difference between those two outcomes is the difference between a growing portfolio and one that runs out. The sensitivity table shows exactly where the line sits.');
    },
    s4intro: 'The return is the lever: at 7% the portfolio grows; below 6% it shrinks. The table below holds the portfolio, withdrawal, and duration fixed and moves only the return:',
    s4outro: function (I, R, D, C, sens) {
      return 'At 5% the ending balance is ' + sens[0].result.hero + '; at 8% it is ' + sens[3].result.hero + '. A single point of return is worth hundreds of thousands over ' + I.durationYears + ' years \u2014 which is why the return assumption, not the withdrawal, is the number to stress-test.';
    },
    sensitivity: {
      caption: 'Ending balance by annual return \u2014 $500,000 portfolio, $2,500/mo withdrawal, 25 years',
      headers: SWP_SENS_HEADERS,
      cols: SWP_SENS_COLS,
      rows: [
        { label: 'Return 5%', inputs: { startingPortfolio: 500000, monthlyWithdrawal: 2500, annualReturn: 5, durationYears: 25 } },
        { label: 'Return 6%', inputs: { startingPortfolio: 500000, monthlyWithdrawal: 2500, annualReturn: 6, durationYears: 25 } },
        { label: 'Return 7% (this scenario)', inputs: { startingPortfolio: 500000, monthlyWithdrawal: 2500, annualReturn: 7, durationYears: 25 } },
        { label: 'Return 8%', inputs: { startingPortfolio: 500000, monthlyWithdrawal: 2500, annualReturn: 8, durationYears: 25 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return swpSections(this, I, R, D, C, sens); },
    toc: function () { return swpToc(this); },
    faqs: function (I, R, D, C, sens) {
      var at3500 = C.compute({ startingPortfolio: 500000, monthlyWithdrawal: 3500, annualReturn: 7, durationYears: 25 });
      return [
        { q: 'How can the portfolio end higher after ' + I.durationYears + ' years of withdrawals?',
          a: 'Because ' + I.annualReturn + '% growth beats a ' + cardValue(R, 'Withdrawal Rate') + ' withdrawal rate. The portfolio earns about ' + fmt(D.firstYearGrowth) + ' in the first year and pays out ' + fmt(D.withdrawnYr) + ', so the balance grows. You take out ' + cardValue(R, 'Total Withdrawn') + ' in total and still end with ' + R.hero + ' \u2014 more than the ' + fmt(I.startingPortfolio) + ' you started with.' },
        { q: 'Is a ' + cardValue(R, 'Withdrawal Rate') + ' withdrawal rate safe?',
          a: 'It worked here only because the return stayed at ' + I.annualReturn + '% for ' + I.durationYears + ' years. At a 5% return the ending balance falls to ' + sens[0].result.hero + ' \u2014 the sensitivity table shows the ending balance at 5%, 6%, 7%, and 8%. The classic safe rate is 4%; ' + cardValue(R, 'Withdrawal Rate') + ' leaves little margin for a bad decade.' },
        { q: 'What if I withdraw $3,500 a month instead?',
          a: 'That is ' + fmt(3500 * 12) + ' a year, an 8.4% withdrawal rate on ' + fmt(I.startingPortfolio) + ' \u2014 above the ' + I.annualReturn + '% return, so the balance falls every year and ends at ' + at3500.hero + ' after ' + I.durationYears + ' years. The calculator\u2019s withdrawal input lets you test it: raise ' + fmt(I.monthlyWithdrawal) + ' to $3,500 and watch the ending balance.' },
      ];
    },
  },

  /* ---------------- SWP: $1M Portfolio ---------------- */
  {
    file: 'swp-calculator-1-million-portfolio.html',
    slug: 'swp-1-million-portfolio',
    relLabel: 'SWP — million-dollar portfolio',
    parent: 'swp-calculator',
    parentTitle: 'SWP (Systematic Withdrawal Plan) Calculator',
    inputs: { startingPortfolio: 1000000, monthlyWithdrawal: 3333, annualReturn: 7, durationYears: 30 },
    constants: [4, 6, 7, 60000, 2026],
    title: function () { return '$1M Portfolio SWP: $3,333/mo (4% Rule) for 30 Years'; },
    seoTitle: '$1M Portfolio SWP Example — 30-Year Income | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'See how a ' + fmt(I.startingPortfolio) + ' portfolio holds up withdrawing ' + fmt(I.monthlyWithdrawal) + ' a month \u2014 ' + R.hero + ' left after ' + I.durationYears + ' years.'; },
    quickAnswer: function (I, R, D) {
      return 'Withdrawing ' + fmt(I.monthlyWithdrawal) + ' a month from a ' + fmt(I.startingPortfolio) + ' portfolio at ' + I.annualReturn + '% return leaves ' + R.hero + ' after ' + I.durationYears + ' years. You take out ' + cardValue(R, 'Total Withdrawn') + ' in total \u2014 a ' + cardValue(R, 'Withdrawal Rate') + ' annual withdrawal rate, the classic safe level \u2014 and growth still outpaces the withdrawals, so the balance ends far higher than where it started.';
    },
    guideTitle: function () { return 'The Complete Guide to an SWP on a $1,000,000 Portfolio'; },
    s1intro: 'A $1,000,000 portfolio withdrawing $3,333 a month is the 4% rule in its purest form: $40,000 a year, every year, for 30 years. The 4% rule was designed to survive the worst 30-year periods in market history, and at a 7% return it does far more than survive \u2014 the portfolio quadruples while paying out more than a million dollars.',
    s3html: function (I, R, D) {
      return pt('You take ' + fmt(I.monthlyWithdrawal) + ' a month for ' + I.durationYears + ' years \u2014 ' + cardValue(R, 'Total Withdrawn') + ' in total \u2014 and the balance ends at ' + R.hero + '. The ' + cardValue(R, 'Withdrawal Rate') + ' withdrawal rate is well under the ' + I.annualReturn + '% return, so the balance grows almost every year: the first year alone earns about ' + fmt(D.firstYearGrowth) + ' against ' + fmt(D.withdrawnYr) + ' paid out.')
        + pt('The 4% rule is conservative by design. It assumes the worst returns, not the average ones \u2014 and at an average 7% return the portfolio does not merely survive, it grows to more than four times its starting value while paying a full retirement income the whole time.');
    },
    s4intro: 'The withdrawal is the lever: a larger monthly withdrawal moves the ending balance by hundreds of thousands over 30 years. The table below holds the portfolio, return, and duration fixed and moves only the monthly withdrawal:',
    s4outro: function (I, R, D, C, sens) {
      return 'At $2,500 a month the ending balance is ' + sens[0].result.hero + '; at $5,000 it is ' + sens[3].result.hero + '. The withdrawal rate is the whole story: 3.0% grows fast, 6.0% grows slowly, and above the return it shrinks. Stay under the return and the portfolio takes care of itself.';
    },
    sensitivity: {
      caption: 'Ending balance by monthly withdrawal \u2014 $1,000,000 portfolio, 7% return, 30 years',
      headers: SWP_SENS_HEADERS,
      cols: SWP_SENS_COLS,
      rows: [
        { label: 'Withdrawal $2,500/mo', inputs: { startingPortfolio: 1000000, monthlyWithdrawal: 2500, annualReturn: 7, durationYears: 30 } },
        { label: 'Withdrawal $3,333/mo (this scenario)', inputs: { startingPortfolio: 1000000, monthlyWithdrawal: 3333, annualReturn: 7, durationYears: 30 } },
        { label: 'Withdrawal $4,000/mo', inputs: { startingPortfolio: 1000000, monthlyWithdrawal: 4000, annualReturn: 7, durationYears: 30 } },
        { label: 'Withdrawal $5,000/mo', inputs: { startingPortfolio: 1000000, monthlyWithdrawal: 5000, annualReturn: 7, durationYears: 30 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return swpSections(this, I, R, D, C, sens); },
    toc: function () { return swpToc(this); },
    faqs: function (I, R, D, C, sens) {
      return [
        { q: 'Is ' + fmt(I.monthlyWithdrawal) + ' a month the 4% rule?',
          a: 'Yes. 4% of ' + fmt(I.startingPortfolio) + ' is ' + fmt(D.annualAt4pct) + ' a year, or ' + fmt(I.monthlyWithdrawal) + ' a month. It is the classic safe withdrawal rate: the portfolio pays ' + fmt(I.monthlyWithdrawal) + ' a month for ' + I.durationYears + ' years and still grows to ' + R.hero + ', because the ' + I.annualReturn + '% return beats the ' + cardValue(R, 'Withdrawal Rate') + ' withdrawal rate.' },
        { q: 'What if I withdraw $5,000 a month instead?',
          a: 'That is ' + fmt(5000 * 12) + ' a year, a 6.0% withdrawal rate. The portfolio still ends at ' + sens[3].result.hero + ' \u2014 the sensitivity table shows the ending balance at $2,500, $3,333, $4,000, and $5,000 a month \u2014 but the margin shrinks, and a lower return would change the answer fast.' },
        { q: 'How much do I take out in total over ' + I.durationYears + ' years?',
          a: fmt(I.monthlyWithdrawal * 12 * I.durationYears) + ' \u2014 ' + fmt(I.monthlyWithdrawal) + ' a month for ' + D.months + ' months. And the portfolio still ends at ' + R.hero + ', because the money left invested keeps compounding at ' + I.annualReturn + '% while you withdraw.' },
      ];
    },
  },

  /* ---------------- SWP: $2M Portfolio ---------------- */
  {
    file: 'swp-calculator-2-million-portfolio.html',
    slug: 'swp-2-million-portfolio',
    relLabel: 'SWP — two-million-dollar portfolio',
    parent: 'swp-calculator',
    parentTitle: 'SWP (Systematic Withdrawal Plan) Calculator',
    inputs: { startingPortfolio: 2000000, monthlyWithdrawal: 5000, annualReturn: 7, durationYears: 30 },
    constants: [4, 4.2, 7, 84000, 33777, 2026, 10.13],  /* 10.13 = $10.13M in title() */
    title: function () { return '$2M Portfolio SWP: $5,000/mo for 30 Years ($10.13M Left)'; },
    seoTitle: '$2M Portfolio SWP Example — $5k/mo Withdrawal | FigureQuick',  /* 2026-11-29 SEO: verbatim shortened <title> (H1/title() unchanged). */
    subtitle: function (I, R) { return 'See how a ' + fmt(I.startingPortfolio) + ' portfolio holds up withdrawing ' + fmt(I.monthlyWithdrawal) + ' a month \u2014 ' + R.hero + ' left after ' + I.durationYears + ' years.'; },
    quickAnswer: function (I, R, D) {
      return 'Withdrawing ' + fmt(I.monthlyWithdrawal) + ' a month from a ' + fmt(I.startingPortfolio) + ' portfolio at ' + I.annualReturn + '% return leaves ' + R.hero + ' after ' + I.durationYears + ' years. You take out ' + cardValue(R, 'Total Withdrawn') + ' in total \u2014 a ' + cardValue(R, 'Withdrawal Rate') + ' annual withdrawal rate, well under the classic 4% safe level \u2014 and growth still outpaces the withdrawals, so the balance ends far higher than where it started.';
    },
    guideTitle: function () { return 'The Complete Guide to an SWP on a $2,000,000 Portfolio'; },
    s1intro: 'A $2,000,000 portfolio withdrawing $5,000 a month is a 3.0% withdrawal rate \u2014 far under the classic 4% safe level and far under the 7% return. At this rate the portfolio is barely being touched: the withdrawals are a small share of the growth, so the balance compounds almost as if nothing were being taken out. The question is not whether the money lasts, but how large it grows.',
    s3html: function (I, R, D) {
      return pt('You take ' + fmt(I.monthlyWithdrawal) + ' a month for ' + I.durationYears + ' years \u2014 ' + cardValue(R, 'Total Withdrawn') + ' in total \u2014 and the balance ends at ' + R.hero + ', more than five times where it started. The first year sets the pattern: the portfolio earns about ' + fmt(D.firstYearGrowth) + ' against ' + fmt(D.withdrawnYr) + ' paid out, so the balance rises by roughly ' + fmt(D.firstYearGrowth - D.withdrawnYr) + ' in year one alone.')
        + pt('At a 3.0% withdrawal rate the plan has an enormous margin of safety. Even if the return fell to 4% for the full 30 years, the withdrawals would still be covered by the growth \u2014 the portfolio would end lower, but it would not run out. That margin is what a $2,000,000 portfolio buys: the freedom to stop worrying about the return assumption.');
    },
    s4intro: 'The withdrawal is the lever. The table below holds the portfolio, return, and duration fixed and moves only the monthly withdrawal:',
    s4outro: function (I, R, D, C, sens) {
      return 'At $4,000 a month the ending balance is ' + sens[0].result.hero + '; at $7,000 it is ' + sens[3].result.hero + '. Even at $7,000 a month \u2014 a 4.2% withdrawal rate \u2014 the portfolio ends ahead, because 7% growth still beats the withdrawal rate. The $2,000,000 starting point is doing most of the work here.';
    },
    sensitivity: {
      caption: 'Ending balance by monthly withdrawal \u2014 $2,000,000 portfolio, 7% return, 30 years',
      headers: SWP_SENS_HEADERS,
      cols: SWP_SENS_COLS,
      rows: [
        { label: 'Withdrawal $4,000/mo', inputs: { startingPortfolio: 2000000, monthlyWithdrawal: 4000, annualReturn: 7, durationYears: 30 } },
        { label: 'Withdrawal $5,000/mo (this scenario)', inputs: { startingPortfolio: 2000000, monthlyWithdrawal: 5000, annualReturn: 7, durationYears: 30 } },
        { label: 'Withdrawal $6,000/mo', inputs: { startingPortfolio: 2000000, monthlyWithdrawal: 6000, annualReturn: 7, durationYears: 30 } },
        { label: 'Withdrawal $7,000/mo', inputs: { startingPortfolio: 2000000, monthlyWithdrawal: 7000, annualReturn: 7, durationYears: 30 } },
      ],
    },
    sections: function (I, R, D, C, sens) { return swpSections(this, I, R, D, C, sens); },
    toc: function () { return swpToc(this); },
    faqs: function (I, R, D, C, sens) {
      var ending = (R.yearly && R.yearly.length) ? R.yearly[R.yearly.length - 1].value : 0;
      var monthlyAt4 = Math.round(ending * 0.04 / 12);
      return [
        { q: 'Why is the withdrawal rate only 3.0%?',
          a: fmt(I.monthlyWithdrawal) + ' a month is ' + fmt(D.withdrawnYr) + ' a year, and ' + fmt(D.withdrawnYr) + ' is 3.0% of ' + fmt(I.startingPortfolio) + '. A 3% rate is well under the classic 4% safe level, which is why the portfolio grows so strongly \u2014 to ' + R.hero + ' after ' + I.durationYears + ' years \u2014 even after ' + cardValue(R, 'Total Withdrawn') + ' of withdrawals.' },
        { q: 'What if I withdraw $7,000 a month?',
          a: 'That is $84,000 a year, a 4.2% withdrawal rate \u2014 just above the classic 4% level. The sensitivity table shows the ending balance at $4,000, $5,000, $6,000, and $7,000 a month; even at $7,000 the portfolio ends at ' + sens[3].result.hero + ', because 7% growth still beats a 4.2% withdrawal rate.' },
        { q: 'How much income does the portfolio produce at the end?',
          a: 'At the end of ' + I.durationYears + ' years the balance is ' + R.hero + '. At a 4% withdrawal rate that balance would pay about ' + fmt(monthlyAt4) + ' a month \u2014 far more than the ' + fmt(I.monthlyWithdrawal) + ' being withdrawn \u2014 which shows how much compounding adds when the withdrawal rate stays under the return.' },
      ];
    },
  },
);

/* ---------- parent formula lines for the Quick Answer box ---------- */

var PARENT_FORMULAS = {
  'dscr-calculator': [
    'Effective Rent = Monthly Rent \u00d7 (1 \u2212 Vacancy Rate)',
    'NOI = (Effective Rent \u2212 Monthly Expenses) \u00d7 12',
    'DSCR = NOI / Annual Debt Service',
  ],
  'brrrr-calculator': [
    'All-in Cost = Purchase Price + Rehab Cost',
    'Refinance Loan = After-Repair Value \u00d7 Refinance LTV',
    'Cash Left in Deal = All-in Cost \u2212 Refinance Loan',
  ],
  'sba-loan-calculator': [
    'Monthly Payment = Loan \u00d7 [r(1 + r)^n] / [(1 + r)^n \u2212 1]',
    'Guarantee Fee = Loan \u00d7 Effective Fee Rate',
  ],
  'coast-fire-calculator': [
    'FIRE Number = Annual Spending / Safe Withdrawal Rate',
    'Coast FIRE Number = FIRE Number / (1 + Annual Return)^Years to Retirement',
  ],
  'swp-calculator': [
    'Withdrawal Rate = Monthly Withdrawal \u00d7 12 / Starting Portfolio',
    'Ending Balance = Starting Portfolio grown at the annual return, less one monthly withdrawal per month',
  ],
};

var FEE_SCHEDULE_FORMULAS = [
  'Guaranty Fee = Loan \u00d7 Guaranteed Portion \u00d7 Tier Rate',
  'Guaranteed Portion = 85% of the loan up to $150,000, 75% above',
];

/* ---------- derived values per parent ---------- */

function derivedFor(parent, I, R) {
  if (parent === 'dscr-calculator') return dscrDerived(I);
  if (parent === 'brrrr-calculator') return brrrrDerived(I);
  if (parent === 'sba-loan-calculator') return sbaDerived(I);
  if (parent === 'coast-fire-calculator') return coastDerived(I, R);
  if (parent === 'swp-calculator') return swpDerived(I);
  fail('no derived() for parent ' + parent);
  return null;
}

/* Extra-compute recorder: builders may call C.compute() for a figure
   a FAQ needs (e.g. a 10-year payment on the $1M SBA page). Every
   such call is recorded so the verifier can include it in the
   allowed-numbers set. */
function makeRecorder(cfg) {
  var extra = [];
  return {
    extra: extra,
    compute: function (inputs) { extra.push(inputs); return cfg.compute(inputs); },
  };
}

/* Resolve a text field that may be a string or a function. */
function resolveText(v, I, R, D, C, sens) {
  return typeof v === 'function' ? v(I, R, D, C, sens) : v;
}

/* ---------- build one scenario page ---------- */

var FORBIDDEN = [
  '$9/mo', '$0%', '/brrrr-method-calculator', 'Embed all', 'Start Free',
  '>Login<', '32 calculators', 'Solving all Your Problems',
  'bond calculator', 'mutual fund calculator', 'CD calculator',
];
var FORBIDDEN_WORD = [/\bROI\b/, /\bCAGR\b/, /\bDRIP\b/];

function buildScenario(S) {
  var parentCfg = API.get(S.parent);
  if (!parentCfg) fail('unknown parent ' + S.parent + ' for ' + S.file);
  var I = S.inputs;
  parentCfg.inputs.forEach(function (spec) {
    var v = I[spec.id];
    if (v == null) fail(S.file + ': missing input ' + spec.id);
    if (typeof spec.min === 'number' && v < spec.min) fail(S.file + ': input ' + spec.id + '=' + v + ' below min ' + spec.min);
    if (typeof spec.max === 'number' && v > spec.max) fail(S.file + ': input ' + spec.id + '=' + v + ' above max ' + spec.max);
  });
  var R = parentCfg.compute(I);
  var D = derivedFor(S.parent, I, R);
  var C = makeRecorder(parentCfg);
  var sens = S.sensitivity.rows.map(function (row) {
    return { label: row.label, inputs: row.inputs, result: parentCfg.compute(row.inputs) };
  });
  var title = resolveText(S.title, I, R, D, C, sens);
  var subtitle = resolveText(S.subtitle, I, R, D, C, sens);
  /* 2026-11-29 SEO: seoTitle is the verbatim shortened <title>/og:title;
     title/subtitle still drive the H1, meta description and JSON-LD. */
  var seoTitle = S.seoTitle || (title + ' \u2014 ' + subtitle + ' | FigureQuick');
  var quickAnswer = resolveText(S.quickAnswer, I, R, D, C, sens);
  var wc = wordCount(quickAnswer);
  if (wc < 40 || wc > 60) fail(S.file + ': quick answer is ' + wc + ' words, need 40-60: ' + quickAnswer);
  var guideTitle = resolveText(S.guideTitle, I, R, D, C, sens);
  var sections = S.sections.call(S, I, R, D, C, sens);
  var toc = S.toc.call(S, I, R, D, C, sens);
  var faqs = S.faqs.call(S, I, R, D, C, sens);
  if (!Array.isArray(faqs) || faqs.length !== 3) fail(S.file + ': need exactly 3 FAQs, got ' + (faqs && faqs.length));

  var formulas = S.file === 'sba-7a-2026-guaranty-fee-schedule.html'
    ? FEE_SCHEDULE_FORMULAS : PARENT_FORMULAS[S.parent];
  var sectionsHtml = sections.map(function (s, i) {
    return h2(s.id, i + 1, s.heading) + s.html;
  }).join('');
  var guideSectionsHtml = quickAnswerBox(quickAnswer, formulas) + sectionsHtml;

  var html = fs.readFileSync(path.join(SITE_DIR, S.parent + '.html'), 'utf8');

  /* Scenario pages are views of the calculator, not the parent: strip the
     parent's "Popular Scenarios" block if the parent was already patched
     (no-op when it was not — the block has no nested <div>, so the first
     </div> closes it). The hide-list entry stays: harmless without the
     element, and it documents the embed behavior. */
  html = html.replace(/ *<div id="popularScenarios"[^>]*>[\s\S]*?<\/div>\n?/, '');
  if (html.indexOf('id="popularScenarios"') !== -1) fail(S.file + ': Popular Scenarios block not stripped from clone');

  /* ---- head ---- */
  html = replaceRegexOnce(html, /<title>[\s\S]*?<\/title>/, function () {
    return '<title>' + esc(seoTitle) + '</title>';
  }, 'title');
  html = replaceRegexOnce(html, /(<meta id="metaDescription" name="description" content=")[^"]*(")/, function (m, a, b) {
    return a + esc(subtitle) + b;
  }, 'metaDescription');
  html = replaceRegexOnce(html, /(<link id="canonicalLink" rel="canonical" href=")[^"]*(")/, function (m, a, b) {
    return a + BASE_URL + '/' + S.file + b;
  }, 'canonicalLink');
  /* 2026-11-29 Worker 3D: og:url was parent-inherited (clone kept the
     parent's og:url while canonical was rewritten to the scenario page).
     Mirror the canonical replacement so og:url == canonical == own URL. */
  html = replaceRegexOnce(html, /(<meta property="og:url" content=")[^"]*(")/, function (m, a, b) {
    return a + BASE_URL + '/' + S.file + b;
  }, 'og:url');
  html = replaceRegexOnce(html, /(<meta property="og:title" content=")[^"]*(")/, function (m, a, b) {
    return a + esc(seoTitle) + b;
  }, 'og:title');
  html = replaceRegexOnce(html, /(<meta property="og:description" content=")[^"]*(")/, function (m, a, b) {
    return a + esc(subtitle) + b;
  }, 'og:description');

  /* ---- JSON-LD ---- */
  html = replaceRegexOnce(html, /<script type="application\/ld\+json" data-fq-static-schema="1">[\s\S]*?<\/script>/, function () {
    return buildJsonLd(S, parentCfg, faqs, title, subtitle, seoTitle);
  }, 'json-ld');

  /* ---- body: hero / results ---- */
  html = replaceInnerById(html, 'pageTitle', esc(title));
  html = replaceInnerById(html, 'pageSubtitle', esc(subtitle));
  html = replaceInnerById(html, 'workspaceHeading', esc('Your ' + title.replace(/ Calculator$/i, '') + ' Details'));
  html = replaceInnerById(html, 'heroValue', esc(String(R.hero)));
  html = replaceInnerById(html, 'heroSub', esc(R.heroSub));
  html = insertAfterById(html, 'heroSub',
    '<p id="scenarioAnswer" class="mt-3 text-sm text-slate-700 leading-relaxed">' + esc(quickAnswer) + '</p>');
  html = replaceInnerById(html, 'statCards', buildStatCards(R));
  html = replaceInnerById(html, 'chartCaption', esc(R.chartCaption || ''));
  html = replaceInnerById(html, 'insight', esc(R.insight || ''));

  /* ---- body: guide ---- */
  html = replaceInnerById(html, 'guideTitle', esc(guideTitle));
  html = replaceInnerById(html, 'guideToc', toc);
  html = replaceInnerById(html, 'guideSections', guideSectionsHtml);
  html = replaceInnerById(html, 'guideFaqHeading', '5. Frequently Asked Questions');
  html = replaceInnerById(html, 'guideFaqs', faqBlock(faqs));

  /* ---- embed form: per-page live snippet (Phase 3.5, 2026-11-29) ----
     The clone inherits the parent's #embedForm verbatim — including its
     static embed snippet, which embeds the PARENT page. Rewrite the
     snippet so it embeds THIS scenario page (own URL + ?embed=1) with
     the scenario title, exactly like a flagship's own snippet. The
     honest success sentence, Copy button and embed_lead ping are
     inherited unchanged from the parent; the form never promises an
     email. */
  html = replaceInnerById(html, 'embedSnippetCode',
    '&lt;iframe src="' + BASE_URL + '/' + S.file + '?embed=1&amp;accent=2563EB" width="100%" height="600" style="border:0" title="' + esc(title) + ' \u2014 FigureQuick" loading="lazy"&gt;&lt;/iframe&gt;\n'
    + '&lt;p style="font-size:12px;margin-top:6px;text-align:center;color:#64748b;"&gt;Interactive &lt;a href="' + BASE_URL + '/' + S.file + '" target="_blank" rel="noopener"&gt;' + esc(title) + '&lt;/a&gt; by FigureQuick&lt;/p&gt;');

  /* ---- inline script patches ---- */
  html = replaceOnce(html,
    "canon.setAttribute('href', 'https://figurequick.com/' + encodeURIComponent(slug) + '.html');",
    "canon.setAttribute('href', '" + BASE_URL + '/' + S.file + "'); /* Week 3 scenario: self-canonical, not the parent slug. */",
    'canonical-line');
  var notFoundBlock = "  if (!cfg) {\n"
    + "    if (!registry) console.error('FigureQuick: calculators-config.js did not load \u2014 window.FIGUREQUICK_CALCULATORS is missing.');\n"
    + "    else console.error('FigureQuick: unknown calculator slug \"' + slug + '\".');\n"
    + "    showNotFound(registry);\n"
    + "    wireChromeOnly();\n"
    + "    return;\n"
    + "  }";
  var overrideBlock = notFoundBlock + "\n"
    + "  /* ---- Week 3 scenario page (generated by scripts/build_scenarios.js):\n"
    + "     this file is a pre-rendered view of the '" + S.parent + "' calculator with\n"
    + "     scenario inputs baked in. The parent slug stays the registry key\n"
    + "     (so cfg, compute, charts and viral-share all work); only the\n"
    + "     display title/subtitle and the input values/defaults are\n"
    + "     overridden, before the inputs are built. ---- */\n"
    + "  window.__fqScenarioPage = true;\n"
    + "  window.__fqScenarioSlug = " + JSON.stringify(S.file.replace(/\.html$/, '')) + ";\n"
    + "  cfg.title = " + JSON.stringify(title) + ";\n"
    + "  cfg.subtitle = " + JSON.stringify(subtitle) + ";\n"
    + "  (function () {\n"
    + "    var __scInputs = " + JSON.stringify(I) + ";\n"
    + "    (cfg.inputs || []).forEach(function (inp) {\n"
    + "      if (Object.prototype.hasOwnProperty.call(__scInputs, inp.id)) {\n"
    + "        inp.value = __scInputs[inp.id];\n"
    + "        if (cfg.defaults) cfg.defaults[inp.id] = __scInputs[inp.id];\n"
    + "      }\n"
    + "    });\n"
    + "  })();";
  html = replaceOnce(html, notFoundBlock, overrideBlock, 'scenario-override');
  html = replaceOnce(html,
    '  (function renderGuide() {',
    '  (function renderGuide() {\n    if (window.__fqScenarioPage) return; /* Week 3 scenario: baked guide/FAQs stay as generated. */',
    'renderGuide-freeze');

  /* ---- guards ---- */
  var ldCount = (html.match(/<script type="application\/ld\+json" data-fq-static-schema="1">/g) || []).length;
  if (ldCount !== 1) fail(S.file + ': expected exactly 1 static JSON-LD block, found ' + ldCount);
  var _ld = html.match(/<script type="application\/ld\+json" data-fq-static-schema="1">([\s\S]*?)<\/script>/);
  var _ldJson = _ld && JSON.parse(_ld[1]);
  var _ldFaq = _ldJson && (_ldJson['@graph'] || []).filter(function (g) { return g['@type'] === 'FAQPage'; })[0];
  if (!_ldFaq || !(_ldFaq.mainEntity || []).length) fail(S.file + ': JSON-LD FAQPage missing');
  if (html.indexOf('js/viral-share.min.js') === -1) fail(S.file + ': viral-share.min.js tag missing');  // 2026-12-01 Semrush Batch 3: pages load the minified file
  if (html.indexOf('224') !== -1) fail(S.file + ': contains 224 (sync_counts backstop)');
  FORBIDDEN.forEach(function (f) {
    if (html.indexOf(f) !== -1) fail(S.file + ': forbidden string present: ' + f);
  });
  FORBIDDEN_WORD.forEach(function (re) {
    if (re.test(html)) fail(S.file + ': forbidden word present: ' + re);
  });
  if (html.indexOf('__fqScenarioPage') === -1) fail(S.file + ': scenario override missing');
  if (html.indexOf('/' + S.parent + '.html') === -1) fail(S.file + ': parent link missing');

  var outPath = path.join(SITE_DIR, S.file);
  fs.writeFileSync(outPath, html, 'utf8');
  return {
    file: S.file,
    parent: S.parent,
    title: title,
    hero: String(R.hero),
    quickWords: wc,
    extraComputes: C.extra,
  };
}

/* ---------- main ---------- */

function main() {
  if (SCENARIOS.length !== 18) fail('expected 18 scenarios, got ' + SCENARIOS.length);
  var seen = {};
  SCENARIOS.forEach(function (S) {
    if (seen[S.file]) fail('duplicate file ' + S.file);
    seen[S.file] = true;
  });
  var reports = SCENARIOS.map(buildScenario);
  reports.forEach(function (r) {
    console.log('built ' + r.file + ' (parent ' + r.parent + ') hero=' + r.hero + ' quickAnswer=' + r.quickWords + 'w');
  });
  console.log('Built ' + reports.length + '/18 scenario pages.');
}

if (require.main === module) main();

module.exports = {
  SCENARIOS: SCENARIOS,
  buildScenario: buildScenario,
  derivedFor: derivedFor,
  cardValue: cardValue,
  wordCount: wordCount,
};
