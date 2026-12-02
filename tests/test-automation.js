// test-automation.js — verification for the FigureQuick post-sale automation.
// Run: node --test tests/test-automation.js
// Uses in-memory stores + a stub mailer. No real Stripe, Brevo, or deploy.
'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');

const lib = require('../netlify/functions/lib');

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------
function stubMailer(sent) {
  return {
    send: async (msg) => { sent.push(msg); return true; },
  };
}
function failingMailer(sent, failOn = () => true) {
  return {
    send: async (msg) => {
      if (failOn(msg)) throw new Error('simulated Brevo outage');
      sent.push(msg);
      return true;
    },
  };
}
function signPayload(payload, secret, ts = Math.floor(Date.now() / 1000)) {
  const sig = crypto.createHmac('sha256', secret).update(ts + '.' + payload, 'utf8').digest('hex');
  return 't=' + ts + ',v1=' + sig;
}
function checkoutSession(overrides = {}) {
  return {
    id: 'cs_test_123',
    object: 'checkout.session',
    mode: 'subscription',
    payment_link: 'plink_test_wl_single',
    amount_total: 900,
    currency: 'usd',
    customer_details: { email: 'buyer@example.com', name: 'Test Buyer' },
    collected_information: { individual_name: 'Test Buyer', business_name: 'Test Buyer LLC' },
    customer_email: 'buyer@example.com',
    subscription: 'sub_test_123',
    payment_intent: null,
    custom_fields: [
      { key: 'website_domain', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'https://www.example.com/' } },
      { key: 'which_calculator', label: { type: 'custom', custom: 'Which calculator do you want to embed?' }, type: 'text', text: { value: 'mortgage calculator' } },
    ],
    ...overrides,
  };
}
function stripeEvent(type, object, id = 'evt_test_1', previousAttributes) {
  const evt = { id, type, data: { object } };
  if (previousAttributes !== undefined) evt.data.previous_attributes = previousAttributes;
  return evt;
}
function subscriptionObject({ id = 'sub_test_123', amount = 900, email = 'buyer@example.com', interval = 'month', status, cancelAtPeriodEnd, currentPeriodEnd } = {}) {
  const sub = {
    id, object: 'subscription', customer_email: email,
    items: { data: [{ price: { id: 'price_' + amount, unit_amount: amount, currency: 'usd', recurring: { interval } } }] },
  };
  // status is optional: older fixtures omit it (no status transition), new
  // P0-3 fixtures pass 'past_due' / 'unpaid' / 'active' explicitly.
  if (status !== undefined) sub.status = status;
  if (cancelAtPeriodEnd !== undefined) sub.cancel_at_period_end = cancelAtPeriodEnd;
  if (currentPeriodEnd !== undefined) sub.current_period_end = currentPeriodEnd;
  return sub;
}
function prevItems(amount, interval = 'month') {
  return { items: { data: [{ price: { id: 'price_' + amount, unit_amount: amount, currency: 'usd', recurring: { interval } } }] } };
}
async function seedWlSingle(stores, sent, eventId = 'evt_sw_seed_1') {
  await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), eventId), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' } });
  return sent[0].html.match(/FIGUREQUICK-WL-2026-[A-Z2-9]{8}/)[0];
}
async function seedWlCategory(stores) {
  // Legacy helper: seeds a category-scoped key DIRECTLY in the store.
  // Checkout no longer issues category scope (Professional is now
  // unlimited), so a category-scoped key can only exist as a pre-rename
  // legacy record. Used to prove legacy keys still validate and switch.
  const key = 'FIGUREQUICK-WL-2026-LEGACYKY';
  await stores.licenses.setJSON(lib.wlRecordKey(key), {
    kind: 'wl', key, scope: { type: 'category', value: 'real-estate-calculators' },
    categoryName: 'Real Estate & Mortgages', domain: 'shop.example', email: 'buyer@example.com',
    name: 'Test Buyer', status: 'active', paymentRef: 'sub_test_123', sessionId: 'cs_test_123',
    subscriptionId: 'sub_test_123', createdAt: new Date().toISOString(),
  });
  await stores.licenses.setJSON(lib.payRefKey('sub_test_123'), { kind: 'wl', key });
  return key;
}
async function seedWlAll(stores, sent, eventId = 'evt_sw_seed_3') {
  const session = checkoutSession({
    id: 'cs_test_124', payment_link: 'plink_w3', amount_total: 7900, subscription: 'sub_test_124',
    custom_fields: [
      { key: 'd', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'big.example' } },
    ],
  });
  await runWebhook(stripeEvent('checkout.session.completed', session, eventId), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_ALL: 'plink_w3' } });
  return sent[0].html.match(/FIGUREQUICK-WL-2026-[A-Z2-9]{8}/)[0];
}
async function runWebhook(eventObj, { stores, mailer, env = {}, fetchImpl, fetchCalls } = {}) {
  const secret = 'whsec_test_secret';
  const rawBody = JSON.stringify(eventObj);
  const sig = signPayload(rawBody, secret);
  assert.equal(lib.verifyStripeSignature(rawBody, sig, secret), true);
  // Exercise the same path the handler uses: verify, parse, handle.
  const parsed = JSON.parse(rawBody);
  // Default test env: the sync/GA4 credentials are configured and the
  // external APIs are stubbed, so a checkout exercises the same paths as
  // production without sending anything. A test can opt out by passing
  // the key as undefined (missing-key path) or its own fetchImpl.
  const calls = fetchCalls || [];
  const fetch = fetchImpl || (async (url, opts) => {
    calls.push({ url, opts });
    return { ok: true, status: 200, text: async () => '', json: async () => ({}) };
  });
  const fullEnv = { BEEHIIV_API_KEY: 'test_beehiiv_key', BREVO_API_KEY: 'test_brevo_key', GA4_API_SECRET: 'test_ga4_secret', ...env };
  return lib.handleStripeEvent(parsed, { stores, mailer, env: fullEnv, fetchImpl: fetch });
}

// ---------------------------------------------------------------------------
// 1. Signature verification
// ---------------------------------------------------------------------------
test('signature: valid signature passes, tampered body fails', () => {
  const secret = 'whsec_test_secret';
  const body = JSON.stringify({ id: 'evt_1', type: 'checkout.session.completed' });
  const sig = signPayload(body, secret);
  assert.equal(lib.verifyStripeSignature(body, sig, secret), true);
  assert.equal(lib.verifyStripeSignature(body + ' ', sig, secret), false);
  assert.equal(lib.verifyStripeSignature(body, sig, 'whsec_wrong'), false);
  assert.equal(lib.verifyStripeSignature(body, null, secret), false);
});

test('signature: stale timestamp rejected, second v1 value accepted', () => {
  const secret = 'whsec_test_secret';
  const body = '{"a":1}';
  const oldTs = Math.floor(Date.now() / 1000) - 3600;
  assert.equal(lib.verifyStripeSignature(body, signPayload(body, secret, oldTs), secret), false);
  const ts = Math.floor(Date.now() / 1000);
  const good = crypto.createHmac('sha256', secret).update(ts + '.' + body, 'utf8').digest('hex');
  assert.equal(lib.verifyStripeSignature(body, 't=' + ts + ',v1=deadbeef,v1=' + good, secret), true);
});

// ---------------------------------------------------------------------------
// 2. Fuzzy matching
// ---------------------------------------------------------------------------
test('matcher: calculator names resolve to the right slug', () => {
  const cases = [
    ['mortgage calculator', 'mortgage-payment-calculator'],
    ['Mortgage Payment Calculator', 'mortgage-payment-calculator'],
    ['BMI', 'bmi-calculator'],
    ['emi', 'emi-calculator'],
    ['compound interest', 'compound-interest-calculator'],
    ['car loan', 'auto-loan-calculator'],
    ['loan', 'loan-calculator'],
    ['401k', '401k-calculator'],
    ['tip calculator', 'gratuity-calculator'],
  ];
  for (const [input, slug] of cases) {
    const m = lib.matchCalculator(input);
    assert.equal(m.confident, true, input + ' should be confident');
    assert.equal(m.match.slug, slug, input);
  }
});

test('matcher: category names resolve to the right page', () => {
  const cases = [
    ['real estate', 'real-estate-calculators'],
    ['mortgage', 'real-estate-calculators'],
    ['tax', 'tax-calculators'],
    ['fitness', 'fitness-health-calculators'],
    ['bmi', 'fitness-health-calculators'],
    ['math', 'math-calculators'],
    ['investing', 'investing-calculators'],
    ['insurance', 'insurance-calculators'],
    ['freelance', 'freelance-calculators'],
  ];
  for (const [input, page] of cases) {
    const m = lib.matchCategory(input);
    assert.equal(m.confident, true, input + ' should be confident');
    assert.equal(m.match.page, page, input);
  }
});

test('matcher: ambiguous or gibberish input is NOT confident', () => {
  for (const input of ['auto', 'asdfqwer', 'xyzzy calc', '']) {
    assert.equal(lib.matchCalculator(input).confident, false, JSON.stringify(input));
  }
  assert.equal(lib.matchCategory('asdfqwer').confident, false);
});

test('matcher: every alias target exists in the catalog', () => {
  // Aliases are internal; verify via behavior instead: known shorthands resolve.
  for (const [input, slug] of [['emi', 'emi-calculator'], ['apr', 'apr-calculator'], ['tdee', 'tdee-calorie-calculator'], ['roi', 'roi-calculator'], ['vat', 'vat-calculator']]) {
    assert.equal(lib.matchCalculator(input).match.slug, slug, input);
  }
  assert.equal(lib.catalog.calculators.length, 242);
  assert.equal(lib.catalog.categories.length, 14);
});

// ---------------------------------------------------------------------------
// 3. Product identification
// ---------------------------------------------------------------------------
test('identifyProduct: link map wins; field fallback works without it', () => {
  const env = {
    FQ_LINK_PRO: 'plink_pro', FQ_LINK_SPONSOR_SINGLE: 'plink_s1', FQ_LINK_SPONSOR_SITEWIDE: 'plink_s2',
    FQ_LINK_WL_SINGLE: 'plink_w1', FQ_LINK_WL_CATEGORY: 'plink_w2', FQ_LINK_WL_ALL: 'plink_w3',
  };
  const map = lib.linkMapFromEnv(env);
  assert.equal(lib.identifyProduct({ payment_link: 'plink_pro', mode: 'payment', custom_fields: [] }, map).product, 'pro');
  assert.equal(lib.identifyProduct({ payment_link: 'plink_w2', mode: 'subscription', custom_fields: [] }, map).product, 'wl-category');
  // Fallback with no link map at all:
  assert.equal(lib.identifyProduct(checkoutSession({ payment_link: null }), {}).product, 'wl-single');
  assert.equal(lib.identifyProduct(checkoutSession({
    payment_link: null,
    custom_fields: [{ key: 'd', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'example.com' } }],
  }), {}).product, 'wl-all');
  assert.equal(lib.identifyProduct(checkoutSession({
    payment_link: null, amount_total: 29900,
    custom_fields: [{ key: 'u', label: { type: 'custom', custom: 'Your website URL' }, type: 'text', text: { value: 'https://sponsor.example' } }],
  }), {}).product, 'sponsor-sitewide');
  assert.equal(lib.identifyProduct({ payment_link: null, mode: 'payment', amount_total: 499, custom_fields: [] }, {}).product, 'pro');
});

