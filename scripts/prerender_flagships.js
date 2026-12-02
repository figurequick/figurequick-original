#!/usr/bin/env node
/* ============================================================
   FigureQuick — prerender_flagships.js
   Week 1 (1A) of the Viral Backlink Engine & SEO Domination Build.

   Bakes real static HTML into the 15 flagship calculator pages so
   Googlebot (first wave) and non-JS AI crawlers (GPTBot,
   PerplexityBot, ClaudeBot) read complete content on first byte.

   Loads site/js/calculators-config.js and
   site/js/calculators-guides.js in a sandboxed Node `vm` context,
   computes each flagship's default values (cfg.compute(defaults)),
   and rewrites the 15 flagship .html files in place.

   Per page it:
     1. Sets <title> to entry.seoTitle (Jacob's verbatim SEO title),
        the meta description to entry.metaDescription, og:title to
        the SEO title and og:description to the meta, and the
        canonical link to the slug URL. The page's inline runtime
        title/meta lines are likewise pointed at seoTitle /
        metaDescription so hydration cannot overwrite the static
        copy. entry.title is the verbatim H1; entry.subtitle is
        the visible page subtitle (unchanged).
     2. Fills pageTitle / pageSubtitle / workspaceHeading /
        heroLabel / heroValue / heroSub / statCards with the real
        values the runtime would render at defaults.
     3. Bakes the full Section 10 guide (guideTitle, guideToc,
        guideSections) and FAQs (guideFaqs) into the raw HTML,
        reproducing the runtime's exact markup (same escaping,
        same attribute order) so hydration is a byte-identical
        no-op.
     4. Injects a 40-60 word "Quick Answer & Formula" box at the
        top of #guideSections (definition from the guide's "What
        It Is" section + the exact <p class="formula"> equation).
        The runtime's renderGuideSections is guarded to preserve
        this box across hydration (it is not part of the runtime's
        section output).
     5. Injects ONE static JSON-LD block
        (<script type="application/ld+json"
        data-fq-static-schema="1">) into <head> with an @graph
        containing FAQPage + BreadcrumbList.
        Guards the runtime registry.injectSchema(slug) call so it
        skips injection when the static block exists.
     6. Standardizes extensionless internal links to canonical
        .html URLs (e.g. /pricing -> /pricing.html).

   Idempotent: re-running produces identical output (existing
   static blocks are replaced, guards are not duplicated, links
   already ending in .html are untouched).

   READ-ONLY inputs: calculators-config.js, calculators-guides.js
   (loaded, never modified). Calculator math is never touched —
   values come from cfg.compute() itself.
   ============================================================ */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var ROOT = path.resolve(__dirname, '..');
var SITE_DIR = path.join(ROOT, 'site');
var CONFIG_PATH = path.join(SITE_DIR, 'js', 'calculators-config.js');
var GUIDES_PATH = path.join(SITE_DIR, 'js', 'calculators-guides.js');
var BASE_URL = 'https://figurequick.com';

/* The 15 flagships (file names add -calculator.html). */
var SLUGS = [
  'retirement-calculator',
  'tdee-macro-calculator',
  'bmi-calculator',
  'mortgage-payoff-calculator',
  'profit-margin-calculator',
  'compound-interest-calculator',
  'coast-fire-calculator',
  'swp-calculator',
  '401k-calculator',
  'brrrr-calculator',
  'rental-cash-flow-calculator',
  'sba-loan-calculator',
  'sip-calculator',
  'mortgage-calculator',
  'dscr-calculator',
  'personal-loan-calculator',
  'heloc-calculator',
  'lcm-calculator',
  'height-calculator',
];

/* Category -> hub page for the BreadcrumbList. */
var HUBS = {
  'investing':    { slug: 'investing-calculators',      name: 'Investing Calculators' },
  'real-estate':  { slug: 'real-estate-calculators',    name: 'Real Estate Calculators' },
  'business':     { slug: 'small-business-calculators', name: 'Small Business Calculators' },
  'fitness':      { slug: 'fitness-health-calculators', name: 'Fitness & Health Calculators' },
};

