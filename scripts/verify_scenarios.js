#!/usr/bin/env node
/**
 * FigureQuick — verify_scenarios.js (Week 3)
 *
 * Static verification of the 18 Week 3 scenario pages. Recomputes every
 * displayed number from cfg.compute() (never trusts the file), and diffs
 * the baked guide/FAQs/sensitivity table against the generator's own
 * builders run with a fresh extra-compute recorder.
 *
 * Checks per page: unique title/meta description/self-canonical/OG tags;
 * 40-60 word #scenarioAnswer (exact match to the reproduced quick answer);
 * sensitivity table 3-5 rows with every cell recomputed from
 * cfg.compute(); exactly 3 FAQs (exact match); exactly ONE static JSON-LD
 * block (parses; FAQPage + BreadcrumbList, with
 * name/description matching the reproduced title/subtitle); internal
 * links to the parent flagship + relevant guide; viral-share.js defer
 * tag; inline-script scenario override (inputs JSON, title/subtitle,
 * slug, renderGuide freeze, self-canonical); no Popular Scenarios block;
 * all displayed numbers in the allowed set (scenario inputs, main +
 * sensitivity + extra compute results, derived values, constants);
 * forbidden strings + the "224" backstop.
 *
 * Also checks: the 5 parents (Popular Scenarios block + embed hide-list
 * + links resolve), fq-track.js MD5, sitemap/llms/build_catalog/
 * sync_counts counts (65 / 49 / 65 / 65).
 *
 * Zero-dependency. Usage: node scripts/verify_scenarios.js
 * Exit 0 = all checks pass; exit 1 = any failure (all failures printed).
 */
'use strict';

var fs = require('fs');
var path = require('path');
var crypto = require('crypto');

var ROOT = path.resolve(__dirname, '..');
var SITE_DIR = path.join(ROOT, 'site');
var BASE_URL = 'https://figurequick.com';
var FQ_TRACK_MD5 = 'a5e527b3b3a1be30a33e1adee2e5e564';

var B = require('./build_scenarios.js');
var API = require(path.join(SITE_DIR, 'js', 'calculators-config.js'));

var failures = [];
var passes = 0;
function fail(msg) { failures.push(msg); console.log('FAIL: ' + msg); }
function ok(msg) { passes++; /* console.log('ok: ' + msg); */ }

/* ---------- small helpers (mirroring the generator exactly) ---------- */
function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
}
function unesc(s) {
  return String(s || '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'");
}
function stripTags(s) { return String(s).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim(); }
function normText(s) { return stripTags(unesc(String(s || ''))).replace(/\s+/g, ' ').trim(); }
function wordCount(s) { return String(s || '').trim().split(/\s+/).filter(Boolean).length; }
function resolveText(v, I, R, D, C, sens) {
  return typeof v === 'function' ? v(I, R, D, C, sens) : v;
}
function fmt(n) { return '$' + Math.round(n).toLocaleString('en-US'); }

function extractById(html, id) {
  var safeId = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  var openRe = new RegExp('<([a-zA-Z][a-zA-Z0-9]*)\\b[^>]*\\bid="' + safeId + '"[^>]*>', 'i');
  var m = openRe.exec(html);
  if (!m) return null;
  var tag = m[1].toLowerCase();
  var openEnd = m.index + m[0].length;
  var scanRe = new RegExp('<(/?)' + tag + '(\\s[^>]*)?>', 'gi');
  scanRe.lastIndex = openEnd;
  var depth = 1, match;
  while ((match = scanRe.exec(html)) !== null) {
    if (match[1] === '/') {
      depth--;
      if (depth === 0) return html.slice(openEnd, match.index);
    } else depth++;
  }
  return null;
}
function innerText(html, id) {
  var inner = extractById(html, id);
  return inner == null ? null : normText(inner);
}

/* Quick Answer box + section helpers (copied from the generator). */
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
  return '<h2 id="' + esc(id) + '" class="text-xl md:text-2xl font-bold tracking-tight text-slate-900 mt-10">' + n + '. ' + esc(heading) + '</h2>\n';
}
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

var FORBIDDEN = [
  '$9/mo', '$0%', '/brrrr-method-calculator', 'Embed all', 'Start Free',
  '>Login<', '32 calculators', 'Solving all Your Problems',
  'bond calculator', 'mutual fund calculator', 'CD calculator',
];
var FORBIDDEN_WORD = [/\bROI\b/, /\bCAGR\b/, /\bDRIP\b/];

var GUIDES = {
  'dscr-calculator': '/rental-property-guide.html',
  'brrrr-calculator': '/rental-property-guide.html',
  'sba-loan-calculator': '/small-business-finance-guide.html',
  'coast-fire-calculator': '/retirement-savings-guide.html',
  'swp-calculator': '/investing-guide.html',
};

