// founder-dashboard-api.js — auth-gated Founders' Dashboard API.
// Serves the /hq/ dashboard (site/hq/index.html, built by the UI worker).
// JSON only — no server-side HTML rendering.
//
// Auth: a 30-day HttpOnly HMAC-signed session cookie (fq_hq_session) OR a
// Bearer token (Authorization header), compared with crypto.timingSafeEqual
// against FOUNDER_DASHBOARD_SECRET. Passwordless entry points:
//   - POST action=request_magic_link (unauthenticated): Brevo emails a
//     15-minute single-use HMAC-signed login link to the founder inbox.
//     The link is https://figurequick.com/hq/#magic=<token> — the token
//     lives in the URL hash fragment, so email scanners prefetching the
//     GET can never see or burn it.
//   - POST action=exchange_magic (unauthenticated): exchanges the
//     #magic= token for a session cookie (the 1-click login flow).
//     GET ?magic=... never consumes a nonce; it 302s to /hq/.
//   - POST action=exchange_key (unauthenticated): exchanges the dashboard
//     key for a session cookie (the #key= magic bookmark flow).
//   - POST action=logout: clears the session cookie.
//   - Secret unset  -> 503 { error: 'dashboard_not_configured' }
//   - Unauthenticated -> 401 with an EMPTY body (0 bytes leaked).
//
// GET  ?range=24h|7d|30d|all
//   -> { asOf, morningBrief, stripe, inbox, analytics, outreach,
//        systemHealth, alerts }
//   Each section is live data, or { unavailable: true, envVar } when its
//   credential is unset. Numbers are never invented.
//
// POST { action }  (auth required, all actions)
//   Every POST returns { ok: true, ...data } on success and
//   { ok: false, error: '<specific actionable reason>' } on failure.
//   reply_email      { threadId, to, subject, body }
//   update_status    { id, status }
//   update_scorecard { delta }  (or { field, delta: n }, converted)
//   upsert_prospect  { prospect }
//   send_test_alert  {}  -> { ok, sent, provider, webhook, emailed }
//
// Blobs keys (events store): founder:scorecard, founder:prospects,
// founder:deploy (shape { id, timestamp }), founder:hardlock (shape
// { locked: true/false, at }). NOTE: no writer for founder:deploy /
// founder:hardlock exists anywhere in the repo, so both read as
// { unavailable: true } and the UI renders "not recorded" until one is
// added. That is graceful degradation, not a bug — do NOT invent data.
'use strict';

const crypto = require('crypto');
const lib = require('./lib');
const founderEvents = require('./_founder-events');
const founderGmail = require('./_founder-gmail');
const founderNotify = require('./_founder-notify');

const CONTACT_EMAIL = lib.CONTACT_EMAIL;
const SCORECARD_KEY = 'founder:scorecard';
const PROSPECTS_KEY = 'founder:prospects';
const DEPLOY_KEY = 'founder:deploy';
const HARDLOCK_KEY = 'founder:hardlock';
const RANGES = new Set(['24h', '7d', '30d', 'all']);

function json(statusCode, obj, extraHeaders) {
  return {
    statusCode,
    headers: Object.assign({ 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, extraHeaders || {}),
    body: obj === null ? '' : JSON.stringify(obj),
  };
}

function unavailable(envVar) { return { unavailable: true, envVar, asOf: new Date().toISOString() }; }

// --- auth ---------------------------------------------------------------
function parseCookies(event) {
  const out = {};
  const raw = (event.headers && (event.headers.cookie || event.headers.Cookie)) || '';
  String(raw).split(';').forEach((part) => {
    const i = part.indexOf('=');
    if (i > 0) {
      // A malformed Cookie header (bad %-escape) must not 500 the whole
      // request — skip the undecodable pair; the caller stays
      // unauthenticated instead of throwing.
      try {
        out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim());
      } catch (e) { /* skip malformed cookie pair */ }
    }
  });
  return out;
}

function isAuthed(event) {
  const secret = process.env.FOUNDER_DASHBOARD_SECRET;
  if (!secret) return { configured: false, authed: false };
  const headers = event.headers || {};
  const authHeader = headers.authorization || headers.Authorization;
  if (typeof authHeader === 'string' && authHeader.toLowerCase().startsWith('bearer ')) {
    const token = authHeader.slice(7).trim();
    const a = Buffer.from(String(token).trim(), 'utf8');
    const b = Buffer.from(String(secret).trim(), 'utf8');
    const ok = a.length === b.length && crypto.timingSafeEqual(a, b);
    return { configured: true, authed: ok, token: ok ? String(token) : null };
  }
  // HMAC-signed session cookie (fq_hq_session) — the primary passwordless
  // auth. Bearer remains for API clients.
  const sessionToken = parseCookies(event)[SESSION_COOKIE] || null;
  if (!sessionToken) return { configured: true, authed: false, token: null };
  const payload = verifyToken(secret, sessionToken);
  if (payload && payload.v === 1 && Number.isFinite(payload.exp) && payload.exp > Date.now()) {
    return { configured: true, authed: true, token: sessionToken, via: 'session' };
  }
  return { configured: true, authed: false, token: null };
}

// --- HMAC-signed session cookie + magic-link tokens -----------------------
// Session token: base64url(JSON {v:1, exp}) + '.' + base64url(HMAC-SHA256(secret, payloadB64))
// Magic token:   base64url(JSON {nonce, exp}) + '.' + base64url(HMAC-SHA256(secret, payloadB64))
// Both verified with crypto.timingSafeEqual. The raw secret is never placed
// in a cookie or a URL; only the HMAC-signed token is. (b64url is defined
// in the GA4 section below; function declarations hoist, so it is usable
// here.)
const SESSION_COOKIE = 'fq_hq_session';
const SESSION_MAX_AGE = 30 * 24 * 60 * 60; // 30 days, in seconds
const MAGIC_TTL_MS = 15 * 60 * 1000; // 15 minutes
const MAGIC_RATE_KEY = 'founder:magic-link-rate';
const MAGIC_NONCE_PREFIX = 'founder:magic-nonce:';

function hmacSign(secret, payloadB64) {
  return b64url(crypto.createHmac('sha256', secret).update(payloadB64, 'utf8').digest());
}
function signToken(secret, payloadObj) {
  const payloadB64 = b64url(JSON.stringify(payloadObj));
  return payloadB64 + '.' + hmacSign(secret, payloadB64);
}
function verifyToken(secret, token) {
  if (typeof token !== 'string') return null;
  const dot = token.indexOf('.');
  if (dot <= 0) return null;
  const payloadB64 = token.slice(0, dot);
  const sig = token.slice(dot + 1);
  const expected = hmacSign(secret, payloadB64);
  const a = Buffer.from(sig, 'utf8');
  const b = Buffer.from(expected, 'utf8');
  if (a.length !== b.length) return null;
  if (!crypto.timingSafeEqual(a, b)) return null;
  let payload;
  try {
    payload = JSON.parse(Buffer.from(payloadB64, 'base64').toString('utf8'));
  } catch (e) { return null; }
  return payload && typeof payload === 'object' ? payload : null;
}
function issueSession(secret) {
  return signToken(secret, { v: 1, exp: Date.now() + SESSION_MAX_AGE * 1000 });
}
function sessionCookieHeader(token) {
  return SESSION_COOKIE + '=' + token + '; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=' + SESSION_MAX_AGE;
}
function clearSessionCookieHeader() {
  return SESSION_COOKIE + '=; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=0';
}

// Actor label for the audit log (directive 2026-11-28 9:15 AM): the stable
// label 'founder' plus a short hash of the presented token so distinct
// sessions are distinguishable. The token itself is never stored.
function actorId(token) {
  const hash = crypto.createHash('sha256').update(String(token || ''), 'utf8').digest('hex').slice(0, 8);
  return 'founder:' + hash;
}

// Write one audit record for a mutating POST action. Never throws; the
// audit write must never fail the action it records.
async function logAudit(stores, actor, action, diff) {
  try {
    await founderEvents.logFounderEvent(stores, {
      category: 'audit',
      type: 'audit:' + action,
      direction: 'outbound',
      subject: 'Dashboard action: ' + action,
      message: null,
      metadata: { actor, action, diff, at: new Date().toISOString() },
    });
  } catch (err) {
    console.error('audit log failed', err);
  }
}

