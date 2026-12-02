// _founder-gmail.js — Gmail API access via raw fetch (no googleapis dep).
// Exchanges GMAIL_REFRESH_TOKEN for an access token, then reads threads and
// sends mail. Shared helper, bundled as an import — NOT a standalone
// Function, so it is NOT in FUNCTION_NAMES.
//
// Env: GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, GMAIL_REFRESH_TOKEN.
// Every export returns { unavailable: true, envVar } instead of throwing
// when credentials are unset, and { unavailable: true, error } on API
// failure — the dashboard shows a Connect badge, never fake data.
'use strict';

const TOKEN_URL = 'https://oauth2.googleapis.com/token';
const GMAIL_BASE = 'https://gmail.googleapis.com/gmail/v1/users/me';

function firstMissingEnv(env) {
  if (!env.GMAIL_CLIENT_ID) return 'GMAIL_CLIENT_ID';
  if (!env.GMAIL_CLIENT_SECRET) return 'GMAIL_CLIENT_SECRET';
  if (!env.GMAIL_REFRESH_TOKEN) return 'GMAIL_REFRESH_TOKEN';
  return null;
}

async function getAccessToken(env, fetchImpl) {
  const f = fetchImpl || fetch;
  const body = new URLSearchParams({
    client_id: env.GMAIL_CLIENT_ID,
    client_secret: env.GMAIL_CLIENT_SECRET,
    refresh_token: env.GMAIL_REFRESH_TOKEN,
    grant_type: 'refresh_token',
  });
  const res = await f(TOKEN_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: body.toString(),
  });
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error('Gmail token exchange failed: HTTP ' + res.status + ' ' + String(text).slice(0, 200));
  }
  const data = await res.json();
  if (!data.access_token) throw new Error('Gmail token exchange returned no access token');
  return data.access_token;
}

function headerValue(headers, name) {
  if (!Array.isArray(headers)) return null;
  const h = headers.find((x) => x && String(x.name || '').toLowerCase() === name.toLowerCase());
  return h ? String(h.value || '') : null;
}

function b64urlDecode(s) {
  if (!s) return '';
  try {
    const norm = String(s).replace(/-/g, '+').replace(/_/g, '/');
    return Buffer.from(norm, 'base64').toString('utf8');
  } catch (e) {
    return '';
  }
}

// Walk a Gmail message payload for the best text/plain body (fallback: any
// text/html part, tags stripped). Returns plain text, capped.
function extractBodyText(payload) {
  if (!payload) return '';
  const parts = [];
  const walk = (node) => {
    if (!node) return;
    if (node.body && node.body.data) {
      parts.push({ mime: String(node.mimeType || ''), data: node.body.data });
    }
    if (Array.isArray(node.parts)) node.parts.forEach(walk);
  };
  walk(payload);
  const plain = parts.find((p) => p.mime === 'text/plain');
  if (plain) return b64urlDecode(plain.data).slice(0, 20000);
  const html = parts.find((p) => p.mime === 'text/html');
  if (html) {
    return b64urlDecode(html.data)
      .replace(/<[^>]*>/g, ' ')
      .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
      .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, ' ')
      .trim().slice(0, 20000);
  }
  return '';
}

function parseAddress(from) {
  const raw = String(from || '');
  const m = raw.match(/^(?:"?([^"<]+)"?\s*)?<([^>]+)>$/);
  if (m) return { name: (m[1] || '').trim() || null, email: m[2].trim() };
  const bare = raw.trim();
  return { name: null, email: bare.includes('@') ? bare : null };
}

function normalizeMessage(msg) {
  const headers = (msg.payload && msg.payload.headers) || [];
  const from = parseAddress(headerValue(headers, 'From'));
  return {
    id: msg.id || null,
    threadId: msg.threadId || null,
    subject: headerValue(headers, 'Subject'),
    from: headerValue(headers, 'From'),
    email: from.email,
    name: from.name,
    date: headerValue(headers, 'Date'),
    snippet: msg.snippet || null,
    bodyText: extractBodyText(msg.payload),
  };
}