/* ---------- number collection / matching ---------- */
var NUM_RE = /\$[\d,]+(?:\.\d+)?|[\d,]+(?:\.\d+)?%|\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+(?:\.\d+)?|\b\d+\b/g;
function parseNum(tok) {
  return parseFloat(String(tok).replace(/[$,%]/g, ''));
}
function collectFromValue(v, out) {
  if (v == null) return;
  if (typeof v === 'number' && isFinite(v)) { out.push(v); return; }
  if (typeof v === 'string') {
    var m = v.match(NUM_RE);
    if (m) m.forEach(function (tok) { out.push(parseNum(tok)); });
    return;
  }
  if (Array.isArray(v)) { v.forEach(function (x) { collectFromValue(x, out); }); return; }
  if (typeof v === 'object') {
    Object.keys(v).forEach(function (k) { collectFromValue(v[k], out); });
  }
}
function numbersMatch(a, b) {
  if (a === b) return true;
  /* Round-to-2dp equality covers displayed rounding (10.06 vs 10.0627).
     Deliberately NO relative tolerance: 150001 must not match 150000. */
  return Math.round(a * 100) / 100 === Math.round(b * 100) / 100;
}
function checkNumber(value, allowed, ctx) {
  for (var i = 0; i < allowed.length; i++) {
    if (numbersMatch(value, allowed[i])) return true;
  }
  fail(ctx + ': number ' + value + ' not in allowed set');
  return false;
}
/* Text prepared for the number scan: formula paragraphs are symbolic
   (their 1s and 12s are math constants, not figures); h2/FAQ-heading
   section numbers are structural; 7(a), the SBA notice number and the
   NAICS range are identifiers, not figures. */
function prepScanText(htmlFragment) {
  var t = String(htmlFragment || '');
  t = t.replace(/<p class="formula">[\s\S]*?<\/p>/g, ' ');
  t = t.replace(/<h2[^>]*>\d+\.\s*/g, '<h2>');
  t = t.replace(/5000-872051/g, '');
  t = t.replace(/5000-881797/g, '');  /* FY2027 notice: identifier, not a figure (same rationale as 5000-872051) */
  t = t.replace(/NAICS 31[\u2013-]33/g, 'NAICS manufacturers');
  t = t.replace(/7\(a\)/g, 'SBA');
  /* Dates are identifiers, not figures ("October 1, 2025" -> "October"). */
  t = t.replace(/(January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}/g, '$1');
  return t;
}
function scanNumbers(htmlFragment, allowed, ctx) {
  var text = normText(prepScanText(htmlFragment));
  /* Strip a leading section number left over in plain-text regions. */
  text = text.replace(/^\d+\.\s+/, '');
  var m, bad = 0;
  NUM_RE.lastIndex = 0;
  while ((m = NUM_RE.exec(text)) !== null) {
    var value = parseNum(m[0]);
    var after = text.slice(NUM_RE.lastIndex, NUM_RE.lastIndex + 1);
    /* "$300K" titles: the K means thousands — check value x 1000. */
    var candidates = after === 'K' ? [value * 1000] : [value];
    var found = candidates.some(function (v) {
      return allowed.some(function (a) { return numbersMatch(v, a); });
    });
    if (!found) {
      fail(ctx + ': number ' + m[0] + ' not in allowed set (near "' + text.slice(Math.max(0, m.index - 40), m.index + 40) + '")');
      bad++;
    }
  }
  return bad;
}

/* ---------- per-scenario verification ---------- */
function sensCell(result, col) {
  if (col === 'hero') return result.hero;
  if (col.slice(0, 5) === 'card:') return B.cardValue(result, col.slice(5));
  if (col.slice(0, 6) === 'cardN:') {
    var c = (result.cards || [])[parseInt(col.slice(6), 10)];
    return c ? c.value : null;
  }
  return null;
}

var seenTitles = {};
var seenDescs = {};