test('parseCustomFields: matches by label, ignores order', () => {
  const session = checkoutSession({
    custom_fields: [
      { key: 'f2', label: { type: 'custom', custom: 'Which calculator do you want to embed?' }, type: 'text', text: { value: 'BMI' } },
      { key: 'f1', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'mysite.com' } },
    ],
  });
  const f = lib.parseCustomFields(session);
  assert.equal(f.domain, 'mysite.com');
  assert.equal(f.calculatorText, 'BMI');
  assert.equal(f.categoryText, null);
});

// ---------------------------------------------------------------------------
// 4. Full webhook flows
// ---------------------------------------------------------------------------
test('webhook: Pro purchase issues a code, emails it, replay is a duplicate', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const session = checkoutSession({ mode: 'payment', payment_link: 'plink_pro', amount_total: 499, subscription: null, payment_intent: 'pi_test_1', custom_fields: [] });
  const env = { FQ_LINK_PRO: 'plink_pro' };
  const r1 = await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_pro_1'), { stores, mailer: stubMailer(sent), env });
  assert.equal(r1.product, 'pro');
  assert.equal(sent.length, 2);
  assert.equal(sent[0].to, 'buyer@example.com');
  assert.match(sent[0].html, /FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/);
  assert.match(sent[0].html, /thank-you\.html/);
  const toJacob = sent.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(toJacob);
  assert.equal(toJacob.subject, 'New FigureQuick Pro purchase — buyer@example.com ($4.99/mo)');
  assert.match(toJacob.text, /FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/);
  assert.match(toJacob.text, /cs_test_123/);
  assert.match(toJacob.text, /\$4\.99/);
  const code = sent[0].html.match(/FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/)[0];
  const rec = await stores.licenses.get(lib.proRecordKey(code), { type: 'json' });
  assert.equal(rec.status, 'active');
  assert.equal(rec.email, 'buyer@example.com');
  // Stripe retries the same event: duplicate, no second code/email.
  const r2 = await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_pro_1'), { stores, mailer: stubMailer(sent), env });
  assert.equal(r2.duplicate, true);
  assert.equal(sent.length, 2);
  // A *different* event for the same payment intent reuses the code.
  const sent2 = [];
  const r3 = await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_pro_2'), { stores, mailer: stubMailer(sent2), env });
  assert.equal(r3.codeIssued, false);
  assert.equal(sent2.length, 2);
  assert.match(sent2[0].html, new RegExp(code.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
});

test('webhook: white-label single issues a scoped key with the embed snippet', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const r = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), 'evt_wl_1'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' } });
  assert.equal(r.product, 'wl-single');
  assert.equal(r.keyIssued, true);
  assert.equal(sent.length, 2);
  const toJacob = sent.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(toJacob);
  assert.equal(toJacob.subject, 'New FigureQuick white-label purchase — buyer@example.com (Starter, $9/mo)');
  assert.match(toJacob.text, /https:\/\/www\.example\.com\//);
  assert.match(toJacob.text, /\$9\.00\/month/);
  assert.match(toJacob.text, /cs_test_123/);
  const key = sent[0].html.match(/FIGUREQUICK-WL-2026-[A-Z2-9]{8}/)[0];
  assert.match(sent[0].html, /mortgage-payment-calculator\.html\?embed=1&amp;wl=/);
  assert.match(sent[0].html, /thank-you\.html/);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.deepEqual(rec.scope, { type: 'calculator', value: 'mortgage-payment-calculator' });
  assert.equal(rec.domain, 'https://www.example.com/');
  assert.equal(rec.status, 'active');
});

test('webhook: white-label professional + agency tiers scope to all (unlimited)', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  // Professional ($29): even though the checkout still carries a category
  // field, the key is unlimited — no category matching, no pending.
  const catSession = checkoutSession({
    payment_link: 'plink_w2', amount_total: 2900,
    custom_fields: [
      { key: 'd', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'shop.example' } },
      { key: 'c', label: { type: 'custom', custom: 'Which category?' }, type: 'text', text: { value: 'real estate' } },
    ],
  });
  const r1 = await runWebhook(stripeEvent('checkout.session.completed', catSession, 'evt_wlc_1'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_CATEGORY: 'plink_w2' } });
  assert.equal(r1.product, 'wl-category');
  const key1 = sent[0].html.match(/FIGUREQUICK-WL-2026-[A-Z2-9]{8}/)[0];
  const rec1 = await stores.licenses.get(lib.wlRecordKey(key1), { type: 'json' });
  assert.deepEqual(rec1.scope, { type: 'all' });
  assert.match(sent[0].html, /all 242/);

  const sent2 = [];
  const allSession = checkoutSession({
    id: 'cs_test_124', payment_link: 'plink_w3', amount_total: 7900, subscription: 'sub_test_124',
    custom_fields: [
      { key: 'd', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'big.example' } },
    ],
  });
  const r2 = await runWebhook(stripeEvent('checkout.session.completed', allSession, 'evt_wla_1'), { stores, mailer: stubMailer(sent2), env: { FQ_LINK_WL_ALL: 'plink_w3' } });
  assert.equal(r2.product, 'wl-all');
  const key2 = sent2[0].html.match(/FIGUREQUICK-WL-2026-[A-Z2-9]{8}/)[0];
  const rec2 = await stores.licenses.get(lib.wlRecordKey(key2), { type: 'json' });
  assert.deepEqual(rec2.scope, { type: 'all' });
});

test('webhook: Pro + white-label purchases notify Jacob (monthly + annual subjects)', async () => {
  const stores = lib.memoryStores();
  // Pro: Jacob gets the code, the session id and the $4.99 amount.
  const sent = [];
  const proSession = checkoutSession({ mode: 'payment', payment_link: 'plink_pro', amount_total: 499, subscription: null, payment_intent: 'pi_jac_1', custom_fields: [] });
  await runWebhook(stripeEvent('checkout.session.completed', proSession, 'evt_jac_pro'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_PRO: 'plink_pro' } });
  const proJacob = sent.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(proJacob);
  assert.equal(proJacob.subject, 'New FigureQuick Pro purchase — buyer@example.com ($4.99/mo)');
  assert.match(proJacob.text, /FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/);
  assert.match(proJacob.text, /cs_test_123/);
  assert.match(proJacob.text, /\$4\.99/);

  // WL single monthly: "$9/mo" in the subject, full amount + domain + key in the body.
  const sent2 = [];
  await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), 'evt_jac_wl1'), { stores, mailer: stubMailer(sent2), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' } });
  const wlJacob = sent2.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(wlJacob);
  assert.equal(wlJacob.subject, 'New FigureQuick white-label purchase — buyer@example.com (Starter, $9/mo)');
  assert.match(wlJacob.text, /https:\/\/www\.example\.com\//);
  assert.match(wlJacob.text, /\$9\.00\/month/);
  assert.match(wlJacob.text, /FIGUREQUICK-WL-2026-[A-Z2-9]{8}/);
  assert.match(wlJacob.text, /sub_test_123/);

  // WL category annual: "$290/yr" in the subject, "$290.00/year" in the body.
  const sent3 = [];
  const catAnnual = checkoutSession({
    id: 'cs_test_125', payment_link: 'plink_a2', amount_total: 29000, subscription: 'sub_test_125',
    custom_fields: [
      { key: 'd', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'shop.example' } },
      { key: 'c', label: { type: 'custom', custom: 'Which category?' }, type: 'text', text: { value: 'real estate' } },
    ],
  });
  await runWebhook(stripeEvent('checkout.session.completed', catAnnual, 'evt_jac_wl2'), { stores, mailer: stubMailer(sent3), env: { FQ_LINK_WL_CATEGORY_ANNUAL: 'plink_a2' } });
  const catJacob = sent3.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(catJacob);
  assert.equal(catJacob.subject, 'New FigureQuick white-label purchase — buyer@example.com (Professional, $290/yr)');
  assert.match(catJacob.text, /\$290\.00\/year/);
  assert.match(catJacob.text, /shop\.example/);
  assert.match(catJacob.text, /sub_test_125/);

  // WL all monthly: "(All Calculators, $79/mo)".
  const sent4 = [];
  const allSession = checkoutSession({
    id: 'cs_test_126', payment_link: 'plink_w3', amount_total: 7900, subscription: 'sub_test_126',
    custom_fields: [
      { key: 'd', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'big.example' } },
    ],
  });
  await runWebhook(stripeEvent('checkout.session.completed', allSession, 'evt_jac_wl3'), { stores, mailer: stubMailer(sent4), env: { FQ_LINK_WL_ALL: 'plink_w3' } });
  const allJacob = sent4.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(allJacob);
  assert.equal(allJacob.subject, 'New FigureQuick white-label purchase — buyer@example.com (Agency, $79/mo)');
  assert.match(allJacob.text, /\$79\.00\/month/);
});

test('webhook: unmatchable calculator text escalates, no key is issued', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const session = checkoutSession({
    custom_fields: [
      { key: 'd', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'weird.example' } },
      { key: 'c', label: { type: 'custom', custom: 'Which calculator do you want to embed?' }, type: 'text', text: { value: 'asdfqwer blorp' } },
    ],
  });
  const r = await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_wlp_1'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' } });
  assert.equal(r.pending, true);
  assert.equal(sent.length, 2);
  const toJacob = sent.find((m) => m.to === 'contact@figurequick.com');
  const toCustomer = sent.find((m) => m.to === 'buyer@example.com');
  assert.ok(toJacob && /needs your confirmation/.test(toJacob.subject));
  assert.ok(toCustomer && /being prepared/.test(toCustomer.subject));
  assert.match(toJacob.text, /asdfqwer blorp/);
  const pend = await stores.licenses.get(lib.pendingKey('cs_test_123'), { type: 'json' });
  assert.equal(pend.kind, 'pending');
  // No key exists for this order.
  const listed = await stores.licenses.list({ prefix: 'wl:' });
  assert.equal(listed.blobs.length, 0);
});

test('webhook: sponsorship emails Jacob + the customer, no code', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const session = checkoutSession({
    payment_link: 'plink_s1', amount_total: 9900, subscription: 'sub_sp_1',
    custom_fields: [
      { key: 'u', label: { type: 'custom', custom: 'Your website URL' }, type: 'text', text: { value: 'https://sponsor.example' } },
    ],
  });
  const r = await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_sp_1'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_SPONSOR_SINGLE: 'plink_s1' } });
  assert.equal(r.product, 'sponsor-single');
  assert.equal(sent.length, 2);
  const toJacob = sent.find((m) => m.to === 'contact@figurequick.com');
  const toCustomer = sent.find((m) => m.to === 'buyer@example.com');
  assert.match(toJacob.text, /sponsor\.example/);
  assert.match(toJacob.text, /Single Category/);
  assert.match(toCustomer.subject, /sponsorship is confirmed/);
  assert.match(toCustomer.html, /thank-you\.html/);
});

test('webhook: unknown product and missing email notify Jacob, never crash', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const r1 = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession({ payment_link: 'plink_mystery', custom_fields: [] }), 'evt_unk_1'), { stores, mailer: stubMailer(sent), env: {} });
  assert.equal(r1.unknownProduct, true);
  assert.equal(sent.length, 1);
  assert.equal(sent[0].to, 'contact@figurequick.com');

  const sent2 = [];
  const noEmail = checkoutSession({ customer_details: {}, customer_email: null });
  const r2 = await runWebhook(stripeEvent('checkout.session.completed', noEmail, 'evt_noem_1'), { stores, mailer: stubMailer(sent2), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' } });
  assert.equal(r2.noEmail, true);
  assert.equal(sent2.length, 1);
  assert.equal(sent2[0].to, 'contact@figurequick.com');
});

