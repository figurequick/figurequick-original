#!/usr/bin/env node
// test_email_functions.js — Phase 2 email-function tests (Steps 1–3).
// Run directly: node test_email_functions.js  (prints PASS: N  FAIL: M,
// exits 1 on any failure). Also run as part of test_catalog.js.
// No live email is ever sent: Brevo is stubbed via global.fetch.
'use strict';

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const ROOT = __dirname;
const RETIRED_URL_FRAGMENTS = ['6oU7sK1ve5xUfHC4WUfYY00', 'cNi14mddWe4qbrmblifYY06'];
const RETIRED_STRINGS = ['$9/mo', '$90/yr'];
const DISCLAIMER = 'FigureQuick calculators are educational tools. Results are estimates for planning purposes only and are not financial, tax, or legal advice.';
const PRO_ANNUAL_URL = 'https://buy.stripe.com/8x2cN45Lud0mdzuahefYY0b';
const PRO_MONTHLY_URL = 'https://pay.figurequick.com/b/00weVcgq89Oacvq896fYY0a';

async function run() {
  let pass = 0;
  let fail = 0;
  const failures = [];
  const check = (name, cond) => {
    if (cond) pass++;
    else { fail++; failures.push(name); }
  };

  // Stub fetch BEFORE requiring the handler, so no live Brevo call is made.
  process.env.BREVO_API_KEY = 'test-key';
  delete process.env.BEEHIIV_API_KEY;
  const captured = [];
  global.fetch = async (url, opts) => {
    captured.push({ url, body: JSON.parse(opts.body) });
    return { ok: true, text: async () => '' };
  };

  const lib = require('./netlify/functions/lib');
  const emailResults = require('./netlify/functions/email-results');

  const payload = (over) => Object.assign({
    email: 'a@gmail.com',
    slug: 'mortgage-calculator',
    title: 'Mortgage Calculator',
    inputs: 'Home price: $425,000',
    results: 'Total Monthly Payment: $2,655.94\nTotal Interest: $100,000.00',
    beehiiv_optin: false,
  }, over || {});
  // Synthetic event must carry the same Origin a real on-page browser
  // fetch sends (Phase 1.3 strict origin allowlist rejects events with
  // no Origin/Referer with 403 before the mailer runs — without this
  // header every call returns 403, `captured` stays empty, and
  // userMail([], 0) crashes reading .body of undefined).
  const callHandler = (body) => emailResults.handler({ httpMethod: 'POST', headers: { origin: 'https://figurequick.com' }, body: JSON.stringify(body) });
  const userMail = (calls, idx) => calls[idx].body; // Brevo payload: [0]=user, [1]=lead

  // ---------------------------------------------------------- 1. Handler
  const invalidSlugs = ['', 'Mortgage Calculator', 'mortgage-calculator<script>alert(1)</script>',
    '../../etc/passwd', 'mortgage_calculator', 'MORTGAGE-CALCULATOR', 'mortgage--calculator',
    '-mortgage-calculator', 'mortgage-calculator-'];
  for (const slug of invalidSlugs) {
    const before = captured.length;
    const res = await callHandler(payload({ slug }));
    check('handler rejects invalid slug ' + JSON.stringify(slug) + ' with 400', res.statusCode === 400);
    check('handler sends no email for invalid slug ' + JSON.stringify(slug), captured.length === before);
  }
  const validSlugs = ['mortgage-calculator', 'dscr-calculator', 'sip-calculator'];
  for (const slug of validSlugs) {
    const res = await callHandler(payload({ slug, title: slug }));
    check('handler accepts valid slug ' + slug + ' with 200', res.statusCode === 200);
  }

  // Row 1 + Row 17 outputs for a non-commercial slug (mortgage) and a
  // commercial slug (dscr), with opt-in on / off.
  const beforeMortgage = captured.length;
  await callHandler(payload({ email: 'a@gmail.com', beehiiv_optin: false }));
  const mortgageCalls = captured.slice(beforeMortgage);
  const mortgageUser = userMail(mortgageCalls, 0);
  const mortgageLead = userMail(mortgageCalls, 1);
  const beforeDscr = captured.length;
  await callHandler(payload({ email: 'jane@acme-realty.com', slug: 'dscr-calculator', title: 'DSCR Calculator', results: 'DSCR: 1.25\nTotal Monthly Payment: $3,100.00', beehiiv_optin: true }));
  const dscrCalls = captured.slice(beforeDscr);
  const dscrUser = userMail(dscrCalls, 0);
  const dscrLead = userMail(dscrCalls, 1);

  check('lead href is exactly the canonical URL',
    mortgageLead.htmlContent.includes('<a href="https://figurequick.com/mortgage-calculator.html">https://figurequick.com/mortgage-calculator.html</a>'));
  check('no raw < inside the lead href value',
    !/href="[^"]*</.test(mortgageLead.htmlContent));
  check('Row 1 subject is Your <title> Report — FigureQuick',
    mortgageUser.subject === 'Your Mortgage Calculator Report — FigureQuick');
  check('Row 1 html has Re-Open CTA with reopen UTM',
    mortgageUser.htmlContent.includes('Re-Open &amp; Adjust Your Numbers') &&
    mortgageUser.htmlContent.includes('utm_campaign=mortgage-calculator&amp;utm_content=reopen'));
  check('Row 1 html contains $39/yr', mortgageUser.htmlContent.includes('$39/yr'));
  check('Row 1 html contains Save 35%', mortgageUser.htmlContent.includes('Save 35%'));
  check('Row 1 html contains the Pro annual URL', mortgageUser.htmlContent.includes(PRO_ANNUAL_URL));
  check('Row 1 Agency P.S. ($790/yr) present in dscr html', dscrUser.htmlContent.includes('$790/yr'));
  check('Row 1 Agency P.S. ($790/yr) present in dscr text', dscrUser.textContent.includes('$790/yr'));
  check('Row 1 Agency P.S. ($790/yr) absent in mortgage html', !mortgageUser.htmlContent.includes('$790/yr'));
  check('Row 1 Agency P.S. ($790/yr) absent in mortgage text', !mortgageUser.textContent.includes('$790/yr'));
  check('Row 1 next-tool link present for mortgage (payoff)',
    mortgageUser.htmlContent.includes('mortgage-payoff-calculator.html?utm_source=email'));
  check('Row 1 next-tool link present for dscr (brrrr)',
    dscrUser.htmlContent.includes('brrrr-calculator.html?utm_source=email'));
  const beforeCustomDomain = captured.length;
  await callHandler(payload({ email: 'jane@acme-realty.com', beehiiv_optin: false }));
  check('Row 17 [B2B LEAD] for custom-domain email on non-commercial slug',
    captured[beforeCustomDomain + 1].body.subject.startsWith('[B2B LEAD] New results-email lead: jane@acme-realty.com — Mortgage Calculator'));
  const beforeGmailDscr = captured.length;
  await callHandler(payload({ email: 'a@gmail.com', slug: 'dscr-calculator', title: 'DSCR Calculator', results: 'DSCR: 1.25', beehiiv_optin: false }));
  check('Row 17 [B2B LEAD] for gmail on commercial slug',
    captured[beforeGmailDscr + 1].body.subject.startsWith('[B2B LEAD]'));
  check('Row 17 [Lead] for gmail on non-commercial slug',
    mortgageLead.subject.startsWith('[Lead] New results-email lead: a@gmail.com — Mortgage Calculator'));
  check('Row 17 lead html shows Beehiiv opt-in Yes',
    dscrLead.htmlContent.includes('Weekly brief opt-in:</strong> Yes'));
  check('Row 17 lead html shows Beehiiv opt-in No',
    mortgageLead.htmlContent.includes('Weekly brief opt-in:</strong> No'));

  // ---------------------------------------------------------- 2. config + esbuild
  check('lib.CONFIG is defined', !!lib.CONFIG);
  check('lib.CONFIG.pro_annual.url is the Stripe URL', lib.CONFIG && lib.CONFIG.pro_annual.url === PRO_ANNUAL_URL);
  const tmpLib = '/tmp/email-test-lib-bundle.js';
  const tmpRes = '/tmp/email-test-results-bundle.js';
  try {
    execSync('npx -y esbuild netlify/functions/lib.js --bundle --platform=node --format=cjs --target=node20 --outfile=' + tmpLib,
      { cwd: ROOT, stdio: 'pipe', timeout: 180000 });
    check('esbuild bundles netlify/functions/lib.js with exit 0', true);
  } catch (e) {
    check('esbuild bundles netlify/functions/lib.js with exit 0', false);
  }
  try {
    execSync('npx -y esbuild netlify/functions/email-results.js --bundle --platform=node --format=cjs --target=node20 --outfile=' + tmpRes,
      { cwd: ROOT, stdio: 'pipe', timeout: 180000 });
    check('esbuild bundles netlify/functions/email-results.js with exit 0', true);
  } catch (e) {
    check('esbuild bundles netlify/functions/email-results.js with exit 0', false);
  }
  try {
    const bundled = fs.readFileSync(tmpLib, 'utf8');
    check('bundled lib.js contains the $39/yr Stripe URL (config inlined)',
      bundled.includes('8x2cN45Lud0mdzuahefYY0b'));
  } catch (e) {
    check('bundled lib.js contains the $39/yr Stripe URL (config inlined)', false);
  } finally {
    [tmpLib, tmpRes].forEach((f) => { try { fs.unlinkSync(f); } catch (e) { /* already gone */ } });
  }

  // ---------------------------------------------------------- 3. retired URLs
  const fnDir = path.join(ROOT, 'netlify', 'functions');
  const fnFiles = fs.readdirSync(fnDir).filter((f) => f.endsWith('.js'));
  for (const frag of RETIRED_URL_FRAGMENTS) {
    let found = 0;
    for (const f of fnFiles) found += fs.readFileSync(path.join(fnDir, f), 'utf8').split(frag).length - 1;
    check('0 occurrences of retired URL fragment ' + frag + ' in netlify/functions/*.js', found === 0);
  }

  // ---------------------------------------------------------- 4 + 6. the 16 emails
  const legacyResub = lib.resubscribeLinkFor({ kind: 'wl', scope: { type: 'calculator' } });
  const outputs = [
    ['Row 1 results (mortgage)', mortgageUser],
    ['Row 1 results (dscr)', dscrUser],
    ['Row 2 proCodeEmail', lib.proCodeEmail({ code: 'FIGUREQUICK-PRO-2026-ABCDEFGH', name: 'Jane' })],
    ['Row 3 proTrialCodeEmail', lib.proTrialCodeEmail({ code: 'FIGUREQUICK-PRO-2026-ABCDEFGH', name: 'Jane', expiresAt: '2027-01-01T00:00:00.000Z' })],
    ['Row 4 wlKeyEmail', lib.wlKeyEmail({ key: 'FIGUREQUICK-WL-2026-ABCDEFGH', scope: { type: 'all' } })],
    ['Row 5 wlPendingEmail', lib.wlPendingEmail({ typedText: 'Mortgage Calculator', tier: 'Starter' })],
    ['Row 6 sponsorCustomerEmail', lib.sponsorCustomerEmail({ tier: 'Single Category', businessName: 'Acme' })],
    ['Row 7 paymentFailedCustomerEmail', lib.paymentFailedCustomerEmail({ email: 'a@example.com', name: 'Jane', amountDue: 499, subscriptionId: 'sub_1', invoiceId: 'in_1' })],
    ['Row 8 accessRestoredCustomerEmail', lib.accessRestoredCustomerEmail({ email: 'a@example.com', name: 'Jane', codeOrKey: 'FIGUREQUICK-PRO-2026-ABCDEFGH', kind: 'pro' })],
    ['Row 9 renewalUpcomingCustomerEmail', lib.renewalUpcomingCustomerEmail({ email: 'a@example.com', name: 'Jane', productLabel: 'White-Label — Legacy Starter (retired)', amount: 900, currency: 'USD', renewsAt: 1798761600, subscriptionId: 'sub_1' })],
    ['Row 10 renewalPaidCustomerEmail', lib.renewalPaidCustomerEmail({ email: 'a@example.com', name: 'Jane', productLabel: 'White-Label — Legacy Starter (retired)', amount: 900, currency: 'USD', periodEnd: 1798761600, invoiceUrl: 'https://pay.stripe.com/invoice/test', subscriptionId: 'sub_1' })],
    ['Row 11 trialReminderCustomerEmail', lib.trialReminderCustomerEmail({ email: 'a@example.com', name: 'Jane', code: 'FIGUREQUICK-PRO-2026-ABCDEFGH', expiresAt: '2027-01-01T00:00:00.000Z' })],
    ['Row 12 cancelledCustomerEmail', lib.cancelledCustomerEmail({ email: 'a@example.com', name: 'Jane', productLabel: 'White-Label — Legacy Starter (retired)', codeOrKey: 'FIGUREQUICK-WL-2026-ABCDEFGH', kind: 'wl', endedAt: 1798761600, resubscribeLink: legacyResub })],
    ['Row 13 cancelScheduledCustomerEmail', lib.cancelScheduledCustomerEmail({ email: 'a@example.com', name: 'Jane', productLabel: 'White-Label — Legacy Starter (retired)', codeOrKey: 'K', kind: 'wl', periodEnd: 1798761600, resubscribeLink: legacyResub })],
    ['Row 14 wlSwitchEmail', lib.wlSwitchEmail({ key: 'FIGUREQUICK-WL-2026-ABCDEFGH', scope: { type: 'all' }, oldTierName: 'Professional ($29/mo)', newTierName: 'Agency ($79/mo)' })],
    ['Row 15 wlSwitchPendingEmail', lib.wlSwitchPendingEmail({ key: 'K', newTierName: 'Agency ($79/mo)' })],
    ['Row 16 wlSwitchRevokeCustomerEmail', lib.wlSwitchRevokeCustomerEmail({ oldTierName: 'Agency ($79/mo)', newPlanName: 'Sponsorship — Single Category ($99/mo)' })],
  ];
  // Brevo payloads use htmlContent/textContent; template fns use html/text.
  const htmlOf = (o) => o.htmlContent || o.html || '';
  const textOf = (o) => o.textContent || o.text || '';
  for (const [name, out] of outputs) {
    const h = htmlOf(out);
    const t = textOf(out);
    check(name + ': no retired string in html', !RETIRED_STRINGS.some((s) => h.includes(s)));
    check(name + ': no retired string in text', !RETIRED_STRINGS.some((s) => t.includes(s)));
    check(name + ': both html and text non-empty', h.length > 0 && t.length > 0);
    check(name + ': html has enterprise shell markers (max-width:600px, #0f766e, disclaimer)',
      h.includes('max-width:600px') && h.includes('#0f766e') && h.includes(DISCLAIMER));
  }
  const scalarLegacy = [
    ['wlTierName(wl-single, 900)', lib.wlTierName('wl-single', 900)],
    ['wlTierName(wl-single, 9000)', lib.wlTierName('wl-single', 9000)],
    ['tierDisplay(wl-single, month)', lib.tierDisplay('wl-single', 'month')],
    ['tierDisplay(wl-single, year)', lib.tierDisplay('wl-single', 'year')],
  ];
  for (const [name, s] of scalarLegacy) {
    check(name + ': no retired string', !RETIRED_STRINGS.some((r) => String(s).includes(r)));
  }
  check('resubscribeLinkFor wl-single returns the white-label URL (not retired)',
    legacyResub === 'https://figurequick.com/white-label.html');
  check('resubscribeLinkFor pro returns the Pro URL',
    lib.resubscribeLinkFor({ kind: 'pro' }) === PRO_MONTHLY_URL);

  // Rows 3 / 11 / 1 annual-first
  const row3 = outputs[3][1];
  const row11 = outputs[11][1];
  check('Row 3 html contains $39/yr', row3.html.includes('$39/yr'));
  check('Row 3 text contains $39/yr', row3.text.includes('$39/yr'));
  check('Row 3 html contains the Pro annual URL', row3.html.includes(PRO_ANNUAL_URL));
  check('Row 3 text contains the Pro annual URL', row3.text.includes(PRO_ANNUAL_URL));
  check('Row 11 html contains $39/yr', row11.html.includes('$39/yr'));
  check('Row 11 text contains $39/yr', row11.text.includes('$39/yr'));
  check('Row 11 html contains the Pro annual URL', row11.html.includes(PRO_ANNUAL_URL));
  check('Row 11 text contains the Pro annual URL', row11.text.includes(PRO_ANNUAL_URL));
  check('Row 1 text contains $39/yr', mortgageUser.textContent.includes('$39/yr'));
  check('Row 1 text contains the Pro annual URL', mortgageUser.textContent.includes(PRO_ANNUAL_URL));
  check('Row 1 html has UTM tags on the Pro links',
    mortgageUser.htmlContent.includes('utm_content=pro_annual') && mortgageUser.htmlContent.includes('utm_content=pro_monthly'));
  check('Row 1 text has UTM tags on the Pro links',
    mortgageUser.textContent.includes('utm_content=pro_annual') && mortgageUser.textContent.includes('utm_content=pro_monthly'));

  // ---------------------------------------------------------- 5. embed snippet
  check('embedSnippet uses mortgage-calculator.html',
    lib.embedSnippet('mortgage-calculator', 'KEY').includes('mortgage-calculator.html'));
  const wlAll = lib.wlKeyEmail({ key: 'FIGUREQUICK-WL-2026-ABCDEFGH', scope: { type: 'all' } });
  check('wlKeyEmail all-scope contains mortgage-calculator.html', wlAll.html.includes('mortgage-calculator.html'));
  check('wlKeyEmail all-scope does not contain mortgage-payment-calculator', !wlAll.html.includes('mortgage-payment-calculator'));
  const swAll = lib.wlSwitchEmail({ key: 'K', scope: { type: 'all' }, oldTierName: 'Professional ($29/mo)', newTierName: 'Agency ($79/mo)' });
  check('wlSwitchEmail all-scope contains mortgage-calculator.html', swAll.html.includes('mortgage-calculator.html'));
  check('wlSwitchEmail all-scope does not contain mortgage-payment-calculator', !swAll.html.includes('mortgage-payment-calculator'));
  const rep = lib.representativeCalculator('real-estate-calculators');
  check('representativeCalculator returns a slug that exists in catalog.json',
    lib.catalog.calculators.some((c) => c.slug === rep));
  check('representativeCalculator does not return mortgage-payment-calculator',
    rep !== 'mortgage-payment-calculator');

  // CALC_ALIASES.mortgage must point at the canonical indexed slug, not the
  // noindex duplicate (final completion batch, NEXT_RELEASE.md).
  check('CALC_ALIASES.mortgage is mortgage-calculator',
    lib.CALC_ALIASES && lib.CALC_ALIASES.mortgage === 'mortgage-calculator');
  check('CALC_ALIASES.mortgage is not the noindex duplicate',
    lib.CALC_ALIASES && lib.CALC_ALIASES.mortgage !== 'mortgage-payment-calculator');
  check('CALC_ALIASES.mortgage resolves to a slug in catalog.json',
    lib.CALC_ALIASES && lib.catalog.calculators.some((c) => c.slug === lib.CALC_ALIASES.mortgage));

  return { pass, fail, failures };
}

if (require.main === module) {
  run().then((r) => {
    console.log('PASS: ' + r.pass + '  FAIL: ' + r.fail);
    if (r.failures.length) {
      console.log('--- failures ---');
      r.failures.forEach((f) => console.log(' - ' + f));
    }
    process.exit(r.fail ? 1 : 0);
  }).catch((e) => {
    console.error('test run crashed:', e);
    process.exit(1);
  });
}

module.exports = { run };