/* Phase 2 M3 (2026-11-30): sticky mobile mini-result bar (#fqMobileResultBar).
   Inserted once before </body> on each flagship (idempotent: skipped when
   already present). The bar shows only at <=768px, only after the hero
   result card has been seen and then scrolls out of view (IntersectionObserver),
   and never in ?embed=1 (URL check + body.embed-mode CSS). Its script READS
   #heroLabel/#heroValue text only (MutationObserver + input listener) and
   scrolls to the result card -- it NEVER assigns .value to any calculator
   field (the build's form-field write guard would fail otherwise). The
   scenario builder clones flagship HTML, so the 18 scenario pages inherit
   the bar on their next regenerate. CSS lives in site/css/styles.min.css. */
var FQ_MOBILE_BAR = "<!-- Phase 2 M3 (2026-11-30): sticky mobile mini-result bar -->\n<div id=\"fqMobileResultBar\" role=\"status\" aria-live=\"polite\"><div class=\"fq-bar-text\"><span id=\"fqBarLabel\"></span><span id=\"fqBarValue\"></span></div><button id=\"fqBarJump\" type=\"button\">View Result \u2191</button></div>\n<script>(function(){'use strict';var bar=document.getElementById('fqMobileResultBar');var labelEl=document.getElementById('fqBarLabel');var valueEl=document.getElementById('fqBarValue');var jump=document.getElementById('fqBarJump');var hero=document.getElementById('heroValue');var heroLabel=document.getElementById('heroLabel');if(!bar||!hero||!jump){return;}try{if(new URLSearchParams(window.location.search).get('embed')==='1'){return;}}catch(e){}var card=hero.parentElement;function sync(){if(heroLabel){labelEl.textContent=heroLabel.textContent||'';}valueEl.textContent=hero.textContent||'';}sync();try{var mo=new MutationObserver(sync);mo.observe(hero,{childList:true,characterData:true,subtree:true});if(heroLabel){mo.observe(heroLabel,{childList:true,characterData:true,subtree:true});}}catch(e){}document.addEventListener('input',sync,true);var seen=false;var shown=false;function setShown(v){if(v===shown){return;}shown=v;if(v){bar.classList.add('fq-bar-visible');}else{bar.classList.remove('fq-bar-visible');}}if('IntersectionObserver' in window&&card){new IntersectionObserver(function(entries){var e=entries[0];if(e.isIntersecting){seen=true;}setShown(seen&&!e.isIntersecting);},{threshold:0}).observe(card);}jump.addEventListener('click',function(){if(card&&card.scrollIntoView){card.scrollIntoView({behavior:'smooth',block:'start'});}});})();</script>";

/* Extensionless internal link targets that have a .html file. */
var LINK_TARGETS = [
  'pricing',
  'investing-guide',
  'mortgage-costs-guide',
  'ecommerce-fees-guide',
  'fitness-health-guide',
  'rental-property-guide',
  'retirement-savings-guide',
  'small-business-finance-guide',
];

/* ---------- helpers replicating the runtime exactly ---------- */

/* Flagship inline esc() — escapes & < > " ' (single quote -> &#39;).
   This is the esc used by the flagship pages' render code; the
   pre-renderer must use it (not the config's esc, which skips
   the single quote) so pre-rendered HTML is byte-identical. */
function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
}

/* Config stripTags() — used for FAQ answers inside JSON-LD. */
function stripTags(s) {
  return String(s).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
}

/* Config fmt() — '$' + rounded, en-US grouped. */
function fmt(n) {
  return '$' + Math.round(n).toLocaleString('en-US');
}

/* Flagship cardToneClass() — exact classes from the pages. */
function cardToneClass(tone) {
  if (tone === 'green' || tone === 'positive' || tone === 'good' || tone === 'emerald') {
    return {
      box: 'rounded-xl bg-emerald-50 border border-emerald-200 p-4',
      label: 'text-xs font-semibold uppercase tracking-wide text-emerald-700',
      value: 'mt-1 text-xl font-extrabold text-emerald-600 tabular-nums',
    };
  }
  if (tone === 'red' || tone === 'negative' || tone === 'bad' || tone === 'rose') {
    return {
      box: 'rounded-xl bg-rose-50 border border-rose-200 p-4',
      label: 'text-xs font-semibold uppercase tracking-wide text-rose-700',
      value: 'mt-1 text-xl font-extrabold text-rose-600 tabular-nums',
    };
  }
  return {
    box: 'rounded-xl bg-slate-50 border border-slate-200 p-4',
    label: 'text-xs font-semibold uppercase tracking-wide text-slate-500',
    value: 'mt-1 text-xl font-extrabold text-slate-900 tabular-nums',
  };
}