test('webhook: email failure notifies Jacob and throws (Stripe retries; retry reuses the license)', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const session = checkoutSession({ mode: 'payment', payment_link: 'plink_pro', amount_total: 499, subscription: null, payment_intent: 'pi_fail_1', custom_fields: [] });
  const env = { FQ_LINK_PRO: 'plink_pro' };
  // Customer email always fails; the failure notice to Jacob succeeds.
  const mailer = {
    send: async (msg) => {
      if (msg.to === 'contact@figurequick.com') { sent.push(msg); return true; }
      throw new Error('simulated Brevo outage');
    },
  };
  await assert.rejects(
    runWebhook(stripeEvent('checkout.session.completed', session, 'evt_fail_1'), { stores, mailer, env }),
    /simulated Brevo outage/,
  );
  assert.equal(sent.length, 1);
  assert.match(sent[0].subject, /ACTION NEEDED/);
  assert.match(sent[0].text, /FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/);
  // Retry with a working mailer: same code is reused, not re-issued.
  const sent2 = [];
  const r = await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_fail_1'), { stores, mailer: stubMailer(sent2), env });
  assert.equal(r.codeIssued, false);
  assert.equal(sent2.length, 2);
  const code1 = sent[0].text.match(/FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/)[0];
  assert.ok(sent2[0].html.includes(code1));
});

test('webhook: subscription deleted revokes the key and notifies Jacob', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const session = checkoutSession();
  await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_del_0'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' } });
  const key = sent[0].html.match(/FIGUREQUICK-WL-2026-[A-Z2-9]{8}/)[0];
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.deleted', { id: 'sub_test_123', customer_email: 'buyer@example.com' }, 'evt_del_1'), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.revoked, true);
  assert.equal(r.customerEmailed, true);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.equal(rec.status, 'revoked');
  // P1-3: Jacob AND the customer are emailed now (was Jacob only).
  assert.equal(sent2.length, 2);
  const toJacob = sent2.find((m) => m.to === 'contact@figurequick.com');
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  assert.ok(toJacob);
  assert.match(toJacob.subject, /cancelled/);
  assert.ok(toCustomer);
  assert.match(toCustomer.subject, /subscription is cancelled/);
  assert.match(toCustomer.text, /no longer works/);
  assert.match(toCustomer.text, /pay\.figurequick\.com\/b\/6oU7sK1ve5xUfHC4WUfYY00/);
  assert.ok(toCustomer.html.includes(key));
});

test('webhook: failed invoice payment notifies Jacob AND the customer', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const r = await runWebhook(stripeEvent('invoice.payment_failed', { id: 'in_test_1', customer_email: 'buyer@example.com', amount_due: 2900, subscription: 'sub_test_123' }, 'evt_inv_1'), { stores, mailer: stubMailer(sent), env: {} });
  assert.equal(r.received, true);
  assert.equal(r.customerEmailed, true);
  // Jacob first, then the customer: Stripe does NOT email the customer
  // about failed payments (all customer failed-payment emails are off in
  // the Dashboard), so FigureQuick is the only one telling them.
  assert.equal(sent.length, 2);
  const toJacob = sent.find((m) => m.to === 'contact@figurequick.com');
  const toCustomer = sent.find((m) => m.to === 'buyer@example.com');
  assert.ok(toJacob);
  assert.match(toJacob.text, /\$29\.00/);
  assert.match(toJacob.text, /does NOT email the customer/);
  assert.doesNotMatch(toJacob.text, /has emailed the customer/);
  assert.ok(toCustomer);
  assert.match(toCustomer.subject, /didn't go through/);
  assert.match(toCustomer.html, /update your payment method/);
  assert.match(toCustomer.html, /paused until a payment succeeds/);
});

// ---------------------------------------------------------------------------
// 7. Plan switches (customer.subscription.updated)
// ---------------------------------------------------------------------------
test('plan switch: starter -> professional re-scopes to all, same key', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingle(stores, sent);
  assert.equal(sent.length, 2);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 2900 }), 'evt_sw_1', prevItems(900)), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.switched, true);
  assert.equal(r.from, 'wl-single');
  assert.equal(r.to, 'wl-category');
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  // Professional is unlimited: the key now works on every calculator.
  assert.deepEqual(rec.scope, { type: 'all' });
  assert.equal(rec.status, 'active');
  assert.equal(sent2.length, 2);
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  const toJacob = sent2.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(toCustomer && /plan changed/.test(toCustomer.subject));
  assert.ok(toCustomer.html.includes(key)); // same key, not a new one
  assert.match(toCustomer.html, /all 242/);
  assert.ok(toJacob && /switched/.test(toJacob.subject));
  assert.match(toJacob.text, /Mortgage Calculator/);
});

test('plan switch: cancel-at-period-end toggle changes nothing', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingle(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 900 }), 'evt_sw_2', { cancel_at_period_end: true }), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.noChange, true);
  assert.equal(sent2.length, 0);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.deepEqual(rec.scope, { type: 'calculator', value: 'mortgage-payment-calculator' });
  assert.equal(rec.status, 'active');
});

test('plan switch: legacy category key -> agency widens to all, same key', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlCategory(stores);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 7900 }), 'evt_sw_3', prevItems(2900)), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.switched, true);
  assert.equal(r.from, 'wl-category');
  assert.equal(r.to, 'wl-all');
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.deepEqual(rec.scope, { type: 'all' });
  assert.equal(rec.status, 'active');
  assert.equal(sent2.length, 2);
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  assert.ok(toCustomer.html.includes(key));
  assert.match(toCustomer.html, /all 242/);
});

test('plan switch: all -> single escalates, old scope stays active', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlAll(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ id: 'sub_test_124', amount: 900 }), 'evt_sw_4', prevItems(7900)), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.switched, true);
  assert.equal(r.needsChoice, true);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.deepEqual(rec.scope, { type: 'all' }); // unchanged until someone picks
  assert.equal(rec.status, 'active');
  assert.equal(rec.pendingSwitch.newTier, 'wl-single');
  assert.equal(sent2.length, 2);
  const toJacob = sent2.find((m) => m.to === 'contact@figurequick.com');
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  assert.ok(toJacob && /needs your pick/.test(toJacob.subject));
  assert.match(toJacob.text, /"action": "rescope"/);
  assert.ok(toCustomer && /one quick question/.test(toCustomer.subject));
  assert.ok(toCustomer.html.includes(key));
});

test('plan switch: white-label -> sponsorship revokes the key', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingle(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 9900 }), 'evt_sw_5', prevItems(900)), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.revoked, true);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.equal(rec.status, 'revoked');
  assert.equal(sent2.length, 2);
  const toJacob = sent2.find((m) => m.to === 'contact@figurequick.com');
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  assert.ok(toJacob && /cancelled/.test(toJacob.subject));
  assert.ok(toCustomer && /turned off/.test(toCustomer.subject));
});

test('plan switch: duplicate event is ignored, unknown subscription is a no-op', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  await seedWlSingle(stores, sent);
  const sent2 = [];
  const evt = stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 2900 }), 'evt_sw_6', prevItems(900));
  const r1 = await runWebhook(evt, { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r1.switched, true);
  assert.equal(sent2.length, 2);
  const sent3 = [];
  const r2 = await runWebhook(evt, { stores, mailer: stubMailer(sent3), env: {} });
  assert.equal(r2.duplicate, true);
  assert.equal(sent3.length, 0);

  const sent4 = [];
  const r3 = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ id: 'sub_unknown', amount: 2900 }), 'evt_sw_7', prevItems(900)), { stores, mailer: stubMailer(sent4), env: {} });
  assert.equal(r3.noLicense, true);
  assert.equal(r3.needsChoice, true);
  // No key exists for this subscription, so the switch escalates to Jacob
  // (a customer is paying for a WL tier and has nothing to show for it).
  assert.equal(sent4.length, 1);
  assert.equal(sent4[0].to, 'contact@figurequick.com');
  assert.match(sent4[0].subject, /needs your pick/);
});

test('admin rescope: resolves a pending switch and emails the customer', async () => {
  const libMod = require('../netlify/functions/lib');
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlAll(stores, sent);
  // Switch All -> Single: escalates (pendingSwitch set, scope stays all).
  const sent2 = [];
  await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ id: 'sub_test_124', amount: 900 }), 'evt_sw_8', prevItems(7900)), { stores, mailer: stubMailer(sent2), env: {} });
  const origStores = libMod.realStores;
  const origMailer = libMod.mailerFromEnv;
  libMod.realStores = () => stores;
  libMod.mailerFromEnv = () => stubMailer(sent2);
  try {
    const admin = require('../netlify/functions/admin-issue-key');
    process.env.FQ_ADMIN_SECRET = 'test-admin-secret';
    const badAuth = await admin.handler({
      httpMethod: 'POST', headers: { 'x-admin-secret': 'wrong' },
      body: JSON.stringify({ action: 'rescope', key, calculatorSlug: 'bmi-calculator' }),
    });
    assert.equal(badAuth.statusCode, 401);
    const res = await admin.handler({
      httpMethod: 'POST', headers: { 'x-admin-secret': 'test-admin-secret' },
      body: JSON.stringify({ action: 'rescope', key, calculatorSlug: 'bmi-calculator' }),
    });
    assert.equal(res.statusCode, 200);
    const body = JSON.parse(res.body);
    assert.equal(body.key, key);
    assert.deepEqual(body.scope, { type: 'calculator', value: 'bmi-calculator' });
    const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
    assert.deepEqual(rec.scope, { type: 'calculator', value: 'bmi-calculator' });
    assert.equal(rec.pendingSwitch, undefined);
    assert.equal(rec.status, 'active');
    const toCustomer = sent2.find((m) => m.to === 'buyer@example.com' && /white-label key/.test(m.subject));
    assert.ok(toCustomer);
    assert.ok(toCustomer.html.includes(key));
    assert.match(toCustomer.html, /bmi-calculator\.html\?embed=1&amp;wl=/);
    // Second rescope of the same key works (still active); unknown key 404s.
    const res2 = await admin.handler({
      httpMethod: 'POST', headers: { 'x-admin-secret': 'test-admin-secret' },
      body: JSON.stringify({ action: 'rescope', key: 'FIGUREQUICK-WL-2026-NOPE0000', calculatorSlug: 'bmi-calculator' }),
    });
    assert.equal(res2.statusCode, 404);
  } finally {
    libMod.realStores = origStores;
    libMod.mailerFromEnv = origMailer;
    delete process.env.FQ_ADMIN_SECRET;
  }
});

