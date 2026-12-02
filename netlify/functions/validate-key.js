// validate-key.js — server-side white-label key check for embeds.
// ALL keys are validated here, server-side. The embed script on calculator
// pages calls this endpoint for any wl= key: config.js no longer publishes
// keys (the public all-scope master key was removed 2026-11-25 — a key in a
// public file is not a secret). The sole exception is the demo key handled
// below, which lives in this server-side code only, never in a file served
// to browsers, and is valid only for the demo slugs listed below (mortgage,
// DSCR, SBA loan, BRRRR, rental cash flow, profit margin, SIP, Coast FIRE)
// AND only when embedded on figurequick.com (the client passes the parent
// host; external embeds get valid:false) so the white-label page's demo
// embed keeps working.
// GET /.netlify/functions/validate-key?key=...&slug=<calculator-slug>&category=<category-page>
'use strict';

const lib = require('./lib');

function json(statusCode, obj) {
  return {
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(obj),
  };
}

exports.handler = async (event) => {
  if (event.httpMethod !== 'GET') return json(405, { valid: false, error: 'method not allowed' });
  const q = event.queryStringParameters || {};
  const key = String(q.key || '').trim().toUpperCase();
  const slug = String(q.slug || '').trim().toLowerCase();
  const category = String(q.category || '').trim().toLowerCase();
  if (!key) return json(200, { valid: false });
  // Demo key (server-side only): the white-label page embeds a demo of the
  // mortgage calculator with this key. Valid ONLY for the demo slugs below
  // AND only when the embedding parent page is figurequick.com.
  // The client passes the parent host (document.referrer inside the iframe)
  // as &parent=. The fetch's own Origin/Referer reflect the iframe
  // (figurequick.com), not the parent, so only the client-supplied parent
  // is checked. Missing/empty parent fails closed (valid:false).
  // Paid keys are unaffected (separate branch below, no parent check).
  if (key === 'FIGUREQUICK-WL-DEMO') {
    let parent = String(q.parent || '').trim().toLowerCase();
    parent = parent.replace(/^https?:\/\//, '').split('/')[0].split(':')[0];
    const parentOk = parent === 'figurequick.com' || parent === 'www.figurequick.com';
    const demoSlugs = ['mortgage-calculator', 'mortgage-payment-calculator', 'dscr-calculator', 'sba-loan-calculator', 'brrrr-calculator', 'rental-cash-flow-calculator', 'profit-margin-calculator', 'sip-calculator', 'coast-fire-calculator', 'tdee-macro-calculator'];
    if (parentOk && demoSlugs.includes(slug)) {
      return json(200, { valid: true, scope: { type: 'calculator', value: slug } });
    }
    return json(200, { valid: false });
  }
  try {
    const stores = lib.realStores(event);
    const rec = await stores.licenses.get(lib.wlRecordKey(key), { type: 'json' });
    if (!rec || rec.status !== 'active') return json(200, { valid: false });
    const scope = rec.scope || { type: 'all' };
    let valid = false;
    if (scope.type === 'all') valid = true;
    else if (scope.type === 'calculator' && scope.value && String(scope.value).toLowerCase() === slug) valid = true;
    else if (scope.type === 'category' && scope.value && String(scope.value).toLowerCase() === category) valid = true;
    return json(200, { valid, scope: valid ? scope : undefined });
  } catch (err) {
    console.error('validate-key failed', err);
    return json(500, { valid: false });
  }
};