/* Flagship heroText() — same logic as the pages' render(). */
function heroText(result) {
  if (typeof result.hero === 'string') return result.hero;
  if (typeof result.hero === 'number') return fmt(result.hero);
  return result.heroValue != null ? fmt(result.heroValue) : '$0';
}

/* Count words (whitespace-separated tokens). */
function wordCount(s) {
  return String(s || '').trim().split(/\s+/).filter(Boolean).length;
}

/* ---------- vm loading ---------- */

/* Load a config/guides file in a sandboxed vm context and return
   its module.exports (falling back to the window global). The
   files are IIFEs that read `window` / `module` / `document`;
   the sandbox provides window (= the sandbox itself), module,
   exports and console, and leaves `document` undefined so the
   config's DOCUMENT is null (injectSchema is never called here). */
function loadModule(filePath, windowName) {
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
  if (sandbox[windowName]) return sandbox[windowName];
  throw new Error('Could not load ' + filePath + ' (no exports, no ' + windowName + ')');
}

/* ---------- HTML surgery ---------- */

/* Replace the inner HTML of the element with the given id, using
   depth counting so nested elements with the same tag name
   (e.g. a <div> inside #guideSections) are handled. Returns
   { html, changed }. The element's opening tag and id are kept. */
function replaceInnerById(html, id, newInner) {
  var safeId = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  var openRe = new RegExp('<([a-zA-Z][a-zA-Z0-9]*)\\b[^>]*\\bid="' + safeId + '"[^>]*>', 'i');
  var m = openRe.exec(html);
  if (!m) return { html: html, changed: false };
  var tag = m[1].toLowerCase();
  var openEnd = m.index + m[0].length;
  var scanRe = new RegExp('<(/?)' + tag + '(\\s[^>]*)?>', 'gi');
  scanRe.lastIndex = openEnd;
  var depth = 1;
  var match;
  while ((match = scanRe.exec(html)) !== null) {
    if (match[1] === '/') {
      depth--;
      if (depth === 0) {
        return {
          html: html.slice(0, openEnd) + newInner + html.slice(match.index),
          changed: true,
        };
      }
    } else {
      depth++;
    }
  }
  return { html: html, changed: false };
}

/* ---------- Quick Answer box ---------- */

/* Build the "Quick Answer & Formula" box from the guide:
   definition = opening sentences of the "What It Is" section
   (40-60 words), formula = the exact <p class="formula"> blocks
   from the formula section, verbatim.
   Word targeting: take whole sentences until the count reaches
   40; if the sentence that crosses 40 would push past 60,
   fill the remainder with its clauses (split on , ; : or an
   em dash) so the box lands in 40-60 words with complete
   thoughts — never a mid-word or mid-clause cut.
   Note: 4 guides (retirement, bmi, compound-interest, mortgage)
   have no <p class="formula"> block anywhere — their equation
   is inline in the definition prose itself (bmi, compound,
   mortgage) or described conceptually (retirement), so no
   separate formula block is emitted for them. */