test('admin rescope: scope "all" widens a legacy category key to unlimited', async () => {
  const libMod = require('../netlify/functions/lib');
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlCategory(stores);
  const origStores = libMod.realStores;
  const origMailer = libMod.mailerFromEnv;
  libMod.realStores = () => stores;
  libMod.mailerFromEnv = () => stubMailer(sent);
  try {
    const admin = require('../netlify/functions/admin-issue-key');
    process.env.FQ_ADMIN_SECRET = 'test-admin-secret';
    const res = await admin.handler({
      httpMethod: 'POST', headers: { 'x-admin-secret': 'test-admin-secret' },
      body: JSON.stringify({ action: 'rescope', key, scope: 'all' }),
    });
    assert.equal(res.statusCode, 200);
    const body = JSON.parse(res.body);
    assert.equal(body.key, key);
    assert.deepEqual(body.scope, { type: 'all' });
    const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
    assert.deepEqual(rec.scope, { type: 'all' });
    assert.equal(rec.status, 'active');
    assert.equal(sent.length, 1);
    assert.match(sent[0].html, /all 242/);
  } finally {
    libMod.realStores = origStores;
    libMod.mailerFromEnv = origMailer;
    delete process.env.FQ_ADMIN_SECRET;
  }
});

// ---------------------------------------------------------------------------
// 5. Validation endpoints (monkey-patched stores)
// ---------------------------------------------------------------------------
test('validate-key and validate-code enforce scope and status', async () => {
  const libMod = require('../netlify/functions/lib');
  const stores = lib.memoryStores();
  const orig = libMod.realStores;
  libMod.realStores = () => stores;
  try {
    const validateKey = require('../netlify/functions/validate-key');
    const validateCode = require('../netlify/functions/validate-code');
    await stores.licenses.setJSON(lib.wlRecordKey('FIGUREQUICK-WL-2026-ABCDEFGH'), {
      kind: 'wl', key: 'FIGUREQUICK-WL-2026-ABCDEFGH',
      scope: { type: 'calculator', value: 'mortgage-payment-calculator' }, status: 'active', email: 'a@b.c',
    });
    // Legacy category-scoped key (issued before the 2026-11-20 tier rename):
    // still valid inside its category, invalid outside it.
    await stores.licenses.setJSON(lib.wlRecordKey('FIGUREQUICK-WL-2026-LEGACY01'), {
      kind: 'wl', key: 'FIGUREQUICK-WL-2026-LEGACY01',
      scope: { type: 'category', value: 'real-estate-calculators' }, status: 'active', email: 'a@b.c',
    });
    await stores.licenses.setJSON(lib.proRecordKey('FIGUREQUICK-PRO-2026-ZZZZZZZZ'), {
      kind: 'pro', code: 'FIGUREQUICK-PRO-2026-ZZZZZZZZ', status: 'active', email: 'a@b.c',
    });
    const ok = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'figurequick-wl-2026-abcdefgh', slug: 'mortgage-payment-calculator', category: 'financial-calculators' } });
    assert.equal(JSON.parse(ok.body).valid, true);
    const wrongCalc = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'FIGUREQUICK-WL-2026-ABCDEFGH', slug: 'bmi-calculator', category: 'fitness-health-calculators' } });
    assert.equal(JSON.parse(wrongCalc.body).valid, false);
    const legacyIn = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'FIGUREQUICK-WL-2026-LEGACY01', slug: 'mortgage-refinance-calculator', category: 'real-estate-calculators' } });
    assert.equal(JSON.parse(legacyIn.body).valid, true);
    const legacyOut = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'FIGUREQUICK-WL-2026-LEGACY01', slug: 'bmi-calculator', category: 'fitness-health-calculators' } });
    assert.equal(JSON.parse(legacyOut.body).valid, false);
    const noKey = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'NOPE', slug: 'mortgage-payment-calculator', category: 'financial-calculators' } });
    assert.equal(JSON.parse(noKey.body).valid, false);
    const codeOk = await validateCode.handler({ httpMethod: 'POST', body: JSON.stringify({ code: 'figurequick-pro-2026-zzzzzzzz' }) });
    assert.equal(JSON.parse(codeOk.body).valid, true);
    const codeBad = await validateCode.handler({ httpMethod: 'POST', body: JSON.stringify({ code: 'wrong-code' }) });
    assert.equal(JSON.parse(codeBad.body).valid, false);
    // Revoked keys stop working.
    const rec = await stores.licenses.get(lib.wlRecordKey('FIGUREQUICK-WL-2026-ABCDEFGH'), { type: 'json' });
    rec.status = 'revoked';
    await stores.licenses.setJSON(lib.wlRecordKey('FIGUREQUICK-WL-2026-ABCDEFGH'), rec);
    const revoked = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'FIGUREQUICK-WL-2026-ABCDEFGH', slug: 'mortgage-payment-calculator', category: 'financial-calculators' } });
    assert.equal(JSON.parse(revoked.body).valid, false);
  } finally {
    libMod.realStores = orig;
  }
});

test('validate-key: old public master key rejected; demo key valid only for the mortgage calculator', async () => {
  const libMod = require('../netlify/functions/lib');
  const stores = lib.memoryStores();
  const orig = libMod.realStores;
  libMod.realStores = () => stores;
  try {
    const validateKey = require('../netlify/functions/validate-key');
    // The old all-scope master key was published in site/config.js and was
    // removed 2026-11-25. It was never issued through checkout, so it has
    // no record in Blobs and must validate false for every slug.
    const master = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'FIGUREQUICK-WL-2026', slug: 'mortgage-payment-calculator', category: 'real-estate-calculators' } });
    assert.equal(JSON.parse(master.body).valid, false);
    const masterOther = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'figurequick-wl-2026', slug: 'bmi-calculator', category: 'fitness-health-calculators' } });
    assert.equal(JSON.parse(masterOther.body).valid, false);
    // Demo key: valid for the mortgage calculator only (white-label page demo).
    const demo = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'FIGUREQUICK-WL-DEMO', slug: 'mortgage-payment-calculator', category: 'real-estate-calculators' } });
    const demoBody = JSON.parse(demo.body);
    assert.equal(demoBody.valid, true);
    assert.deepEqual(demoBody.scope, { type: 'calculator', value: 'mortgage-payment-calculator' });
    // Case-insensitive: the handler uppercases the key first.
    const demoLower = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'figurequick-wl-demo', slug: 'mortgage-payment-calculator', category: 'real-estate-calculators' } });
    assert.equal(JSON.parse(demoLower.body).valid, true);
    // Same key on any other calculator must be rejected.
    const demoWrong = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key: 'FIGUREQUICK-WL-DEMO', slug: 'bmi-calculator', category: 'fitness-health-calculators' } });
    assert.equal(JSON.parse(demoWrong.body).valid, false);
  } finally {
    libMod.realStores = orig;
  }
});

// ---------------------------------------------------------------------------
// 5b. Pro trial codes (30-day free trial, then $4.99/mo to keep)
// ---------------------------------------------------------------------------
test('pro trial: admin issues a trial code; validate-code accepts it within 30 days', async () => {
  const libMod = require('../netlify/functions/lib');
  const stores = lib.memoryStores();
  const sent = [];
  const origStores = libMod.realStores;
  const origMailer = libMod.mailerFromEnv;
  libMod.realStores = () => stores;
  libMod.mailerFromEnv = () => stubMailer(sent);
  try {
    const admin = require('../netlify/functions/admin-issue-key');
    const validateCode = require('../netlify/functions/validate-code');
    process.env.FQ_ADMIN_SECRET = 'test-admin-secret';
    const before = Date.now();
    const res = await admin.handler({
      httpMethod: 'POST', headers: { 'x-admin-secret': 'test-admin-secret' },
      body: JSON.stringify({ action: 'issue-pro-trial', email: 'trial@example.com', name: 'Trial User' }),
    });
    assert.equal(res.statusCode, 200);
    const body = JSON.parse(res.body);
    assert.match(body.code, /FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/);
    assert.equal(body.email, 'trial@example.com');
    assert.equal(body.trial, true);
    const rec = await stores.licenses.get(lib.proRecordKey(body.code), { type: 'json' });
    assert.equal(rec.kind, 'pro');
    assert.equal(rec.status, 'active');
    assert.equal(rec.trial, true);
    assert.equal(rec.email, 'trial@example.com');
    const msLeft = Date.parse(rec.expiresAt) - before;
    // The handler computes expiry from its own clock, a few ms after
    // `before` was captured, so the upper bound needs a small tolerance —
    // without it this assertion fails by 1–2ms on a slow tick.
    assert.ok(msLeft > 29 * 24 * 3600 * 1000 && msLeft <= 30 * 24 * 3600 * 1000 + 60000, 'expiresAt ~30 days out, got ' + msLeft + 'ms');
    assert.equal(rec.expiresAt, body.expiresAt);
    // The customer email carries the code, the trial length and the $4.99 link.
    assert.equal(sent.length, 1);
    assert.equal(sent[0].to, 'trial@example.com');
    assert.match(sent[0].subject, /free trial/i);
    assert.ok(sent[0].html.includes(body.code));
    assert.match(sent[0].html, /30-day/);
    assert.match(sent[0].html, /pay\.figurequick\.com\/b\/00weVcgq89Oacvq896fYY0a/);
    assert.match(sent[0].html, /\$4\.99/);
    // validate-code accepts the fresh trial code, and flags it as a trial.
    const ok = await validateCode.handler({ httpMethod: 'POST', body: JSON.stringify({ code: body.code }) });
    const okBody = JSON.parse(ok.body);
    assert.equal(okBody.valid, true);
    assert.equal(okBody.trial, true);
    assert.equal(okBody.expiresAt, rec.expiresAt);
  } finally {
    libMod.realStores = origStores;
    libMod.mailerFromEnv = origMailer;
    delete process.env.FQ_ADMIN_SECRET;
  }
});

test('pro trial: expired trial code returns valid:false with reason trial_expired; permanent code unaffected', async () => {
  const libMod = require('../netlify/functions/lib');
  const stores = lib.memoryStores();
  const orig = libMod.realStores;
  libMod.realStores = () => stores;
  try {
    const validateCode = require('../netlify/functions/validate-code');
    const past = new Date(Date.now() - 24 * 3600 * 1000).toISOString();
    await stores.licenses.setJSON(lib.proRecordKey('FIGUREQUICK-PRO-2026-EXPIRED1'), {
      kind: 'pro', code: 'FIGUREQUICK-PRO-2026-EXPIRED1', status: 'active', email: 't@e.c',
      trial: true, expiresAt: past, createdAt: new Date(Date.now() - 31 * 24 * 3600 * 1000).toISOString(),
    });
    const expired = await validateCode.handler({ httpMethod: 'POST', body: JSON.stringify({ code: 'FIGUREQUICK-PRO-2026-EXPIRED1' }) });
    const expiredBody = JSON.parse(expired.body);
    assert.equal(expiredBody.valid, false);
    assert.equal(expiredBody.reason, 'trial_expired');
    assert.equal(expiredBody.trial, true);
    assert.equal(expiredBody.expiresAt, past);
    // A permanent code (no trial fields) still validates exactly as before.
    await stores.licenses.setJSON(lib.proRecordKey('FIGUREQUICK-PRO-2026-PERMAN01'), {
      kind: 'pro', code: 'FIGUREQUICK-PRO-2026-PERMAN01', status: 'active', email: 'p@e.c',
    });
    const perm = await validateCode.handler({ httpMethod: 'POST', body: JSON.stringify({ code: 'FIGUREQUICK-PRO-2026-PERMAN01' }) });
    assert.deepEqual(JSON.parse(perm.body), { valid: true });
  } finally {
    libMod.realStores = orig;
  }
});

