// get-ratings.js — public read of one calculator's star-rating aggregate.
// Stars only: no comment field, no review text anywhere (Jacob, 2026-11-24).
// Returns aggregates only — individual ratings and IP hashes are never
// stored in a readable form and never exposed here.
//
// GET /.netlify/functions/get-ratings?slug=<calculator slug>
//   -> 200 { "count": N, "average": X | null }   (average rounded to 1 decimal;
//        null while a slug has fewer than 3 ratings — the ≥3 gate: an
//        average from 1–2 ratings is never shown)
//   -> 400 { "error": "..." } on a missing, invalid, or unknown slug
//        (the slug must be a calculator in catalog.json).
'use strict';

const lib = require('./lib');

const SLUG_RE = /^[a-z0-9]+(-[a-z0-9]+)*$/;

function json(statusCode, obj) {
  return {
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(obj),
  };
}

exports.handler = async (event) => {
  if (event.httpMethod !== 'GET') return json(405, { error: 'method not allowed' });
  const params = (event && event.queryStringParameters) || {};
  const slug = typeof params.slug === 'string' ? params.slug.trim() : '';
  if (!slug || slug.length > 80 || !SLUG_RE.test(slug)) {
    return json(400, { error: 'invalid slug' });
  }
  // Never aggregate for a slug that is not a real calculator: a nonexistent
  // slug must not return (or create the impression of) a rating aggregate.
  if (!lib.catalog.calculators.some((c) => c.slug === slug)) {
    return json(400, { error: 'unknown calculator slug: ' + slug });
  }
  try {
    const stores = lib.realStores(event);
    const agg = (await stores.ratings.get(lib.ratingAggKey(slug), { type: 'json' })) || { count: 0, sum: 0 };
    const count = agg.count || 0;
    // ≥3 gate, enforced here: an average from fewer than 3 ratings is
    // never shown, even though the count itself is still returned.
    const average = count >= 3 ? Math.round((agg.sum / count) * 10) / 10 : null;
    return json(200, { count, average });
  } catch (err) {
    console.error('get-ratings failed', err);
    return json(500, { error: 'handler error' });
  }
};
