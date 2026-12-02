// Verify the Pro-unlock gating for the NEW-TEMPLATE mortgage page.
// Pro unlock lives in site/js/modals.js (server-only fetch to
// /.netlify/functions/validate-code), NOT in an inline handler on the page:
// site/mortgage-calculator.html carries 0 occurrences of validate-code.
// This harness therefore verifies, by exact shipped strings:
//   (a) site/js/modals.js — the validate-code fetch, the data.valid === true
//       gate (unlock proceeds ONLY on a server-valid answer), the 8s
//       AbortController timeout, the lazily injected checkout modal's unlock
//       form elements + their wiring, and NO offline/literal-code fallback.
//   (b) site/mortgage-calculator.html — it loads js/modals.js and carries
//       the Pro unlock trigger hooks (proCta/plusCta -> openCheckout ->
//       window.FQModals.openCheckout).
// Exits 0 on PASS, non-zero on FAIL, and prints an explicit PASS/FAIL line.
// (Rewritten 2026-11-29, Phase 2.2 / C4 — the previous harness asserted the
// old inline handler's offline-fallback scenarios against this page and
// could never pass: the page has no inline validate-code handler. The old
// inline handler still ships on the 4 legacy pages only.)
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname);
const modals = fs.readFileSync(path.join(ROOT, 'site/js/modals.js'), 'utf8');
const page = fs.readFileSync(path.join(ROOT, 'site/mortgage-calculator.html'), 'utf8');

let total = 0;
let failures = 0;
function check(name, ok) {
  total++;
  console.log((ok ? 'PASS' : 'FAIL') + ' — ' + name);
  if (!ok) failures++;
}
function mustContain(haystack, needle, name) {
  check(name + ' — contains ' + JSON.stringify(needle), haystack.includes(needle));
}
function mustNotContain(haystack, needle, name) {
  check(name + ' — absent ' + JSON.stringify(needle), !haystack.includes(needle));
}
function countOccurrences(haystack, needle) {
  return haystack.split(needle).length - 1;
}

// ---- (a) site/js/modals.js: server-validated unlock -----------------------
// A1. The validate-code fetch (line ~690).
mustContain(modals, "fetch('/.netlify/functions/validate-code', {", 'modals.js: validate-code fetch');
// A2. The valid gate — unlock proceeds only when the server says valid (line ~696).
mustContain(modals, 'if (data && data.valid === true) {', 'modals.js: data.valid === true gate');
// A3. setProUnlocked() is called exactly once, inside the valid branch only:
//     the slice from the valid gate to the trial_expired branch must contain
//     the call, and there must be no other setProUnlocked() call site.
(function () {
  const gate = 'if (data && data.valid === true) {';
  const gateIdx = modals.indexOf(gate);
  const branchEnd = modals.indexOf("} else if (data && data.reason === 'trial_expired')", gateIdx);
  const branch = gateIdx >= 0 && branchEnd > gateIdx
    ? modals.slice(gateIdx, branchEnd) : '';
  check('modals.js: setProUnlocked() called inside the data.valid === true branch',
    branch.includes('setProUnlocked();'));
  check('modals.js: exactly one setProUnlocked() call site (no unlock outside the valid branch)',
    countOccurrences(modals, 'setProUnlocked();') === 1);
})();
// A4. The 8-second timeout: AbortController + setTimeout(..., 8000) + signal
//     wired into the fetch (lines ~687-694).
mustContain(modals, 'new AbortController()', 'modals.js: 8s timeout — AbortController created');
mustContain(modals, '}, 8000);', 'modals.js: 8s timeout — setTimeout(..., 8000)');
mustContain(modals, 'signal: validateController ? validateController.signal : undefined',
  'modals.js: 8s timeout — abort signal passed to the validate-code fetch');
mustContain(modals, 'Validation timed out', 'modals.js: timeout surfaces a retry message (AbortError branch)');
// A5. The checkout modal (with the unlock form) is lazily injected by
//     modals.js — checkoutModalHtml() builds it, and it is injected on first
//     openCheckout. Assert the injected markup carries every unlock element.
mustContain(modals, 'function checkoutModalHtml()', 'modals.js: checkoutModalHtml() builds the modal');
mustContain(modals, 'wrap2.innerHTML = checkoutModalHtml();', 'modals.js: checkout modal injected on first use');
mustContain(modals, 'id="checkout-modal"', 'modals.js: injected modal has id="checkout-modal"');
mustContain(modals, 'id="checkout-unlock-toggle"', 'modals.js: injected modal has id="checkout-unlock-toggle"');
mustContain(modals, 'id="checkout-unlock-form"', 'modals.js: injected modal has id="checkout-unlock-form"');
mustContain(modals, 'id="checkout-pro-code"', 'modals.js: injected modal has id="checkout-pro-code"');
mustContain(modals, 'id="checkout-unlock-submit"', 'modals.js: injected modal has id="checkout-unlock-submit"');
mustContain(modals, 'id="checkout-unlock-message"', 'modals.js: injected modal has id="checkout-unlock-message"');
// A6. The unlock wiring binds those elements.
mustContain(modals, "$('checkout-unlock-toggle')", 'modals.js: unlock toggle wired');
mustContain(modals, "$('checkout-unlock-submit')", 'modals.js: unlock submit wired');
mustContain(modals, "$('checkout-pro-code')", 'modals.js: pro code input read');
// A7. Server-only: NO offline / literal-code fallback. The legacy
//     proUnlockCode fallback must not exist in modals.js (0 occurrences).
mustNotContain(modals, 'proUnlockCode', 'modals.js: no literal-code offline fallback');

// ---- (b) site/mortgage-calculator.html: loader + trigger hooks ------------
// B1. The page loads modals.min.js (line ~744).
mustContain(page, '<script src="js/modals.min.js" defer></script>', 'mortgage page: loads js/modals.min.js');  // 2026-12-01 Semrush Batch 3: pages load the minified file
// B2. The Pro unlock trigger buttons.
mustContain(page, 'id="proCta"', 'mortgage page: Pro trigger button id="proCta"');
mustContain(page, 'id="plusCta"', 'mortgage page: Pro trigger button id="plusCta"');
// B3. The trigger wiring: clicks call openCheckout('pro') / ('plus'), which
//     hands off to window.FQModals.openCheckout (modals.js).
mustContain(page, 'function openCheckout(plan)', 'mortgage page: openCheckout(plan) defined');
mustContain(page, "openCheckout('pro')", 'mortgage page: proCta click opens checkout plan "pro"');
mustContain(page, "openCheckout('plus')", 'mortgage page: plusCta click opens checkout plan "plus"');
mustContain(page, 'window.FQModals.openCheckout', 'mortgage page: hands off to window.FQModals.openCheckout');

// ---- Verdict ---------------------------------------------------------------
if (failures === 0) {
  console.log('ALL ' + total + ' CHECKS PASS — Pro unlock verified (modals.js + mortgage page)');
  process.exit(0);
} else {
  console.error('FAIL: ' + failures + ' of ' + total + ' checks failed');
  process.exit(1);
}