// Fetch the inbox threads (latest 50), each with its messages.
// Returns [{ threadId, subject, from, email, name, date, snippet,
//            bodyText, messageCount }] or { unavailable: true, ... }.
async function fetchGmailThreads(env, fetchImpl) {
  const missing = firstMissingEnv(env || {});
  if (missing) return { unavailable: true, envVar: missing };
  const f = fetchImpl || fetch;
  try {
    const token = await getAccessToken(env, f);
    const auth = { Authorization: 'Bearer ' + token };
    const listRes = await f(GMAIL_BASE + '/threads?maxResults=50', { headers: auth });
    if (!listRes.ok) {
      const text = await listRes.text().catch(() => '');
      return { unavailable: true, envVar: 'GMAIL_REFRESH_TOKEN', error: 'Gmail threads list failed: HTTP ' + listRes.status + ' ' + String(text).slice(0, 200) };
    }
    const listData = await listRes.json();
    const threads = Array.isArray(listData.threads) ? listData.threads : [];
    const out = [];
    for (const t of threads) {
      try {
        const res = await f(GMAIL_BASE + '/threads/' + encodeURIComponent(t.id) + '?format=full', { headers: auth });
        if (!res.ok) continue;
        const data = await res.json();
        const messages = Array.isArray(data.messages) ? data.messages.map(normalizeMessage) : [];
        if (!messages.length) continue;
        const first = messages[0];
        const allText = messages.map((m) => m.bodyText || '').filter(Boolean).join('\n\n---\n\n');
        out.push({
          threadId: t.id,
          subject: first.subject,
          from: first.from,
          email: first.email,
          name: first.name,
          date: first.date,
          snippet: data.messages && data.messages.length ? (data.messages[data.messages.length - 1].snippet || first.snippet) : first.snippet,
          bodyText: allText.slice(0, 20000),
          messageCount: messages.length,
          messages,
        });
      } catch (err) {
        console.error('fetchGmailThreads thread read failed for ' + t.id, err);
      }
    }
    return out;
  } catch (err) {
    console.error('fetchGmailThreads failed', err);
    return { unavailable: true, envVar: 'GMAIL_REFRESH_TOKEN', error: String(err && err.message ? err.message : err).slice(0, 300) };
  }
}

// Send one message via the Gmail API. `threadId` (optional) keeps the reply
// in the same Gmail thread. Returns { sent: true, id } or
// { unavailable: true, ... }. The raw RFC 2822 message is base64url-encoded.
async function sendGmailMessage(env, msg, fetchImpl) {
  const missing = firstMissingEnv(env || {});
  if (missing) return { unavailable: true, envVar: missing };
  const f = fetchImpl || fetch;
  try {
    const token = await getAccessToken(env, f);
    const to = String(msg.to || '').trim();
    const subject = String(msg.subject || '').trim();
    const bodyText = String(msg.bodyText || msg.text || '');
    if (!to || !subject) return { unavailable: true, error: 'to and subject are required' };
    const raw = 'To: ' + to + '\r\n'
      + 'Subject: ' + subject.replace(/[\r\n]+/g, ' ') + '\r\n'
      + 'Content-Type: text/plain; charset="UTF-8"\r\n\r\n'
      + bodyText;
    const encoded = Buffer.from(raw, 'utf8').toString('base64')
      .replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    const payload = { raw: encoded };
    if (msg.threadId) payload.threadId = msg.threadId;
    const res = await f(GMAIL_BASE + '/messages/send', {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      return { unavailable: true, envVar: 'GMAIL_REFRESH_TOKEN', error: 'Gmail send failed: HTTP ' + res.status + ' ' + String(text).slice(0, 200) };
    }
    const data = await res.json();
    return { sent: true, id: data.id || null };
  } catch (err) {
    console.error('sendGmailMessage failed', err);
    return { unavailable: true, envVar: 'GMAIL_REFRESH_TOKEN', error: String(err && err.message ? err.message : err).slice(0, 300) };
  }
}

module.exports = { fetchGmailThreads, sendGmailMessage, getAccessToken };
