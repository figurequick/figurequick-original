// admin-issue-key.js — resolve a white-label order whose calculator could
// not be matched automatically (fuzzy-match escalation).
// Jacob (or Muse, with the secret) confirms the right calculator and this
// endpoint issues the scoped key, stores it, and emails it to the customer
// — no redeploy needed.
//
// POST /.netlify/functions/admin-issue-key
//   Header: x-admin-secret: <FQ_ADMIN_SECRET>
//   Body: { "sessionId": "cs_...", "calculatorSlug": "mortgage-payment-calculator" }
//
// Only resolves orders in the `pending` state (created by the webhook when
// the typed name had no confident match). Returns 404 otherwise.
//
// Tier model (2026-11-20): Starter = 1 calculator (scope 'calculator'),
// Professional = unlimited calculators (scope 'all'), Agency = unlimited
// calculators on up to 5 websites (scope 'all'). Scope 'category' is
// LEGACY: validate-key still honours it for keys issued before the rename,
// but no new key is issued with a category scope. A pending order from the
// old $29 Category tier is resolved to scope 'all' (Professional).
//
// Also handles `{"action": "rescope", "key": "...", "calculatorSlug": "..."}`
// — re-scopes an EXISTING white-label key after a portal plan switch whose
// new tier could not be scoped automatically (downgrade to Starter). Same
// key, new scope; the customer is emailed the updated snippet. No redeploy
// needed. It also accepts `{"action": "rescope", "key": "...", "scope": "all"}`
// to widen a key to unlimited (e.g. a legacy category key moving to
// Professional). A "categoryPage" rescope is still accepted for legacy
// manual use, but it NEVER creates a category-scoped key — it forces
// scope 'all' (see rescopeExistingKey).
//
// Also handles `{"action": "issue-pro-trial", "email": "...", "name": "..."}`
// — issues a free 30-day Pro trial code (same code format as a purchased
// code, stored with trial:true + expiresAt 30 days out) and emails it to
// the customer. After the trial expires the customer subscribes for $4.99/month via the
// existing Pro payment link and the webhook issues an unlock code exactly
// as it does for any Pro purchase. No redeploy needed.
'use strict';

const crypto = require('crypto');
const lib = require('./lib');

function json(statusCode, obj) {
  return {
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(obj),
  };
}

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') return json(405, { error: 'method not allowed' });
  const adminSecret = process.env.FQ_ADMIN_SECRET;
  const provided = (event.headers && (event.headers['x-admin-secret'] || event.headers['X-Admin-Secret'])) || '';
  // Constant-time comparison: a plain !== leaks the secret's length/prefix
  // via timing. timingSafeEqual throws on length mismatch, so the length
  // check comes first; buffers of different length can never match.
  const a = Buffer.from(String(provided), 'utf8');
  const b = Buffer.from(String(adminSecret || ''), 'utf8');
  if (!adminSecret || a.length !== b.length || !crypto.timingSafeEqual(a, b)) return json(401, { error: 'unauthorized' });

  let body;
  try {
    body = JSON.parse(event.body || '{}');
  } catch (e) {
    return json(400, { error: 'invalid JSON' });
  }
  if (String(body.action || '').trim().toLowerCase() === 'rescope') {
    return rescopeExistingKey(event, body);
  }
  if (String(body.action || '').trim().toLowerCase() === 'issue-pro-trial') {
    return issueProTrial(event, body);
  }

  const sessionId = String(body.sessionId || '').trim();
  const calculatorSlug = String(body.calculatorSlug || '').trim().toLowerCase();
  const categoryPage = String(body.categoryPage || '').trim().toLowerCase();
  if (!sessionId || (!calculatorSlug && !categoryPage)) {
    return json(400, { error: 'sessionId and calculatorSlug or categoryPage are required' });
  }

  try {
    const stores = lib.realStores(event);
    const mailer = lib.mailerFromEnv(process.env);
    const pend = await stores.licenses.get(lib.pendingKey(sessionId), { type: 'json' });
    if (!pend || pend.kind !== 'pending') return json(404, { error: 'no pending order for this session' });

    let scope;
    let calculatorTitle;
    let categoryName;
    if (calculatorSlug) {
      const calc = lib.catalog.calculators.find((c) => c.slug === calculatorSlug);
      if (!calc) return json(400, { error: 'unknown calculator slug: ' + calculatorSlug });
      scope = { type: 'calculator', value: calc.slug };
      calculatorTitle = calc.title;
    } else {
      const cat = lib.catalog.categories.find((c) => c.page === categoryPage);
      if (!cat) return json(400, { error: 'unknown category page: ' + categoryPage });
      scope = { type: 'category', value: cat.page };
      categoryName = cat.name;
    }
    // Legacy $29 Category-tier pendings resolve to scope 'all': the $29 tier
    // is now Professional (unlimited calculators). The categoryPage is still
    // accepted (and validated) for backwards compatibility with the
    // documented call shape, but it no longer limits the key.
    if (pend.tier === 'Category') {
      scope = { type: 'all' };
      categoryName = undefined;
    }

    const key = lib.generateWhiteLabelKey();
    const record = {
      kind: 'wl', key, scope, domain: pend.domain || null, email: pend.email, name: pend.name || '',
      status: 'active', paymentRef: pend.paymentRef || null, sessionId,
      subscriptionId: null, createdAt: new Date().toISOString(),
    };
    if (calculatorTitle) record.calculatorTitle = calculatorTitle;
    if (categoryName) record.categoryName = categoryName;
    await stores.licenses.setJSON(lib.wlRecordKey(key), record);
    if (pend.paymentRef) {
      await stores.licenses.setJSON(lib.payRefKey(pend.paymentRef), { kind: 'wl', key });
    }
    await stores.licenses.delete(lib.pendingKey(sessionId));

    const msg = lib.wlKeyEmail({
      key, scope, domain: pend.domain,
      calculatorTitle, calculatorSlug: scope.type === 'calculator' ? scope.value : undefined,
      categoryName, categoryPage: scope.type === 'category' ? scope.value : undefined,
    });
    await mailer.send({ to: pend.email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'white-label'] });
    return json(200, { key, scope, email: pend.email });
  } catch (err) {
    console.error('admin-issue-key failed', err);
    return json(500, { error: 'handler error' });
  }
};