function buildDefinition(whatHtml) {
  var defText = stripTags(whatHtml || '');
  /* Decimal guard (2026-11-29, Worker 2B): the sentence splitter below
     treats every '.' as a sentence end, so "18.5" was split into
     "18. 5" in the baked Quick Answer (BMI). Hide digit-decimal-digit
     points behind a placeholder before splitting and restore them in
     the returned text. */
  var DEC = '\u0001';
  defText = defText.replace(/(\d)\.(\d)/g, '$1' + DEC + '$2');
  var sentences = (defText.match(/[^.!?]+[.!?]+/g) || [defText]).map(function (s) {
    return s.trim();
  }).filter(Boolean);
  if (sentences.length === 0) return { def: '', words: 0 };

  /* Find the smallest sentence prefix reaching >= 40 words. */
  var cum = 0;
  var cut = sentences.length;
  for (var i = 0; i < sentences.length; i++) {
    cum += wordCount(sentences[i]);
    if (cum >= 40) { cut = i + 1; break; }
  }
  var chosen = sentences.slice(0, cut);
  var total = chosen.reduce(function (a, s) { return a + wordCount(s); }, 0);

  if (total > 60 && chosen.length > 0) {
    /* The last sentence overshoots: keep the earlier sentences
       and fill the remainder with that sentence's clauses. */
    var base = chosen.slice(0, -1);
    var baseWords = base.reduce(function (a, s) { return a + wordCount(s); }, 0);
    var last = chosen[chosen.length - 1];
    var clauses = last.split(/(?<=[,;:])\s+/).map(function (c) { return c.trim(); }).filter(Boolean);
    /* If the sentence has no clause boundary, fall back to
       splitting on ' — ' (em dash with spaces). */
    if (clauses.length < 2) {
      clauses = last.split(/\s+[—–]\s+/).map(function (c) { return c.trim(); }).filter(Boolean);
    }
    var filled = base.slice();
    var filledWords = baseWords;
    for (var j = 0; j < clauses.length; j++) {
      var cw = wordCount(clauses[j]);
      if (filledWords + cw > 60 && filledWords >= 40) break;
      filled.push(clauses[j]);
      filledWords += cw;
      if (filledWords >= 40) break;
    }
    /* If clause-filling still left us short (single long clause),
       keep the whole last sentence — a complete thought beats a
       fragment. */
    if (filledWords < 40) {
      chosen = base.concat([last]);
      total = baseWords + wordCount(last);
    } else {
      chosen = filled;
      total = filledWords;
    }
  }

  /* Phase 5 (2026-11-29): the clause-fill can end the definition on a
     trailing comma/semicolon/colon — the clause boundary keeps its
     punctuation, so e.g. SIP ended "...invest a large lump sum,",
     BRRRR "...renovate it,", 401k "...grow tax-deferred;". The
     trailing [,;:] is stripped so the box never ends mid-sentence.
     Word count is unchanged (punctuation only) and whole-sentence
     definitions (ending . ! ?) are untouched. */
  return { def: chosen.join(' ').split(DEC).join('.').replace(/[,;:]\s*$/, ''), words: total };
}

function buildQuickAnswer(guide, entry) {
  var sections = guide.sections || [];
  var what = null;
  var formulaSec = null;
  sections.forEach(function (s) {
    if (/-what$/.test(s.id || '')) what = s;
    if (/-formula$/.test(s.id || '')) formulaSec = s;
  });
  if (!what) what = sections[0] || { html: '' };

  /* Verbatim override (2026-11-29, Worker 2B): when the config entry
     carries quickAnswer, it is used word-for-word, bypassing the
     sentence derivation (TDEE). */
  var def = (entry && entry.quickAnswer)
    ? { def: entry.quickAnswer, words: wordCount(entry.quickAnswer) }
    : buildDefinition(what.html);

  var formulaHtml = '';
  if (formulaSec) {
    var blocks = (formulaSec.html || '').match(/<p class="formula">[\s\S]*?<\/p>/g) || [];
    formulaHtml = blocks.join('');
  }

  var box =
    '<div id="fqQuickAnswer" class="not-prose rounded-xl border border-emerald-200 bg-emerald-50 px-5 py-4 my-6">'
    + '<p class="text-sm font-bold text-emerald-800">Quick Answer &amp; Formula</p>'
    + '<p class="mt-2 text-sm text-slate-700 leading-relaxed">' + esc(def.def) + '</p>'
    + formulaHtml
    + '</div>';

  return {
    box: box,
    defWords: def.words,
    formulaBlocks: (formulaHtml.match(/<p class="formula">/g) || []).length,
  };
}

/* ---------- JSON-LD ---------- */