test('pro trial: unauthorized admin call returns 401; missing or invalid email returns 400', async () => {
  const libMod = require('../netlify/functions/lib');
  const stores = lib.memoryStores();
  const sent = [];
  const origStores = libMod.realStores;
  const origMailer = libMod.mailerFromEnv;
  libMod.realStores = () => stores;
  libMod.mailerFromEnv = () => stubMailer(sent);
  try {
    const admin = require('../netlify/functions/admin-issue-key');
    process.env.FQ_ADMIN_SECRET = 'test-admin-secret';
    const noAuth = await admin.handler({
      httpMethod: 'POST', headers: {},
      body: JSON.stringify({ action: 'issue-pro-trial', email: 't@e.c' }),
    });
    assert.equal(noAuth.statusCode, 401);
    const noEmail = await admin.handler({
      httpMethod: 'POST', headers: { 'x-admin-secret': 'test-admin-secret' },
      body: JSON.stringify({ action: 'issue-pro-trial' }),
    });
    assert.equal(noEmail.statusCode, 400);
    const badEmail = await admin.handler({
      httpMethod: 'POST', headers: { 'x-admin-secret': 'test-admin-secret' },
      body: JSON.stringify({ action: 'issue-pro-trial', email: 'not-an-email' }),
    });
    assert.equal(badEmail.statusCode, 400);
    assert.equal(sent.length, 0);
    assert.equal((await stores.licenses.list({ prefix: 'pro:' })).blobs.length, 0);
  } finally {
    libMod.realStores = origStores;
    libMod.mailerFromEnv = origMailer;
    delete process.env.FQ_ADMIN_SECRET;
  }
});

test('admin-issue-key resolves a pending order and emails the key', async () => {
  const libMod = require('../netlify/functions/lib');
  const stores = lib.memoryStores();
  const sent = [];
  const origStores = libMod.realStores;
  const origMailer = libMod.mailerFromEnv;
  libMod.realStores = () => stores;
  libMod.mailerFromEnv = () => stubMailer(sent);
  try {
    const admin = require('../netlify/functions/admin-issue-key');
    const noAuth = await admin.handler({ httpMethod: 'POST', headers: {}, body: '{}' });
    assert.equal(noAuth.statusCode, 401);
    // Seed a pending order (as the webhook would).
    await stores.licenses.setJSON(lib.pendingKey('cs_pending_1'), {
      kind: 'pending', tier: 'Starter', email: 'buyer@example.com', name: 'Test Buyer',
      domain: 'weird.example', typedText: 'asdfqwer', suggestions: [], paymentRef: 'sub_p_1', sessionId: 'cs_pending_1',
    });
    process.env.FQ_ADMIN_SECRET = 'test-admin-secret';
    const res = await admin.handler({
      httpMethod: 'POST',
      headers: { 'x-admin-secret': 'test-admin-secret' },
      body: JSON.stringify({ sessionId: 'cs_pending_1', calculatorSlug: 'bmi-calculator' }),
    });
    assert.equal(res.statusCode, 200);
    const { key } = JSON.parse(res.body);
    assert.match(key, /FIGUREQUICK-WL-2026-[A-Z2-9]{8}/);
    assert.equal(sent.length, 1);
    assert.match(sent[0].html, /bmi-calculator\.html\?embed=1&amp;wl=/);
    const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
    assert.deepEqual(rec.scope, { type: 'calculator', value: 'bmi-calculator' });
    assert.equal(await stores.licenses.get(lib.pendingKey('cs_pending_1'), { type: 'json' }), null);
    // Second call for the same session: no pending order left.
    const res2 = await admin.handler({
      httpMethod: 'POST',
      headers: { 'x-admin-secret': 'test-admin-secret' },
      body: JSON.stringify({ sessionId: 'cs_pending_1', calculatorSlug: 'bmi-calculator' }),
    });
    assert.equal(res2.statusCode, 404);
  } finally {
    libMod.realStores = origStores;
    libMod.mailerFromEnv = origMailer;
    delete process.env.FQ_ADMIN_SECRET;
  }
});

// ---------------------------------------------------------------------------
// 6. Email templates
// ---------------------------------------------------------------------------
test('email templates render with the key/code, snippet and thank-you link', () => {
  const pro = lib.proCodeEmail({ code: 'FIGUREQUICK-PRO-2026-ABCDEFGH', name: 'Test' });
  assert.match(pro.html, /FIGUREQUICK-PRO-2026-ABCDEFGH/);
  assert.match(pro.html, /marketplace-fee-comparison-chart\.html/);
  assert.match(pro.html, /thank-you\.html/);
  assert.doesNotMatch(pro.html, /{{/);
  const wl = lib.wlKeyEmail({ key: 'FIGUREQUICK-WL-2026-ABCDEFGH', scope: { type: 'calculator', value: 'bmi-calculator' }, domain: 'x.example', calculatorTitle: 'BMI Calculator', calculatorSlug: 'bmi-calculator' });
  assert.match(wl.html, /FIGUREQUICK-WL-2026-ABCDEFGH/);
  assert.match(wl.html, /bmi-calculator\.html\?embed=1&amp;wl=FIGUREQUICK-WL-2026-ABCDEFGH/);
  assert.match(wl.html, /thank-you\.html/);
  assert.doesNotMatch(wl.html, /{{/);
  const wlAll = lib.wlKeyEmail({ key: 'FIGUREQUICK-WL-2026-ABCDEFGH', scope: { type: 'all' }, domain: 'x.example' });
  assert.match(wlAll.html, /all 242/);
  const esc = lib.escalationEmail({ tier: 'Starter', name: 'T', email: 'a@b.c', domain: 'x.example', typedText: 'asdf', suggestions: [{ title: 'BMI Calculator', slug: 'bmi-calculator', score: 40 }], sessionId: 'cs_1', amount: 900 });
  assert.match(esc.text, /asdf/);
  assert.match(esc.text, /bmi-calculator/);
});

// ---------------------------------------------------------------------------
// 7. Annual white-label billing (10x monthly = 2 months free)
// ---------------------------------------------------------------------------
test('identifyProduct: annual payment links map to the same products as monthly', () => {
  const map = lib.linkMapFromEnv({
    FQ_LINK_WL_SINGLE: 'plink_w1', FQ_LINK_WL_CATEGORY: 'plink_w2', FQ_LINK_WL_ALL: 'plink_w3',
    FQ_LINK_WL_SINGLE_ANNUAL: 'plink_a1', FQ_LINK_WL_CATEGORY_ANNUAL: 'plink_a2', FQ_LINK_WL_ALL_ANNUAL: 'plink_a3',
  });
  assert.equal(lib.identifyProduct({ payment_link: 'plink_a1', mode: 'subscription', custom_fields: [] }, map).product, 'wl-single');
  assert.equal(lib.identifyProduct({ payment_link: 'plink_a2', mode: 'subscription', custom_fields: [] }, map).product, 'wl-category');
  assert.equal(lib.identifyProduct({ payment_link: 'plink_a3', mode: 'subscription', custom_fields: [] }, map).product, 'wl-all');
  // Annual amounts never misidentify via the fields fallback: domain +
  // calculator text is wl-single even at $90, and domain-only is wl-all
  // even at $790 (never a sponsorship — that needs a website URL, no domain).
  assert.equal(lib.identifyProduct(checkoutSession({ payment_link: null, amount_total: 9000 }), {}).product, 'wl-single');
  assert.equal(lib.identifyProduct(checkoutSession({
    payment_link: null, amount_total: 79000,
    custom_fields: [{ key: 'd', label: { type: 'custom', custom: "Website domain where you'll embed the calculators" }, type: 'text', text: { value: 'big.example' } }],
  }), {}).product, 'wl-all');
});

test('identifySubscriptionProduct: annual prices resolve to their tiers; other intervals do not', () => {
  const sub = (amount, interval) => ({ id: 'sub_x', items: { data: [{ price: { id: 'p', unit_amount: amount, currency: 'usd', recurring: { interval } } }] } });
  assert.equal(lib.identifySubscriptionProduct(sub(9000, 'year')), 'wl-single');
  assert.equal(lib.identifySubscriptionProduct(sub(29000, 'year')), 'wl-category');
  assert.equal(lib.identifySubscriptionProduct(sub(79000, 'year')), 'wl-all');
  assert.equal(lib.identifySubscriptionProduct(sub(900, 'month')), 'wl-single');
  assert.equal(lib.identifySubscriptionProduct(sub(9000, 'week')), null);
  assert.equal(lib.identifySubscriptionProduct(sub(12345, 'year')), null);
  assert.equal(lib.tierDisplay('wl-single', 'year'), 'Starter ($90/yr)');
  assert.equal(lib.tierDisplay('wl-category', 'month'), 'Professional ($29/mo)');
  assert.equal(lib.tierDisplay('wl-all', 'month'), 'Agency ($79/mo)');
  assert.equal(lib.wlTierName('wl-all', 79000), 'White-Label — Agency ($790/yr)');
  assert.equal(lib.wlTierName('wl-all', 7900), 'White-Label — Agency ($79/mo)');
  assert.equal(lib.wlTierName('wl-category', 29000), 'White-Label — Professional ($290/yr)');
  assert.equal(lib.wlTierName('wl-single', 9000), 'White-Label — Starter ($90/yr)');
  assert.equal(lib.wlAmountLabel(9000), '$90.00/year');
  assert.equal(lib.wlAmountLabel(900), '$9.00/month');
  assert.equal(lib.wlAmountLabel(null), '(unknown)');
});

test('webhook: annual white-label single issues the same scoped key as monthly', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const session = checkoutSession({ payment_link: 'plink_a1', amount_total: 9000 });
  const r = await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_ann_1'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE_ANNUAL: 'plink_a1' } });
  assert.equal(r.product, 'wl-single');
  assert.equal(r.keyIssued, true);
  const key = sent[0].html.match(/FIGUREQUICK-WL-2026-[A-Z2-9]{8}/)[0];
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.deepEqual(rec.scope, { type: 'calculator', value: 'mortgage-payment-calculator' });
});

test('plan switch: monthly -> annual of the same tier changes nothing (same scope)', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingle(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 9000, interval: 'year' }), 'evt_ann_sw_1', prevItems(900, 'month')), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.noChange, true);
  assert.equal(sent2.length, 0);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.deepEqual(rec.scope, { type: 'calculator', value: 'mortgage-payment-calculator' });
  assert.equal(rec.status, 'active');
});

test('plan switch: starter monthly -> professional annual re-scopes to all and names the annual price', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingle(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 29000, interval: 'year' }), 'evt_ann_sw_2', prevItems(900, 'month')), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.switched, true);
  assert.equal(r.from, 'wl-single');
  assert.equal(r.to, 'wl-category');
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  // Professional is unlimited: the key now works on every calculator.
  assert.deepEqual(rec.scope, { type: 'all' });
  assert.equal(rec.status, 'active');
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  assert.ok(toCustomer.html.includes(key)); // same key, not a new one
  assert.match(toCustomer.html, /Professional \(\$290\/yr\)/);
  assert.match(toCustomer.html, /Starter \(\$9\/mo\)/);
  const toJacob = sent2.find((m) => m.to === 'contact@figurequick.com');
  assert.match(toJacob.text, /Professional \(\$290\/yr\)/);
});