// --- small helpers ------------------------------------------------------
function cleanStr(v, max) {
  if (v == null) return null;
  const s = String(v).trim();
  return s ? s.slice(0, max || 2000) : null;
}
function domainOf(urlOrEmail) {
  const s = String(urlOrEmail || '').trim();
  if (!s) return null;
  const host = s.includes('@') ? (s.split('@')[1] || '') : s.replace(/^https?:\/\//i, '').split('/')[0];
  return host.toLowerCase().replace(/^www\./, '') || null;
}
function mondayOf(d) {
  const date = new Date(d);
  const day = date.getDay(); // 0 Sun .. 6 Sat
  const diff = (day + 6) % 7; // days since Monday
  date.setDate(date.getDate() - diff);
  date.setHours(0, 0, 0, 0);
  return date.toISOString().slice(0, 10);
}
function rangeStartMs(range) {
  const now = Date.now();
  if (range === '24h') return now - 24 * 60 * 60 * 1000;
  if (range === '7d') return now - 7 * 24 * 60 * 60 * 1000;
  if (range === '30d') return now - 30 * 24 * 60 * 60 * 1000;
  return 0;
}

// --- Stripe (raw fetch, no SDK) -----------------------------------------
async function stripeGet(path) {
  const res = await fetch('https://api.stripe.com' + path, {
    headers: { Authorization: 'Bearer ' + process.env.STRIPE_SECRET_KEY },
  });
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error('Stripe ' + path + ' failed: HTTP ' + res.status + ' ' + String(text).slice(0, 200));
  }
  return res.json();
}

const MRR_HISTORY_KEY = 'founder:mrr-history';

// MRR period-over-period deltas (directive 2026-11-28 9:15 AM). One snapshot
// per day is kept in Blobs (last 60 days). A delta is only computed when a
// snapshot exists for (or before) the target date; otherwise delta is null
// with reason 'no_prior_period_data' — never fabricated.
async function mrrDeltas(stores, currentMrrCents) {
  const out = { wow: null, mom: null };
  try {
    const today = new Date().toISOString().slice(0, 10);
    let history = (await stores.events.get(MRR_HISTORY_KEY, { type: 'json' })) || [];
    if (!Array.isArray(history)) history = [];
    if (!history.some((h) => h && h.date === today)) {
      history.push({ date: today, mrrCents: currentMrrCents });
    }
    history = history
      .filter((h) => h && h.date && Number.isFinite(Number(h.mrrCents)))
      .sort((a, b) => String(a.date).localeCompare(String(b.date)))
      .slice(-60);
    await stores.events.setJSON(MRR_HISTORY_KEY, history);
    const daysAgo = (n) => {
      const d = new Date();
      d.setDate(d.getDate() - n);
      return d.toISOString().slice(0, 10);
    };
    const pick = (targetDate) => {
      const eligible = history.filter((h) => h.date <= targetDate);
      return eligible.length ? eligible[eligible.length - 1] : null;
    };
    const deltaFor = (n) => {
      const prior = pick(daysAgo(n));
      if (!prior) return { delta: null, deltaPct: null, prior: null, priorDate: null, reason: 'no_prior_period_data' };
      const diff = currentMrrCents - prior.mrrCents;
      return {
        delta: diff,
        deltaPct: prior.mrrCents ? Math.round((diff / prior.mrrCents) * 1000) / 10 : null,
        prior: prior.mrrCents,
        priorDate: prior.date,
      };
    };
    out.wow = deltaFor(7);
    out.mom = deltaFor(30);
  } catch (err) {
    console.error('mrrDeltas failed', err);
    out.wow = { delta: null, deltaPct: null, prior: null, priorDate: null, reason: 'no_prior_period_data' };
    out.mom = { delta: null, deltaPct: null, prior: null, priorDate: null, reason: 'no_prior_period_data' };
  }
  return out;
}

async function buildStripeSection(stores) {
  if (!process.env.STRIPE_SECRET_KEY) return unavailable('STRIPE_SECRET_KEY');
  const out = {
    asOf: new Date().toISOString(),
    balance: { available: [], pending: [] },
    payouts: [],
    mrrCents: 0,
    arrCents: 0,
    mrrDeltas: {
      wow: { delta: null, deltaPct: null, prior: null, priorDate: null, reason: 'no_prior_period_data' },
      mom: { delta: null, deltaPct: null, prior: null, priorDate: null, reason: 'no_prior_period_data' },
    },
    activeSubscriptions: 0,
    planBreakdown: {},
    activeTrials: 0,
    expiringTrialsIn7Days: [],
    latestCharges: [],
    cancellations: [],
    refunds: [],
    disputes: [],
    failedPayments: [],
    stripeErrors: {},
  };
  // Stripe reads use raw fetch (no SDK), so both full-access (sk_live_)
  // and restricted (rk_live_) keys work. Each sub-read is independent: a
  // missing permission degrades only that sub-field (recorded in
  // stripeErrors), never the whole Money panel.
  const settled = await Promise.allSettled([
    stripeGet('/v1/balance'),
    stripeGet('/v1/payouts?limit=5'),
    stripeGet('/v1/subscriptions?status=active&limit=100'),
    stripeGet('/v1/subscriptions?status=trialing&limit=100'),
    stripeGet('/v1/subscriptions?status=canceled&limit=20'),
    stripeGet('/v1/charges?limit=50'),
    stripeGet('/v1/refunds?limit=10'),
    stripeGet('/v1/disputes?limit=10'),
  ]);
  const fieldNames = ['balance', 'payouts', 'activeSubscriptions', 'trialingSubscriptions', 'canceledSubscriptions', 'charges', 'refunds', 'disputes'];
  settled.forEach((r, i) => {
    if (r.status === 'rejected') {
      out.stripeErrors[fieldNames[i]] = String((r.reason && r.reason.message) || r.reason || 'failed').slice(0, 200);
      console.error('founder dashboard stripe sub-read failed: ' + fieldNames[i], r.reason);
    }
  });
  const [balance, payouts, active, trialing, canceled, charges, refunds, disputes] =
    settled.map((r) => (r.status === 'fulfilled' ? r.value : null));
  if (balance) {
    out.balance = {
      available: (balance.available || []).map((b) => ({ amount: b.amount, currency: b.currency })),
      pending: (balance.pending || []).map((b) => ({ amount: b.amount, currency: b.currency })),
    };
  }
  if (payouts) {
    out.payouts = (payouts.data || []).map((p) => ({
      id: p.id, amount: p.amount, currency: p.currency,
      arrivalDate: p.arrival_date ? new Date(p.arrival_date * 1000).toISOString() : null,
      status: p.status,
    }));
  }
  let mrrCents = 0;
  const planBreakdown = {};
  for (const sub of (active && active.data) || []) {
    for (const item of (sub.items && sub.items.data) || []) {
      const price = item.price || {};
      const amt = (price.unit_amount || 0) * (item.quantity || 1);
      const interval = price.recurring ? price.recurring.interval : 'one_time';
      const monthly = interval === 'year' ? Math.round(amt / 12) : amt;
      mrrCents += monthly;
      const key = (price.nickname || price.id || 'unknown') + ' (' + interval + ')';
      planBreakdown[key] = planBreakdown[key] || { count: 0, mrrCents: 0 };
      planBreakdown[key].count += 1;
      planBreakdown[key].mrrCents += monthly;
    }
  }
  out.mrrCents = mrrCents;
  out.arrCents = mrrCents * 12;
  out.planBreakdown = planBreakdown;
  out.activeSubscriptions = active ? (active.data || []).length : 0;
  const nowSec = Math.floor(Date.now() / 1000);
  out.activeTrials = trialing ? (trialing.data || []).length : 0;
  out.expiringTrialsIn7Days = ((trialing && trialing.data) || [])
    // Lower bound (trial_end - nowSec) > 0: an already-expired trial
    // (trial_end in the past) is not "expiring within 7 days".
    .filter((s) => s.trial_end && (s.trial_end - nowSec) > 0 && (s.trial_end - nowSec) <= 7 * 24 * 60 * 60)
    .map((s) => ({
      subscriptionId: s.id,
      email: (s.customer && s.customer.email) || null,
      trialEnds: new Date(s.trial_end * 1000).toISOString(),
    }));
  const chargeList = (charges && charges.data) || [];
  out.latestCharges = chargeList.map((c) => ({
    id: c.id, amount: c.amount, currency: c.currency,
    email: (c.billing_details && c.billing_details.email) || null,
    status: c.status, refunded: c.refunded,
    created: new Date(c.created * 1000).toISOString(),
  }));
  out.failedPayments = chargeList
    .filter((c) => c.status === 'failed')
    .map((c) => ({
      id: c.id, amount: c.amount, currency: c.currency,
      email: (c.billing_details && c.billing_details.email) || null,
      status: c.status,
      declineReason: c.failure_message || c.failure_code || null,
      created: new Date(c.created * 1000).toISOString(),
    }));
  out.refunds = ((refunds && refunds.data) || []).map((r) => ({
    id: r.id, amount: r.amount, currency: r.currency,
    status: r.status,
    created: r.created ? new Date(r.created * 1000).toISOString() : null,
  }));
  out.disputes = ((disputes && disputes.data) || []).map((d) => ({
    id: d.id, amount: d.amount, currency: d.currency,
    status: d.status, reason: d.reason || null,
    created: d.created ? new Date(d.created * 1000).toISOString() : null,
  }));
  // Cancellations, enriched best-effort with the customer email, plan and
  // amount from Stripe. Each enrichment degrades independently to null.
  const canceledList = (canceled && canceled.data) || [];
  out.cancellations = await Promise.all(canceledList.map(async (s) => {
    const item = (s.items && s.items.data && s.items.data[0]) || {};
    const price = item.price || {};
    let email = null;
    try {
      const customerId = typeof s.customer === 'string' ? s.customer : (s.customer && s.customer.id);
      if (customerId) {
        const customer = await stripeGet('/v1/customers/' + encodeURIComponent(customerId));
        email = (customer && customer.email) || null;
      } else if (s.customer && s.customer.email) {
        email = s.customer.email;
      }
    } catch (e) { email = null; }
    return {
      subscriptionId: s.id,
      email,
      plan: price.nickname || price.id || null,
      amountCents: price.unit_amount != null ? (price.unit_amount * (item.quantity || 1)) : null,
      canceledAt: s.canceled_at ? new Date(s.canceled_at * 1000).toISOString() : null,
      cancelReason: s.cancellation_details ? s.cancellation_details.reason : null,
    };
  }));
  try {
    out.mrrDeltas = await mrrDeltas(stores, mrrCents);
  } catch (err) {
    console.error('mrrDeltas failed', err);
  }
  return out;
}

