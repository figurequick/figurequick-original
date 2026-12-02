// founder-inbound-email.js — inbound email webhook for the Founders'
// Dashboard. Accepts Resend inbound, Cloudflare Email Workers, and
// Postmark inbound JSON payloads. Stores each message as a founder event
// (category email_inbound, direction inbound) and fires a founder alert
// (kind direct_reply) so Jacob sees direct mail / outreach replies.
//
// POST /.netlify/functions/founder-inbound-email
//
// Signature: when INBOUND_EMAIL_WEBHOOK_SECRET is set, the request must
// carry a matching sha256 HMAC over the raw body in `x-webhook-signature`
// or `x-signature` (accepts "sha256=<hex>" or bare hex). Without the secret
// configured the webhook REJECTS the mail (503 inbound_webhook_not_configured,
// fail-closed) — the endpoint is only useful once the provider is pointed
// at it AND the secret is set.
// Errors never leak internals: generic 500 only.
'use strict';

const crypto = require('crypto');
const lib = require('./lib');
const founderEvents = require('./_founder-events');
const founderNotify = require('./_founder-notify');

// Dedupe marker for one inbound messageId, stored in the events Blobs
// store. The raw messageId is never used as a key (it can contain
// < > @ and other key-unsafe characters); the key is its sha256 hex.
const INBOUND_MSGID_PREFIX = 'inbound-msgid:';
function inboundMsgIdKey(messageId) {
  return INBOUND_MSGID_PREFIX + crypto.createHash('sha256').update(String(messageId), 'utf8').digest('hex');
}

function header(event, name) {
  const headers = event.headers || {};
  const wanted = name.toLowerCase();
  for (const k of Object.keys(headers)) {
    if (k.toLowerCase() === wanted) return headers[k];
  }
  return undefined;
}

function json(statusCode, obj) {
  return {
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(obj),
  };
}

function cleanStr(v, max) {
  if (v == null) return null;
  const s = String(v).trim();
  return s ? s.slice(0, max || 2000) : null;
}

function parseAddress(raw) {
  const s = String(raw || '').trim();
  if (!s) return { name: null, email: null };
  const m = s.match(/^(?:"?([^"<]+)"?\s*)?<([^>]+)>$/);
  if (m) return { name: (m[1] || '').trim() || null, email: m[2].trim() };
  return { name: null, email: s.includes('@') ? s : null };
}

// Normalize the three known inbound shapes plus a generic {from, subject,
// body/text} fallback. Returns null when nothing usable is present.
function parseInboundPayload(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) return null;
  // Postmark inbound: From / FromFull / Subject / TextBody / HtmlBody.
  // Resend inbound: from / subject / text / html (+ to, headers).
  // Cloudflare Email Workers: from / subject / text / html, or a
  // { headers, raw } envelope.
  const fromRaw = body.from || body.From || (body.FromFull && body.FromFull.Email)
    || (body.envelope && body.envelope.from) || null;
  const subject = body.subject || body.Subject || null;
  const text = body.text || body.TextBody || body.plain || null;
  const html = body.html || body.HtmlBody || null;
  const toRaw = body.to || body.To || (body.envelope && body.envelope.to) || null;
  const from = parseAddress(fromRaw);
  const bodyText = cleanStr(text, 20000)
    || (html ? cleanStr(String(html).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim(), 20000) : null);
  if (!from.email && !subject && !bodyText) return null;
  return {
    from,
    to: cleanStr(Array.isArray(toRaw) ? toRaw.join(', ') : toRaw, 500),
    subject: cleanStr(subject, 500),
    bodyText,
    messageId: cleanStr(body.messageId || body.MessageID || body.message_id || null, 200),
    provider: body.provider || (body.FromFull ? 'postmark' : (body.envelope ? 'cloudflare' : 'generic')),
  };
}

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') return json(405, { error: 'method not allowed' });
  const rawBody = event.isBase64Encoded
    ? Buffer.from(event.body || '', 'base64').toString('utf8')
    : (event.body || '');
  const secret = process.env.INBOUND_EMAIL_WEBHOOK_SECRET;
  if (secret) {
    const sig = header(event, 'x-webhook-signature') || header(event, 'x-signature');
    if (!founderNotify.verifyHmacSignature(secret, rawBody, sig)) {
      console.error('founder-inbound-email signature verification failed');
      return json(401, { error: 'invalid signature' });
    }
  } else {
    console.error('founder-inbound-email: INBOUND_EMAIL_WEBHOOK_SECRET is not set — rejecting unsigned webhook');
    return json(503, { error: 'inbound_webhook_not_configured' });
  }
  let parsed;
  try {
    parsed = JSON.parse(rawBody);
  } catch (e) {
    return json(400, { error: 'invalid JSON' });
  }
  const inbound = parseInboundPayload(parsed);
  if (!inbound) return json(400, { error: 'unrecognized inbound payload' });
  try {
    const stores = lib.realStores(event);
    // Deduplicate on messageId (Blobs) BEFORE logging the founder event
    // or sending the direct_reply alert: a duplicate webhook delivery
    // must not create a duplicate event or a duplicate alert. A message
    // with no messageId cannot be deduped and is logged once under a
    // time-based threadId, as before.
    let dedupeKey = null;
    if (inbound.messageId) {
      dedupeKey = inboundMsgIdKey(inbound.messageId);
      const seen = await stores.events.get(dedupeKey, { type: 'json' }).catch(() => null);
      if (seen) return json(200, { received: true, duplicate: true, id: seen.eventId || null });
    }
    const threadId = inbound.messageId || ('inbound:' + (inbound.email || 'unknown') + ':' + Date.now());
    const rec = await founderEvents.logFounderEvent(stores, {
      threadId,
      category: 'email_inbound',
      type: 'inbound_email',
      direction: 'inbound',
      email: inbound.from.email,
      name: inbound.from.name,
      subject: inbound.subject,
      message: inbound.bodyText,
      metadata: { provider: inbound.provider, to: inbound.to, messageId: inbound.messageId },
    });
    // Mark this messageId as seen BEFORE alerting, so a redelivery racing
    // this one (or arriving after the event but before the alert) is still
    // recognised as a duplicate and never double-alerts.
    if (dedupeKey) {
      try {
        await stores.events.setJSON(dedupeKey, { at: new Date().toISOString(), eventId: rec ? rec.id : null });
      } catch (markerErr) {
        console.error('founder-inbound-email dedupe marker write failed', markerErr);
      }
    }
    // Fire-and-forget alert (kind direct_reply). The notify helper skips
    // the backup email for this kind, so no reply loop is possible.
    try {
      await founderNotify.notifyFounder(process.env, stores, {
        kind: 'direct_reply',
        title: 'New email: ' + (inbound.subject || '(no subject)'),
        body: 'From: ' + (inbound.from.email || '(unknown)') + '\nSubject: ' + (inbound.subject || '(no subject)') + '\n\n' + String(inbound.bodyText || '').slice(0, 500),
        url: 'https://figurequick.com/hq/',
      });
    } catch (notifyErr) {
      console.error('founder-inbound-email notify failed', notifyErr);
    }
    return json(200, { received: true, id: rec ? rec.id : null });
  } catch (err) {
    console.error('founder-inbound-email failed', err);
    try {
      await founderEvents.logFounderEvent(lib.realStores(event), {
        category: 'system_error',
        type: 'founder_inbound_email_error',
        subject: 'founder-inbound-email handler error',
        message: String(err && err.message ? err.message : err).slice(0, 1000),
      });
    } catch (logErr) { console.error('system_error log failed', logErr); }
    return json(500, { error: 'handler error' });
  }
};
