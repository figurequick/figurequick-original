// notify-engagement.js — email Jacob the moment someone shares a page or
// copies an embed snippet. Shares and embeds are client-side GA4 events
// only (share_click, embed_copy_free, embed_copy_whitelabel), so the client
// pings this endpoint fire-and-forget (sendBeacon) from the same handlers.
//
// POST /.netlify/functions/notify-engagement
//   Body: { "event": "share" | "embed", "slug": "<calculator-or-page slug>",
//           "network": "reddit"|"x"|"facebook"|"linkedin"|"email"|"messenger" (shares),
//           "pageTitle": "<document.title>" }
//
// Throttled so the public endpoint cannot spam Jacob: at most 1 email per
// slug+event per 5 minutes, global cap 100 emails/hour. A throttled request
// returns 200 { throttled: true } and sends no email (the client never
// retries). Invalid payloads return 400 and send no email.
'use strict';

const lib = require('./lib');
const founderEvents = require('./_founder-events');

function json(statusCode, obj) {
  return {
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(obj),
  };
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
  try {
    const result = await lib.handleEngagementNotification(body, {
      env: process.env,
      event,
      stores: lib.realStores(event),
      mailer: lib.mailerFromEnv(process.env),
    });
    if (result.invalid) return json(400, { error: result.error });
    if (result.throttled) return json(200, { throttled: true });
    // Founder-dashboard hook (non-blocking, never changes the response):
    // log an embed as an embed lead, with the referrer domain when the
    // client sent one (body.referrer) or the browser sent one (Referer
    // header). Shares are already emailed to Jacob; they are not leads.
    if (body.event === 'embed' || body.event === 'embed_lead' || body.event === 'embed_copy_free') {
      try {
        const rawRef = (typeof body.referrer === 'string' && body.referrer)
          || (typeof body.referrerDomain === 'string' && body.referrerDomain)
          || ((event.headers && (event.headers.referer || event.headers.Referer)) || '');
        let refDomain = null;
        if (rawRef) {
          try { refDomain = new URL(String(rawRef).includes('://') ? rawRef : 'https://' + rawRef).hostname.replace(/^www\./, ''); } catch (e) { refDomain = null; }
        }
        await founderEvents.logFounderEvent(lib.realStores(event), {
          threadId: 'embed:' + body.slug,
          category: 'embed_lead',
          type: 'embed_lead:engagement',
          direction: 'inbound',
          website: refDomain,
          subject: 'Embed copied: ' + body.slug + (refDomain ? ' (from ' + refDomain + ')' : ''),
          calculatorSlug: body.slug,
          metadata: { referrer: refDomain, source: 'notify-engagement' },
        });
      } catch (hookErr) {
        console.error('notify-engagement founder hook failed', hookErr && hookErr.message ? hookErr.message : hookErr);
      }
    }
    return json(200, { notified: true });
  } catch (err) {
    console.error('notify-engagement failed', err);
    try {
      await founderEvents.logFounderEvent(lib.realStores(event), {
        category: 'system_error',
        type: 'notify_engagement_error',
        subject: 'notify-engagement handler error',
        message: String(err && err.message ? err.message : err).slice(0, 1000),
      });
    } catch (logErr) { console.error('system_error log failed', logErr); }
    return json(500, { error: 'handler error' });
  }
};