// Re-scope an EXISTING white-label key after a portal plan switch whose new
// tier could not be scoped automatically. Same key, new scope; the customer
// is emailed the updated snippet. The key must exist and be active.
async function rescopeExistingKey(event, body) {
  const key = String(body.key || '').trim().toUpperCase();
  const calculatorSlug = String(body.calculatorSlug || '').trim().toLowerCase();
  const categoryPage = String(body.categoryPage || '').trim().toLowerCase();
  const scopeAll = String(body.scope || '').trim().toLowerCase() === 'all';
  if (!key || (!calculatorSlug && !categoryPage && !scopeAll)) {
    return json(400, { error: 'key and calculatorSlug, categoryPage, or scope "all" are required' });
  }
  try {
    const stores = lib.realStores(event);
    const mailer = lib.mailerFromEnv(process.env);
    const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
    if (!rec || rec.kind !== 'wl') return json(404, { error: 'no white-label key found: ' + key });
    if (rec.status !== 'active') return json(409, { error: 'key is not active (status: ' + rec.status + ')' });
    let scope;
    let calculatorTitle;
    let categoryName;
    if (scopeAll) {
      // Widen to unlimited (e.g. a legacy category key moving to Professional).
      scope = { type: 'all' };
    } else if (calculatorSlug) {
      const calc = lib.catalog.calculators.find((c) => c.slug === calculatorSlug);
      if (!calc) return json(400, { error: 'unknown calculator slug: ' + calculatorSlug });
      scope = { type: 'calculator', value: calc.slug };
      calculatorTitle = calc.title;
    } else {
      // categoryPage is accepted (and validated) for backwards
      // compatibility with the documented call shape, but it NEVER creates
      // a category-scoped key on rescope: scope 'category' is legacy and
      // no new key is issued with it — the key is forced to scope 'all'.
      const cat = lib.catalog.categories.find((c) => c.page === categoryPage);
      if (!cat) return json(400, { error: 'unknown category page: ' + categoryPage });
      scope = { type: 'all' };
    }
    rec.previousScope = rec.scope;
    rec.scope = scope;
    // Scope 'all' carries no calculator title: drop any stale one left
    // from a previous single-calculator scope.
    if (scope.type === 'all') delete rec.calculatorTitle;
    if (calculatorTitle !== undefined) rec.calculatorTitle = calculatorTitle; else delete rec.calculatorTitle;
    if (categoryName !== undefined) rec.categoryName = categoryName; else delete rec.categoryName;
    rec.switchedAt = new Date().toISOString();
    delete rec.pendingSwitch;
    await stores.licenses.setJSON(lib.wlRecordKey(key), rec);
    const msg = lib.wlKeyEmail({
      key, scope, domain: rec.domain,
      calculatorTitle, calculatorSlug: scope.type === 'calculator' ? scope.value : undefined,
      categoryName, categoryPage: scope.type === 'category' ? scope.value : undefined,
    });
    await mailer.send({ to: rec.email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'white-label'] });
    return json(200, { key, scope, email: rec.email });
  } catch (err) {
    console.error('admin-issue-key rescope failed', err);
    return json(500, { error: 'handler error' });
  }
}

// Issue a free 30-day Pro trial code and email it to the customer.
// Same code format as a purchased Pro code; the record carries trial:true
// and expiresAt 30 days out, so validate-code accepts it until expiry and
// then returns valid:false with reason 'trial_expired'. The $4.99/month purchase
// flow is untouched: after expiry the customer subscribes via the existing Pro
// link and the webhook issues an unlock code.
async function issueProTrial(event, body) {
  const email = String(body.email || '').trim().toLowerCase();
  const name = String(body.name || '').trim();
  if (!email || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
    return json(400, { error: 'a valid email is required' });
  }
  try {
    const stores = lib.realStores(event);
    const mailer = lib.mailerFromEnv(process.env);
    const code = lib.generateProCode();
    const expiresAt = lib.proTrialExpiryDate();
    const record = {
      kind: 'pro', code, email, name, status: 'active',
      trial: true, expiresAt, createdAt: new Date().toISOString(),
    };
    await stores.licenses.setJSON(lib.proRecordKey(code), record);
    const msg = lib.proTrialCodeEmail({ code, name, expiresAt });
    try {
      await mailer.send({ to: email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'pro', 'trial'] });
    } catch (err) {
      // The code is stored and valid even if the email failed — return it
      // so the caller can send it manually instead of losing it.
      console.error('admin-issue-key trial email failed', err);
      return json(500, { error: 'trial code issued but email failed to send', code, email, expiresAt });
    }
    return json(200, { code, email, expiresAt, trial: true });
  } catch (err) {
    console.error('admin-issue-key issue-pro-trial failed', err);
    return json(500, { error: 'handler error' });
  }
}
