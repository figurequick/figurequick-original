#!/usr/bin/env node
/**
 * FigureQuick — add_popular_scenarios.js (Week 3)
 *
 * Inserts the compact "Popular Scenarios" link block on each of the 5
 * parent flagship calculators, immediately after the
 * <p id="saveExportLink"> line inside the results card, and adds
 * 'popularScenarios' to each parent's ?embed=1 hide-list so the block
 * never renders in any embed mode (free or white-label — the white-label
 * data-embed="white-label" attribute is only ever set inside the same
 * isEmbed block, so the hide-list covers both).
 *
 * Idempotent: re-running is a no-op (the block's id is checked before
 * inserting, and the hide-list entry is checked before adding).
 * Zero-dependency. Usage: node scripts/add_popular_scenarios.js
 */

'use strict';

var fs = require('fs');
var path = require('path');

var ROOT = path.join(__dirname, '..');
var SITE = path.join(ROOT, 'site');

function fail(msg) { throw new Error('add_popular_scenarios: ' + msg); }

var PARENTS = [
  {
    file: 'dscr-calculator.html',
    links: [
      ['dscr-calculator-airbnb-str.html', 'DSCR for Airbnb &amp; Short-Term Rentals'],
      ['dscr-calculator-duplex-multifamily.html', 'DSCR for a Duplex &amp; Multifamily'],
      ['dscr-calculator-1-25-ratio-example.html', 'DSCR 1.25 Ratio Example'],
      ['dscr-calculator-300k-rental.html', 'DSCR for a $300K Rental'],
    ],
  },
  {
    file: 'brrrr-calculator.html',
    links: [
      ['brrrr-calculator-200k-deal.html', 'BRRRR on a $200K Deal'],
      ['brrrr-calculator-75-ltv-refinance.html', 'BRRRR at 75% LTV Refinance'],
      ['brrrr-calculator-100-cash-out.html', 'BRRRR 100% Cash-Out'],
    ],
  },
  {
    file: 'sba-loan-calculator.html',
    links: [
      ['sba-7a-loan-payment-250k.html', 'SBA 7(a) Payment on $250K'],
      ['sba-7a-loan-payment-500k.html', 'SBA 7(a) Payment on $500K'],
      ['sba-7a-loan-payment-1m.html', 'SBA 7(a) Payment on $1M'],
      ['sba-7a-2026-guaranty-fee-schedule.html', 'SBA 7(a) 2026 Guaranty Fee Schedule'],
    ],
  },
  {
    file: 'coast-fire-calculator.html',
    links: [
      ['coast-fire-at-age-30.html', 'Coast FIRE at Age 30'],
      ['coast-fire-at-age-35.html', 'Coast FIRE at Age 35'],
      ['coast-fire-at-age-40.html', 'Coast FIRE at Age 40'],
      ['coast-fire-1-million-target.html', 'Coast FIRE: $1 Million Target'],
    ],
  },
  {
    file: 'swp-calculator.html',
    links: [
      ['swp-calculator-500k-portfolio.html', 'SWP on a $500K Portfolio'],
      ['swp-calculator-1-million-portfolio.html', 'SWP on a $1M Portfolio'],
      ['swp-calculator-2-million-portfolio.html', 'SWP on a $2M Portfolio'],
    ],
  },
];

var SAVE_LINK_RE = /(<p id="saveExportLink"[^>]*>.*?<\/p>)/;
var HIDE_LIST_OLD = "'relatedSection', 'guideArticle', 'affiliateSection', 'trustSection', 'siteFooter'\n    ].forEach";
var HIDE_LIST_NEW = "'relatedSection', 'guideArticle', 'affiliateSection', 'trustSection', 'siteFooter',\n     'popularScenarios'\n    ].forEach";

function blockHtml(links) {
  var items = links.map(function (l) {
    return '          <li><a href="/' + l[0] + '" class="text-sm font-semibold text-emerald-700 hover:text-emerald-800">' + l[1] + '</a></li>';
  }).join('\n');
  return '      <div id="popularScenarios" class="mt-8">\n'
    + '        <h3 class="text-base font-bold text-slate-900">Popular Scenarios</h3>\n'
    + '        <ul class="mt-2 space-y-1">\n'
    + items + '\n'
    + '        </ul>\n'
    + '      </div>';
}

function patchParent(parent) {
  var filePath = path.join(SITE, parent.file);
  var html = fs.readFileSync(filePath, 'utf8');
  var changed = false;

  /* 1. Popular Scenarios block after <p id="saveExportLink">. */
  if (html.indexOf('id="popularScenarios"') !== -1) {
    console.log(parent.file + ': Popular Scenarios block already present, skipping insert');
  } else {
    var m = html.match(SAVE_LINK_RE);
    if (!m) fail(parent.file + ': saveExportLink anchor not found');
    if ((html.match(/<p id="saveExportLink"/g) || []).length !== 1) {
      fail(parent.file + ': saveExportLink anchor must occur exactly once');
    }
    /* All 18 scenario files must exist before the block links to them. */
    parent.links.forEach(function (l) {
      if (!fs.existsSync(path.join(SITE, l[0]))) fail(parent.file + ': scenario file missing: ' + l[0]);
    });
    html = html.replace(SAVE_LINK_RE, function (whole) {
      return whole + '\n' + blockHtml(parent.links);
    });
    changed = true;
    console.log(parent.file + ': inserted Popular Scenarios block (' + parent.links.length + ' links)');
  }

  /* 2. Embed hide-list entry. */
  if (html.indexOf("'popularScenarios'") !== -1) {
    console.log(parent.file + ': hide-list entry already present, skipping');
  } else {
    if (html.indexOf(HIDE_LIST_OLD) === -1) fail(parent.file + ': embed hide-list anchor not found');
    if (html.split(HIDE_LIST_OLD).length - 1 !== 1) fail(parent.file + ': hide-list anchor must occur exactly once');
    html = html.replace(HIDE_LIST_OLD, HIDE_LIST_NEW);
    changed = true;
    console.log(parent.file + ': added popularScenarios to embed hide-list');
  }

  if (changed) fs.writeFileSync(filePath, html);
  return changed;
}

function main() {
  var changed = 0;
  PARENTS.forEach(function (p) { if (patchParent(p)) changed++; });
  console.log(changed === 0 ? 'All 5 parents already patched (no-op).' : 'Patched ' + changed + ' parent(s).');
}

main();