test('escalation email labels annual amounts per year, not per month', () => {
  const annual = lib.escalationEmail({ tier: 'Starter', name: 'T', email: 'a@b.c', domain: 'x.example', typedText: 'asdf', suggestions: [], sessionId: 'cs_1', amount: 9000 });
  assert.match(annual.text, /\$90\.00\/year/);
  assert.doesNotMatch(annual.text, /\/month/);
  const monthly = lib.escalationEmail({ tier: 'Starter', name: 'T', email: 'a@b.c', domain: 'x.example', typedText: 'asdf', suggestions: [], sessionId: 'cs_1', amount: 900 });
  assert.match(monthly.text, /\$9\.00\/month/);
});

// ---------------------------------------------------------------------------
// 8. Share / embed engagement notifications (notify-engagement)
// ---------------------------------------------------------------------------
async function runNotify(body, { stores, sent, method = 'POST' } = {}) {
  const libMod = require('../netlify/functions/lib');
  const notify = require('../netlify/functions/notify-engagement');
  const origStores = libMod.realStores;
  const origMailer = libMod.mailerFromEnv;
  libMod.realStores = () => stores;
  libMod.mailerFromEnv = () => stubMailer(sent);
  try {
    return notify.handler({ httpMethod: method, body: typeof body === 'string' ? body : JSON.stringify(body) });
  } finally {
    libMod.realStores = origStores;
    libMod.mailerFromEnv = origMailer;
  }
}

test('notify-engagement: valid share emails Jacob with the exact subject', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const res = await runNotify({ event: 'share', slug: 'mortgage-payment-calculator', network: 'reddit', pageTitle: 'Mortgage Payment Calculator' }, { stores, sent });
  assert.equal(res.statusCode, 200);
  assert.deepEqual(JSON.parse(res.body), { notified: true });
  assert.equal(sent.length, 1);
  assert.equal(sent[0].to, 'contact@figurequick.com');
  assert.equal(sent[0].subject, 'FigureQuick share — reddit — mortgage-payment-calculator');
  assert.match(sent[0].text, /Network: reddit/);
  assert.match(sent[0].text, /https:\/\/figurequick\.com\/mortgage-payment-calculator\.html/);
  assert.match(sent[0].text, /Mortgage Payment Calculator/);
  assert.match(sent[0].text, /Time: \d{4}-\d{2}-\d{2}T/);
});

test('notify-engagement: valid embed emails Jacob; homepage uses the root URL', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const res = await runNotify({ event: 'embed', slug: 'bmi-calculator', pageTitle: 'BMI Calculator' }, { stores, sent });
  assert.equal(res.statusCode, 200);
  assert.equal(sent.length, 1);
  assert.equal(sent[0].subject, 'FigureQuick embed — bmi-calculator');
  assert.match(sent[0].text, /https:\/\/figurequick\.com\/bmi-calculator\.html/);
  assert.doesNotMatch(sent[0].text, /Network:/);

  const sent2 = [];
  const res2 = await runNotify({ event: 'share', slug: 'index', network: 'x', pageTitle: 'FigureQuick' }, { stores, sent: sent2 });
  assert.equal(res2.statusCode, 200);
  assert.equal(sent2[0].subject, 'FigureQuick share — x — index');
  assert.match(sent2[0].text, /Page URL: https:\/\/figurequick\.com\/\n/);
});

test('notify-engagement: non-POST returns 405 and sends no email', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const res = await runNotify({ event: 'share', slug: 'index', network: 'x' }, { stores, sent, method: 'GET' });
  assert.equal(res.statusCode, 405);
  assert.equal(sent.length, 0);
});

test('notify-engagement: invalid payloads return 400 and send no email', async () => {
  const cases = [
    { event: 'click', slug: 'bmi-calculator', network: 'x' },          // bad event
    { event: 'share', slug: 'not-a-real-calculator', network: 'x' },   // unknown slug
    { event: 'share', slug: 'bmi-calculator', network: 'tiktok' },     // bad network
    { event: 'share', slug: 'bmi-calculator' },                        // share without network
    { event: 'embed', slug: 'bmi-calculator', pageTitle: 42 },         // pageTitle must be a string
    { event: 'embed' },                                                // missing slug
    'not json at all',                                                  // invalid JSON
  ];
  for (const body of cases) {
    const stores = lib.memoryStores();
    const sent = [];
    const res = await runNotify(body, { stores, sent });
    assert.equal(res.statusCode, 400, JSON.stringify(body));
    assert.equal(sent.length, 0, JSON.stringify(body));
  }
});

test('notify-engagement: throttle — second identical event within 5 min sends no second email', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const first = await runNotify({ event: 'share', slug: 'bmi-calculator', network: 'facebook' }, { stores, sent });
  assert.equal(first.statusCode, 200);
  assert.equal(sent.length, 1);
  const second = await runNotify({ event: 'share', slug: 'bmi-calculator', network: 'facebook' }, { stores, sent });
  assert.equal(second.statusCode, 200);
  assert.deepEqual(JSON.parse(second.body), { throttled: true });
  assert.equal(sent.length, 1);
  // A different slug is NOT throttled, and neither is a different event on the same slug.
  const otherSlug = await runNotify({ event: 'share', slug: 'apr-calculator', network: 'facebook' }, { stores, sent });
  assert.equal(JSON.parse(otherSlug.body).notified, true);
  assert.equal(sent.length, 2);
  const otherEvent = await runNotify({ event: 'embed', slug: 'bmi-calculator' }, { stores, sent });
  assert.equal(JSON.parse(otherEvent.body).notified, true);
  assert.equal(sent.length, 3);
});

test('notify-engagement: throttle expires after 5 minutes (injected clock)', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const mailer = stubMailer(sent);
  const t0 = Date.now();
  const r1 = await lib.handleEngagementNotification({ event: 'embed', slug: 'bmi-calculator' }, { stores, mailer, now: t0 });
  assert.equal(r1.notified, true);
  assert.equal(sent.length, 1);
  const r2 = await lib.handleEngagementNotification({ event: 'embed', slug: 'bmi-calculator' }, { stores, mailer, now: t0 + 5 * 60 * 1000 - 1 });
  assert.equal(r2.throttled, true);
  assert.equal(sent.length, 1);
  const r3 = await lib.handleEngagementNotification({ event: 'embed', slug: 'bmi-calculator' }, { stores, mailer, now: t0 + 5 * 60 * 1000 });
  assert.equal(r3.notified, true);
  assert.equal(sent.length, 2);
});

test('notify-engagement: hourly cap of 100 blocks the 101st email', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const mailer = stubMailer(sent);
  const now = Date.now();
  await stores.events.setJSON(lib.engagementHourKey(now), { count: 100 });
  const r = await lib.handleEngagementNotification({ event: 'share', slug: 'bmi-calculator', network: 'x' }, { stores, mailer, now });
  assert.equal(r.throttled, true);
  assert.equal(r.reason, 'hourly-cap');
  assert.equal(sent.length, 0);
  // Below the cap, the same payload goes through.
  await stores.events.setJSON(lib.engagementHourKey(now), { count: 99 });
  const r2 = await lib.handleEngagementNotification({ event: 'share', slug: 'bmi-calculator', network: 'x' }, { stores, mailer, now });
  assert.equal(r2.notified, true);
  assert.equal(sent.length, 1);
});

test('notify-engagement: static-page slugs validate; template subjects are exact', () => {
  for (const slug of ['index', 'white-label', 'marketplace-fee-comparison-chart']) {
    assert.equal(lib.validateEngagementPayload({ event: 'embed', slug }).ok, true, slug);
  }
  assert.equal(lib.validateEngagementPayload({ event: 'embed', slug: 'about' }).ok, false);
  const share = lib.engagementJacobEmail({ event: 'share', slug: 'bmi-calculator', network: 'linkedin', pageTitle: null, at: '2026-11-20T00:00:00.000Z' });
  assert.equal(share.subject, 'FigureQuick share — linkedin — bmi-calculator');
  const embed = lib.engagementJacobEmail({ event: 'embed', slug: 'bmi-calculator', network: null, pageTitle: null, at: '2026-11-20T00:00:00.000Z' });
  assert.equal(embed.subject, 'FigureQuick embed — bmi-calculator');
});

// ---------------------------------------------------------------------------
// 9. P0 post-sale fixes (2026-11-25): refund/chargeback revocation,
// $0 Pro checkout = trial code, failed-payment customer email + suspension
// ---------------------------------------------------------------------------
function chargeObject({ id = 'ch_test_1', amount = 900, amount_refunded = 900, payment_intent = 'pi_ref_1', invoice = 'in_test_1', email = 'buyer@example.com' } = {}) {
  return {
    id, object: 'charge', amount, amount_refunded, payment_intent, invoice,
    customer: 'cus_test_1', billing_details: { email },
  };
}
function disputeObject({ id = 'dp_test_1', charge = 'ch_test_1', payment_intent = 'pi_ref_1', amount = 900, reason = 'fraudulent', status = 'needs_response' } = {}) {
  return { id, object: 'dispute', charge, payment_intent, amount, reason, status };
}
async function seedWlSingleWithPi(stores, sent, eventId = 'evt_p0_seed_1') {
  const session = checkoutSession({ payment_intent: 'pi_ref_1' });
  await runWebhook(stripeEvent('checkout.session.completed', session, eventId), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' } });
  return sent[0].html.match(/FIGUREQUICK-WL-2026-[A-Z2-9]{8}/)[0];
}
async function seedProSubscription(stores, sent, eventId = 'evt_p0_seed_pro') {
  const session = checkoutSession({ mode: 'subscription', payment_link: 'plink_pro', amount_total: 499, subscription: 'sub_pro_1', payment_intent: 'pi_pro_1', custom_fields: [] });
  await runWebhook(stripeEvent('checkout.session.completed', session, eventId), { stores, mailer: stubMailer(sent), env: { FQ_LINK_PRO: 'plink_pro' } });
  return sent[0].html.match(/FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/)[0];
}
async function keyIsValid(stores, key, slug = 'mortgage-payment-calculator') {
  const libMod = require('../netlify/functions/lib');
  const orig = libMod.realStores;
  libMod.realStores = () => stores;
  try {
    const validateKey = require('../netlify/functions/validate-key');
    const res = await validateKey.handler({ httpMethod: 'GET', queryStringParameters: { key, slug, category: 'financial-calculators' } });
    return JSON.parse(res.body).valid;
  } finally {
    libMod.realStores = orig;
  }
}
async function codeIsValid(stores, code) {
  const libMod = require('../netlify/functions/lib');
  const orig = libMod.realStores;
  libMod.realStores = () => stores;
  try {
    const validateCode = require('../netlify/functions/validate-code');
    const res = await validateCode.handler({ httpMethod: 'POST', body: JSON.stringify({ code }) });
    return JSON.parse(res.body);
  } finally {
    libMod.realStores = orig;
  }
}

test('P0-1: full refund of a white-label first payment revokes the key', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingleWithPi(stores, sent);
  assert.equal(await keyIsValid(stores, key), true);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('charge.refunded', chargeObject({}), 'evt_ref_1'), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.revoked, true);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.equal(rec.status, 'revoked');
  assert.equal(rec.revokedReason, 'refunded');
  assert.equal(await keyIsValid(stores, key), false);
  assert.equal(sent2.length, 1);
  assert.equal(sent2[0].to, 'contact@figurequick.com');
  assert.match(sent2[0].subject, /license revoked/);
  assert.match(sent2[0].text, /\$9\.00/);
  assert.match(sent2[0].text, /did NOT cancel the subscription/);
});