// --- GA4 (service-account JWT signed with Node crypto, no new deps) ------
function b64url(buf) {
  return Buffer.from(buf).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

async function ga4AccessToken(sa) {
  const nowSec = Math.floor(Date.now() / 1000);
  const header = b64url(JSON.stringify({ alg: 'RS256', typ: 'JWT' }));
  const claims = b64url(JSON.stringify({
    iss: sa.client_email,
    scope: 'https://www.googleapis.com/auth/analytics.readonly',
    aud: 'https://oauth2.googleapis.com/token',
    exp: nowSec + 3600,
    iat: nowSec,
  }));
  const signingInput = header + '.' + claims;
  const sig = crypto.sign('RSA-SHA256', Buffer.from(signingInput, 'utf8'), sa.private_key);
  const res = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer',
      assertion: signingInput + '.' + b64url(sig),
    }).toString(),
  });
  if (!res.ok) throw new Error('GA4 token exchange failed: HTTP ' + res.status);
  const data = await res.json();
  if (!data.access_token) throw new Error('GA4 token exchange returned no access token');
  return data.access_token;
}

// Degraded realtime object: zero fake numbers, clean "Not connected"
// handling when GA4 is unset or the realtime report fails.
const GA4_REALTIME_UNSET_REASON = 'Set GA4_PROPERTY_ID and Google service account credentials in Netlify (Functions scope) for live traffic.';
function degradedRealtime(reason) {
  return { connected: false, activeUsersNow: null, realtimePageviews: null, topActivePages: [], reason: reason || GA4_REALTIME_UNSET_REASON, fetchedAt: new Date().toISOString() };
}