function verifyScenario(S) {
  var ctx = S.file;
  var filePath = path.join(SITE_DIR, S.file);
  if (!fs.existsSync(filePath)) { fail(ctx + ': file missing'); return; }
  var html = fs.readFileSync(filePath, 'utf8');
  var parentCfg = API.get(S.parent);
  if (!parentCfg) { fail(ctx + ': unknown parent ' + S.parent); return; }
  var I = S.inputs;
  var R = parentCfg.compute(I);
  var D = B.derivedFor(S.parent, I, R);
  var recorder = {
    extra: [],
    compute: function (inputs) { recorder.extra.push(inputs); return parentCfg.compute(inputs); },
  };
  var sens = S.sensitivity.rows.map(function (row) {
    return { label: row.label, inputs: row.inputs, result: parentCfg.compute(row.inputs) };
  });
  var title = resolveText(S.title, I, R, D, recorder, sens);
  var subtitle = resolveText(S.subtitle, I, R, D, recorder, sens);
  var seoTitle = S.seoTitle || (title + ' \u2014 ' + subtitle + ' | FigureQuick');
  var quickAnswer = resolveText(S.quickAnswer, I, R, D, recorder, sens);
  var guideTitle = resolveText(S.guideTitle, I, R, D, recorder, sens);
  var sections = S.sections.call(S, I, R, D, recorder, sens);
  var toc = S.toc.call(S, I, R, D, recorder, sens);
  var faqs = S.faqs.call(S, I, R, D, recorder, sens);
  if (!Array.isArray(faqs) || faqs.length !== 3) { fail(ctx + ': expected 3 FAQs, got ' + (faqs && faqs.length)); return; }

  /* Allowed numbers: inputs, main + sensitivity + extra compute results
     (all numeric leaves), derived values, constants. */
  var allowed = [];
  Object.keys(I).forEach(function (k) { allowed.push(I[k]); });
  collectFromValue(R, allowed);
  sens.forEach(function (row) {
    Object.keys(row.inputs).forEach(function (k) { allowed.push(row.inputs[k]); });
    collectFromValue(row.result, allowed);
  });
  recorder.extra.forEach(function (inputs) {
    Object.keys(inputs).forEach(function (k) { allowed.push(inputs[k]); });
    collectFromValue(parentCfg.compute(inputs), allowed);
  });
  Object.keys(D).forEach(function (k) { if (typeof D[k] === 'number') allowed.push(D[k]); });
  (S.constants || []).forEach(function (c) { allowed.push(c); });
  /* Universal constants (documented, not scenario figures): 12 months per
     year, 30 days in a typical month (also covers the age-30 cross-reference
     on the Coast 40 page and the September 30 date). */
  allowed.push(12, 30);

  function eq(actual, expected, what) {
    if (actual !== expected) fail(ctx + ': ' + what + ' mismatch.\n  expected: ' + JSON.stringify(expected) + '\n  actual:   ' + JSON.stringify(actual));
    else ok(ctx + ' ' + what);
  }

  /* ---- head ---- */
  var titleM = html.match(/<title>([\s\S]*?)<\/title>/);
  eq(titleM ? unesc(titleM[1]) : null, seoTitle, 'title');
  if (titleM) {
    if (seenTitles[titleM[1]]) fail(ctx + ': duplicate title with ' + seenTitles[titleM[1]]);
    seenTitles[titleM[1]] = ctx;
  }
  var descM = html.match(/<meta id="metaDescription" name="description" content="([^"]*)"/);
  eq(descM ? unesc(descM[1]) : null, subtitle, 'meta description');
  if (descM) {
    if (seenDescs[descM[1]]) fail(ctx + ': duplicate meta description with ' + seenDescs[descM[1]]);
    seenDescs[descM[1]] = ctx;
  }
  var canonM = html.match(/<link id="canonicalLink" rel="canonical" href="([^"]*)"/);
  eq(canonM ? canonM[1] : null, BASE_URL + '/' + S.file, 'canonical');
  var ogT = html.match(/<meta property="og:title" content="([^"]*)"/);
  eq(ogT ? unesc(ogT[1]) : null, seoTitle, 'og:title');
  var ogD = html.match(/<meta property="og:description" content="([^"]*)"/);
  eq(ogD ? unesc(ogD[1]) : null, subtitle, 'og:description');

  /* ---- body: hero / results ---- */
  eq(innerText(html, 'pageTitle'), title, 'pageTitle');
  eq(innerText(html, 'pageSubtitle'), subtitle, 'pageSubtitle');
  eq(innerText(html, 'heroValue'), String(R.hero), 'heroValue');
  eq(innerText(html, 'heroSub'), R.heroSub, 'heroSub');
  var qaText = innerText(html, 'scenarioAnswer');
  eq(qaText, quickAnswer, 'scenarioAnswer text');
  var qaWords = wordCount(qaText || '');
  if (qaWords < 40 || qaWords > 60) fail(ctx + ': scenarioAnswer is ' + qaWords + ' words, need 40-60');
  else ok(ctx + ' scenarioAnswer word count ' + qaWords);
  var cardsInner = extractById(html, 'statCards');
  if (cardsInner == null) fail(ctx + ': statCards missing');
  else {
    var pairs = [];
    var cardRe = /<p class="[^"]*">([^<]*)<\/p>\s*<p class="[^"]*">([^<]*)<\/p>/g;
    var cm;
    while ((cm = cardRe.exec(cardsInner)) !== null) pairs.push([unesc(cm[1]), unesc(cm[2])]);
    var expectedCards = (R.cards || []).map(function (c) { return [c.label, c.value]; });
    if (JSON.stringify(pairs) !== JSON.stringify(expectedCards)) {
      fail(ctx + ': statCards mismatch.\n  expected: ' + JSON.stringify(expectedCards) + '\n  actual:   ' + JSON.stringify(pairs));
    } else ok(ctx + ' statCards (' + pairs.length + ')');
  }
  eq(innerText(html, 'chartCaption'), R.chartCaption || '', 'chartCaption');
  eq(innerText(html, 'insight'), R.insight || '', 'insight');

  /* ---- body: guide ---- */
  eq(innerText(html, 'guideTitle'), guideTitle, 'guideTitle');
  var formulas = S.file === 'sba-7a-2026-guaranty-fee-schedule.html' ? FEE_SCHEDULE_FORMULAS : PARENT_FORMULAS[S.parent];
  var reproducedSections = quickAnswerBox(quickAnswer, formulas)
    + sections.map(function (s, i) { return h2(s.id, i + 1, s.heading) + s.html; }).join('');
  var fileSections = extractById(html, 'guideSections');
  if (fileSections == null) fail(ctx + ': guideSections missing');
  else if (normText(fileSections) !== normText(reproducedSections)) {
    var a = normText(fileSections), b = normText(reproducedSections);
    var k = 0;
    while (k < Math.min(a.length, b.length) && a[k] === b[k]) k++;
    fail(ctx + ': guideSections text differs from reproduced builders at char ' + k
      + ' (len file=' + a.length + ' reproduced=' + b.length + ').\n  file:       "...' + a.slice(Math.max(0, k - 80), k + 120) + '"\n  reproduced: "...' + b.slice(Math.max(0, k - 80), k + 120) + '"');
  } else ok(ctx + ' guideSections text matches builders');
  var tocInner = extractById(html, 'guideToc');
  if (tocInner == null) fail(ctx + ': guideToc missing');
  else if (normText(tocInner) !== normText(toc)) fail(ctx + ': guideToc mismatch.\n  expected: ' + JSON.stringify(normText(toc)) + '\n  actual:   ' + JSON.stringify(normText(tocInner)));
  else ok(ctx + ' guideToc');
  eq(innerText(html, 'guideFaqHeading'), '5. Frequently Asked Questions', 'guideFaqHeading');

  /* ---- FAQs: exactly 3, exact match ---- */
  var faqsInner = extractById(html, 'guideFaqs');
  if (faqsInner == null) fail(ctx + ': guideFaqs missing');
  else {
    var faqRe = /<h3[^>]*>([\s\S]*?)<\/h3>\s*<p[^>]*>([\s\S]*?)<\/p>/g;
    var found = [], fm;
    while ((fm = faqRe.exec(faqsInner)) !== null) found.push({ q: unesc(fm[1]).trim(), a: unesc(fm[2]).trim() });
    if (found.length !== 3) fail(ctx + ': expected 3 FAQs in guideFaqs, found ' + found.length);
    else {
      for (var fi = 0; fi < 3; fi++) {
        if (found[fi].q !== faqs[fi].q) fail(ctx + ': FAQ ' + (fi + 1) + ' question mismatch.\n  expected: ' + JSON.stringify(faqs[fi].q) + '\n  actual:   ' + JSON.stringify(found[fi].q));
        else if (found[fi].a !== faqs[fi].a) fail(ctx + ': FAQ ' + (fi + 1) + ' answer mismatch.\n  expected: ' + JSON.stringify(faqs[fi].a) + '\n  actual:   ' + JSON.stringify(found[fi].a));
        else ok(ctx + ' FAQ ' + (fi + 1));
      }
    }
  }

  /* ---- sensitivity table: every cell recomputed ----
     The fee-schedule page has TWO tables (the FY2026 tier table first);
     select the table whose caption matches the sensitivity caption. */
  var tables = (extractById(html, 'guideSections') || '').match(/<table>[\s\S]*?<\/table>/g) || [];
  var tableM = null;
  tables.forEach(function (t) {
    var cap = t.match(/<caption>([\s\S]*?)<\/caption>/);
    if (cap && normText(cap[1]) === S.sensitivity.caption) tableM = t;
  });
  if (!tableM) fail(ctx + ': sensitivity table missing (caption: ' + S.sensitivity.caption + ')');
  else {
    var rowRe = /<tr>([\s\S]*?)<\/tr>/g;
    var rows = [], rm;
    while ((rm = rowRe.exec(tableM)) !== null) {
      var cells = [];
      var cellRe = /<t[dh][^>]*>([\s\S]*?)<\/t[dh]>/g;
      var cm2;
      while ((cm2 = cellRe.exec(rm[1])) !== null) cells.push(normText(cm2[1]));
      rows.push(cells);
    }
    if (rows.length < 1 || JSON.stringify(rows[0]) !== JSON.stringify(S.sensitivity.headers)) {
      fail(ctx + ': sensitivity table headers mismatch.\n  expected: ' + JSON.stringify(S.sensitivity.headers) + '\n  actual:   ' + JSON.stringify(rows[0]));
    }
    var dataRows = rows.slice(1);
    if (dataRows.length < 3 || dataRows.length > 5) fail(ctx + ': sensitivity table has ' + dataRows.length + ' data rows, need 3-5');
    else if (dataRows.length !== sens.length) fail(ctx + ': sensitivity table has ' + dataRows.length + ' rows, expected ' + sens.length);
    else {
      for (var ri = 0; ri < sens.length; ri++) {
        var expected = [sens[ri].label];
        S.sensitivity.cols.forEach(function (col) {
          var v = sensCell(sens[ri].result, col);
          expected.push(v == null ? '' : String(v));
        });
        if (JSON.stringify(dataRows[ri]) !== JSON.stringify(expected)) {
          fail(ctx + ': sensitivity row ' + (ri + 1) + ' (' + sens[ri].label + ') mismatch.\n  expected: ' + JSON.stringify(expected) + '\n  actual:   ' + JSON.stringify(dataRows[ri]));
        } else ok(ctx + ' sensitivity row ' + (ri + 1));
      }
    }
    var capM = tableM.match(/<caption>([\s\S]*?)<\/caption>/);
    if (!capM || normText(capM[1]) !== S.sensitivity.caption) fail(ctx + ': sensitivity caption mismatch');
    else ok(ctx + ' sensitivity caption');
  }

  /* ---- JSON-LD: exactly one block, parses, full structure ---- */
  var ldBlocks = html.match(/<script type="application\/ld\+json" data-fq-static-schema="1">[\s\S]*?<\/script>/g) || [];
  if (ldBlocks.length !== 1) fail(ctx + ': expected exactly 1 static JSON-LD block, found ' + ldBlocks.length);
  else {
    var ldJson;
    try { ldJson = JSON.parse(ldBlocks[0].replace(/^<script[^>]*>/, '').replace(/<\/script>$/, '')); }
    catch (e) { fail(ctx + ': JSON-LD does not parse: ' + e.message); }
    if (ldJson) {
      var graph = ldJson['@graph'] || [];
      var types = graph.map(function (g) { return g['@type']; });
      ['FAQPage', 'BreadcrumbList'].forEach(function (t) {
        if (types.indexOf(t) === -1) fail(ctx + ': JSON-LD missing ' + t);
      });
      var faqPage = graph.filter(function (g) { return g['@type'] === 'FAQPage'; })[0];
      if (faqPage) {
        var ents = faqPage.mainEntity || [];
        if (ents.length !== 3) fail(ctx + ': JSON-LD FAQPage has ' + ents.length + ' entities, expected 3');
        else for (var ei = 0; ei < 3; ei++) {
          if (ents[ei].name !== faqs[ei].q) fail(ctx + ': JSON-LD FAQ ' + (ei + 1) + ' question mismatch');
          else if (ents[ei].acceptedAnswer.text !== stripTags(faqs[ei].a)) fail(ctx + ': JSON-LD FAQ ' + (ei + 1) + ' answer mismatch');
          else ok(ctx + ' JSON-LD FAQ ' + (ei + 1));
        }
      }
      var crumbs = graph.filter(function (g) { return g['@type'] === 'BreadcrumbList'; })[0];
      if (crumbs) {
        var items = crumbs.itemListElement || [];
        if (items.length !== 4) fail(ctx + ': JSON-LD BreadcrumbList has ' + items.length + ' items, expected 4');
        else {
          eq(items[3].name, title, 'JSON-LD breadcrumb last name');
          eq(items[3].item, BASE_URL + '/' + S.file, 'JSON-LD breadcrumb last item');
          eq(items[2].item, BASE_URL + '/' + S.parent + '.html', 'JSON-LD breadcrumb parent item');
          eq(items[1].name, parentCfg.category === 'real-estate' ? 'Real Estate Calculators' : parentCfg.category === 'business' ? 'Small Business Calculators' : 'Investing Calculators', 'JSON-LD breadcrumb hub name');
        }
      }
    }
  }

  /* ---- inline script: scenario override + freeze + self-canonical ---- */
  if (html.indexOf('window.__fqScenarioPage = true;') === -1) fail(ctx + ': __fqScenarioPage flag missing');
  else ok(ctx + ' __fqScenarioPage flag');
  var slugM = html.match(/window\.__fqScenarioSlug = "([^"]*)"/);
  eq(slugM ? slugM[1] : null, S.file.replace(/\.html$/, ''), '__fqScenarioSlug');
  var scM = html.match(/var __scInputs = (\{[^;]*\});/);
  if (!scM) fail(ctx + ': __scInputs JSON missing');
  else {
    var scInputs;
    try { scInputs = JSON.parse(scM[1]); } catch (e) { fail(ctx + ': __scInputs JSON does not parse'); }
    if (scInputs && JSON.stringify(scInputs) !== JSON.stringify(I)) {
      fail(ctx + ': __scInputs mismatch.\n  expected: ' + JSON.stringify(I) + '\n  actual:   ' + JSON.stringify(scInputs));
    } else if (scInputs) ok(ctx + ' __scInputs match scenario inputs');
  }
  if (html.indexOf('cfg.title = ' + JSON.stringify(title) + ';') === -1) fail(ctx + ': cfg.title override missing');
  else ok(ctx + ' cfg.title override');
  if (html.indexOf('cfg.subtitle = ' + JSON.stringify(subtitle) + ';') === -1) fail(ctx + ': cfg.subtitle override missing');
  else ok(ctx + ' cfg.subtitle override');
  if (html.indexOf('if (window.__fqScenarioPage) return;') === -1) fail(ctx + ': renderGuide freeze missing');
  else ok(ctx + ' renderGuide freeze');
  if (html.indexOf("canon.setAttribute('href', '" + BASE_URL + '/' + S.file + "');") === -1) fail(ctx + ': self-canonical line missing');
  else ok(ctx + ' self-canonical line');
  if (html.indexOf('id="popularScenarios"') !== -1) fail(ctx + ': Popular Scenarios block must NOT be on a scenario page');
  else ok(ctx + ' no Popular Scenarios block');
  var bodySlug = html.match(/<body[^>]*data-calculator-slug="([^"]*)"/);
  eq(bodySlug ? bodySlug[1] : null, S.parent, 'data-calculator-slug');

  /* ---- tags, links ---- */
  if (!/<script[^>]*src="[^"]*viral-share\.min\.js"[^>]*defer[^>]*>|<script[^>]*defer[^>]*src="[^"]*viral-share\.min\.js"[^>]*>/.test(html)) {
    fail(ctx + ': viral-share.min.js defer tag missing');  // 2026-12-01 Semrush Batch 3
  } else ok(ctx + ' viral-share.min.js defer tag');
  if (html.indexOf('/' + S.parent + '.html') === -1) fail(ctx + ': parent flagship link missing');
  else ok(ctx + ' parent flagship link');
  if (html.indexOf(GUIDES[S.parent]) === -1) fail(ctx + ': relevant guide link missing (' + GUIDES[S.parent] + ')');
  else ok(ctx + ' relevant guide link');

  /* ---- number scan over every displayed scenario region ---- */
  var regions = {
    title: (html.match(/<title>([\s\S]*?)<\/title>/) || [])[1] || '',
    metaDescription: (descM && descM[1]) || '',
    pageTitle: extractById(html, 'pageTitle') || '',
    pageSubtitle: extractById(html, 'pageSubtitle') || '',
    heroLabel: extractById(html, 'heroLabel') || '',
    heroValue: extractById(html, 'heroValue') || '',
    heroSub: extractById(html, 'heroSub') || '',
    statCards: extractById(html, 'statCards') || '',
    chartCaption: extractById(html, 'chartCaption') || '',
    insight: extractById(html, 'insight') || '',
    scenarioAnswer: extractById(html, 'scenarioAnswer') || '',
    guideTitle: extractById(html, 'guideTitle') || '',
    guideToc: extractById(html, 'guideToc') || '',
    guideSections: extractById(html, 'guideSections') || '',
    guideFaqHeading: extractById(html, 'guideFaqHeading') || '',
    guideFaqs: extractById(html, 'guideFaqs') || '',
  };
  Object.keys(regions).forEach(function (name) {
    var before = failures.length;
    scanNumbers(regions[name], allowed, ctx + ' [' + name + ']');
    if (failures.length === before) ok(ctx + ' numbers [' + name + ']');
  });

  /* ---- forbidden strings + 224 backstop ---- */
  FORBIDDEN.forEach(function (f) {
    if (html.indexOf(f) !== -1) fail(ctx + ': forbidden string present: ' + JSON.stringify(f));
  });
  FORBIDDEN_WORD.forEach(function (re) {
    if (re.test(html)) fail(ctx + ': forbidden word present: ' + re);
  });
  if (html.indexOf('224') !== -1) fail(ctx + ': contains 224');
  else ok(ctx + ' forbidden/224 clean');
}

