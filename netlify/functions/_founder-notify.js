// _founder-notify.js — founder alert fan-out for the Founders' Dashboard.
// Two channels, both best-effort, never throw, never block the caller:
//
//   1. FOUNDER_ALERT_WEBHOOK_URL (when set): provider auto-detected from
//      the URL host — ntfy.sh (plain-text body + Title / Priority / Tags /
//      Click headers), Discord (JSON {content}), Slack (JSON {text}), or a
//      generic JSON payload {title, message, category, url, timestamp} for
//      any other webhook. 5s timeout.
//   2. Backup email to contact@figurequick.com via Brevo (lib.mailerFromEnv),
//      SKIPPED for kinds email_inbound / direct_reply so an inbound email
//      can never trigger an alert email loop.
//
// Kinds: sale, trial, direct_reply, contact, embed_lead, payment_failure,
// refund, dispute, cancellation, system_error.
//
// Shared helper, bundled as an import — NOT a standalone Function, so it is
// NOT in FUNCTION_NAMES.
'use strict';

const crypto = require('crypto');
const lib = require('./lib');

const KINDS = new Set([
  'sale', 'trial', 'direct_reply', 'contact', 'embed_lead',
  'payment_failure', 'refund', 'dispute', 'cancellation', 'system_error',
]);

// Inbound-reply kinds never get the backup email — the alert itself was
// caused by an email, and emailing about it risks a reply loop.
const NO_EMAIL_KINDS = new Set(['email_inbound', 'direct_reply']);

// ntfy.sh priority per kind (https://docs.ntfy.sh/publish/#message-priority).
const NTFY_PRIORITY = {
  payment_failure: 'urgent',
  dispute: 'urgent',
  refund: 'high',
  system_error: 'high',
  cancellation: 'high',
  sale: 'default',
  trial: 'default',
  contact: 'default',
  embed_lead: 'default',
  direct_reply: 'default',
};

const HQ_URL = 'https://figurequick.com/hq/';

// Detect the webhook provider from the URL host. Returns one of
// 'ntfy' | 'discord' | 'slack' | 'generic' | 'none'.
function detectProvider(url) {
  if (!url) return 'none';
  let host = '';
  try {
    host = new URL(String(url)).hostname.toLowerCase();
  } catch (e) {
    return 'generic';
  }
  if (host === 'ntfy.sh' || host.endsWith('.ntfy.sh') || host.includes('ntfy')) return 'ntfy';
  if (host === 'discord.com' || host.endsWith('.discord.com')
    || host === 'discordapp.com' || host.endsWith('.discordapp.com')) return 'discord';
  if (host === 'hooks.slack.com' || host.endsWith('.hooks.slack.com')) return 'slack';
  return 'generic';
}

// Build the per-provider request { body, headers } for one alert.
// title/body are already length-capped plain text; url may be null.
function buildWebhookRequest(provider, kind, title, body, url) {
  const link = url || HQ_URL;
  const text = title + (body ? '\n' + body : '');
  if (provider === 'ntfy') {
    return {
      body: text,
      headers: {
        Title: title,
        Priority: NTFY_PRIORITY[kind] || 'default',
        Tags: ['figurequick', 'founder-alert', kind].join(','),
        Click: link,
      },
    };
  }
  if (provider === 'discord') {
    return {
      body: JSON.stringify({ content: '**' + title + '**' + (body ? '\n' + body : '') + '\n' + link }),
      headers: { 'Content-Type': 'application/json' },
    };
  }
  if (provider === 'slack') {
    return {
      body: JSON.stringify({ text: '*' + title + '*' + (body ? '\n' + body : '') + '\n' + link }),
      headers: { 'Content-Type': 'application/json' },
    };
  }
  return {
    body: JSON.stringify({
      title,
      message: body,
      category: kind,
      url: link,
      timestamp: new Date().toISOString(),
    }),
    headers: { 'Content-Type': 'application/json' },
  };
}

async function postWebhook(url, request, fetchImpl) {
  const f = fetchImpl || fetch;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 5000);
  try {
    const res = await f(url, {
      method: 'POST',
      headers: request.headers || { 'Content-Type': 'application/json' },
      body: request.body,
      signal: controller.signal,
    });
    return !!res.ok;
  } catch (err) {
    console.error('founder webhook alert failed', err);
    return false;
  } finally {
    clearTimeout(timer);
  }
}

// alert = { kind, title, body, url }.
// Returns { webhook, emailed, provider }. Never throws.
async function notifyFounder(env, stores, alert) {
  const out = { webhook: false, emailed: false, provider: 'none' };
  try {
    const a = alert && typeof alert === 'object' ? alert : {};
    // The no-email guard is checked against the RAW kind, before
    // normalization: 'email_inbound' is not a member of KINDS, so checking
    // the normalized kind would never match it.
    const rawKind = a.kind;
    const kind = KINDS.has(rawKind) ? rawKind : 'system_error';
    const title = String(a.title || 'FigureQuick alert').slice(0, 200);
    const body = String(a.body || '').slice(0, 2000);
    const url = a.url ? String(a.url).slice(0, 500) : null;
    if (env && env.FOUNDER_ALERT_WEBHOOK_URL) {
      const provider = detectProvider(env.FOUNDER_ALERT_WEBHOOK_URL);
      out.provider = provider;
      out.webhook = await postWebhook(
        env.FOUNDER_ALERT_WEBHOOK_URL,
        buildWebhookRequest(provider, kind, title, body, url),
      );
    }
    if (!NO_EMAIL_KINDS.has(rawKind) && env && env.BREVO_API_KEY) {
      try {
        const mailer = lib.mailerFromEnv(env);
        const html = '<p>' + escapeHtml(body) + '</p>'
          + (url ? '<p><a href="' + escapeHtml(url) + '">' + escapeHtml(url) + '</a></p>' : '');
        await mailer.send({
          to: lib.CONTACT_EMAIL,
          subject: '[Founder] ' + title,
          html,
          text: body + (url ? '\n' + url : ''),
          tags: ['figurequick', 'founder-alert', kind],
        });
        out.emailed = true;
      } catch (err) {
        console.error('founder backup alert email failed', err);
      }
    }
    if (out.provider === 'none' && out.emailed) out.provider = 'email';
    // NOTE: no event record is written for the alert itself. The call sites
    // already log the underlying business event (sale, inbound email, ...);
    // writing a second record here would double-count it in the dashboard
    // KPIs (a 'sale' alert logged as category sale counted twice).
    return out;
  } catch (err) {
    console.error('notifyFounder failed', err);
    return out;
  }
}

function escapeHtml(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

// HMAC helper shared by founder-inbound-email.js (kept here so the webhook
// handler stays small). Returns true only on a constant-time match.
function verifyHmacSignature(secret, rawBody, signatureHeader) {
  if (!secret || !signatureHeader || rawBody == null) return false;
  const sig = String(signatureHeader).trim().replace(/^sha256=/i, '');
  if (!/^[0-9a-fA-F]+$/.test(sig)) return false;
  const expected = crypto.createHmac('sha256', secret).update(rawBody, 'utf8').digest('hex');
  const a = Buffer.from(sig.toLowerCase(), 'utf8');
  const b = Buffer.from(expected, 'utf8');
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

module.exports = { KINDS, notifyFounder, verifyHmacSignature, detectProvider, buildWebhookRequest };