test('P0-1: partial refund leaves the key active and alerts Jacob', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingleWithPi(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('charge.refunded', chargeObject({ amount_refunded: 450 }), 'evt_ref_2'), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.partial, true);
  assert.equal(r.revoked, false);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.equal(rec.status, 'active');
  assert.equal(await keyIsValid(stores, key), true);
  assert.equal(sent2.length, 1);
  assert.match(sent2[0].subject, /partial refund/);
  assert.match(sent2[0].text, /left active/);
});

test('P0-1: full refund with no matching license escalates to Jacob, nothing crashes', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const r = await runWebhook(stripeEvent('charge.refunded', chargeObject({ payment_intent: 'pi_unknown_1' }), 'evt_ref_3'), { stores, mailer: stubMailer(sent), env: {} });
  assert.equal(r.unmapped, true);
  assert.equal(r.revoked, false);
  assert.equal(sent.length, 1);
  assert.match(sent[0].subject, /license NOT found/);
  assert.match(sent[0].text, /pi_unknown_1/);
});

test('P0-1: dispute revokes the key and names the reason', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingleWithPi(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('charge.dispute.created', disputeObject({}), 'evt_dsp_1'), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.revoked, true);
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.equal(rec.status, 'revoked');
  assert.equal(rec.revokedReason, 'dispute');
  assert.equal(await keyIsValid(stores, key), false);
  assert.equal(sent2.length, 1);
  assert.match(sent2[0].subject, /dispute — license revoked/);
  assert.match(sent2[0].text, /fraudulent/);
});

test('P0-1: refund of a Pro purchase revokes the code', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const code = await seedProSubscription(stores, sent);
  assert.equal((await codeIsValid(stores, code)).valid, true);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('charge.refunded', chargeObject({ amount: 499, amount_refunded: 499, payment_intent: 'pi_pro_1', invoice: null }), 'evt_ref_4'), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.revoked, true);
  const rec = await stores.licenses.get(lib.proRecordKey(code), { type: 'json' });
  assert.equal(rec.status, 'revoked');
  assert.equal((await codeIsValid(stores, code)).valid, false);
  assert.equal(sent2.length, 1);
  assert.match(sent2[0].subject, /license revoked/);
});

test('P0-2: $0 Pro checkout issues a 30-day trial code, not a permanent one', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const session = checkoutSession({ mode: 'subscription', payment_link: 'plink_pro', amount_total: 0, subscription: 'sub_trial_1', payment_intent: 'pi_zero_1', custom_fields: [] });
  const before = Date.now();
  const r = await runWebhook(stripeEvent('checkout.session.completed', session, 'evt_p0_trial'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_PRO: 'plink_pro' } });
  assert.equal(r.product, 'pro');
  assert.equal(r.trial, true);
  assert.equal(sent.length, 2);
  const toCustomer = sent.find((m) => m.to === 'buyer@example.com');
  const toJacob = sent.find((m) => m.to === 'contact@figurequick.com');
  assert.match(toCustomer.subject, /free trial/i);
  assert.match(toCustomer.html, /30-day/);
  assert.match(toJacob.subject, /Pro trial/);
  assert.match(toJacob.text, /\$0\.00 today/);
  const code = toCustomer.html.match(/FIGUREQUICK-PRO-2026-[A-Z2-9]{8}/)[0];
  const rec = await stores.licenses.get(lib.proRecordKey(code), { type: 'json' });
  assert.equal(rec.trial, true);
  assert.equal(rec.status, 'active');
  const msLeft = Date.parse(rec.expiresAt) - before;
  assert.ok(msLeft > 29 * 24 * 3600 * 1000 && msLeft <= 30 * 24 * 3600 * 1000 + 60000, 'expiresAt ~30 days out, got ' + msLeft + 'ms');
  const check = await codeIsValid(stores, code);
  assert.equal(check.valid, true);
  assert.equal(check.trial, true);
  // A normal $4.99 Pro checkout is still a permanent code (no trial flag).
  const sent2 = [];
  const code2 = await seedProSubscription(stores, sent2, 'evt_p0_perm');
  const rec2 = await stores.licenses.get(lib.proRecordKey(code2), { type: 'json' });
  assert.equal(rec2.trial, undefined);
  assert.equal(rec2.expiresAt, undefined);
});

test('P0-3: past-due subscription suspends the key; active again restores it', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingle(stores, sent);
  assert.equal(await keyIsValid(stores, key), true);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 900, status: 'past_due' }), 'evt_p0_pastdue', prevItems(900)), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.suspended, true);
  assert.equal(r.status, 'past_due');
  const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.equal(rec.status, 'suspended');
  assert.equal(rec.suspendedReason, 'past_due');
  assert.equal(await keyIsValid(stores, key), false);
  assert.equal(sent2.length, 1);
  assert.match(sent2[0].subject, /license suspended/);
  assert.match(sent2[0].text, /past_due/);
  // Payment succeeds: subscription back to active, key works again, and
  // the customer is told their access is back on.
  const sent3 = [];
  const r2 = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 900, status: 'active' }), 'evt_p0_active', prevItems(900)), { stores, mailer: stubMailer(sent3), env: {} });
  assert.equal(r2.reactivated, true);
  const rec2 = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
  assert.equal(rec2.status, 'active');
  assert.equal(rec2.suspendedReason, undefined);
  assert.equal(await keyIsValid(stores, key), true);
  assert.equal(sent3.length, 2);
  const toCustomer = sent3.find((m) => m.to === 'buyer@example.com');
  const toJacob = sent3.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(toCustomer && /back on/.test(toCustomer.subject));
  assert.ok(toCustomer.html.includes(key));
  assert.ok(toJacob && /license restored/.test(toJacob.subject));
});

test('P0-3: past-due suspends a Pro code too', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const code = await seedProSubscription(stores, sent);
  assert.equal((await codeIsValid(stores, code)).valid, true);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ id: 'sub_pro_1', amount: 499, status: 'past_due' }), 'evt_p0_pro_pastdue', prevItems(499)), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.suspended, true);
  const rec = await stores.licenses.get(lib.proRecordKey(code), { type: 'json' });
  assert.equal(rec.status, 'suspended');
  assert.equal((await codeIsValid(stores, code)).valid, false);
  assert.equal(sent2.length, 1);
  assert.match(sent2[0].subject, /license suspended/);
  const sent3 = [];
  const r2 = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ id: 'sub_pro_1', amount: 499, status: 'active' }), 'evt_p0_pro_active', prevItems(499)), { stores, mailer: stubMailer(sent3), env: {} });
  assert.equal(r2.reactivated, true);
  assert.equal((await codeIsValid(stores, code)).valid, true);
  assert.equal(sent3.length, 2);
});

// ---------------------------------------------------------------------------
// 10. P1 post-sale automations (2026-11-25): renewal emails, trial
// reminders, cancellation customer email, buyer sync, GA4 purchase event
// ---------------------------------------------------------------------------
function invoiceObject({ id = 'in_test_1', amount_due = 900, amount_paid = null, currency = 'usd', subscription = 'sub_test_123', email = 'buyer@example.com', period_start = 1794000000, period_end = 1796688000, billing_reason = 'subscription_cycle', payment_intent = null, hosted_invoice_url = null, next_payment_attempt = null, priceAmount = 900 } = {}) {
  const inv = {
    id, object: 'invoice', amount_due, currency, subscription,
    customer_email: email, period_start, period_end, billing_reason,
    lines: { data: [{ price: { id: 'price_' + priceAmount, unit_amount: priceAmount, currency, recurring: { interval: 'month' } } }] },
  };
  if (amount_paid != null) inv.amount_paid = amount_paid;
  if (payment_intent) inv.payment_intent = payment_intent;
  if (hosted_invoice_url) inv.hosted_invoice_url = hosted_invoice_url;
  if (next_payment_attempt) inv.next_payment_attempt = next_payment_attempt;
  return inv;
}
async function seedTrialCode(stores, { email = 'trial@example.com', daysLeft = 2, reminded = false, expired = false } = {}) {
  const code = lib.generateProCode();
  const expiresAt = new Date(Date.now() + (expired ? -1 : daysLeft) * 24 * 60 * 60 * 1000).toISOString();
  const rec = { kind: 'pro', code, email, name: 'Trial User', status: 'active', trial: true, expiresAt, createdAt: new Date().toISOString() };
  if (reminded) { rec.reminderSent = true; rec.reminderSentAt = new Date().toISOString(); }
  await stores.licenses.setJSON(lib.proRecordKey(code), rec);
  return code;
}
async function runTrialReminder({ stores, sent }) {
  const libMod = require('../netlify/functions/lib');
  const trialReminder = require('../netlify/functions/trial-reminder');
  const origStores = libMod.realStores;
  const origMailer = libMod.mailerFromEnv;
  libMod.realStores = () => stores;
  libMod.mailerFromEnv = () => stubMailer(sent);
  try {
    return trialReminder.handler({ httpMethod: 'GET' });
  } finally {
    libMod.realStores = origStores;
    libMod.mailerFromEnv = origMailer;
  }
}

test('P1-1: invoice.upcoming emails the customer and Jacob with the renewal date and amount', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const r = await runWebhook(stripeEvent('invoice.upcoming', invoiceObject({}), 'evt_p1_up_1'), { stores, mailer: stubMailer(sent), env: {} });
  assert.equal(r.reminded, true);
  assert.equal(r.product, 'wl-single');
  assert.equal(sent.length, 2);
  const toCustomer = sent.find((m) => m.to === 'buyer@example.com');
  const toJacob = sent.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(toCustomer);
  assert.match(toCustomer.subject, /renews on/);
  assert.match(toCustomer.subject, /\$9\.00/);
  assert.ok(toCustomer.text.includes(lib.fmtDate(1796688000)));
  assert.match(toCustomer.text, /No action is needed/);
  assert.doesNotMatch(toCustomer.text, /Stripe has emailed/);
  assert.ok(toJacob);
  assert.match(toJacob.subject, /renewal coming up/);
  assert.match(toJacob.text, /\$9\.00/);
});

test('P1-1: annual renewal reminder names the yearly amount, not a monthly one', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const r = await runWebhook(stripeEvent('invoice.upcoming', invoiceObject({ amount_due: 79000, priceAmount: 79000 }), 'evt_p1_up_2'), { stores, mailer: stubMailer(sent), env: {} });
  assert.equal(r.product, 'wl-all');
  const toCustomer = sent.find((m) => m.to === 'buyer@example.com');
  assert.match(toCustomer.subject, /\$790\.00/);
  assert.match(toCustomer.text, /Agency \(\$790\/yr\)/);
  assert.doesNotMatch(toCustomer.text, /\$790\.00\/month/);
});

test('P1-1: invoice.paid renewal confirms payment and maps the payment intent, so a renewal refund can revoke', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingle(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('invoice.paid', invoiceObject({ payment_intent: 'pi_renew_1', hosted_invoice_url: 'https://pay.stripe.com/invoice/in_test_1' }), 'evt_p1_renew_1'), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.renewed, true);
  assert.equal(r.paymentIntentMapped, true);
  assert.equal(sent2.length, 2);
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  assert.match(toCustomer.subject, /renewal went through/);
  assert.match(toCustomer.text, /\$9\.00/);
  assert.ok(toCustomer.text.includes(lib.fmtDate(1796688000)));
  assert.match(toCustomer.html, /pay\.stripe\.com\/invoice\/in_test_1/);
  // The renewal payment intent is now mapped: refunding it revokes the key.
  const mapping = await stores.licenses.get(lib.payRefKey('pi_renew_1'), { type: 'json' });
  assert.deepEqual(mapping, { kind: 'wl', key });
  const sent3 = [];
  const r2 = await runWebhook(stripeEvent('charge.refunded', chargeObject({ payment_intent: 'pi_renew_1' }), 'evt_p1_renew_2'), { stores, mailer: stubMailer(sent3), env: {} });
  assert.equal(r2.revoked, true);
  assert.equal(await keyIsValid(stores, key), false);
});

