// submit-rating.js — collect one star rating (1-5) for a calculator page.
// Stars only: no comment field, no review text anywhere (Jacob, 2026-11-24).
// The aggregate feeds the page's SoftwareApplication aggregateRating, but
// only once a slug has 3+ real ratings (see build_catalog.py + the pull
// script) — a rating is never invented, seeded, or shown below that bar.
//
// POST /.netlify/functions/submit-rating  { "slug": "<calculator slug>", "stars": 1-5 }
//   -> 200 { "count": N, "average": X }          (average rounded to 1 decimal)
//   -> 200 { "duplicate": true, "count": N, "average": X }  (same IP-hash rated
//        this slug inside 24h — the vote is NOT counted twice)
//   -> 400 { "error": "..." } on an invalid slug or stars value.
//
// Dedupe: one rating per visitor per calculator — the client also keeps a
// localStorage flag, but the server is the authority: one rating per
// IP-hash per slug per 24h, recorded in the same Blobs store. The raw IP is
// never stored or returned; only its SHA-256 hash, inside the dedupe key.
// Aggregates are public (get-ratings reads them); individual ratings and
// IP hashes are never exposed.
'use strict';

const crypto = require('crypto');
const lib = require('./lib');
const founderEvents = require('./_founder-events');

const DAY_MS = 24 * 60 * 60 * 1000;
const SLUG_RE = /^[a-z0-9]+(-[a-z0-9]+)*$/;

function json(statusCode, obj) {
  return {
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(obj),
  };
}

function clientIpHash(event) {
  const headers = (event && event.headers) || {};
  const raw = headers['x-nf-client-connection-ip']
    || (headers['x-forwarded-for'] || '').split(',')[0].trim()
    || headers['x-real-ip']
    || 'no-ip';
  return crypto.createHash('sha256').update(String(raw)).digest('hex');
}

function averageOf(agg) {
  if (!agg || !agg.count) return null;
  return Math.round((agg.sum / agg.count) * 10) / 10;
}

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') return json(405, { error: 'method not allowed' });
  let body;
  try {
    const raw = event.isBase64Encoded
      ? Buffer.from(event.body || '', 'base64').toString('utf8')
      : (event.body || '');
    body = JSON.parse(raw);
  } catch (e) {
    return json(400, { error: 'invalid JSON' });
  }
  const slug = typeof body.slug === 'string' ? body.slug.trim() : '';
  const stars = body.stars;
  if (!slug || slug.length > 80 || !SLUG_RE.test(slug)) {
    return json(400, { error: 'invalid slug' });
  }
  if (typeof stars !== 'number' || !Number.isInteger(stars) || stars < 1 || stars > 5) {
    return json(400, { error: 'stars must be an integer from 1 to 5' });
  }
  try {
    const stores = lib.realStores(event);
    const ipHash = clientIpHash(event);
    const dedupeKey = lib.ratingDedupeKey(slug, ipHash);
    const prior = await stores.ratings.get(dedupeKey, { type: 'json' });
    const aggKey = lib.ratingAggKey(slug);
    const agg = (await stores.ratings.get(aggKey, { type: 'json' })) || { count: 0, sum: 0 };
    if (prior && prior.at && (Date.now() - prior.at) < DAY_MS) {
      return json(200, { duplicate: true, count: agg.count, average: averageOf(agg) });
    }
    const next = { count: (agg.count || 0) + 1, sum: (agg.sum || 0) + stars };
    await stores.ratings.setJSON(aggKey, next);
    await stores.ratings.setJSON(dedupeKey, { at: Date.now() });
    // Founder-dashboard hook (non-blocking, never changes the response):
    // log the counted rating only — duplicates are not new signal.
    try {
      await founderEvents.logFounderEvent(stores, {
        threadId: 'rating:' + slug,
        category: 'rating',
        type: 'rating',
        direction: 'inbound',
        calculatorSlug: slug,
        subject: 'New ' + stars + '-star rating: ' + slug,
        metadata: { stars, count: next.count, average: averageOf(next) },
      });
    } catch (hookErr) {
      console.error('submit-rating founder hook failed', hookErr && hookErr.message ? hookErr.message : hookErr);
    }
    return json(200, { count: next.count, average: averageOf(next) });
  } catch (err) {
    console.error('submit-rating failed', err);
    try {
      await founderEvents.logFounderEvent(lib.realStores(event), {
        category: 'system_error',
        type: 'submit_rating_error',
        subject: 'submit-rating handler error',
        message: String(err && err.message ? err.message : err).slice(0, 1000),
        metadata: { calculatorSlug: slug || null },
      });
    } catch (logErr) { console.error('system_error log failed', logErr); }
    return json(500, { error: 'handler error' });
  }
};