function buildJsonLd(entry, guide, slug) {
  var url = BASE_URL + '/' + slug + '.html';
  var today = new Date().toISOString().slice(0, 10);

  var runtimeTitle = entry.seoTitle || (entry.title + ' \u2014 ' + entry.subtitle + ' | FigureQuick');
  var runtimeMeta = entry.metaDescription || entry.subtitle;

  /* WebPage node as @graph[0] (Dec 1 Final Blocker standard, restored
     Dec 2): the pre-renderer used to emit only FAQPage + BreadcrumbList,
     so its own rewrite stripped the hand-added WebPage node from all 19
     flagships on the next run (found by Step 4 verification: mortgage
     @graph had lost its WebPage node vs the Dec 1 16:34 Final Blocker
     state). Emitting it here makes the node survive future runs.
     Structure is the Final Blocker standard: @id = canonical +
     '#webpage', name = exact <title> verbatim (the config seoTitle
     carries the raw &, matching the HTML-decoded-& convention),
     description = exact meta description verbatim, plus the isPartOf
     WebSite block. */
  var webpage = {
    '@type': 'WebPage',
    '@id': url + '#webpage',
    url: url,
    name: runtimeTitle,
    description: runtimeMeta,
    isPartOf: {
      '@type': 'WebSite',
      '@id': BASE_URL + '/#website',
      name: 'FigureQuick',
      url: BASE_URL + '/'
    }
  };

  var faq = {
    '@type': 'FAQPage',
    mainEntity: (entry.faqs || []).map(function (f) {
      return {
        '@type': 'Question',
        name: f.q,
        acceptedAnswer: { '@type': 'Answer', text: stripTags(f.a) },
      };
    }),
  };

  var items = [
    { '@type': 'ListItem', position: 1, name: 'Home', item: BASE_URL + '/' },
  ];
  var hub = HUBS[entry.category];
  if (hub) {
    items.push({
      '@type': 'ListItem',
      position: 2,
      name: hub.name,
      item: BASE_URL + '/' + hub.slug + '.html',
    });
  }
  items.push({
    '@type': 'ListItem',
    position: items.length + 1,
    name: entry.title,
    item: url,
  });
  var breadcrumb = { '@type': 'BreadcrumbList', itemListElement: items };

  var graph = {
    '@context': 'https://schema.org',
    '@graph': [webpage, faq, breadcrumb],
  };

  /* Personal-loan HowTo (spec extra_schema, build_catalog.py:16791):
     the only HowTo among the flagships; the pre-render stripped it
     together with the WebPage node. Its SoftwareApplication sibling in
     the same extra_schema is deliberately NOT re-emitted (Semrush P1:
     zero real ratings — never emit a rating-less SoftwareApplication).
     Order note: the Dec 1 hand-built personal-loan block ordered the
     nodes [WebPage, BreadcrumbList, FAQPage, HowTo]; the generator
     emits [WebPage, FAQPage, BreadcrumbList, HowTo] uniformly — the
     node SET is identical, @graph order is not semantically meaningful
     and no gate checks it. */
  if (slug === 'personal-loan-calculator') {
    graph['@graph'].push({
      '@type': 'HowTo',
      name: 'How to calculate a personal loan payment',
      step: [
        { '@type': 'HowToStep', text: 'Enter the loan amount, annual interest rate, and loan term in years, then click Calculate.' },
        { '@type': 'HowToStep', text: 'The calculator works out your monthly payment, total interest, and total paid.' },
        { '@type': 'HowToStep', text: 'An origination fee is taken out of the loan when it is paid out, so less reaches your account, and the fee raises the true APR.' },
        { '@type': 'HowToStep', text: 'A $15,000 loan at 9% over 5 years costs $311.38 a month and $3,682.52 in total interest, and a 5% origination fee raises the true APR to 11.22%.' }
      ]
    });
  }

  return '<script type="application/ld+json" data-fq-static-schema="1">'
    + JSON.stringify(graph, null, 2)
    + '</script>';
}

/* ---------- per-slug pre-render ---------- */

