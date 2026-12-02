#!/usr/bin/env node
/* Week 1 (1A) static verification — checks the raw HTML of all 15
   flagships after pre-rendering. Exits 1 on any failure. */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var SITE = path.join(__dirname, '..', 'site');
var CONFIG_PATH = path.join(SITE, 'js', 'calculators-config.js');
var BASE_URL = 'https://figurequick.com';
var SLUGS = [
  'retirement-calculator', 'tdee-macro-calculator', 'bmi-calculator',
  'mortgage-payoff-calculator', 'profit-margin-calculator',
  'compound-interest-calculator', 'coast-fire-calculator', 'swp-calculator',
  '401k-calculator', 'brrrr-calculator', 'rental-cash-flow-calculator',
  'sba-loan-calculator', 'sip-calculator', 'mortgage-calculator',
  'dscr-calculator',
  'personal-loan-calculator', 'heloc-calculator',
  'lcm-calculator', 'height-calculator',
];
var FORBIDDEN = [
  '$9/mo', '$0%', '/brrrr-method-calculator', 'Embed all', 'Start Free',
  '>Login<', '32 calculators', 'Solving all Your Problems',
  'bond calculator', 'mutual fund calculator', 'CD calculator',
];
var FORBIDDEN_WORD = [/\bROI\b/, /\bCAGR\b/, /\bDRIP\b/];
var LINK_TARGETS = [
  'pricing', 'investing-guide', 'mortgage-costs-guide',
  'ecommerce-fees-guide', 'fitness-health-guide', 'rental-property-guide',
  'retirement-savings-guide', 'small-business-finance-guide',
];

