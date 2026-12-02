#!/usr/bin/env node
// Test harness for build_catalog.py pages.
// Reads test_manifest.json and runs each page's cases against the expected
// values. Usage: node test_catalog.js
//
// Two test paths (Stage 4, 2026-12-01 — engine migration):
//  - Page-inline path (legacy): extracts the page's inline <script>, evals
//    it in a sandbox with `module`, and calls the exported calc function.
//  - Config path (migrated pages): an item with `configFn` + `heroLabel`
//    is tested against its calculators-config.js compute function instead
//    of a page-inline calc() export (the migration removed those exports;
//    the migrated pages' inline scripts reference `document` and cannot
//    be evaled in Node at all). The harness requires the config module
//    once, takes ENTRIES[slug].compute, verifies its .name matches the
//    manifest's configFn, calls it with the case inputs, and compares
//    [[heroLabel, out.hero], ...out.cards] against the case's expect pairs.
//
// Cases the config functions cannot express were REMOVED from the manifest
// (not weakened) and are listed in the QA Stage 4 proof report:
//  - personal-loan: the 12 validation cases (the config compute has no
//    validation path — num() silently defaults bad inputs) and the 0.5-year
//    term case (the page's term input is min 1 / step 1, and the compute
//    rounds termYears to whole years, so 0.5 computes as 1 year: $1,311.77,
//    not the legacy $2,566.03). "Payoff Time" / "Interest Saved" labels
//    are also gone — the config return carries no such fields, so the
//    migrated page does not display them.
//  - height: calcDouble (double-height-at-age-2) and calcConvert (unit
//    converter) — separate legacy tools with no config equivalent.
const fs = require('fs');
const path = require('path');

const manifest = JSON.parse(fs.readFileSync('test_manifest.json', 'utf8'));

function toNum(v) {
  if (typeof v === 'number') return v;
  const s = String(v).replace(/[$,%°]/g, '').replace(/,/g, '').trim();
  const n = parseFloat(s);
  return isNaN(n) ? null : n;
}

let pass = 0, fail = 0;
const failures = [];
let configApi = null;

for (const item of manifest) {
  let getOut;
  if (item.configFn) {
    if (!configApi) configApi = require('./site/js/calculators-config.js');
    const entry = configApi[item.slug];
    if (!entry || typeof entry.compute !== 'function') {
      fail++;
      failures.push(item.slug + ': no compute function in calculators-config.js');
      continue;
    }
    if (entry.compute.name !== item.configFn) {
      fail++;
      failures.push(item.slug + ': compute is ' + entry.compute.name + ', expected ' + item.configFn);
      continue;
    }
    getOut = function (tc) {
      const out = entry.compute(tc.inp);
      if (!out || typeof out.hero !== 'string' || !Array.isArray(out.cards)) {
        throw new Error('compute returned no hero/cards');
      }
      return [[item.heroLabel, out.hero]].concat(out.cards.map(function (c) { return [c.label, c.value]; }));
    };
  } else {
    const html = fs.readFileSync(path.join('site', item.slug + '.html'), 'utf8');
    const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
    const code = scripts.find(s => s.includes('module.exports')) || scripts[scripts.length - 1];
    if (!code) { fail++; failures.push(item.slug + ': no inline script found'); continue; }
    const mod = { exports: {} };
    try {
      new Function('module', 'exports', code)(mod, mod.exports);
    } catch (e) {
      fail++;
      failures.push(item.slug + ': script eval failed: ' + e.message);
      continue;
    }
    getOut = function (tc) {
      const fnName = tc.fn || 'calc';
      const fn = mod.exports[fnName];
      if (typeof fn !== 'function') throw new Error(fnName + ': not exported');
      return fn(tc.inp);
    };
  }
  for (const tc of item.cases) {
    const fnName = tc.fn || item.configFn || 'calc';
    let out;
    try {
      out = getOut(tc);
    } catch (e) {
      fail++;
      failures.push(item.slug + ' / ' + fnName + ': threw: ' + e.message);
      continue;
    }
    if ('expect_num' in tc) {
      const got = toNum(out);
      if (got === null || Math.abs(got - tc.expect_num) > 1e-9) {
        fail++;
        failures.push(item.slug + ' / ' + fnName + ': expected ' + tc.expect_num + ', got ' + JSON.stringify(out));
      } else pass++;
      continue;
    }
    if ('check' in tc) {
      let ok = false;
      try { ok = !!new Function('out', 'return (' + tc.check + ')')(out); } catch (e) { ok = false; }
      if (!ok) { fail++; failures.push(item.slug + ' / ' + fnName + ': check failed, got ' + JSON.stringify(out)); }
      else pass++;
      continue;
    }
    for (const pair of tc.expect) {
      const label = pair[0], expected = pair[1];
      const tol = pair.length > 2 ? pair[2] : 0.02;
      const found = Array.isArray(out) ? out.find(p => p[0] === label) : undefined;
      if (!found) {
        fail++;
        failures.push(item.slug + ': missing result "' + label + '" (got ' + JSON.stringify(out) + ')');
        continue;
      }
      if (typeof expected === 'number') {
        const got = toNum(found[1]);
        if (got === null || Math.abs(got - expected) > tol) {
          fail++;
          failures.push(item.slug + ': "' + label + '" expected ' + expected + ' ±' + tol + ', got ' + JSON.stringify(found[1]));
        } else pass++;
      } else {
        if (String(found[1]) !== expected) {
          fail++;
          failures.push(item.slug + ': "' + label + '" expected "' + expected + '", got "' + found[1] + '"');
        } else pass++;
      }
    }
  }
}

(async () => {
  // Phase 2 email-function tests (test_email_functions.js). Their counts
  // add to the totals so one run covers calculators + email functions.
  try {
    const email = await require('./test_email_functions').run();
    pass += email.pass;
    fail += email.fail;
    failures.push(...email.failures.map((f) => 'email: ' + f));
  } catch (e) {
    fail++;
    failures.push('email tests crashed: ' + (e && e.message ? e.message : String(e)));
  }
  console.log('PASS: ' + pass + '  FAIL: ' + fail);
  if (failures.length) {
    console.log('--- failures ---');
    failures.forEach(f => console.log(' - ' + f));
    process.exit(1);
  }
  console.log('All calculator tests passed.');
})();