function prerenderSlug(slug, registry, guides) {
  var entry = registry.get ? registry.get(slug) : registry[slug];
  if (!entry) throw new Error('No config entry for ' + slug);
  var guide = guides[entry.guideKey] || guides[slug] || {};
  if (!guide.sections) throw new Error('No guide sections for ' + slug + ' (guideKey ' + entry.guideKey + ')');
  var result = entry.compute(entry.defaults);

  var filePath = path.join(SITE_DIR, slug + '.html');
  var html = fs.readFileSync(filePath, 'utf8');
  var report = { slug: slug, changes: [], warnings: [] };

  function setInner(id, newInner, label) {
    var r = replaceInnerById(html, id, newInner);
    if (!r.changed) {
      report.warnings.push('element #' + id + ' not found (skipped ' + label + ')');
      return;
    }
    html = r.html;
    report.changes.push(label);
  }

  /* 1. <title> = runtime title (not the raw short title). */
  var runtimeTitle = entry.seoTitle || (entry.title + ' \u2014 ' + entry.subtitle + ' | FigureQuick');
  if (!/<title>[\s\S]*?<\/title>/.test(html)) {
    report.warnings.push('<title> not found');
  } else {
    html = html.replace(/<title>[\s\S]*?<\/title>/, '<title>' + esc(runtimeTitle) + '</title>');
    report.changes.push('title');
  }

  /* Meta description + canonical = runtime values. */
  if (/<meta id="metaDescription"[^>]*>/.test(html)) {
    html = html.replace(
      /<meta id="metaDescription"[^>]*>/,
      '<meta id="metaDescription" name="description" content="' + esc(entry.metaDescription || entry.subtitle) + '">'
    );
    report.changes.push('metaDescription');
  } else {
    report.warnings.push('metaDescription tag not found');
  }
  /* og:title / og:description = SEO title / meta (the runtime never
     touches og tags, so the static values are what crawlers see). */
  if (/<meta property="og:title"[^>]*>/.test(html)) {
    html = html.replace(
      /<meta property="og:title"[^>]*>/,
      '<meta property="og:title" content="' + esc(runtimeTitle) + '">'
    );
    report.changes.push('ogTitle');
  } else {
    report.warnings.push('og:title tag not found');
  }
  if (/<meta property="og:description"[^>]*>/.test(html)) {
    html = html.replace(
      /<meta property="og:description"[^>]*>/,
      '<meta property="og:description" content="' + esc(entry.metaDescription || entry.subtitle) + '">'
    );
    report.changes.push('ogDescription');
  } else {
    report.warnings.push('og:description tag not found');
  }
  if (/<link id="canonicalLink"[^>]*>/.test(html)) {
    html = html.replace(
      /<link id="canonicalLink"[^>]*>/,
      '<link id="canonicalLink" rel="canonical" href="' + BASE_URL + '/' + slug + '.html">'
    );
    report.changes.push('canonicalLink');
  } else {
    report.warnings.push('canonicalLink tag not found');
  }

  /* Runtime head sync: each flagship's inline script recomposes
     document.title and the meta description from the config on
     load. Point it at seoTitle / metaDescription so hydration
     cannot overwrite the static SEO copy. Idempotent: the new
     form is detected and left alone on re-runs. */
  var titleSyncOld = "document.title = cfg.title + ' \u2014 ' + cfg.subtitle + ' | FigureQuick';";
  var titleSyncNew = "document.title = cfg.seoTitle || (cfg.title + ' \u2014 ' + cfg.subtitle + ' | FigureQuick');";
  if (html.indexOf(titleSyncNew) === -1) {
    if (html.indexOf(titleSyncOld) === -1) {
      report.warnings.push('runtime document.title line not found \u2014 seoTitle sync not applied');
    } else {
      html = html.replace(titleSyncOld, titleSyncNew);
      report.changes.push('runtimeTitleSync');
    }
  }
  var metaSyncOld = "if (metaDesc) metaDesc.setAttribute('content', cfg.subtitle);";
  var metaSyncNew = "if (metaDesc) metaDesc.setAttribute('content', cfg.metaDescription || cfg.subtitle);";
  if (html.indexOf(metaSyncNew) === -1) {
    if (html.indexOf(metaSyncOld) === -1) {
      report.warnings.push('runtime metaDesc line not found \u2014 metaDescription sync not applied');
    } else {
      html = html.replace(metaSyncOld, metaSyncNew);
      report.changes.push('runtimeMetaSync');
    }
  }

  /* 2. Head / hero / stat cards — runtime values at defaults. */
  var workspaceHeading = 'Your ' + entry.title.replace(/ Calculator$/i, '') + ' Details';
  setInner('pageTitle', esc(entry.title), 'pageTitle');
  setInner('pageSubtitle', esc(entry.subtitle), 'pageSubtitle');
  setInner('workspaceHeading', esc(workspaceHeading), 'workspaceHeading');
  setInner('heroLabel', esc(entry.heroLabel || 'Your Result'), 'heroLabel');
  setInner('heroValue', esc(heroText(result)), 'heroValue');
  setInner('heroSub', esc(result.heroSub != null ? result.heroSub : ''), 'heroSub');

  var cards = result.cards || [];
  var statCardsHtml = cards.map(function (c) {
    var cls = cardToneClass(c.tone);
    return '<div class="' + cls.box + '"><p class="' + cls.label + '">' + esc(c.label) + '</p>'
      + '<p class="' + cls.value + '">' + esc(c.value) + '</p></div>';
  }).join('');
  setInner('statCards', statCardsHtml, 'statCards');
  report.statCards = cards.length;
  report.heroValue = heroText(result);

  /* 3. Guide + FAQs — reproduce the runtime's exact markup. */
  var toc = guide.toc || [];
  var faqId = 'faq';
  toc.forEach(function (t) {
    if (/frequent/i.test(t.label || '')) faqId = t.id;
  });
  setInner('guideTitle', esc(guide.title || ('The Complete Guide to ' + entry.title.replace(/ Calculator$/i, ''))), 'guideTitle');
  setInner('guideToc', toc.map(function (t) {
    return '<li><a href="#' + esc(t.id) + '" class="hover:text-blue-700">' + esc(t.label) + '</a></li>';
  }).join(''), 'guideToc');

  /* Quick Answer box + guide sections (FAQ section excluded —
     it lives in config.faqs / #guideFaqs, exactly like the
     runtime). */
  var qa = buildQuickAnswer(guide, entry);
  var sectionsHtml = (guide.sections || []).filter(function (s) {
    return s.id !== faqId;
  }).map(function (s) {
    return '<h2 id="' + esc(s.id) + '" class="text-xl md:text-2xl font-bold tracking-tight text-slate-900 mt-10">'
      + esc(s.heading) + '</h2>' + (s.html || '');
  }).join('');
  setInner('guideSections', qa.box + sectionsHtml, 'guideSections');
  report.quickAnswerWords = qa.defWords;
  report.quickAnswerFormulas = qa.formulaBlocks;
  report.guideSections = (guide.sections || []).filter(function (s) { return s.id !== faqId; }).length;

  /* FAQ heading: text only — the runtime reassigns its id to
     faqId, so the pre-render must keep id="guideFaqHeading"
     or the runtime's getElementById('guideFaqHeading') breaks. */
  setInner('guideFaqHeading', esc('8. Frequently Asked Questions'), 'guideFaqHeading');
  setInner('guideFaqs', (entry.faqs || []).map(function (f) {
    return '<div><h3 class="text-base font-bold text-slate-900">' + esc(f.q) + '</h3>'
      + '<p class="text-slate-600 leading-relaxed mt-1">' + esc(f.a) + '</p></div>';
  }).join(''), 'guideFaqs');
  report.faqs = (entry.faqs || []).length;
  report.tocItems = toc.length;

  /* 4. Static JSON-LD (one block, @graph of the three types). */
  var jsonLd = buildJsonLd(entry, guide, slug);
  /* Remove any previous static block (idempotency). */
  html = html.replace(/<script type="application\/ld\+json" data-fq-static-schema="1">[\s\S]*?<\/script>\n?/g, '');
  if (html.indexOf('</head>') === -1) {
    report.warnings.push('</head> not found — JSON-LD not injected');
  } else {
    html = html.replace('</head>', jsonLd + '\n</head>');
    report.changes.push('jsonLd');
  }

  /* Guard the runtime injectSchema call: skip when the static
     block exists. (The runtime's own injectSchema is idempotent
     on data-fq-schema tags, but it would ADD two more tags —
     the guard keeps exactly one ld+json block per page.) */
  var injectOld = "if (registry && typeof registry.injectSchema === 'function') registry.injectSchema(slug);";
  var injectNew = 'if (!document.querySelector(\'script[data-fq-static-schema="1"]\') && registry && typeof registry.injectSchema === \'function\') registry.injectSchema(slug);';
  if (html.indexOf(injectNew) === -1) {
    if (html.indexOf(injectOld) === -1) {
      report.warnings.push('injectSchema call site not found — guard not applied');
    } else {
      html = html.replace(injectOld, injectNew);
      report.changes.push('injectSchemaGuard');
    }
  }

  /* Preserve the Quick Answer box across hydration: the runtime
     rebuilds #guideSections innerHTML wholesale, which would
     wipe the box (it is not part of the runtime's section
     output). Capture its outerHTML first and prepend it back. */
  if (html.indexOf('_qaHtml') === -1) {
    var guideRe = /([ \t]*)\$\('guideSections'\)\.innerHTML = \(guide\.sections/;
    if (!guideRe.test(html)) {
      report.warnings.push('renderGuideSections assignment not found — Quick Answer preservation not applied');
    } else {
      html = html.replace(guideRe, function (m, indent) {
        return indent + "var _qaEl = document.getElementById('fqQuickAnswer');\n"
          + indent + "var _qaHtml = _qaEl ? _qaEl.outerHTML : '';\n"
          + indent + "$('guideSections').innerHTML = _qaHtml + (guide.sections";
      });
      report.changes.push('quickAnswerPreserve');
    }
  }

  /* White-label zero-leak fix (pre-existing leak, found in
     Playwright verification): the Pro upsell band
     (<section class="fq-pro-band">, "Unlock FigureQuick Pro …")
     is NOT in the ?embed=1 hide list, so it stayed visible in
     embed mode — including white-label mode, where zero
     FigureQuick branding may render. Hide it in embed mode.
     The band is present on all 15 flagships; the querySelector
     is a no-op if absent. Idempotent (guarded by _proBand). */
  if (html.indexOf('_proBand') === -1) {
    var saveLinkLine = "    var saveLink = $('saveExportLink');";
    if (html.indexOf(saveLinkLine) === -1) {
      report.warnings.push('embed saveLink line not found — Pro band hide not applied');
    } else {
      html = html.replace(
        saveLinkLine,
        "    /* White-label zero-leak: hide the Pro upsell band in embed mode. */\n"
        + "    var _proBand = document.querySelector('.fq-pro-band');\n"
        + "    if (_proBand) _proBand.style.display = 'none';\n"
        + saveLinkLine
      );
      report.changes.push('proBandEmbedHide');
    }
  }

  /* 5. Standardize extensionless internal links to .html. */
  var linkCount = 0;
  LINK_TARGETS.forEach(function (target) {
    var re = new RegExp('href="/' + target + '"', 'g');
    var n = (html.match(re) || []).length;
    if (n > 0) {
      html = html.replace(re, 'href="/' + target + '.html"');
      linkCount += n;
    }
  });
  if (linkCount > 0) report.changes.push('links(' + linkCount + ')');
  report.linksFixed = linkCount;

  /* Phase 2 M3: sticky mobile mini-result bar (insert once, before </body>). */
  if (html.indexOf('id="fqMobileResultBar"') === -1) {
    if (html.indexOf('</body>') === -1) {
      report.warnings.push('</body> not found -- mobile result bar not applied');
    } else {
      html = html.replace('</body>', FQ_MOBILE_BAR + '\n</body>');
      report.changes.push('mobileResultBar');
    }
  }

  fs.writeFileSync(filePath, html, 'utf8');
  return report;
}

/* ---------- main ---------- */

function main() {
  var registry = loadModule(CONFIG_PATH, 'FIGUREQUICK_CALCULATORS');
  var guides = loadModule(GUIDES_PATH, 'FIGUREQUICK_GUIDES');

  console.log('Loaded calculators-config.js (entries: ' + Object.keys(registry.entries || registry).length + ')');
  console.log('Loaded calculators-guides.js (guides: ' + Object.keys(guides).length + ')');

  var reports = [];
  var failures = 0;
  SLUGS.forEach(function (slug) {
    try {
      var r = prerenderSlug(slug, registry, guides);
      reports.push(r);
      console.log(
        'OK  ' + slug
        + ' | hero=' + r.heroValue
        + ' | cards=' + r.statCards
        + ' | toc=' + r.tocItems
        + ' | sections=' + r.guideSections
        + ' | faqs=' + r.faqs
        + ' | QA=' + r.quickAnswerWords + ' words, ' + r.quickAnswerFormulas + ' formula(s)'
        + ' | links=' + r.linksFixed
        + ' | changes: ' + r.changes.join(', ')
      );
      r.warnings.forEach(function (w) { console.log('    WARN ' + slug + ': ' + w); });
    } catch (e) {
      failures++;
      console.error('FAIL ' + slug + ': ' + (e && e.message));
    }
  });

  console.log('---');
  console.log('Pre-rendered ' + reports.length + '/' + SLUGS.length + ' flagships, ' + failures + ' failure(s).');
  if (failures > 0) process.exit(1);
}

main();