test('P1-1: invoice.paid for the FIRST payment sends no renewal email', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const r = await runWebhook(stripeEvent('invoice.paid', invoiceObject({ billing_reason: 'subscription_create' }), 'evt_p1_renew_3'), { stores, mailer: stubMailer(sent), env: {} });
  assert.equal(r.notRenewal, true);
  assert.equal(sent.length, 0);
});

test('P1-2: trial reminder sends once, 3 days before expiry, never twice', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const mailer = stubMailer(sent);
  const dueCode = await seedTrialCode(stores, { email: 'due@example.com', daysLeft: 2 });
  await seedTrialCode(stores, { email: 'later@example.com', daysLeft: 10 });
  await seedTrialCode(stores, { email: 'reminded@example.com', daysLeft: 2, reminded: true });
  await seedTrialCode(stores, { email: 'expired@example.com', expired: true });
  const r = await lib.sendTrialReminders({ stores, mailer });
  assert.equal(r.checked, 1);
  assert.equal(r.reminded, 1);
  assert.deepEqual(r.failures, []);
  assert.equal(sent.length, 1);
  assert.equal(sent[0].to, 'due@example.com');
  assert.match(sent[0].subject, /trial ends in 3 days/);
  assert.ok(sent[0].html.includes(dueCode));
  const rec = await stores.licenses.get(lib.proRecordKey(dueCode), { type: 'json' });
  assert.equal(rec.reminderSent, true);
  assert.ok(rec.reminderSentAt);
  // Second run: nothing left to remind.
  const r2 = await lib.sendTrialReminders({ stores, mailer });
  assert.equal(r2.checked, 0);
  assert.equal(r2.reminded, 0);
  assert.equal(sent.length, 1);
});

test('P1-2: trial-reminder function handler runs the scan end to end', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  await seedTrialCode(stores, { email: 'due@example.com', daysLeft: 1 });
  const res = await runTrialReminder({ stores, sent });
  assert.equal(res.statusCode, 200);
  assert.deepEqual(JSON.parse(res.body), { ok: true, checked: 1, reminded: 1, failures: [] });
  assert.equal(sent.length, 1);
  assert.equal(sent[0].to, 'due@example.com');
  // Empty run: 200 with nothing to do.
  const sent2 = [];
  const res2 = await runTrialReminder({ stores, sent: sent2 });
  assert.equal(res2.statusCode, 200);
  assert.deepEqual(JSON.parse(res2.body), { ok: true, checked: 0, reminded: 0, failures: [] });
  assert.equal(sent2.length, 0);
});

test('P1-3: scheduling a cancellation emails the customer; a repeat update does not re-email', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const key = await seedWlSingle(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 900, status: 'active', cancelAtPeriodEnd: true, currentPeriodEnd: 1796688000 }), 'evt_p1_sched_1', { cancel_at_period_end: false }), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.cancelScheduled, true);
  assert.equal(sent2.length, 2);
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  const toJacob = sent2.find((m) => m.to === 'contact@figurequick.com');
  assert.ok(toCustomer);
  assert.match(toCustomer.subject, /ends on/);
  assert.ok(toCustomer.text.includes(lib.fmtDate(1796688000)));
  assert.match(toCustomer.text, /keeps working until/);
  assert.match(toCustomer.text, /pay\.figurequick\.com\/b\/6oU7sK1ve5xUfHC4WUfYY00/);
  assert.ok(toCustomer.html.includes(key));
  assert.ok(toJacob);
  assert.match(toJacob.subject, /cancelled/);
  assert.match(toJacob.text, /cancellation scheduled/);
  // The key still works — cancellation is only scheduled, not in effect.
  assert.equal(await keyIsValid(stores, key), true);
  // A later unrelated update while still scheduled sends nothing new.
  const sent3 = [];
  const r2 = await runWebhook(stripeEvent('customer.subscription.updated', subscriptionObject({ amount: 900, status: 'active', cancelAtPeriodEnd: true, currentPeriodEnd: 1796688000 }), 'evt_p1_sched_2', { cancel_at_period_end: true }), { stores, mailer: stubMailer(sent3), env: {} });
  assert.equal(r2.noChange, true);
  assert.equal(sent3.length, 0);
});

test('P1-3: subscription deleted emails a Pro customer with the resubscribe link', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const code = await seedProSubscription(stores, sent);
  const sent2 = [];
  const r = await runWebhook(stripeEvent('customer.subscription.deleted', { id: 'sub_pro_1', customer_email: 'buyer@example.com', ended_at: 1796688000 }, 'evt_p1_del_pro'), { stores, mailer: stubMailer(sent2), env: {} });
  assert.equal(r.revoked, true);
  assert.equal(r.customerEmailed, true);
  assert.equal(sent2.length, 2);
  const toCustomer = sent2.find((m) => m.to === 'buyer@example.com');
  assert.ok(toCustomer);
  assert.match(toCustomer.subject, /subscription is cancelled/);
  assert.ok(toCustomer.text.includes(lib.fmtDate(1796688000)));
  assert.match(toCustomer.text, /pay\.figurequick\.com\/b\/00weVcgq89Oacvq896fYY0a/);
  assert.match(toCustomer.text, /why you left/);
  assert.ok(toCustomer.html.includes(code));
});

test('P1-4: checkout syncs the buyer to Brevo Contacts and Beehiiv exactly once', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const calls = [];
  const r = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), 'evt_p1_sync'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' }, fetchCalls: calls });
  assert.equal(r.received, true);
  assert.equal(r.product, 'wl-single');
  const brevo = calls.filter((c) => String(c.url).includes('api.brevo.com/v3/contacts'));
  assert.equal(brevo.length, 1);
  assert.equal(brevo[0].opts.method, 'POST');
  assert.equal(brevo[0].opts.headers['api-key'], 'test_brevo_key');
  const brevoBody = JSON.parse(brevo[0].opts.body);
  assert.equal(brevoBody.email, 'buyer@example.com');
  assert.equal(brevoBody.attributes.FIRSTNAME, 'Test');
  assert.equal(brevoBody.updateEnabled, true);
  const beehiiv = calls.filter((c) => String(c.url).includes('api.beehiiv.com/v2/publications/pub_15e9bb02-9ad0-4240-880a-db0d4d5cb9fe/subscriptions'));
  assert.equal(beehiiv.length, 1);
  assert.equal(beehiiv[0].opts.headers.Authorization, 'Bearer test_beehiiv_key');
  const beehiivBody = JSON.parse(beehiiv[0].opts.body);
  assert.equal(beehiivBody.email, 'buyer@example.com');
  assert.equal(beehiivBody.reactivate_existing, true);
  assert.equal(beehiivBody.send_welcome_email, false);
  assert.equal(beehiivBody.utm_source, 'figurequick-checkout');
});

test('P1-4: missing Beehiiv key logs, alerts Jacob once, and never fails the checkout', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const calls = [];
  const r = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), 'evt_p1_nokey_1'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single', BEEHIIV_API_KEY: undefined }, fetchCalls: calls });
  assert.equal(r.received, true);
  assert.equal(r.product, 'wl-single');
  assert.equal(calls.filter((c) => String(c.url).includes('api.beehiiv.com')).length, 0);
  const alerts = sent.filter((m) => /needs a key/.test(m.subject));
  assert.equal(alerts.length, 1);
  assert.equal(alerts[0].to, 'contact@figurequick.com');
  assert.match(alerts[0].text, /BEEHIIV_API_KEY/);
  assert.match(alerts[0].text, /Settings → API/);
  // A second order with the same missing key does NOT alert again.
  const sent2 = [];
  const r2 = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession({ id: 'cs_test_124', subscription: 'sub_test_124' }), 'evt_p1_nokey_2'), { stores, mailer: stubMailer(sent2), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single', BEEHIIV_API_KEY: undefined }, fetchCalls: calls });
  assert.equal(r2.received, true);
  assert.equal(sent2.filter((m) => /needs a key/.test(m.subject)).length, 0);
});

test('P1-4: a Brevo sync failure never fails the checkout and alerts Jacob once', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const failingBrevoFetch = async (url) => {
    if (String(url).includes('api.brevo.com')) throw new Error('simulated Brevo outage');
    return { ok: true, status: 200, text: async () => '', json: async () => ({}) };
  };
  const r = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), 'evt_p1_brevofail'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' }, fetchImpl: failingBrevoFetch });
  assert.equal(r.received, true);
  assert.equal(r.product, 'wl-single');
  const alerts = sent.filter((m) => /needs a key/.test(m.subject));
  assert.equal(alerts.length, 1);
  assert.match(alerts[0].text, /Brevo Contacts/);
});

test('P1-5: GA4 purchase event fires with the secret, skipped without it', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const calls = [];
  const r = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), 'evt_p1_ga4_1'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' }, fetchCalls: calls });
  assert.equal(r.received, true);
  const ga = calls.filter((c) => String(c.url).includes('google-analytics.com/mp/collect'));
  assert.equal(ga.length, 1);
  assert.match(ga[0].url, /measurement_id=G-JTQJKB4011/);
  assert.match(ga[0].url, /api_secret=test_ga4_secret/);
  const body = JSON.parse(ga[0].opts.body);
  assert.equal(typeof body.client_id, 'string');
  assert.ok(body.client_id.length > 0);
  assert.equal(body.events.length, 1);
  assert.equal(body.events[0].name, 'purchase');
  assert.equal(body.events[0].params.transaction_id, 'cs_test_123');
  assert.equal(body.events[0].params.value, 9);
  assert.equal(body.events[0].params.currency, 'USD');
  assert.equal(body.events[0].params.items[0].item_id, 'wl-single');
  assert.equal(body.events[0].params.items[0].quantity, 1);
  // Without the secret: no GA4 call, checkout still succeeds.
  const stores2 = lib.memoryStores();
  const sent2 = [];
  const calls2 = [];
  const r2 = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), 'evt_p1_ga4_2'), { stores: stores2, mailer: stubMailer(sent2), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single', GA4_API_SECRET: undefined }, fetchCalls: calls2 });
  assert.equal(r2.received, true);
  assert.equal(calls2.filter((c) => String(c.url).includes('google-analytics.com')).length, 0);
});

test('P1-5: a GA4 failure never fails the checkout', async () => {
  const stores = lib.memoryStores();
  const sent = [];
  const failingGa4Fetch = async (url) => {
    if (String(url).includes('google-analytics.com')) throw new Error('simulated GA4 outage');
    return { ok: true, status: 200, text: async () => '', json: async () => ({}) };
  };
  const r = await runWebhook(stripeEvent('checkout.session.completed', checkoutSession(), 'evt_p1_ga4_3'), { stores, mailer: stubMailer(sent), env: { FQ_LINK_WL_SINGLE: 'plink_test_wl_single' }, fetchImpl: failingGa4Fetch });
  assert.equal(r.received, true);
  assert.equal(r.product, 'wl-single');
});