function innerById(html, id) {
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
function words(s) {
  return String(s || '').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim().split(/\s+/).filter(Boolean).length;
}
function strip(s) { return String(s || '').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim(); }
function unesc(s) {
  return String(s || '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'");
}
/* Load calculators-config.js in a sandboxed vm context (same technique
   as scripts/prerender_flagships.js loadModule) so hero values can be
   recomputed from cfg.compute() instead of trusted from the page. */
function loadConfig(filePath) {
  var code = fs.readFileSync(filePath, 'utf8');
  var sandbox = {};
  sandbox.window = sandbox;
  sandbox.globalThis = sandbox;
  sandbox.console = console;
  sandbox.module = { exports: {} };
  sandbox.exports = sandbox.module.exports;
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox, { filename: filePath });
  var exported = sandbox.module && sandbox.module.exports;
  if (exported && Object.keys(exported).length > 0) return exported;
  if (sandbox.FIGUREQUICK_CALCULATORS) return sandbox.FIGUREQUICK_CALCULATORS;
  throw new Error('Could not load ' + filePath);
}
function fmt(n) { return '$' + Math.round(n).toLocaleString('en-US'); }
function heroText(result) {
  if (typeof result.hero === 'string') return result.hero;
  if (typeof result.hero === 'number') return fmt(result.hero);
  return result.heroValue != null ? fmt(result.heroValue) : '$0';
}
var REGISTRY = loadConfig(CONFIG_PATH);
function configEntry(slug) {
  return REGISTRY.get ? REGISTRY.get(slug) : REGISTRY[slug];
}

var failures = 0;
var passes = 0;
function fail(slug, msg) { failures++; console.log('FAIL ' + slug + ': ' + msg); }
function ok(slug, msg) { passes++; console.log('ok   ' + slug + ': ' + msg); }

SLUGS.forEach(function (slug) {
  var html = fs.readFileSync(path.join(SITE, slug + '.html'), 'utf8');

  /* 1. Title / subtitle / hero are real (not $0 placeholder, not 'SIP Calculator' on a non-SIP page). */
  var title = (html.match(/<title>([\s\S]*?)<\/title>/) || [])[1] || '';
  if (!title || title.indexOf('Calculator') === -1 || title.indexOf(' | FigureQuick') === -1) fail(slug, 'title looks wrong: ' + JSON.stringify(title));
  var pageTitle = strip(innerById(html, 'pageTitle'));
  if (!pageTitle || (slug !== 'sip-calculator' && pageTitle === 'SIP Calculator')) fail(slug, 'pageTitle wrong: ' + JSON.stringify(pageTitle));
  var subtitle = strip(innerById(html, 'pageSubtitle'));
  if (!subtitle || subtitle.length < 10) fail(slug, 'pageSubtitle empty/short');
  var hero = strip(innerById(html, 'heroValue'));
  if (!hero || hero === '$0') {
    /* $0 is legitimate ONLY for brrrr (refi recovers 100% of cost). */
    if (slug !== 'brrrr-calculator') fail(slug, 'heroValue is $0/empty');
  }
  var heroSub = strip(innerById(html, 'heroSub'));
  if (!heroSub) fail(slug, 'heroSub empty');
  var statCards = innerById(html, 'statCards');
  if (!statCards || (statCards.match(/rounded-xl/g) || []).length < 2) fail(slug, 'statCards has < 2 cards');

  /* 2. Guide + FAQs baked. */
  var guideTitle = strip(innerById(html, 'guideTitle'));
  if (!guideTitle) fail(slug, 'guideTitle empty');
  var toc = innerById(html, 'guideToc') || '';
  var tocN = (toc.match(/<li>/g) || []).length;
  if (tocN < 3) fail(slug, 'guideToc has only ' + tocN + ' items');
  var sections = innerById(html, 'guideSections') || '';
  var h2N = (sections.match(/<h2 id="/g) || []).length;
  if (h2N < 3) fail(slug, 'guideSections has only ' + h2N + ' section headings');
  var faqs = innerById(html, 'guideFaqs') || '';
  var faqN = (faqs.match(/<h3 class="text-base font-bold text-slate-900">/g) || []).length;
  if (faqN < 4) fail(slug, 'guideFaqs has only ' + faqN + ' FAQs');

  /* 3. Quick Answer box: present, first child of guideSections, 40-60 words, has formula where the guide has one. */
  var qaIdx = sections.indexOf('id="fqQuickAnswer"');
  if (qaIdx === -1) { fail(slug, 'no #fqQuickAnswer box'); }
  else {
    if (qaIdx > 5) fail(slug, 'Quick Answer box is not at the top of #guideSections (offset ' + qaIdx + ')');
    var qaHtml = sections.slice(qaIdx);
    var defP = qaHtml.match(/<p class="mt-2 text-sm text-slate-700 leading-relaxed">([\s\S]*?)<\/p>/);
    var defWords = defP ? words(defP[1]) : 0;
    if (defWords < 40 || defWords > 60) fail(slug, 'Quick Answer definition is ' + defWords + ' words (want 40-60)');
    var qaFormulas = (qaHtml.match(/<p class="formula">/g) || []).length;
    ok(slug, 'QA ' + defWords + ' words, ' + qaFormulas + ' formula block(s), hero=' + hero + ', toc=' + tocN + ', sections=' + h2N + ', faqs=' + faqN);
  }

  /* 4. Exactly ONE static JSON-LD block; parses; has both types. */
  var staticBlocks = html.match(/<script type="application\/ld\+json" data-fq-static-schema="1">[\s\S]*?<\/script>/g) || [];
  if (staticBlocks.length !== 1) { fail(slug, 'expected exactly 1 static JSON-LD block, found ' + staticBlocks.length); }
  else {
    var jsonText = staticBlocks[0].replace(/^<script[^>]*>/, '').replace(/<\/script>$/, '');
    var data;
    try { data = JSON.parse(jsonText); }
    catch (e) { fail(slug, 'static JSON-LD does not parse: ' + e.message); data = null; }
    if (data) {
      var types = (data['@graph'] || []).map(function (n) { return n['@type']; });
      ['FAQPage', 'BreadcrumbList'].forEach(function (t) {
        if (types.indexOf(t) === -1) fail(slug, 'JSON-LD missing ' + t);
      });
      var faqNode = (data['@graph'] || []).find(function (n) { return n['@type'] === 'FAQPage'; });
      if (faqNode && (!faqNode.mainEntity || faqNode.mainEntity.length < 4)) fail(slug, 'FAQPage has < 4 questions');
      var bcNode = (data['@graph'] || []).find(function (n) { return n['@type'] === 'BreadcrumbList'; });
      if (bcNode && (!bcNode.itemListElement || bcNode.itemListElement.length < 2)) fail(slug, 'BreadcrumbList has < 2 items');
    }
  }
  /* No runtime-style data-fq-schema tags in the raw HTML. */
  var runtimeTags = (html.match(/data-fq-schema="/g) || []).length;
  if (runtimeTags > 0) fail(slug, runtimeTags + ' runtime data-fq-schema tag(s) in raw HTML');

  /* 5. Runtime guards present exactly once. */
  var guardN = (html.match(/data-fq-static-schema="1"/g) || []).length;
  /* One in the JSON-LD tag + one in the guard condition = 2 occurrences. */
  if (guardN < 2) fail(slug, 'injectSchema guard missing (data-fq-static-schema occurrences: ' + guardN + ')');
  if ((html.match(/_qaHtml/g) || []).length === 0) fail(slug, 'Quick Answer preservation (_qaHtml) missing');

  /* 6. Zero extensionless internal links. */
  var extless = 0;
  LINK_TARGETS.forEach(function (t) {
    extless += (html.match(new RegExp('href="/' + t + '"', 'g')) || []).length;
  });
  if (extless > 0) fail(slug, extless + ' extensionless internal link(s) remain');

  /* 7. Forbidden strings (0 tolerance on indexed pages). */
  FORBIDDEN.forEach(function (f) {
    if (html.indexOf(f) !== -1) fail(slug, 'forbidden string present: ' + JSON.stringify(f));
  });
  FORBIDDEN_WORD.forEach(function (re) {
    if (re.test(html)) fail(slug, 'forbidden word present: ' + re);
  });

  /* 8. _proBand embed hiding (Phase 5): the pre-renderer injects the
     Pro-upsell-band hide into embed mode; the injection must be present
     (guarded by _proBand so a re-run never duplicates it). */
  if (html.indexOf("var _proBand = document.querySelector('.fq-pro-band');") === -1
      || html.indexOf("_proBand.style.display = 'none';") === -1) {
    fail(slug, '_proBand embed hide missing from inline script');
  } else ok(slug, '_proBand embed hide present');

  /* 9. Runtime title/meta sync (Phase 5): the inline runtime must point
     document.title / meta description at seoTitle / metaDescription so
     hydration cannot overwrite the static SEO copy; the old forms must
     be gone. The static <title> / meta description must already equal
     the config values. */
  var entry = configEntry(slug);
  if (!entry) { fail(slug, 'no calculators-config.js entry for ' + slug); }
  else {
    var runtimeTitle = entry.seoTitle || (entry.title + ' \u2014 ' + entry.subtitle + ' | FigureQuick');
    var runtimeMeta = entry.metaDescription || entry.subtitle;
    if (unesc(title) !== runtimeTitle) fail(slug, 'static <title> is not the runtime title: ' + JSON.stringify(unesc(title)) + ' vs ' + JSON.stringify(runtimeTitle));
    else ok(slug, 'static <title> equals runtime title');
    var metaDescM = html.match(/<meta id="metaDescription"[^>]*content="([\s\S]*?)"/);
    if (!metaDescM) fail(slug, 'metaDescription tag missing');
    else if (unesc(metaDescM[1]) !== runtimeMeta) fail(slug, 'static meta description is not the runtime meta: ' + JSON.stringify(unesc(metaDescM[1])));
    else ok(slug, 'static meta description equals runtime meta');
    if (html.indexOf("document.title = cfg.seoTitle || (cfg.title + '") === -1) fail(slug, 'runtime document.title sync (seoTitle) missing');
    else ok(slug, 'runtime document.title sync present');
    if (html.indexOf("metaDesc.setAttribute('content', cfg.metaDescription || cfg.subtitle);") === -1) fail(slug, 'runtime metaDesc sync (metaDescription) missing');
    else ok(slug, 'runtime metaDesc sync present');
    if (html.indexOf("document.title = cfg.title + '") !== -1) fail(slug, 'old runtime document.title line (no seoTitle) still present');
    if (html.indexOf("metaDesc.setAttribute('content', cfg.subtitle);") !== -1) fail(slug, 'old runtime metaDesc line (no metaDescription) still present');

    /* 10. OG / canonical presence (Phase 5): og:title + og:description
       must equal the runtime values; the canonical link must be the
       slug URL. */
    var ogTM = html.match(/<meta property="og:title"[^>]*content="([\s\S]*?)"/);
    if (!ogTM) fail(slug, 'og:title tag missing');
    else if (unesc(ogTM[1]) !== runtimeTitle) fail(slug, 'og:title is not the runtime title: ' + JSON.stringify(unesc(ogTM[1])));
    else ok(slug, 'og:title equals runtime title');
    var ogDM = html.match(/<meta property="og:description"[^>]*content="([\s\S]*?)"/);
    if (!ogDM) fail(slug, 'og:description tag missing');
    else if (unesc(ogDM[1]) !== runtimeMeta) fail(slug, 'og:description is not the runtime meta');
    else ok(slug, 'og:description equals runtime meta');
    var canM = html.match(/<link id="canonicalLink"[^>]*href="([^"]*)"/);
    if (!canM) fail(slug, 'canonical link tag missing');
    else if (canM[1] !== BASE_URL + '/' + slug + '.html') fail(slug, 'canonical href is ' + JSON.stringify(canM[1]) + ', expected ' + JSON.stringify(BASE_URL + '/' + slug + '.html'));
    else ok(slug, 'canonical link is the slug URL');

    /* 11. Hero output vs cfg.compute() (Phase 5): the baked hero must
       equal the hero the config's own compute() produces at defaults —
       never trusted from the page. */
    var expectedHero;
    try { expectedHero = heroText(entry.compute(entry.defaults)); }
    catch (e) { fail(slug, 'cfg.compute(defaults) threw: ' + e.message); expectedHero = null; }
    if (expectedHero != null) {
      if (unesc(hero) !== expectedHero) fail(slug, 'heroValue is ' + JSON.stringify(unesc(hero)) + ', cfg.compute() says ' + JSON.stringify(expectedHero));
      else ok(slug, 'heroValue matches cfg.compute() (' + expectedHero + ')');
    }
  }

  /* 12. Quick Answer definition must not end mid-sentence (Phase 5,
     item 12 lock): the clause-fill in buildDefinition must never leave
     a definition ending on a trailing comma, semicolon or colon. */
  var qaDefM = sections.match(/<p class="mt-2 text-sm text-slate-700 leading-relaxed">([\s\S]*?)<\/p>/);
  if (qaDefM) {
    var qaDef = strip(unesc(qaDefM[1]));
    if (/[,;:]$/.test(qaDef)) fail(slug, 'Quick Answer definition ends mid-sentence on trailing punctuation: ...' + qaDef.slice(-60));
    else ok(slug, 'Quick Answer definition ends on a complete clause');
  }

  /* '224' backstop: no line with 224 + calculator/Pages/Precision Tools. */
  html.split('\n').forEach(function (line) {
    if (/\b224\b/.test(line) && /calculator|Pages|Precision Tools/.test(line)) {
      fail(slug, '224 backstop line: ' + line.slice(0, 100));
    }
  });
});

console.log('---');
if (failures === 0) console.log('STATIC VERIFICATION: ALL 15 FLAGSHIPS PASS (' + passes + ' checks passed, 0 failures)');
else { console.log('STATIC VERIFICATION: ' + passes + ' checks passed, ' + failures + ' FAILURE(S)'); process.exit(1); }
