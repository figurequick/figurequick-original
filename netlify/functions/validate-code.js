// Validates Pro unlock codes strictly server-side against Netlify Blobs (no client-side static fallback).
// POST /.netlify/functions/validate-code  { "code": "FIGUREQUICK-PRO-YYYY-..." }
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
  if (event.httpMethod !== 'POST') return json(405, { valid: false, error: 'method not allowed' });
  let code = '';
  try {
    code = String((JSON.parse(event.body || '{}').code) || '').trim().toUpperCase();
  } catch (e) {
    return json(200, { valid: false });
  }
  if (!code) return json(200, { valid: false });
  // Malformed codes can never be valid — every issued code (permanent or
  // trial) matches FIGUREQUICK-PRO-YYYY-XXXXXXXX. Reject without a Blobs
  // read so garbage input fails fast. This is a superset of the issued
  // format (any 8 alphanumerics), so no real code is ever rejected here.
  if (!/^FIGUREQUICK-PRO-\d{4}-[A-Z0-9]{8}$/.test(code)) return json(200, { valid: false });
  try {
    const stores = lib.realStores(event);
    const rec = await stores.licenses.get(lib.proRecordKey(code), { type: 'json' });
    if (!rec || rec.status !== 'active') return json(200, { valid: false });
    // Trial codes work exactly like permanent codes until their expiry,
    // then stop. The reason lets the UI point the customer at the $4.99/month
    // keep-it link. Permanent codes carry no expiresAt and are unaffected.
    if (rec.trial && rec.expiresAt) {
      const exp = Date.parse(rec.expiresAt);
      if (Number.isFinite(exp) && Date.now() > exp) {
        return json(200, { valid: false, reason: 'trial_expired', trial: true, expiresAt: rec.expiresAt });
      }
      return json(200, { valid: true, trial: true, expiresAt: rec.expiresAt });
    }
    return json(200, { valid: true });
  } catch (err) {
    console.error('validate-code failed', err);
    return json(500, { valid: false });
  }
};