/* ---------- parents ---------- */
var PARENT_LINKS = {
  'dscr-calculator.html': [
    ['dscr-calculator-airbnb-str.html', 'DSCR for Airbnb & Short-Term Rentals'],
    ['dscr-calculator-duplex-multifamily.html', 'DSCR for a Duplex & Multifamily'],
    ['dscr-calculator-1-25-ratio-example.html', 'DSCR 1.25 Ratio Example'],
    ['dscr-calculator-300k-rental.html', 'DSCR for a $300K Rental'],
  ],
  'brrrr-calculator.html': [
    ['brrrr-calculator-200k-deal.html', 'BRRRR on a $200K Deal'],
    ['brrrr-calculator-75-ltv-refinance.html', 'BRRRR at 75% LTV Refinance'],
    ['brrrr-calculator-100-cash-out.html', 'BRRRR 100% Cash-Out'],
  ],
  'sba-loan-calculator.html': [
    ['sba-7a-loan-payment-250k.html', 'SBA 7(a) Payment on $250K'],
    ['sba-7a-loan-payment-500k.html', 'SBA 7(a) Payment on $500K'],
    ['sba-7a-loan-payment-1m.html', 'SBA 7(a) Payment on $1M'],
    ['sba-7a-2026-guaranty-fee-schedule.html', 'SBA 7(a) 2026 Guaranty Fee Schedule'],
  ],
  'coast-fire-calculator.html': [
    ['coast-fire-at-age-30.html', 'Coast FIRE at Age 30'],
    ['coast-fire-at-age-35.html', 'Coast FIRE at Age 35'],
    ['coast-fire-at-age-40.html', 'Coast FIRE at Age 40'],
    ['coast-fire-1-million-target.html', 'Coast FIRE: $1 Million Target'],
  ],
  'swp-calculator.html': [
    ['swp-calculator-500k-portfolio.html', 'SWP on a $500K Portfolio'],
    ['swp-calculator-1-million-portfolio.html', 'SWP on a $1M Portfolio'],
    ['swp-calculator-2-million-portfolio.html', 'SWP on a $2M Portfolio'],
  ],
};
function verifyParent(file, links) {
  var ctx = 'parent ' + file;
  var html = fs.readFileSync(path.join(SITE_DIR, file), 'utf8');
  var block = extractById(html, 'popularScenarios');
  if (block == null) { fail(ctx + ': Popular Scenarios block missing'); return; }
  var savePos = html.indexOf('id="saveExportLink"');
  var blockPos = html.indexOf('id="popularScenarios"');
  if (blockPos < savePos) fail(ctx + ': Popular Scenarios block is not after saveExportLink');
  else ok(ctx + ' block after saveExportLink');
  links.forEach(function (l) {
    if (block.indexOf('href="/' + l[0] + '"') === -1) fail(ctx + ': missing link to ' + l[0]);
    else if (block.indexOf('>' + l[1].replace(/&/g, '&amp;') + '<') === -1) fail(ctx + ': link label mismatch for ' + l[0]);
    else if (!fs.existsSync(path.join(SITE_DIR, l[0]))) fail(ctx + ': link target missing on disk: ' + l[0]);
    else ok(ctx + ' link ' + l[0]);
  });
  if (html.indexOf("'popularScenarios'") === -1) fail(ctx + ': hide-list entry missing');
  else ok(ctx + ' hide-list entry');
  FORBIDDEN.forEach(function (f) {
    if (html.indexOf(f) !== -1) fail(ctx + ': forbidden string present: ' + JSON.stringify(f));
  });
}

