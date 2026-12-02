// _founder-events.js — centralized founder event / thread / error store.
// Backed by the Netlify Blobs 'figurequick-events' store (lib.realStores).
// Shared helper, bundled as an import by founder-dashboard-api.js and the
// hook sites — NOT a standalone Function, so it is NOT in FUNCTION_NAMES.
//
// Keys:  evt:<id>            one JSON record per event
//        thread:<threadId>   JSON array of event ids in that thread
// All writes are non-blocking from the caller's point of view:
// logFounderEvent never throws and never changes a caller's response.
'use strict';

const crypto = require('crypto');

const CATEGORIES = new Set([
  'sale', 'trial', 'email_inbound', 'email_outbound', 'contact',
  'embed_lead', 'report_email', 'rating', 'payment_failure', 'refund',
  'dispute', 'cancellation', 'system_error',
  // 'audit' — founder-dashboard mutating POST audit records (directive
  // 2026-11-28 9:15 AM). Audit events are admin metadata, never customer data.
  'audit',
]);
const STATUSES = new Set(['new', 'replied', 'resolved']);

const MAX_STR = 2000;
const MAX_MESSAGE = 20000;
const LIST_CAP = 200; // hard bound on any list operation
const THREAD_CAP = 100; // max event ids kept per thread index

function cleanStr(v, max) {
  if (v == null) return null;
  const s = String(v).trim();
  if (!s) return null;
  return s.slice(0, max || MAX_STR);
}

function newId() {
  if (typeof crypto.randomUUID === 'function') return crypto.randomUUID();
  return 'evt_' + Date.now().toString(36) + '_' + crypto.randomBytes(8).toString('hex');
}

// Normalize one inbound event into the shared schema. Unknown categories
// fall back to 'system_error' rather than being dropped silently.
function normalizeEvent(evt) {
  const e = evt && typeof evt === 'object' ? evt : {};
  const id = cleanStr(e.id, 80) || newId();
  const threadId = cleanStr(e.threadId, 120) || id;
  const ts = e.timestamp ? new Date(e.timestamp) : new Date();
  const timestamp = Number.isNaN(ts.getTime()) ? new Date().toISOString() : ts.toISOString();
  return {
    id,
    threadId,
    timestamp,
    category: CATEGORIES.has(e.category) ? e.category : 'system_error',
    type: cleanStr(e.type, 120),
    direction: e.direction === 'outbound' ? 'outbound' : (e.direction === 'inbound' ? 'inbound' : null),
    email: cleanStr(e.email, MAX_STR),
    name: cleanStr(e.name, 200),
    website: cleanStr(e.website, 500),
    subject: cleanStr(e.subject, 500),
    message: cleanStr(e.message, MAX_MESSAGE),
    calculatorSlug: cleanStr(e.calculatorSlug, 120),
    amountCents: Number.isFinite(Number(e.amountCents)) ? Number(e.amountCents) : null,
    plan: cleanStr(e.plan, 120),
    status: STATUSES.has(e.status) ? e.status : 'new',
    metadata: e.metadata && typeof e.metadata === 'object' && !Array.isArray(e.metadata) ? e.metadata : null,
  };
}

function eventKey(id) { return 'evt:' + String(id); }
function threadKey(threadId) { return 'thread:' + String(threadId); }

// Non-blocking, never throws. Returns the stored record, or null on failure.
async function logFounderEvent(stores, evt) {
  try {
    if (!stores || !stores.events) return null;
    const rec = normalizeEvent(evt);
    await stores.events.setJSON(eventKey(rec.id), rec);
    try {
      const idx = (await stores.events.get(threadKey(rec.threadId), { type: 'json' })) || [];
      const ids = Array.isArray(idx) ? idx : [];
      if (!ids.includes(rec.id)) ids.push(rec.id);
      await stores.events.setJSON(threadKey(rec.threadId), ids.slice(-THREAD_CAP));
    } catch (idxErr) {
      console.error('founder-events thread index write failed', idxErr);
    }
    return rec;
  } catch (err) {
    console.error('logFounderEvent failed', err);
    return null;
  }
}

function rangeStartMs(range) {
  const now = Date.now();
  if (range === '24h') return now - 24 * 60 * 60 * 1000;
  if (range === '7d') return now - 7 * 24 * 60 * 60 * 1000;
  if (range === '30d') return now - 30 * 24 * 60 * 60 * 1000;
  return 0; // 'all' or anything else: no lower bound
}

// Latest events, newest first. All evt: records are read, filtered by
// category/range, and sorted newest first BEFORE any cap is applied; only
// then is the result cut to `limit` (default 100, max LIST_CAP). Slicing
// the raw blob list first silently dropped recent/in-range events once the
// store held more than LIST_CAP records (the blob list order is arbitrary).
async function listFounderEvents(stores, opts) {
  const o = opts && typeof opts === 'object' ? opts : {};
  const limit = Math.min(Math.max(parseInt(o.limit, 10) || 100, 1), LIST_CAP);
  const category = CATEGORIES.has(o.category) ? o.category : null;
  const fromMs = o.range ? rangeStartMs(o.range) : 0;
  const listed = await stores.events.list({ prefix: 'evt:' });
  const blobs = (listed && listed.blobs) || [];
  const out = [];
  for (const item of blobs) {
    try {
      const rec = await stores.events.get(item.key, { type: 'json' });
      if (!rec || typeof rec !== 'object') continue;
      if (category && rec.category !== category) continue;
      if (fromMs && Date.parse(rec.timestamp || '') < fromMs) continue;
      out.push(rec);
    } catch (err) {
      console.error('listFounderEvents read failed for ' + item.key, err);
    }
  }
  out.sort((a, b) => Date.parse(b.timestamp || 0) - Date.parse(a.timestamp || 0));
  return out.slice(0, limit);
}

// Full history of one thread, oldest first.
async function getThread(stores, threadId) {
  const clean = cleanStr(threadId, 120);
  if (!clean) return [];
  const ids = (await stores.events.get(threadKey(clean), { type: 'json' })) || [];
  const out = [];
  for (const id of (Array.isArray(ids) ? ids : []).slice(0, THREAD_CAP)) {
    try {
      const rec = await stores.events.get(eventKey(id), { type: 'json' });
      if (rec) out.push(rec);
    } catch (err) {
      console.error('getThread read failed for ' + id, err);
    }
  }
  out.sort((a, b) => Date.parse(a.timestamp || 0) - Date.parse(b.timestamp || 0));
  return out;
}

// Set an event's status. Returns the updated record, or null if not found
// or the status is invalid.
async function updateEventStatus(stores, id, status) {
  if (!STATUSES.has(status)) return null;
  const clean = cleanStr(id, 80);
  if (!clean) return null;
  const rec = await stores.events.get(eventKey(clean), { type: 'json' });
  if (!rec || typeof rec !== 'object') return null;
  rec.status = status;
  await stores.events.setJSON(eventKey(clean), rec);
  return rec;
}

module.exports = {
  CATEGORIES,
  STATUSES,
  LIST_CAP,
  normalizeEvent,
  logFounderEvent,
  listFounderEvents,
  getThread,
  updateEventStatus,
  eventKey,
  threadKey,
};