async function buildAnalyticsSection(stores, range, events) {
  if (!process.env.GA4_PROPERTY_ID || !process.env.GA4_SERVICE_ACCOUNT_JSON) {
    return { ga4: unavailable(!process.env.GA4_PROPERTY_ID ? 'GA4_PROPERTY_ID' : 'GA4_SERVICE_ACCOUNT_JSON'), realtime: degradedRealtime(), leaderboard: buildLeaderboard(stores, events) };
  }
  let sa;
  try {
    sa = JSON.parse(process.env.GA4_SERVICE_ACCOUNT_JSON);
    if (!sa.client_email || !sa.private_key) throw new Error('service account JSON missing client_email/private_key');
  } catch (err) {
    return { ga4: { unavailable: true, envVar: 'GA4_SERVICE_ACCOUNT_JSON', error: 'invalid service account JSON' }, leaderboard: buildLeaderboard(stores, events) };
  }
  try {
    const token = await ga4AccessToken(sa);
    const prop = 'properties/' + process.env.GA4_PROPERTY_ID;
    const days = range === '24h' ? 1 : range === '30d' ? 30 : range === 'all' ? 90 : 7;
    const auth = { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' };
    const ga4Totals = async (startDate, endDate) => {
      const reportRes = await fetch('https://analyticsdata.googleapis.com/v1beta/' + prop + ':runReport', {
        method: 'POST',
        headers: auth,
        body: JSON.stringify({
          dateRanges: [{ startDate, endDate }],
          dimensions: [{ name: 'date' }],
          metrics: [{ name: 'sessions' }, { name: 'totalUsers' }, { name: 'screenPageViews' }],
        }),
      });
      if (!reportRes.ok) throw new Error('GA4 runReport failed: HTTP ' + reportRes.status);
      const report = await reportRes.json();
      const totals = { sessions: 0, users: 0, pageviews: 0 };
      for (const row of report.rows || []) {
        totals.sessions += parseInt((row.metricValues && row.metricValues[0] && row.metricValues[0].value) || '0', 10);
        totals.users += parseInt((row.metricValues && row.metricValues[1] && row.metricValues[1].value) || '0', 10);
        totals.pageviews += parseInt((row.metricValues && row.metricValues[2] && row.metricValues[2].value) || '0', 10);
      }
      return totals;
    };
    // 24h range: yesterday–yesterday (1 day), so the current period and the
    // prior period (2daysAgo–2daysAgo, below) are equal 1-day windows.
    // GA4 'today' data is partial, and using it as the end date would make
    // the current window 2 days (yesterday + today).
    const curStart = days === 1 ? 'yesterday' : days + 'daysAgo';
    const curEnd = days === 1 ? 'yesterday' : 'today';
    const totals = await ga4Totals(curStart, curEnd);
    // Previous equal-length period, for period-over-period deltas. If the
    // prior period cannot be read, deltas are null with a reason — never
    // fabricated.
    let deltas = {
      sessions: { delta: null, deltaPct: null, prior: null, reason: 'no_prior_period_data' },
      users: { delta: null, deltaPct: null, prior: null, reason: 'no_prior_period_data' },
      pageviews: { delta: null, deltaPct: null, prior: null, reason: 'no_prior_period_data' },
    };
    try {
      const prevStart = days === 1 ? '2daysAgo' : (days * 2) + 'daysAgo';
      const prevEnd = days === 1 ? '2daysAgo' : days + 'daysAgo';
      const prior = await ga4Totals(prevStart, prevEnd);
      // Prior-period end date, so GA4 deltas match the canonical MRR delta
      // shape { delta, deltaPct, prior, priorDate }.
      const priorDate = (() => {
        const d = new Date();
        d.setDate(d.getDate() - (days === 1 ? 2 : days));
        return d.toISOString().slice(0, 10);
      })();
      const deltaFor = (cur, prev) => ({
        delta: cur - prev,
        deltaPct: prev ? Math.round(((cur - prev) / prev) * 1000) / 10 : null,
        prior: prev,
        priorDate,
      });
      deltas = {
        sessions: deltaFor(totals.sessions, prior.sessions),
        users: deltaFor(totals.users, prior.users),
        pageviews: deltaFor(totals.pageviews, prior.pageviews),
      };
    } catch (prevErr) {
      console.error('GA4 prior-period report failed', prevErr);
    }
    // Realtime Pulse: active users now (last 30 min), realtime pageviews,
    // and top 5 active pages. Two independent calls; each degrades on its
    // own so a realtime failure never breaks the range report, Stripe, or
    // Inbox. realtimeUsers is kept for the KPI strip (null when degraded).
    let realtime = degradedRealtime();
    let realtimeUsers = null;
    try {
      const rtRes = await fetch('https://analyticsdata.googleapis.com/v1beta/' + prop + ':runRealtimeReport', {
        method: 'POST',
        headers: auth,
        body: JSON.stringify({ metrics: [{ name: 'activeUsers' }, { name: 'screenPageViews' }] }),
      });
      if (rtRes.ok) {
        const rt = await rtRes.json();
        const row = (rt.rows && rt.rows[0]) || null;
        const mv = (row && row.metricValues) || [];
        realtime = {
          connected: true,
          activeUsersNow: parseInt((mv[0] && mv[0].value) || '0', 10),
          realtimePageviews: parseInt((mv[1] && mv[1].value) || '0', 10),
          topActivePages: [],
          fetchedAt: new Date().toISOString(),
        };
        realtimeUsers = realtime.activeUsersNow;
      }
    } catch (rtErr) { console.error('GA4 realtime totals failed', rtErr); }
    try {
      const tpRes = await fetch('https://analyticsdata.googleapis.com/v1beta/' + prop + ':runRealtimeReport', {
        method: 'POST',
        headers: auth,
        body: JSON.stringify({
          dimensions: [{ name: 'pagePath' }],
          metrics: [{ name: 'activeUsers' }],
          orderBys: [{ metric: { metricName: 'activeUsers' }, desc: true }],
          limit: 5,
        }),
      });
      if (tpRes.ok) {
        const tp = await tpRes.json();
        realtime.topActivePages = (tp.rows || []).map((row) => ({
          path: row.dimensionValues && row.dimensionValues[0] && row.dimensionValues[0].value,
          activeUsers: parseInt((row.metricValues && row.metricValues[0] && row.metricValues[0].value) || '0', 10),
        }));
      }
    } catch (tpErr) { console.error('GA4 realtime top pages failed', tpErr); }
    // Key events (calc_completed, CTA clicks, snippet copies) and top
    // landing pages. Each query degrades independently — a failure leaves
    // the field empty, never the whole Pulse panel.
    let keyEvents = {};
    try {
      const keRes = await fetch('https://analyticsdata.googleapis.com/v1beta/' + prop + ':runReport', {
        method: 'POST',
        headers: auth,
        body: JSON.stringify({
          dateRanges: [{ startDate: curStart, endDate: curEnd }],
          dimensions: [{ name: 'eventName' }],
          metrics: [{ name: 'eventCount' }],
          dimensionFilter: { filter: { fieldName: 'eventName', inListFilter: { values: ['calc_completed', 'pro_cta_clicked', 'agency_cta_clicked', 'embed_snippet_copied'] } } },
        }),
      });
      if (keRes.ok) {
        const ke = await keRes.json();
        for (const row of ke.rows || []) {
          const name = row.dimensionValues && row.dimensionValues[0] && row.dimensionValues[0].value;
          const val = row.metricValues && row.metricValues[0] && row.metricValues[0].value;
          if (name) keyEvents[name] = parseInt(val || '0', 10);
        }
      }
    } catch (keErr) { console.error('GA4 key events failed', keErr); }
    let topPages = [];
    try {
      const tpRes = await fetch('https://analyticsdata.googleapis.com/v1beta/' + prop + ':runReport', {
        method: 'POST',
        headers: auth,
        body: JSON.stringify({
          dateRanges: [{ startDate: curStart, endDate: curEnd }],
          dimensions: [{ name: 'pagePath' }],
          metrics: [{ name: 'sessions' }],
          orderBys: [{ metric: { metricName: 'sessions' }, desc: true }],
          limit: 10,
        }),
      });
      if (tpRes.ok) {
        const tp = await tpRes.json();
        topPages = (tp.rows || []).map((row) => ({
          path: row.dimensionValues && row.dimensionValues[0] && row.dimensionValues[0].value,
          sessions: parseInt((row.metricValues && row.metricValues[0] && row.metricValues[0].value) || '0', 10),
        }));
      }
    } catch (tpErr) { console.error('GA4 top pages failed', tpErr); }
    return {
      ga4: { asOf: new Date().toISOString(), range, sessions: totals.sessions, users: totals.users, pageviews: totals.pageviews, realtimeUsers, deltas, keyEvents },
      realtime,
      leaderboard: buildLeaderboard(stores, events),
      topPages,
    };
  } catch (err) {
    console.error('founder dashboard GA4 section failed', err);
    return { ga4: { unavailable: true, envVar: 'GA4_SERVICE_ACCOUNT_JSON', error: String(err.message || err).slice(0, 200), asOf: new Date().toISOString() }, realtime: degradedRealtime('GA4 is configured but the realtime report failed.'), leaderboard: buildLeaderboard(stores, events) };
  }
}

// 19-calculator leaderboard from founder events + the ratings store, plus
// warm embed referrer domains from embed_lead events. Computed synchronously
// from the already-fetched event list; rating aggregates are read lazily by
// the caller (see buildLeaderboardAsync) — this sync version returns the
// event-derived part only when the store read is unavailable.
function buildLeaderboard(stores, events) {
  const reportCounts = {};
  const embedCounts = {};
  const referrers = {};
  for (const e of events || []) {
    if (e.category === 'report_email' && e.calculatorSlug) {
      reportCounts[e.calculatorSlug] = (reportCounts[e.calculatorSlug] || 0) + 1;
    }
    if (e.category === 'embed_lead') {
      if (e.calculatorSlug) embedCounts[e.calculatorSlug] = (embedCounts[e.calculatorSlug] || 0) + 1;
      const ref = (e.metadata && (e.metadata.referrer || e.metadata.domain)) || e.website;
      const d = domainOf(ref);
      if (d) referrers[d] = (referrers[d] || 0) + 1;
    }
  }
  const rows = lib.catalog.calculators.map((c) => ({
    slug: c.slug,
    title: c.title,
    reportEmails: reportCounts[c.slug] || 0,
    embedLeads: embedCounts[c.slug] || 0,
    avgRating: null,
    ratingCount: 0,
  }));
  rows.sort((a, b) => (b.reportEmails + b.embedLeads) - (a.reportEmails + a.embedLeads));
  const warmReferrers = Object.entries(referrers)
    .map(([domain, count]) => ({ domain, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 20);
  return { calculators: rows, warmReferrerDomains: warmReferrers };
}

async function enrichLeaderboardRatings(stores, leaderboard) {
  if (!stores || !stores.ratings || !leaderboard || !leaderboard.calculators) return leaderboard;
  for (const row of leaderboard.calculators) {
    try {
      const agg = await stores.ratings.get(lib.ratingAggKey(row.slug), { type: 'json' });
      if (agg && agg.count) {
        row.ratingCount = agg.count;
        row.avgRating = Math.round((agg.sum / agg.count) * 10) / 10;
      }
    } catch (err) { console.error('leaderboard rating read failed for ' + row.slug, err); }
  }
  return leaderboard;
}

// --- GET ----------------------------------------------------------------
async function handleGet(event, stores, range) {
  let events = [];
  try {
    events = await founderEvents.listFounderEvents(stores, { range, limit: 200 });
  } catch (err) {
    console.error('founder dashboard event list failed', err);
  }
  const fromMs = rangeStartMs(range);
  const inRange = events.filter((e) => !fromMs || Date.parse(e.timestamp || '') >= fromMs);

  const countCat = (cat) => inRange.filter((e) => e.category === cat).length;
  const morningBrief = {
    asOf: new Date().toISOString(),
    range,
    generatedAt: new Date().toISOString(),
    sales: countCat('sale'),
    trials: countCat('trial'),
    reportEmails: countCat('report_email'),
    embedLeads: countCat('embed_lead'),
    ratings: countCat('rating'),
    repliesNeeded: inRange.filter((e) => e.status === 'new' && (e.category === 'email_inbound' || e.category === 'contact')).length,
    paymentFailures: countCat('payment_failure'),
    refunds: countCat('refund'),
    disputes: countCat('dispute'),
    cancellations: countCat('cancellation'),
    systemErrors: countCat('system_error'),
    latest: inRange.slice(0, 10),
  };
  // Canonical morning-brief fields the UI reads: a one-sentence headline,
  // unread (= repliesNeeded) and errors (= systemErrors).
  morningBrief.unread = morningBrief.repliesNeeded;
  morningBrief.errors = morningBrief.systemErrors;
  morningBrief.text = morningBrief.sales + ' sale' + (morningBrief.sales === 1 ? '' : 's')
    + ' \u2022 ' + morningBrief.trials + ' trial' + (morningBrief.trials === 1 ? '' : 's')
    + ' \u2022 ' + morningBrief.repliesNeeded + ' repl' + (morningBrief.repliesNeeded === 1 ? 'y' : 'ies') + ' needed'
    + ' \u2022 ' + morningBrief.systemErrors + ' error' + (morningBrief.systemErrors === 1 ? '' : 's')
    + ' in the last ' + range;

  let stripe;
  try {
    stripe = await buildStripeSection(stores);
  } catch (err) {
    console.error('founder dashboard stripe failed', err);
    stripe = unavailable('STRIPE_SECRET_KEY');
  }

  // Inbox: founder events + Gmail threads, unified, newest first.
  let inbox;
  try {
    const gmail = await founderGmail.fetchGmailThreads(process.env);
    // Canonical inbox item shape (both sources):
    // { id, threadId, source, subject, from, email, name, timestamp, date,
    //   snippet, bodyText, messageCount, messages?, status, category,
    //   type, direction, eventId? }
    // id = the Blobs event id for founder events; 'gmail:<threadId>' for
    // Gmail threads (not resolvable via update_status — see handlePost).
    // category is the closed enum the UI tabs use verbatim:
    // Sales | Replies | Leads | Errors. Inbound mail / contact = Leads,
    // outbound replies = Replies.
    const inboxCategory = (cat) => (cat === 'email_outbound' ? 'Replies' : 'Leads');
    const gmailItems = Array.isArray(gmail)
      ? gmail.map((t) => ({
        id: 'gmail:' + t.threadId,
        source: 'gmail', threadId: t.threadId, subject: t.subject,
        from: t.from, email: t.email, name: t.name,
        timestamp: t.date, date: t.date,
        snippet: t.snippet, bodyText: t.bodyText, messageCount: t.messageCount,
        messages: t.messages || [],
        status: 'new', category: 'Leads', type: 'email', direction: 'inbound',
      }))
      : [];
    const eventItems = inRange
      .filter((e) => ['email_inbound', 'email_outbound', 'contact'].includes(e.category))
      .map((e) => ({
        id: e.id,
        source: 'founder_event', threadId: e.threadId, eventId: e.id,
        subject: e.subject, from: e.email, email: e.email, name: e.name,
        timestamp: e.timestamp, date: e.timestamp,
        snippet: (e.message || '').slice(0, 200),
        bodyText: e.message, messageCount: 1,
        status: e.status, category: inboxCategory(e.category),
        type: 'event', direction: e.direction || (e.category === 'email_outbound' ? 'outbound' : 'inbound'),
      }));
    const gmailUnavailable = gmail && gmail.unavailable ? gmail : null;
    inbox = {
      asOf: new Date().toISOString(),
      items: [...gmailItems, ...eventItems].sort((a, b) => Date.parse(b.timestamp || b.date || 0) - Date.parse(a.timestamp || a.date || 0)).slice(0, 100),
      gmail: gmailUnavailable || { configured: true },
    };
    // Per-thread history for event-sourced threads AND Gmail threads
    // (built from the Gmail messages already fetched).
    const threadIds = [...new Set(eventItems.map((i) => i.threadId))].slice(0, 20);
    const histories = {};
    for (const tid of threadIds) {
      try { histories[tid] = await founderEvents.getThread(stores, tid); } catch (err) { histories[tid] = []; }
    }
    for (const g of gmailItems.slice(0, 20)) {
      if (!histories[g.threadId]) {
        histories[g.threadId] = (g.messages || []).map((m) => ({
          id: m.id, threadId: g.threadId, timestamp: m.date,
          direction: 'inbound', type: 'email',
          subject: m.subject, message: m.bodyText,
          email: m.email, name: m.name,
        }));
      }
    }
    inbox.threadHistory = histories;
  } catch (err) {
    console.error('founder dashboard inbox failed', err);
    inbox = { asOf: new Date().toISOString(), items: [], gmail: unavailable('GMAIL_REFRESH_TOKEN'), threadHistory: {}, error: String(err.message || err).slice(0, 200) };
  }

  let analyticsRaw;
  try {
    analyticsRaw = await buildAnalyticsSection(stores, range, events);
  } catch (err) {
    console.error('founder dashboard analytics failed', err);
    analyticsRaw = { ga4: unavailable('GA4_PROPERTY_ID'), realtime: degradedRealtime(), leaderboard: { calculators: [] }, topPages: [] };
  }
  let leaderboard;
  try {
    leaderboard = await enrichLeaderboardRatings(stores, analyticsRaw.leaderboard);
  } catch (err) {
    console.error('founder dashboard leaderboard failed', err);
    leaderboard = analyticsRaw.leaderboard || { calculators: [] };
  }
  const analytics = {
    asOf: new Date().toISOString(),
    ga4: analyticsRaw.ga4,
    realtime: analyticsRaw.realtime || degradedRealtime(),
    leaderboard,
    topPages: Array.isArray(analyticsRaw.topPages) ? analyticsRaw.topPages : [],
    referrers: (leaderboard && Array.isArray(leaderboard.warmReferrerDomains)) ? leaderboard.warmReferrerDomains : [],
  };

  // Outreach: scorecard + prospects from Blobs.
  let outreach;
  try {
    const scorecard = (await stores.events.get(SCORECARD_KEY, { type: 'json' })) || {
      weekStarting: mondayOf(new Date()),
      emailsSent: 0, replies: 0, previewsClicked: 0, paidConversions: 0,
    };
    const prospectsRaw = (await stores.events.get(PROSPECTS_KEY, { type: 'json' })) || [];
    const nowMs = Date.now();
    // Every prospect carries dueDate (ISO, or null when never contacted —
    // due now) and overdue (>3 days past due), so the UI renders the due
    // list without client-side date math.
    const prospects = (Array.isArray(prospectsRaw) ? prospectsRaw : []).map((p) => {
      if (!p || typeof p !== 'object') return p;
      const last = p.lastContactAt ? Date.parse(p.lastContactAt) : null;
      const followDays = Number.isFinite(Number(p.followUpDays)) ? Number(p.followUpDays) : 3;
      const dueMs = last ? last + followDays * 24 * 60 * 60 * 1000 : null;
      return {
        ...p,
        dueDate: dueMs ? new Date(dueMs).toISOString() : null,
        overdue: dueMs ? (nowMs - dueMs > 3 * 24 * 60 * 60 * 1000) : false,
      };
    });
    const dueToday = [];
    const overdue = [];
    for (const p of prospects) {
      if (!p || p.status === 'paid' || p.status === 'closed') continue;
      if (!p.dueDate) { dueToday.push(p); continue; }
      if (Date.parse(p.dueDate) <= nowMs) {
        if (p.overdue) overdue.push(p);
        else dueToday.push(p);
      }
    }
    outreach = { asOf: new Date().toISOString(), scorecard, prospects, dueToday, overdue };
  } catch (err) {
    console.error('founder dashboard outreach failed', err);
    outreach = { asOf: new Date().toISOString(), scorecard: unavailable('NETLIFY_BLOBS'), prospects: [], dueToday: [], overdue: [] };
  }

  // System health: integration statuses, last deploy, hard-lock flag,
  // recent system errors.
  let systemHealth;
  try {
    let blobsOk = false;
    try { await stores.events.list({ prefix: 'evt:' }); blobsOk = true; } catch (e) { blobsOk = false; }
    const deploy = await stores.events.get(DEPLOY_KEY, { type: 'json' }).catch(() => null);
    const hardlock = await stores.events.get(HARDLOCK_KEY, { type: 'json' }).catch(() => null);
    const recentErrors = events.filter((e) => e.category === 'system_error').slice(0, 10);
    systemHealth = {
      asOf: new Date().toISOString(),
      integrations: {
        brevo: !!process.env.BREVO_API_KEY,
        stripe: !!process.env.STRIPE_SECRET_KEY,
        gmail: !!(process.env.GMAIL_CLIENT_ID && process.env.GMAIL_CLIENT_SECRET && process.env.GMAIL_REFRESH_TOKEN),
        ga4: !!(process.env.GA4_PROPERTY_ID && process.env.GA4_SERVICE_ACCOUNT_JSON),
        blobs: blobsOk,
        alertWebhook: !!process.env.FOUNDER_ALERT_WEBHOOK_URL,
        inboundEmailSecret: !!process.env.INBOUND_EMAIL_WEBHOOK_SECRET,
      },
      lastDeploy: deploy || unavailable('NETLIFY_DEPLOY'),
      hardLock: hardlock || unavailable('NETLIFY_DEPLOY'),
      recentSystemErrors: recentErrors,
      // Booleans the UI reads for the Stripe badge. No writer exists for
      // founder:deploy / founder:hardlock anywhere in the repo, so both
      // read as unavailable ("not recorded") until one is added.
      stripeWebhookConfigured: !!process.env.STRIPE_WEBHOOK_SECRET,
      stripeApiConfigured: !!process.env.STRIPE_SECRET_KEY,
      ga4Configured: !!(process.env.GA4_PROPERTY_ID && process.env.GA4_SERVICE_ACCOUNT_JSON),
    };
  } catch (err) {
    console.error('founder dashboard systemHealth failed', err);
    systemHealth = { asOf: new Date().toISOString(), integrations: {}, lastDeploy: unavailable('NETLIFY_DEPLOY'), hardLock: unavailable('NETLIFY_DEPLOY'), recentSystemErrors: [], stripeWebhookConfigured: !!process.env.STRIPE_WEBHOOK_SECRET, stripeApiConfigured: !!process.env.STRIPE_SECRET_KEY, ga4Configured: !!(process.env.GA4_PROPERTY_ID && process.env.GA4_SERVICE_ACCOUNT_JSON) };
  }

  // Actionable anomalies requiring founder intervention (directive
  // 2026-11-28 9:15 AM). Empty array when nothing needs attention — never null.
  const alerts = buildAlerts({ inRange, stripe, analytics, systemHealth });

  return { asOf: new Date().toISOString(), morningBrief, stripe, inbox, analytics, outreach, systemHealth, alerts };
}

// --- alerts -------------------------------------------------------------
function buildAlerts({ inRange, stripe, analytics, systemHealth }) {
  const alerts = [];
  const push = (severity, kind, title, detail, url) => {
    alerts.push({ severity, kind, title, detail, ...(url ? { url } : {}) });
  };
  const byCat = (cat) => inRange.filter((e) => e.category === cat);
  const failures = byCat('payment_failure');
  if (failures.length) {
    push('critical', 'payment_failure',
      failures.length + ' payment failure' + (failures.length > 1 ? 's' : '') + ' in range',
      failures.slice(0, 3).map((e) => (e.email || 'unknown') + (e.amountCents != null ? ' — $' + (e.amountCents / 100).toFixed(2) : '')).join('; '));
  }
  const refunds = byCat('refund');
  if (refunds.length) {
    push('critical', 'refund',
      refunds.length + ' refund' + (refunds.length > 1 ? 's' : '') + ' in range',
      refunds.slice(0, 3).map((e) => (e.email || 'unknown') + (e.amountCents != null ? ' — $' + (e.amountCents / 100).toFixed(2) : '')).join('; '));
  }
  const disputes = byCat('dispute');
  if (disputes.length) {
    push('critical', 'dispute',
      disputes.length + ' dispute' + (disputes.length > 1 ? 's' : '') + ' in range',
      disputes.slice(0, 3).map((e) => (e.email || 'unknown') + (e.subject || '')).join('; '));
  }
  const cancels = byCat('cancellation');
  if (cancels.length) {
    push('warning', 'cancellation',
      cancels.length + ' cancellation' + (cancels.length > 1 ? 's' : '') + ' in range',
      cancels.slice(0, 3).map((e) => (e.email || 'unknown') + (e.plan ? ' — ' + e.plan : '')).join('; '));
  }
  const errors = byCat('system_error');
  if (errors.length) {
    push('warning', 'system_error',
      errors.length + ' system error' + (errors.length > 1 ? 's' : '') + ' in range',
      errors.slice(0, 3).map((e) => e.subject || e.type || 'error').join('; '));
  }
  if (stripe && !stripe.unavailable && Array.isArray(stripe.expiringTrialsIn7Days) && stripe.expiringTrialsIn7Days.length) {
    push('warning', 'trial_expiring',
      stripe.expiringTrialsIn7Days.length + ' trial' + (stripe.expiringTrialsIn7Days.length > 1 ? 's' : '') + ' expiring within 7 days',
      stripe.expiringTrialsIn7Days.slice(0, 3).map((t) => (t.email || t.subscriptionId) + ' — ends ' + t.trialEnds).join('; '));
  }
  if (stripe && stripe.unavailable && stripe.error) {
    push('warning', 'integration_error', 'Stripe is configured but erroring',
      String(stripe.error).slice(0, 300));
  }
  if (analytics && analytics.ga4 && analytics.ga4.unavailable && analytics.ga4.error) {
    push('warning', 'integration_error', 'GA4 is configured but erroring',
      String(analytics.ga4.error).slice(0, 300));
  }
  if (systemHealth && systemHealth.integrations && systemHealth.integrations.gmail === false && process.env.GMAIL_REFRESH_TOKEN) {
    push('warning', 'integration_error', 'Gmail credentials are partially configured',
      'Some Gmail env vars are set but the full set (client ID, secret, refresh token) is missing.');
  }
  // Same-origin links only (the UI renders an "Open" link only for
  // same-origin urls): money alerts -> Money panel, error alerts -> Pulse.
  for (const a of alerts) {
    if (!a.url) a.url = (a.kind === 'system_error' || a.kind === 'integration_error') ? '/hq/#pulsePanel' : '/hq/#moneyPanel';
  }
  return alerts;
}

// --- Passwordless auth: magic link, key exchange, logout ----------------
// These are the ONLY unauthenticated entry points (request_magic_link,
// exchange_magic, exchange_key, logout). GET ?magic= never consumes a
// nonce — it redirects to /hq/ (see exports.handler).
// The recipient is hardcoded to the founder inbox
// (FOUNDER_LOGIN_EMAIL or contact@figurequick.com); any email field in a
// request body is ignored.
function founderEmail() {
  return process.env.FOUNDER_LOGIN_EMAIL || CONTACT_EMAIL;
}

async function handleRequestMagicLink(event, secret) {
  const stores = lib.realStores(event);
  // Rate limit: max 1 magic-link email per 60 seconds.
  try {
    const last = await stores.events.get(MAGIC_RATE_KEY, { type: 'json' }).catch(() => null);
    if (last && Number.isFinite(last.at) && (Date.now() - last.at) < 60 * 1000) {
      return json(429, { ok: false, error: 'Login link already sent — please wait a minute before requesting another.' });
    }
  } catch (e) { /* rate-limit read failure must not block login */ }
  const nonce = crypto.randomBytes(16).toString('hex');
  const exp = Date.now() + MAGIC_TTL_MS;
  const token = signToken(secret, { nonce, exp });
  // Store the unused nonce. Expiry is enforced on read (Blobs has no
  // native TTL); the nonce is deleted on redemption (single use).
  try {
    await stores.events.setJSON(MAGIC_NONCE_PREFIX + nonce, { exp, used: false });
  } catch (e) {
    console.error('magic nonce store failed', e);
    return json(502, { ok: false, error: 'Could not issue a login link — please try again.' });
  }
  // Hash fragment: the token is never sent to the server on GET, so email
  // scanners / click-trackers prefetching the link cannot burn the nonce.
  const magicUrl = 'https://figurequick.com/hq/#magic=' + encodeURIComponent(token);
  if (!process.env.BREVO_API_KEY) {
    return json(502, { ok: false, error: 'Outbound email provider not configured in Netlify' });
  }
  try {
    const mailer = lib.mailerFromEnv(process.env);
    await mailer.send({
      to: founderEmail(),
      subject: 'Your FigureQuick HQ login link',
      html: '<p>Click the link below to sign in to the FigureQuick Founder\'s Dashboard. The link expires in 15 minutes and works once.</p><p><a href="' + magicUrl + '">Sign in to FQ HQ</a></p><p>If the button does not work, copy and paste this URL into your browser:</p><p>' + magicUrl + '</p>',
      text: 'Sign in to the FigureQuick Founder\'s Dashboard with this link (expires in 15 minutes, single use):\n\n' + magicUrl + '\n',
      tags: ['figurequick', 'founder-login'],
    });
  } catch (err) {
    console.error('magic link email failed', err);
    return json(502, { ok: false, error: 'Could not send the login link', detail: String(err.message || err).slice(0, 200) });
  }
  // Rate-limit timestamp is set only after a successful send, so a failed
  // send does not block an immediate retry.
  try {
    await stores.events.setJSON(MAGIC_RATE_KEY, { at: Date.now() });
  } catch (e) { /* rate-limit write failure must not block this send */ }
  return json(200, { ok: true, message: 'Login link sent to your founder inbox.' });
}

// 1-click login exchange (POST action=exchange_magic, unauthenticated).
// The token arrives in the POST body, never in a GET URL, so email
// scanners prefetching the emailed link cannot consume the nonce.
// On success: 30-day session cookie + 200 { ok: true }.
// On expired/replayed/invalid token: 401 with a friendly inline error
// the lock screen renders (never a raw browser HTTP ERROR 401 page).
const MAGIC_EXPIRED_ERROR = 'This login link has expired or was already used. Click Email Me a Login Link for a fresh one.';
// Nonce grace window (2026-12-01 fix): a first exchange marks the nonce
// used instead of deleting it, and the same token may be re-exchanged for
// 120 seconds afterwards. A lost/interrupted 200 response no longer burns
// a legitimate login; after the grace the token is expired as before.
const MAGIC_GRACE_MS = 120 * 1000; // 120 seconds
function nonceHashPrefix(nonce) {
  return crypto.createHash('sha256').update(String(nonce || ''), 'utf8').digest('hex').slice(0, 8);
}
async function logExchange(stores, nonce, outcome) {
  // Outcome audit: console + one lightweight Blobs audit record. Never
  // logs the raw token, cookie, or secret — only a short hash prefix and
  // the outcome/reason class. Logging must never break the exchange.
  const prefix = nonceHashPrefix(nonce);
  try { console.error('exchange_magic', prefix, outcome); } catch (e) { /* ignore */ }
  if (!stores) return;
  try {
    await logAudit(stores, 'magic:' + prefix, 'exchange_magic', { outcome, nonce: prefix });
  } catch (e) { /* audit write must never fail the exchange */ }
}
async function handleExchangeMagic(event, secret, body) {
  const token = body && typeof body.token === 'string' ? body.token.trim() : '';
  const payload = verifyToken(secret, token);
  if (!payload || !payload.nonce || !Number.isFinite(payload.exp) || payload.exp <= Date.now()) {
    await logExchange(null, (payload && payload.nonce) || '', '401_invalid_sig');
    return json(401, { ok: false, error: MAGIC_EXPIRED_ERROR });
  }
  const stores = lib.realStores(event);
  const key = MAGIC_NONCE_PREFIX + String(payload.nonce);
  let rec = null;
  try {
    rec = await stores.events.get(key, { type: 'json' });
  } catch (e) { rec = null; }
  if (!rec || !Number.isFinite(rec.exp) || rec.exp <= Date.now()) {
    // Missing or expired nonce record. Delete a stale record if present.
    try { if (rec) await stores.events.delete(key); } catch (e) { /* already gone */ }
    await logExchange(stores, payload.nonce, !rec ? '401_missing_nonce' : '401_expired');
    return json(401, { ok: false, error: MAGIC_EXPIRED_ERROR });
  }
  if (rec.used === true) {
    // Re-exchange inside the grace window: the first exchange's 200 may
    // have been lost, so re-issue a fresh session cookie.
    if (Number.isFinite(rec.usedAt) && (Date.now() - rec.usedAt) <= MAGIC_GRACE_MS) {
      const session = issueSession(secret);
      await logExchange(stores, payload.nonce, '200_grace_reuse');
      return json(200, { ok: true }, { 'Set-Cookie': sessionCookieHeader(session) });
    }
    try { await stores.events.delete(key); } catch (e) { /* already gone */ }
    await logExchange(stores, payload.nonce, '401_grace_elapsed');
    return json(401, { ok: false, error: MAGIC_EXPIRED_ERROR });
  }
  // First use: mark used (with timestamp) instead of deleting, so a lost
  // 200 response can still be recovered inside the grace window.
  try {
    await stores.events.setJSON(key, { exp: rec.exp, used: true, usedAt: Date.now() });
  } catch (e) {
    console.error('magic nonce mark-used failed', e);
    await logExchange(stores, payload.nonce, '401_missing_nonce');
    return json(401, { ok: false, error: MAGIC_EXPIRED_ERROR });
  }
  const session = issueSession(secret);
  await logExchange(stores, payload.nonce, '200_first_use');
  return json(200, { ok: true }, { 'Set-Cookie': sessionCookieHeader(session) });
}

function handleExchangeKey(event, secret, body) {
  const key = body && typeof body.key === 'string' ? body.key.trim() : '';
  if (!key) return json(401, { ok: false, error: 'Invalid key' });
  const a = Buffer.from(key, 'utf8');
  const b = Buffer.from(String(secret).trim(), 'utf8');
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) {
    return json(401, { ok: false, error: 'Invalid key' });
  }
  const session = issueSession(secret);
  return json(200, { ok: true }, { 'Set-Cookie': sessionCookieHeader(session) });
}

function handleLogout() {
  return json(200, { ok: true }, { 'Set-Cookie': clearSessionCookieHeader() });
}

// --- POST ---------------------------------------------------------------
// Every mutating action writes an audit record (category 'audit') with the
// actor id and a payload diff. reply_email stores metadata only — never
// the full email body.
async function handlePost(event, stores, body, actor) {
  const action = body && typeof body.action === 'string' ? body.action : '';
  if (action === 'update_status') {
    const id = cleanStr(body.id, 80);
    const status = cleanStr(body.status, 20);
    if (!id || !['new', 'replied', 'resolved'].includes(status)) {
      return json(400, { ok: false, error: 'id and a valid status (new|replied|resolved) are required' });
    }
    if (id.startsWith('gmail:')) {
      return json(400, { ok: false, error: 'Gmail threads cannot be resolved from the dashboard — reply in Gmail instead' });
    }
    const before = await stores.events.get(founderEvents.eventKey(id), { type: 'json' }).catch(() => null);
    const rec = await founderEvents.updateEventStatus(stores, id, status);
    if (!rec) return json(404, { ok: false, error: 'event not found' });
    await logAudit(stores, actor, 'update_status', { id, oldStatus: before ? before.status : null, newStatus: status });
    return json(200, { ok: true, updated: true, event: rec });
  }
  if (action === 'reply_email') {
    const threadId = cleanStr(body.threadId, 120);
    const to = cleanStr(body.to, 254);
    const subject = cleanStr(body.subject, 500);
    const replyBody = cleanStr(body.body, 20000);
    if (!to || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(to)) return json(400, { ok: false, error: 'a valid recipient email is required' });
    if (!subject || !replyBody) return json(400, { ok: false, error: 'subject and body are required' });
    let sent = null;
    const gmail = await founderGmail.sendGmailMessage(process.env, { to, subject, bodyText: replyBody, threadId });
    if (gmail && gmail.sent) {
      sent = { via: 'gmail', id: gmail.id };
    } else if (gmail && gmail.unavailable && gmail.envVar) {
      // Gmail not configured — fall back to Brevo. If no outbound provider
      // is configured at all, say so plainly instead of a generic failure.
      if (!process.env.BREVO_API_KEY) {
        return json(502, { ok: false, error: 'Outbound email provider not configured in Netlify' });
      }
      try {
        const mailer = lib.mailerFromEnv(process.env);
        await mailer.send({ to, subject, html: '<p>' + replyBody.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\n/g, '<br>') + '</p>', text: replyBody, tags: ['figurequick', 'founder-reply'] });
        sent = { via: 'brevo' };
      } catch (err) {
        console.error('founder reply via Brevo failed', err);
        return json(502, { ok: false, error: 'could not send the reply', detail: String(err.message || err).slice(0, 200) });
      }
    } else {
      return json(502, { ok: false, error: 'could not send the reply', detail: (gmail && gmail.error) || 'gmail send failed' });
    }
    const tid = threadId || ('reply:' + to + ':' + Date.now());
    await founderEvents.logFounderEvent(stores, {
      threadId: tid, category: 'email_outbound', type: 'founder_reply',
      direction: 'outbound', email: to, subject, message: replyBody,
      metadata: { via: sent.via },
    });
    // Mark the thread's inbound events replied.
    try {
      const history = await founderEvents.getThread(stores, tid);
      for (const e of history) {
        if (e.status === 'new' && e.category !== 'email_outbound') {
          await founderEvents.updateEventStatus(stores, e.id, 'replied');
        }
      }
    } catch (err) { console.error('reply mark-thread-replied failed', err); }
    await logAudit(stores, actor, 'reply_email', { threadId: tid, recipient: to, subject, bodyLength: replyBody.length });
    return json(200, { ok: true, sent: true, via: sent.via, threadId: tid });
  }
  if (action === 'update_scorecard') {
    // Canonical form is delta: { <field>: n }. The UI's { field, delta: n }
    // form is also accepted and converted, so a stale client still works.
    let delta = body.delta && typeof body.delta === 'object' ? body.delta : null;
    if (!delta && typeof body.field === 'string' && Number.isFinite(Number(body.delta))) {
      delta = { [body.field]: Number(body.delta) };
    }
    if (!delta) return json(400, { ok: false, error: 'delta is required' });
    const allowed = ['emailsSent', 'replies', 'previewsClicked', 'paidConversions'];
    const current = (await stores.events.get(SCORECARD_KEY, { type: 'json' })) || {
      weekStarting: mondayOf(new Date()), emailsSent: 0, replies: 0, previewsClicked: 0, paidConversions: 0,
    };
    if (current.weekStarting !== mondayOf(new Date())) {
      // New week — reset counts, keep the shape.
      current.weekStarting = mondayOf(new Date());
      for (const k of allowed) current[k] = 0;
    }
    for (const k of allowed) {
      if (Number.isFinite(Number(delta[k]))) current[k] = Math.max(0, (current[k] || 0) + Number(delta[k]));
    }
    await stores.events.setJSON(SCORECARD_KEY, current);
    const scoreDiff = allowed
      .filter((k) => Number.isFinite(Number(delta[k])))
      .map((k) => ({ field: k, delta: Number(delta[k]), newValue: current[k] }));
    await logAudit(stores, actor, 'update_scorecard', scoreDiff.length === 1 ? scoreDiff[0] : scoreDiff);
    return json(200, { ok: true, updated: true, scorecard: current });
  }
  if (action === 'upsert_prospect') {
    const p = body.prospect && typeof body.prospect === 'object' ? body.prospect : null;
    if (!p) return json(400, { ok: false, error: 'prospect is required' });
    const email = cleanStr(p.email, 254);
    const name = cleanStr(p.name, 200);
    const website = cleanStr(p.website, 500);
    const calculatorSlug = cleanStr(p.calculatorSlug, 120);
    const status = ['new', 'contacted', 'replied', 'paid', 'closed'].includes(p.status) ? p.status : 'new';
    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return json(400, { ok: false, error: 'prospect needs a valid email' });
    const followUpDays = Number.isFinite(Number(p.followUpDays)) ? Math.min(Math.max(Number(p.followUpDays), 0), 30) : 3;
    const prospects = (await stores.events.get(PROSPECTS_KEY, { type: 'json' })) || [];
    const list = Array.isArray(prospects) ? prospects : [];
    const id = cleanStr(p.id, 80) || ('prospect:' + crypto.randomBytes(6).toString('hex'));
    const lastContactAt = cleanStr(p.lastContactAt, 40);
    const lastMs = lastContactAt ? Date.parse(lastContactAt) : null;
    const dueMs = lastMs ? lastMs + followUpDays * 24 * 60 * 60 * 1000 : null;
    const rec = {
      id, email, name, website, calculatorSlug, status, followUpDays,
      lastContactAt,
      notes: cleanStr(p.notes, 2000),
      dueDate: dueMs ? new Date(dueMs).toISOString() : null,
      overdue: dueMs ? (Date.now() - dueMs > 3 * 24 * 60 * 60 * 1000) : false,
      updatedAt: new Date().toISOString(),
    };
    const idx = list.findIndex((x) => x && (x.id === id || x.email === email));
    const oldRec = idx >= 0 ? list[idx] : null;
    if (idx >= 0) list[idx] = { ...list[idx], ...rec };
    else list.push(rec);
    await stores.events.setJSON(PROSPECTS_KEY, list.slice(-500));
    const changed = {};
    for (const k of Object.keys(rec)) {
      const oldVal = oldRec ? oldRec[k] : undefined;
      if (JSON.stringify(oldVal) !== JSON.stringify(rec[k])) changed[k] = { old: oldVal === undefined ? null : oldVal, new: rec[k] };
    }
    await logAudit(stores, actor, 'upsert_prospect', changed);
    return json(200, { ok: true, updated: true, prospect: rec });
  }
  if (action === 'send_test_alert') {
    const result = await founderNotify.notifyFounder(process.env, stores, {
      kind: 'system_error',
      title: 'Founders Dashboard test alert',
      body: 'This is a test alert from the Founders Dashboard. If you see this, founder alerts are working.',
      url: 'https://figurequick.com/hq/',
    });
    await logAudit(stores, actor, 'send_test_alert', { kind: 'test', provider: result.provider || 'none' });
    if (!result.webhook && !result.emailed) {
      return json(502, { ok: false, error: 'No alert channel configured: set FOUNDER_ALERT_WEBHOOK_URL or BREVO_API_KEY in Netlify' });
    }
    return json(200, { ok: true, sent: true, provider: result.provider || 'none', webhook: result.webhook, emailed: result.emailed });
  }
  if (action === 'send_magic_bookmark') {
    if (!process.env.BREVO_API_KEY) {
      return json(502, { ok: false, error: 'Outbound email provider not configured in Netlify' });
    }
    const secret = process.env.FOUNDER_DASHBOARD_SECRET;
    const bookmarkUrl = 'https://figurequick.com/hq/#key=' + encodeURIComponent(secret);
    try {
      const mailer = lib.mailerFromEnv(process.env);
      await mailer.send({
        to: founderEmail(),
        subject: 'Your FigureQuick HQ private magic bookmark',
        html: '<p>Your private magic bookmark for the FigureQuick Founder\'s Dashboard. Opening it signs you in automatically — keep it private, like a password.</p><p><a href="' + bookmarkUrl + '">Open FQ HQ</a></p><p>If the link does not work, copy and paste this URL into your browser:</p><p>' + bookmarkUrl + '</p><p>The bookmark signs you in for 30 days. Do not share it.</p>',
        text: 'Your private magic bookmark for the FigureQuick Founder\'s Dashboard (keep it private — it signs you in automatically):\n\n' + bookmarkUrl + '\n\nThe bookmark signs you in for 30 days. Do not share it.\n',
        tags: ['figurequick', 'founder-login'],
      });
    } catch (err) {
      console.error('magic bookmark email failed', err);
      return json(502, { ok: false, error: 'Could not send the magic bookmark', detail: String(err.message || err).slice(0, 200) });
    }
    await logAudit(stores, actor, 'send_magic_bookmark', { sent: true });
    return json(200, { ok: true, sent: true });
  }
  return json(400, { ok: false, error: 'unknown action' });
}

exports.handler = async (event) => {
  const secret = process.env.FOUNDER_DASHBOARD_SECRET;
  if (!secret) return json(503, { error: 'dashboard_not_configured' });
  const params = event.queryStringParameters || {};
  // A stale GET ?magic=... link (e.g. an email scanner prefetching the old
  // query-string form, or an old emailed link) must NEVER consume a nonce
  // and must never return a raw 401 page — redirect cleanly to /hq/.
  // The live 1-click flow exchanges the token via POST exchange_magic
  // from the #magic= hash fragment instead.
  if (event.httpMethod === 'GET' && params.magic) {
    return { statusCode: 302, headers: { Location: 'https://figurequick.com/hq/', 'Cache-Control': 'no-store' }, body: '' };
  }
  if (event.httpMethod === 'POST') {
    let body;
    try {
      const raw = event.isBase64Encoded
        ? Buffer.from(event.body || '', 'base64').toString('utf8')
        : (event.body || '');
      body = JSON.parse(raw);
    } catch (e) {
      return json(400, { ok: false, error: 'invalid JSON' });
    }
    const action = body && typeof body.action === 'string' ? body.action : '';
    // Passwordless entry points (unauthenticated POST actions).
    if (action === 'request_magic_link') {
      try {
        return await handleRequestMagicLink(event, secret);
      } catch (err) {
        console.error('request_magic_link failed', err);
        return json(502, { ok: false, error: 'Could not send the login link' });
      }
    }
    if (action === 'exchange_key') {
      return handleExchangeKey(event, secret, body);
    }
    if (action === 'exchange_magic') {
      try {
        return await handleExchangeMagic(event, secret, body);
      } catch (err) {
        console.error('exchange_magic failed', err);
        return json(502, { ok: false, error: 'Could not sign in — please try again.' });
      }
    }
    if (action === 'logout') {
      return handleLogout();
    }
    // All other POST actions require auth.
    const auth = isAuthed(event);
    if (!auth.configured) return json(503, { error: 'dashboard_not_configured' });
    if (!auth.authed) return { statusCode: 401, headers: {}, body: '' };
    try {
      const stores = lib.realStores(event);
      return await handlePost(event, stores, body, actorId(auth.token));
    } catch (err) {
      console.error('founder-dashboard-api failed', err);
      try {
        await founderEvents.logFounderEvent(lib.realStores(event), {
          category: 'system_error',
          type: 'founder_dashboard_api_error',
          subject: 'founder-dashboard-api handler error',
          message: String(err && err.message ? err.message : err).slice(0, 1000),
        });
      } catch (logErr) { console.error('system_error log failed', logErr); }
      // Critical-function-error push alert (non-blocking; notify never throws).
      try {
        await founderNotify.notifyFounder(process.env, null, {
          kind: 'system_error',
          title: 'Founders Dashboard API error',
          body: String(err && err.message ? err.message : err).slice(0, 500),
          url: 'https://figurequick.com/hq/',
        });
      } catch (notifyErr) { console.error('founder-dashboard-api error alert failed', notifyErr); }
      return json(500, { ok: false, error: 'handler error' });
    }
  }
  // GET (no magic token) requires auth.
  const auth = isAuthed(event);
  if (!auth.configured) return json(503, { error: 'dashboard_not_configured' });
  if (!auth.authed) return { statusCode: 401, headers: {}, body: '' };
  try {
    const stores = lib.realStores(event);
    if (event.httpMethod === 'GET') {
      const range = RANGES.has(params.range) ? params.range : '7d';
      const data = await handleGet(event, stores, range);
      return json(200, data);
    }
    return json(405, { ok: false, error: 'method not allowed' });
  } catch (err) {
    console.error('founder-dashboard-api failed', err);
    try {
      await founderEvents.logFounderEvent(lib.realStores(event), {
        category: 'system_error',
        type: 'founder_dashboard_api_error',
        subject: 'founder-dashboard-api handler error',
        message: String(err && err.message ? err.message : err).slice(0, 1000),
      });
    } catch (logErr) { console.error('system_error log failed', logErr); }
    // Critical-function-error push alert (non-blocking; notify never throws).
    try {
      await founderNotify.notifyFounder(process.env, null, {
        kind: 'system_error',
        title: 'Founders Dashboard API error',
        body: String(err && err.message ? err.message : err).slice(0, 500),
        url: 'https://figurequick.com/hq/',
      });
    } catch (notifyErr) { console.error('founder-dashboard-api error alert failed', notifyErr); }
    return json(500, { ok: false, error: 'handler error' });
  }
};