/* ---------- main ---------- */
function main() {
  if (B.SCENARIOS.length !== 18) { fail('expected 18 scenarios, got ' + B.SCENARIOS.length); process.exit(1); }
  B.SCENARIOS.forEach(verifyScenario);
  Object.keys(PARENT_LINKS).forEach(function (f) { verifyParent(f, PARENT_LINKS[f]); });

  /* fq-track.js MD5 unchanged */
  var md5 = crypto.createHash('md5').update(fs.readFileSync(path.join(SITE_DIR, 'fq-track.js'))).digest('hex');
  if (md5 !== FQ_TRACK_MD5) fail('fq-track.js MD5 changed: ' + md5);
  else ok('fq-track.js MD5 unchanged');

  /* sitemap / llms / build_catalog / sync_counts counts */
  var sitemap = fs.readFileSync(path.join(SITE_DIR, 'sitemap.xml'), 'utf8');
  if (sitemap.match(/<url>/g).length !== 65) fail('sitemap.xml <url> count is ' + (sitemap.match(/<url>/g) || []).length + ', expected 65');
  else ok('sitemap.xml 65 <url>');
  if (sitemap.match(/<loc>/g).length !== 65) fail('sitemap.xml <loc> count is ' + (sitemap.match(/<loc>/g) || []).length + ', expected 65');
  else ok('sitemap.xml 65 <loc>');
  B.SCENARIOS.forEach(function (S) {
    if (sitemap.indexOf('https://figurequick.com/' + S.file) === -1) fail('sitemap.xml missing ' + S.file);
  });
  ok('sitemap.xml contains all 18 scenario URLs');
  var llms = fs.readFileSync(path.join(SITE_DIR, 'llms.txt'), 'utf8');
  var llmsUrls = (llms.match(/https:\/\/figurequick\.com\//g) || []).length;
  if (llmsUrls !== 58) fail('llms.txt URL count is ' + llmsUrls + ', expected 58');
  else ok('llms.txt 58 URLs');
  if (llms.indexOf('# FigureQuick — 19 Free Calculators') === -1) fail('llms.txt header changed');
  else ok('llms.txt header still 19 Free Calculators');
  B.SCENARIOS.forEach(function (S) {
    if (llms.indexOf('https://figurequick.com/' + S.file) === -1) fail('llms.txt missing ' + S.file);
  });
  ok('llms.txt contains all 18 scenario URLs');
  var catalog = fs.readFileSync(path.join(ROOT, 'build_catalog.py'), 'utf8');
  var locsM = catalog.match(/SITEMAP_CANONICAL_LOCS = \[([\s\S]*?)\]/);
  var locCount = locsM ? (locsM[1].match(/'https:\/\//g) || []).length : 0;
  if (locCount !== 65) fail('SITEMAP_CANONICAL_LOCS has ' + locCount + ' entries, expected 65');
  else ok('SITEMAP_CANONICAL_LOCS 65 entries');
  if (catalog.indexOf('assert after == 65') === -1) fail('build_catalog.py step-7 assert 1 is not 65');
  if (catalog.indexOf("assert sm.count('<url>') == 65") === -1) fail('build_catalog.py step-7 assert 2 is not 65');
  if (catalog.indexOf('assert after == 44') !== -1 || catalog.indexOf("assert sm.count('<url>') == 44") !== -1) fail('build_catalog.py still has a 44 assert');
  else ok('build_catalog.py asserts are 65');
  var sync = fs.readFileSync(path.join(ROOT, 'sync_counts.py'), 'utf8');
  if (sync.indexOf('if m != 65:') === -1) fail('sync_counts.py expected count is not 65');
  else ok('sync_counts.py expects 65');

  /* Anchor figures (Phase 5, 2026-11-29): hand-typed literals from the
     published llms.txt prose — INDEPENDENT of cfg.compute(). The
     per-scenario checks above recompute from cfg.compute(), so a
     compute() regression that changed the baked page would pass them
     (page and recompute move together); these literals catch that:
     the baked HTML must still carry the published anchor numbers. */
  var ANCHOR_FIGURES = {
    'dscr-calculator-airbnb-str.html': ['1.33'],
    'dscr-calculator-duplex-multifamily.html': ['1.32'],
    'dscr-calculator-1-25-ratio-example.html': ['1.25'],
    'dscr-calculator-300k-rental.html': ['1.11'],
    'sba-7a-loan-payment-250k.html': ['$3,373', '$5,625'],
    'sba-7a-loan-payment-500k.html': ['$6,747', '$11,250'],
    'sba-7a-loan-payment-1m.html': ['$9,442', '$26,250'],
    'coast-fire-at-age-30.html': ['$161,488'],
    'coast-fire-at-age-35.html': ['$237,279'],
    'coast-fire-at-age-40.html': ['$348,641'],
    'coast-fire-1-million-target.html': ['$99,377'],
    'swp-calculator-500k-portfolio.html': ['$837,530'],
    'swp-calculator-1-million-portfolio.html': ['$4,050,334'],
    'swp-calculator-2-million-portfolio.html': ['$10,133,140'],
    'brrrr-calculator-200k-deal.html': ['$15,000'],
    'brrrr-calculator-75-ltv-refinance.html': ['$225,000'],
    'brrrr-calculator-100-cash-out.html': ['$7,500']
  };
  Object.keys(ANCHOR_FIGURES).forEach(function (file) {
    var html = fs.readFileSync(path.join(SITE_DIR, file), 'utf8');
    ANCHOR_FIGURES[file].forEach(function (lit) {
      if (html.indexOf(lit) === -1) fail('anchor figure missing in ' + file + ': ' + lit);
      else ok('anchor ' + file + ' ' + lit);
    });
  });

  console.log('\nverify_scenarios: ' + passes + ' checks passed, ' + failures.length + ' failures.');
  if (failures.length) {
    console.log('FAILURES:');
    failures.forEach(function (f, i) { console.log((i + 1) + '. ' + f); });
    process.exit(1);
  }
  console.log('ALL CHECKS PASSED');
}

main();
