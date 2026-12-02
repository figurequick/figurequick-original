// lib.js — shared helpers for FigureQuick post-sale automation.
// Pure functions (signature verification, product identification, fuzzy
// matching, email templates) are exported for unit tests. Blobs access
// goes through a `stores` object so tests can inject an in-memory store.
'use strict';

const crypto = require('crypto');
const catalog = require('./catalog.json');
const CONFIG = require('../../config.json');

const CONTACT_EMAIL = 'contact@figurequick.com';
const SITE_URL = 'https://figurequick.com';
// Single source of truth for prices + Stripe checkout URLs (Phase 2):
// everything below is derived from config.json — never hardcode a price
// or payment link in an email template.
const PRO_LINK = CONFIG.pro_monthly.url;
const PRO_MONTHLY_PRICE = CONFIG.pro_monthly.price;
const PRO_ANNUAL_PRICE = CONFIG.pro_annual.price;
const PRO_ANNUAL_URL = CONFIG.pro_annual.url;
const WL_PRO_PRICE = CONFIG.whitelabel_professional_monthly.price;
const WL_AGENCY_PRICE = CONFIG.whitelabel_agency_monthly.price;
const WL_PRO_URL = CONFIG.whitelabel_professional_monthly.url;
const WL_PRO_ANNUAL_URL = CONFIG.whitelabel_professional_annual.url;
const WL_AGENCY_URL = CONFIG.whitelabel_agency_monthly.url;
const AGENCY_ANNUAL_PRICE = CONFIG.agency_annual.price;
const AGENCY_ANNUAL_URL = CONFIG.agency_annual.url;
const SPONSOR_CATEGORY_PRICE = CONFIG.advertise_category.price;
const SPONSOR_SITEWIDE_PRICE = CONFIG.advertise_sitewide.price;
const SPONSOR_CATEGORY_URL = CONFIG.advertise_category.url;
const SPONSOR_SITEWIDE_URL = CONFIG.advertise_sitewide.url;
// '$29/mo' -> '$290/yr' (10x monthly, 2 months free) for WL annual labels.
function annualPrice(monthlyPrice) {
  const m = /^\$([\d.]+)\/mo$/.exec(String(monthlyPrice || '').trim());
  if (!m) return String(monthlyPrice);
  const yearly = parseFloat(m[1]) * 10;
  return '$' + (Number.isInteger(yearly) ? String(yearly) : yearly.toFixed(2)) + '/yr';
}
const PRO_TRIAL_DAYS = 30;
// Beehiiv publication for buyer sync (P1-4). Verified via the Beehiiv API
// 2026-11-25: the FigureQuick publication (figurequick.beehiiv.com).
// The API key itself lives in the BEEHIIV_API_KEY env var — never in code.
const BEEHIIV_PUBLICATION_ID = 'pub_15e9bb02-9ad0-4240-880a-db0d4d5cb9fe';
// GA4 Measurement Protocol (P1-5). The measurement ID is public — it is
// already in the site's tracking code. The API secret lives in the
// GA4_API_SECRET env var.
const GA4_MEASUREMENT_ID = 'G-JTQJKB4011';
// Pro trial reminders go out this many days before the code expires (P1-2).
const TRIAL_REMINDER_DAYS = 3;
// Resubscribe links for the cancellation emails (P1-3). Payment links,
// verified live 2026-11-25 — the same links the site itself uses.
const RESUBSCRIBE_LINKS = {
  pro: PRO_LINK,
  // The Starter plan is retired: a legacy single-calculator customer
  // resubscribes from the white-label page, never from a retired link.
  'wl-single': SITE_URL + '/white-label.html',
  // Professional resubscribe depends on the billing interval stored on
  // the license record: annual customers return to the $290/yr link.
  'wl-category': (record) => (record && record.interval === 'year' ? WL_PRO_ANNUAL_URL : WL_PRO_URL),
  'wl-all': WL_AGENCY_URL,
  'sponsor-single': SPONSOR_CATEGORY_URL,
  'sponsor-sitewide': SPONSOR_SITEWIDE_URL,
};
const LICENSE_STORE = 'figurequick-licenses';
const EVENT_STORE = 'figurequick-events';
const RATINGS_STORE = 'ratings';

// ---------------------------------------------------------------------------
// Stores (Netlify Blobs, site-scoped, default eventual consistency)
// ---------------------------------------------------------------------------
// NOTE: do NOT pass { consistency: 'strong' } here. The V1 Lambda handlers
// reach Blobs via connectLambda(event), which sets no uncachedEdgeURL, and
// the @netlify/blobs SDK throws BlobsConsistencyError whenever the edge URL
// is set + consistency is 'strong' + there is no uncachedEdgeURL — every
// Blobs read/write 500s live. Default (eventual) consistency is the fix:
// a newly issued key/code may take seconds to be visible to a validate
// call, which the webhook's idempotency/retry flow tolerates, and
// edge-cached reads are faster, so live performance is not sacrificed.
function realStores(event) {
  const { getStore, connectLambda } = require('@netlify/blobs');
  // V1 Lambda-format handlers do NOT get the Blobs context auto-injected
  // (only V2 functions do). connectLambda() reads event.blobs plus the
  // x-nf-deploy-id / x-nf-site-id headers and sets the context so that
  // getStore() works. Without this, getStore() throws
  // MissingBlobsEnvironmentError on every call. Guarded: if the event
  // carries no blobs payload, behave exactly as before.
  if (event && event.blobs) {
    connectLambda(event);
  }
  return {
    licenses: getStore(LICENSE_STORE),
    events: getStore(EVENT_STORE),
    ratings: getStore(RATINGS_STORE),
  };
}

// In-memory store with the same interface as a Blobs store (tests only).
class MemoryStore {
  constructor() { this.map = new Map(); }
  async get(key, opts) {
    const v = this.map.get(key);
    if (v === undefined) return null;
    if (opts && opts.type === 'json') return typeof v === 'string' ? JSON.parse(v) : v;
    return v;
  }
  async set(key, value) { this.map.set(key, typeof value === 'string' ? value : JSON.stringify(value)); }
  async setJSON(key, value) { this.map.set(key, JSON.stringify(value)); }
  async delete(key) { this.map.delete(key); }
  async list(opts = {}) {
    const keys = [...this.map.keys()].filter((k) => !opts.prefix || k.startsWith(opts.prefix));
    return { blobs: keys.map((key) => ({ key })) };
  }
}
function memoryStores() {
  return { licenses: new MemoryStore(), events: new MemoryStore(), ratings: new MemoryStore() };
}

// License record keys in the licenses store.
const wlRecordKey = (key) => 'wl:' + String(key).toUpperCase();
const proRecordKey = (code) => 'pro:' + String(code).toUpperCase();
const payRefKey = (ref) => 'pay:' + String(ref);
const pendingKey = (sessionId) => 'pending:' + String(sessionId);
const eventKey = (eventId) => 'evt:' + String(eventId);

// Rating record keys in the ratings store (stars-only collection, 2026-11-24).
// One aggregate per slug: {count, sum}. One dedupe record per slug+IP-hash:
// {at: <ms>} — a second rating inside 24h is a duplicate, not a new vote.
const ratingAggKey = (slug) => 'agg:' + String(slug);
const ratingDedupeKey = (slug, ipHash) => 'dedup:' + String(slug) + ':' + String(ipHash);

// ---------------------------------------------------------------------------
// Code / key generation
// ---------------------------------------------------------------------------
function randomToken(n) {
  const chars = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; // no 0/O/1/I/L — unambiguous
  const bytes = crypto.randomBytes(n);
  let out = '';
  for (let i = 0; i < n; i++) out += chars[bytes[i] % chars.length];
  return out;
}
function generateWhiteLabelKey() { return 'FIGUREQUICK-WL-2026-' + randomToken(8); }
function generateProCode() { return 'FIGUREQUICK-PRO-2026-' + randomToken(8); }

// Pro trial codes expire PRO_TRIAL_DAYS after issuance. `now` is injectable
// so tests can pin the clock; defaults to the current time.
function proTrialExpiryDate(now) {
  const base = now instanceof Date ? now.getTime() : (typeof now === 'number' ? now : Date.now());
  return new Date(base + PRO_TRIAL_DAYS * 24 * 60 * 60 * 1000).toISOString();
}

// ---------------------------------------------------------------------------
// Stripe webhook signature verification (HMAC-SHA256, no Stripe SDK needed)
// ---------------------------------------------------------------------------
function verifyStripeSignature(rawBody, signatureHeader, secret, toleranceSeconds = 300, nowSeconds = Math.floor(Date.now() / 1000)) {
  if (!secret || !signatureHeader || !rawBody) return false;
  let t = null;
  const v1s = [];
  for (const part of String(signatureHeader).split(',')) {
    const p = part.trim();
    if (p.startsWith('t=')) t = p.slice(2);
    else if (p.startsWith('v1=')) v1s.push(p.slice(3));
  }
  if (!t || v1s.length === 0) return false;
  const ts = parseInt(t, 10);
  if (!Number.isFinite(ts) || Math.abs(nowSeconds - ts) > toleranceSeconds) return false;
  const expected = crypto.createHmac('sha256', secret).update(t + '.' + rawBody, 'utf8').digest('hex');
  const expectedBuf = Buffer.from(expected, 'utf8');
  return v1s.some((v1) => {
    const buf = Buffer.from(v1, 'utf8');
    return buf.length === expectedBuf.length && crypto.timingSafeEqual(buf, expectedBuf);
  });
}

// ---------------------------------------------------------------------------
// Fuzzy matching: typed calculator / category names -> catalog slugs
// ---------------------------------------------------------------------------
const STOPWORDS = new Set(['calculator', 'calculators', 'calc', 'calcs', 'the', 'a', 'an', 'for', 'my', 'online', 'free', 'best', 'tool', 'tools', 'and', 'of', 'to']);
const SYNONYMS = { car: 'auto', house: 'mortgage', home: 'mortgage' };

function normText(s) {
  return String(s || '')
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/&/g, ' and ')
    .replace(/[^a-z0-9]+/g, ' ')
    .split(' ')
    .map((w) => SYNONYMS[w] || w)
    .filter((w) => w && !STOPWORDS.has(w))
    .join(' ');
}

// Unambiguous shorthand -> calculator slug (verified against the catalog).
const CALC_ALIASES = {
  mortgage: 'mortgage-calculator',
  bmi: 'bmi-calculator',
  '401k': '401k-calculator',
  tdee: 'tdee-macro-calculator',
  sba: 'sba-loan-calculator',
  coast: 'coast-fire-calculator',
};

// Shorthand -> category page slug (the 14 real categories).
const CATEGORY_ALIASES = {
  mortgage: 'real-estate-calculators',
  'real estate': 'real-estate-calculators',
  home: 'real-estate-calculators',
  house: 'real-estate-calculators',
  property: 'real-estate-calculators',
  housing: 'real-estate-calculators',
  tax: 'tax-calculators',
  's corp': 'tax-calculators',
  scorp: 'tax-calculators',
  fitness: 'fitness-health-calculators',
  health: 'fitness-health-calculators',
  workout: 'fitness-health-calculators',
  weight: 'fitness-health-calculators',
  math: 'math-calculators',
  finance: 'financial-calculators',
  financial: 'financial-calculators',
  money: 'financial-calculators',
  investing: 'investing-calculators',
  investment: 'investing-calculators',
  stocks: 'investing-calculators',
  retirement: 'retirement-calculators',
  fire: 'retirement-calculators',
  auto: 'auto-calculators',
  car: 'auto-calculators',
  vehicle: 'auto-calculators',
  business: 'small-business-calculators',
  'small business': 'small-business-calculators',
  ecommerce: 'ecommerce-calculators',
  'e commerce': 'ecommerce-calculators',
  seller: 'ecommerce-calculators',
  amazon: 'ecommerce-calculators',
  ebay: 'ecommerce-calculators',
  shopify: 'ecommerce-calculators',
  construction: 'construction-calculators',
  'home improvement': 'construction-calculators',
  freelance: 'freelance-calculators',
  gig: 'freelance-calculators',
  insurance: 'insurance-calculators',
  other: 'other-calculators',
  misc: 'other-calculators',
};

function tokenScore(inputNorm, candNorm) {
  if (!inputNorm || !candNorm) return 0;
  if (inputNorm === candNorm) return 100;
  const it = new Set(inputNorm.split(' '));
  const ct = new Set(candNorm.split(' '));
  const inter = [...it].filter((w) => ct.has(w)).length;
  if (inter === 0) {
    if (candNorm.includes(inputNorm) || inputNorm.includes(candNorm)) return 70;
    return 0;
  }
  if (inter === it.size) return 92; // every word typed appears in the candidate
  if (inter === ct.size) return 85; // every candidate word appears in the input
  const j = inter / (it.size + ct.size - inter);
  return Math.round(55 + 35 * j);
}

function pickBest(scored) {
  const sorted = [...scored].sort((a, b) => b.score - a.score);
  const best = sorted[0];
  const second = sorted[1];
  const exactUnique = !!best && best.score === 100 && !sorted.slice(1).some((s) => s.score === 100);
  const clearMargin = !!best && best.score >= 85 && (!second || best.score - second.score >= 10);
  const confident = exactUnique || clearMargin;
  return { best: best || null, confident, suggestions: sorted.slice(0, 3) };
}

function matchCalculator(text) {
  const n = normText(text);
  if (!n) return { match: null, confident: false, suggestions: [] };
  if (CALC_ALIASES[n]) {
    const c = catalog.calculators.find((x) => x.slug === CALC_ALIASES[n]);
    if (c) {
      return { match: { slug: c.slug, title: c.title, category: c.category, categoryPage: c.categoryPage, score: 100 }, confident: true, suggestions: [] };
    }
  }
  const scored = catalog.calculators.map((c) => ({
    slug: c.slug,
    title: c.title,
    category: c.category,
    categoryPage: c.categoryPage,
    score: Math.max(tokenScore(n, normText(c.title)), tokenScore(n, normText(c.slug.replace(/-/g, ' ')))),
  }));
  const r = pickBest(scored);
  return { match: r.confident ? r.best : null, confident: r.confident, suggestions: r.suggestions };
}

function matchCategory(text) {
  const n = normText(text);
  if (!n) return { match: null, confident: false, suggestions: [] };
  if (CATEGORY_ALIASES[n]) {
    const c = catalog.categories.find((x) => x.page === CATEGORY_ALIASES[n]);
    if (c) {
      return { match: { page: c.page, name: c.name, score: 100 }, confident: true, suggestions: [] };
    }
  }
  const scored = catalog.categories.map((c) => ({ page: c.page, name: c.name, score: tokenScore(n, normText(c.name)) }));
  const r = pickBest(scored);
  if (r.confident) return { match: r.best, confident: true, suggestions: r.suggestions };
  // Fallback: the typed text names a calculator — use that calculator's category.
  const calc = matchCalculator(text);
  if (calc.confident && calc.match) {
    const c = catalog.categories.find((x) => x.page === calc.match.categoryPage);
    if (c) {
      return { match: { page: c.page, name: c.name, score: calc.match.score }, confident: true, suggestions: r.suggestions };
    }
  }
  return { match: null, confident: false, suggestions: r.suggestions };
}

// ---------------------------------------------------------------------------
// Payment-link custom fields (matched by label — never by position)
// ---------------------------------------------------------------------------
const FIELD_LABELS = {
  domain: ["website domain where you ll embed the calculators", 'website domain'],
  calculator: ['which calculator do you want to embed'],
  category: ['which category'],
  websiteUrl: ['your website url'],
};
function normLabel(s) {
  return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
}
function parseCustomFields(session) {
  const out = { domain: null, calculatorText: null, categoryText: null, websiteUrl: null };
  const fields = Array.isArray(session.custom_fields) ? session.custom_fields : [];
  for (const f of fields) {
    const label = normLabel(f.label && f.label.custom ? f.label.custom : f.label || '');
    const key = String(f.key || '').toLowerCase();
    const value = f.text && typeof f.text.value === 'string'
      ? f.text.value.trim()
      : (typeof f.text === 'string' ? f.text.trim() : '');
    if (!value) continue;
    if (FIELD_LABELS.domain.includes(label) || key.includes('domain')) out.domain = value;
    else if (FIELD_LABELS.calculator.includes(label) || key.includes('calculator')) out.calculatorText = value;
    else if (FIELD_LABELS.category.includes(label) || key.includes('category')) out.categoryText = value;
    else if (FIELD_LABELS.websiteUrl.includes(label) || key.includes('website')) out.websiteUrl = value;
  }
  return out;
}

// ---------------------------------------------------------------------------
// Product identification
// Primary: payment_link ID -> env-var map (exact, promo-proof).
// Fallback: custom-field set + mode + amount (works if the env map is empty).
// Annual white-label purchases ($90/$290/$790) cannot be misidentified by
// the fallback: annual links carry the same custom fields as monthly
// (domain + calculator/category text), and the sponsor amount check below
// only runs when there is a website URL and NO domain field. The Pro
// fallback needs mode 'payment' with no fields at all, or mode
// 'subscription' with no fields and a Pro amount (0/499/3900 — a trial
// converting at $0, monthly, or annual); white-label checkouts are mode
// 'subscription' with a domain field. So an annual purchase falls through
// to exactly the same wl-single / wl-category / wl-all result as its
// monthly twin.
// ---------------------------------------------------------------------------
const LINK_ENV_VARS = [
  ['FQ_LINK_PRO', 'pro'],
  ['FQ_LINK_PRO_ANNUAL', 'pro'],
  ['FQ_LINK_SPONSOR_SINGLE', 'sponsor-single'],
  ['FQ_LINK_SPONSOR_SITEWIDE', 'sponsor-sitewide'],
  ['FQ_LINK_WL_SINGLE', 'wl-single'],
  ['FQ_LINK_WL_CATEGORY', 'wl-category'],
  ['FQ_LINK_WL_ALL', 'wl-all'],
  // Annual white-label links map to the SAME products as their monthly twins.
  // The billing period is Stripe's business; the scope the webhook issues
  // is identical, so an annual purchase gets exactly the same key.
  ['FQ_LINK_WL_SINGLE_ANNUAL', 'wl-single'],
  ['FQ_LINK_WL_CATEGORY_ANNUAL', 'wl-category'],
  ['FQ_LINK_WL_ALL_ANNUAL', 'wl-all'],
];
function linkMapFromEnv(env) {
  const map = {};
  for (const [varName, product] of LINK_ENV_VARS) {
    if (env[varName]) map[String(env[varName]).trim()] = product;
  }
  return map;
}

function identifyProduct(session, linkMap) {
  const linkId = session.payment_link;
  if (linkId && linkMap && linkMap[linkId]) return { product: linkMap[linkId], method: 'link' };
  const f = parseCustomFields(session);
  const mode = session.mode;
  const amount = session.amount_total;
  if (f.domain && f.calculatorText) return { product: 'wl-single', method: 'fields' };
  if (f.domain && f.categoryText) return { product: 'wl-category', method: 'fields' };
  if (f.domain && !f.calculatorText && !f.categoryText && !f.websiteUrl) return { product: 'wl-all', method: 'fields' };
  if (f.websiteUrl && !f.domain) {
    if (amount === 29900) return { product: 'sponsor-sitewide', method: 'fields-amount' };
    if (amount === 9900) return { product: 'sponsor-single', method: 'fields-amount' };
    return { product: 'sponsor-unknown', method: 'fields-amount' };
  }
  if (!f.domain && !f.calculatorText && !f.categoryText && !f.websiteUrl && (mode === 'payment' || (mode === 'subscription' && (amount === 0 || amount === 499 || amount === 3900)))) {
    return { product: 'pro', method: 'fields' };
  }
  return { product: null, method: 'unknown' };
}

// ---------------------------------------------------------------------------
// Embed snippet
// ---------------------------------------------------------------------------
function embedSnippet(slug, key) {
  return '<iframe src="' + SITE_URL + '/' + slug + '.html?embed=1&wl=' + key + '" width="100%" height="680" style="border:1px solid #0F172A;border-radius:14px;" loading="lazy"></iframe>';
}
function representativeCalculator(categoryPage) {
  const c = catalog.calculators.find((x) => x.categoryPage === categoryPage);
  return c ? c.slug : 'mortgage-calculator';
}

// ---------------------------------------------------------------------------
// Email via Brevo transactional API (no SMTP library needed)
// ---------------------------------------------------------------------------
async function sendBrevoEmail({ apiKey, to, subject, html, text, tags = [], attachments = [], fetchImpl }) {
  if (!apiKey) throw new Error('BREVO_API_KEY is not configured');
  const f = fetchImpl || fetch;
  const payload = {
    sender: { name: 'FigureQuick', email: CONTACT_EMAIL },
    to: [{ email: to }],
    replyTo: { email: CONTACT_EMAIL },
    subject,
    htmlContent: html,
    textContent: text,
    tags: ['figurequick', ...tags],
  };
  // Brevo attachment: [{ content: base64, name: filename }]
  if (attachments && attachments.length) payload.attachment = attachments;
  const res = await f('https://api.brevo.com/v3/smtp/email', {
    method: 'POST',
    headers: { 'api-key': apiKey, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const body = await res.text().catch(() => '');
    throw new Error('Brevo send failed: HTTP ' + res.status + ' ' + String(body).slice(0, 300));
  }
  return true;
}

function mailerFromEnv(env, fetchImpl) {
  return {
    send: (msg) => sendBrevoEmail({ apiKey: env.BREVO_API_KEY, fetchImpl, ...msg }),
  };
}

// ---------------------------------------------------------------------------
// Email templates (HTML + plain text). Sender is always contact@figurequick.com.
// ---------------------------------------------------------------------------
// Format a Stripe Unix timestamp (seconds) or ISO string as a readable
// date, e.g. "December 25, 2026". Used by the renewal / cancellation
// emails so they always show the date Stripe itself reports.
function fmtDate(ts) {
  try {
    const d = typeof ts === 'number' ? new Date(ts * 1000) : new Date(ts);
    if (Number.isNaN(d.getTime())) return String(ts);
    return d.toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
  } catch (e) { return String(ts); }
}

function emailShell(title, bodyHtml) {
  return '<!DOCTYPE html><html><body style="margin:0;padding:0;background:#f4f7f4;font-family:Arial,Helvetica,sans-serif;color:#121418;">'
    + '<div style="max-width:560px;margin:0 auto;padding:24px 16px;">'
    + '<div style="background:#199d17;color:#ffffff;padding:16px 20px;border-radius:12px 12px 0 0;font-size:20px;font-weight:bold;">FigureQuick</div>'
    + '<div style="background:#ffffff;padding:24px 20px;border:1px solid #e2e8f0;border-top:none;border-radius:0 0 12px 12px;">'
    + '<h1 style="font-size:20px;margin:0 0 12px;">' + title + '</h1>'
    + bodyHtml
    + '<p style="font-size:13px;color:#555555;margin-top:24px;">Questions? Reply to this email or write to <a href="mailto:' + CONTACT_EMAIL + '">' + CONTACT_EMAIL + '</a>.</p>'
    + '</div></div></body></html>';
}
// ---------------------------------------------------------------------------
// Enterprise email layout (Phase 2). All 16 client-facing emails use this;
// the 17 admin alerts keep emailShell as-is.
// ---------------------------------------------------------------------------
function renderEnterpriseEmail({ preheader, badge, title, introHtml, bodyHtml, primaryCta, upsellBlock, psHtml, footerNote }) {
  const fontStack = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif";
  const cta = primaryCta
    ? '<table role="presentation" cellpadding="0" cellspacing="0" style="margin:20px 0 4px;"><tr><td align="center" bgcolor="' + (primaryCta.color || '#0f172a') + '" style="border-radius:8px;"><a href="' + escapeHtml(primaryCta.url) + '" style="display:inline-block;line-height:44px;padding:0 24px;color:#ffffff;text-decoration:none;font-weight:bold;font-size:16px;">' + escapeHtml(primaryCta.label) + '</a></td></tr></table>'
    : '';
  const upsell = upsellBlock
    ? '<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:18px;margin-top:20px;">' + upsellBlock + '</div>'
    : '';
  const ps = psHtml
    ? '<div style="border-top:1px solid #e2e8f0;margin-top:20px;padding-top:16px;">' + psHtml + '</div>'
    : '';
  const note = footerNote ? '<p style="margin:12px 0 0;">' + footerNote + '</p>' : '';
  return '<!DOCTYPE html><html><body style="margin:0;padding:0;background:#f8fafc;font-family:' + fontStack + ';color:#0f172a;">'
    + '<span style="display:none;max-height:0;overflow:hidden;">' + escapeHtml(preheader || '') + '</span>'
    + '<table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="background:#f8fafc;"><tr><td align="center" style="padding:24px 12px;">'
    + '<table role="presentation" cellpadding="0" cellspacing="0" width="600" style="max-width:600px;width:100%;background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;"><tr><td style="background:#0f766e;height:4px;font-size:0;line-height:0;border-radius:12px 12px 0 0;">&nbsp;</td></tr>'
    + '<tr><td style="padding:28px 28px 24px;">'
    + '<div style="font-size:20px;font-weight:bold;color:#0f172a;">FigureQuick</div>'
    + (badge ? '<p style="margin:14px 0 0;"><span style="display:inline-block;background:#f0fdfa;color:#0f766e;border:1px solid #99f6e4;border-radius:999px;padding:2px 10px;font-size:12px;font-weight:bold;">' + escapeHtml(badge) + '</span></p>' : '')
    + '<h1 style="font-size:22px;line-height:1.3;margin:14px 0 12px;color:#0f172a;">' + escapeHtml(title) + '</h1>'
    + (introHtml || '')
    + (bodyHtml || '')
    + cta
    + upsell
    + ps
    + '<div style="border-top:1px solid #e2e8f0;margin-top:24px;padding-top:16px;font-size:12px;line-height:1.6;color:#475569;">'
    + '<p style="margin:0 0 8px;">FigureQuick calculators are educational tools. Results are estimates for planning purposes only and are not financial, tax, or legal advice.</p>'
    + '<p style="margin:0 0 8px;">Your email address is used only to deliver what you asked for. We never sell it.</p>'
    + '<p style="margin:0 0 8px;"><a href="https://figurequick.com/" style="color:#0f766e;">FigureQuick.com</a> &middot; <a href="https://figurequick.com/privacy-policy.html" style="color:#0f766e;">Privacy Policy</a></p>'
    + '<p style="margin:0;">Questions? Reply to this email or write to <a href="mailto:' + CONTACT_EMAIL + '" style="color:#0f766e;">' + CONTACT_EMAIL + '</a>.</p>'
    + note
    + '</div>'
    + '</td></tr></table>'
    + '</td></tr></table></body></html>';
}

// Plain-text trust footer appended to every migrated client-facing email.
function enterpriseTextFooter() {
  return '\n\n—\nFigureQuick calculators are educational tools. Results are estimates for planning purposes only and are not financial, tax, or legal advice.\nYour email address is used only to deliver what you asked for. We never sell it.\nFigureQuick.com: https://figurequick.com/\nPrivacy Policy: https://figurequick.com/privacy-policy.html\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
}

function codeBox(value) {
  return '<p style="background:#eaf6ea;border:1px solid #199d17;border-radius:8px;padding:14px 16px;font-family:monospace;font-size:17px;font-weight:bold;letter-spacing:0.5px;word-break:break-all;">' + value + '</p>';
}

function proCodeEmail({ code, name }) {
  const subject = 'Your FigureQuick Pro unlock code';
  const html = renderEnterpriseEmail({ preheader: 'Your Pro unlock code is inside — paste it to unlock unlimited exports.', badge: 'Pro', title: 'Your Pro unlock code is here', bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Thanks for getting FigureQuick Pro. Your unlock code:</p>'
    + codeBox(escapeHtml(code))
    + '<p><strong>How to use it:</strong></p>'
    + '<ol><li>Open any FigureQuick calculator.</li>'
    + '<li>Click the <strong>Pro</strong> button.</li>'
    + '<li>Paste your code and click Unlock.</li></ol>'
    + '<p>Your code unlocks unlimited CSV and report exports across all 19 FigureQuick calculators, on any device where you enter it.</p>'
    + '<p>Keep this code somewhere safe — it is yours and should not be shared.</p>'
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>',
    primaryCta: { label: 'What happens next →', url: SITE_URL + '/thank-you.html' } });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nThanks for getting FigureQuick Pro. Your unlock code:\n\n' + code + '\n\nHow to use it:\n1. Open any FigureQuick calculator\n2. Click the Pro button.\n3. Paste your code and click Unlock.\n\nYour code unlocks unlimited CSV and report exports across all 19 FigureQuick calculators.' + enterpriseTextFooter();
  return { subject, html, text };
}

// Trial version of the Pro code email. A trial code works exactly like a
// permanent code for PRO_TRIAL_DAYS from issuance, then stops working.
// The keep-it link is the existing $4.99/mo Pro payment link — after
// the trial expires the customer subscribes there and the webhook issues an
// unlock code exactly as it does for any Pro purchase.
function proTrialCodeEmail({ code, name, expiresAt }) {
  const expiryDate = (() => {
    try {
      return new Date(expiresAt).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
    } catch (e) { return expiresAt; }
  })();
  const subject = 'Your FigureQuick Pro free trial — 30 days of unlimited reports';
  const html = renderEnterpriseEmail({ preheader: 'Your free 30-day Pro trial code is inside — keep it for ' + PRO_ANNUAL_PRICE + ' a year.', badge: 'Pro', title: 'Your Pro free trial starts now', bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Here is your free 30-day FigureQuick Pro trial code:</p>'
    + codeBox(escapeHtml(code))
    + '<p><strong>How to use it:</strong></p>'
    + '<ol><li>Open any FigureQuick calculator.</li>'
    + '<li>Click the <strong>Pro</strong> button.</li>'
    + '<li>Paste your code and click Unlock.</li></ol>'
    + '<p>Your code unlocks unlimited CSV and report exports across all 19 FigureQuick calculators until <strong>' + escapeHtml(expiryDate) + '</strong>. After that it stops working.</p>'
    + '<p><strong>Want to keep it?</strong> Lock in Annual Pro — ' + PRO_ANNUAL_PRICE + ' (' + CONFIG.pro_annual.savings + ') — and you will get an unlock code by email right after you subscribe. It stays active as long as your subscription is active. Prefer monthly? ' + PRO_MONTHLY_PRICE + ' — cancel anytime: <a href="' + PRO_LINK + '">' + PRO_LINK + '</a>.</p>'
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>',
    primaryCta: { label: 'Lock in Annual Pro — ' + PRO_ANNUAL_PRICE + ' (' + CONFIG.pro_annual.savings + ') →', url: PRO_ANNUAL_URL, color: '#0f766e' } });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nHere is your free 30-day FigureQuick Pro trial code:\n\n' + code + '\n\nHow to use it:\n1. Open any FigureQuick calculator\n2. Click the Pro button.\n3. Paste your code and click Unlock.\n\nYour code unlocks unlimited CSV and report exports across all 19 FigureQuick calculators until ' + expiryDate + '. After that it stops working.\n\nWant to keep it? Lock in Annual Pro — ' + PRO_ANNUAL_PRICE + ' (' + CONFIG.pro_annual.savings + '): ' + PRO_ANNUAL_URL + '. You will get an unlock code by email right after you subscribe. It stays active as long as your subscription is active. Prefer monthly? ' + PRO_MONTHLY_PRICE + ' — cancel anytime: ' + PRO_LINK + '.' + enterpriseTextFooter();
  return { subject, html, text };
}

function wlKeyEmail({ key, scope, domain, calculatorTitle, calculatorSlug, categoryName, categoryPage }) {
  let scopeLine;
  let snippetSlug;
  let extraNote = '';
  if (scope.type === 'calculator') {
    scopeLine = 'Your key works only on the <strong>' + escapeHtml(calculatorTitle || calculatorSlug) + '</strong> — it will not unbrand any other calculator.';
    snippetSlug = calculatorSlug;
  } else if (scope.type === 'category') {
    scopeLine = 'Your key works on every calculator in <strong>' + escapeHtml(categoryName) + '</strong>, including new ones added to the category later.';
    snippetSlug = representativeCalculator(categoryPage);
    extraNote = '<p>That snippet embeds ' + escapeHtml(calculatorTitle || snippetSlug) + ' as an example. You can swap the page in the snippet URL for any other calculator in ' + escapeHtml(categoryName) + ' — the same key works on all of them.</p>';
  } else {
    scopeLine = 'Your key works on <strong>all 19 FigureQuick calculators</strong>, including every new calculator added later.';
    snippetSlug = 'mortgage-calculator';
    extraNote = '<p>That snippet embeds the Mortgage Calculator as an example. Swap the page in the snippet URL for any of the 19 calculators — the same key works on all of them.</p>';
  }
  const snippet = embedSnippet(snippetSlug, key);
  const subject = 'Your FigureQuick white-label key';
  const html = renderEnterpriseEmail({ preheader: 'Your white-label key and embed snippet are inside.', badge: 'White-Label', title: 'Your white-label key is here', bodyHtml:
    '<p>Hi,</p>'
    + '<p>Thanks for subscribing to FigureQuick White-Label. Your key:</p>'
    + codeBox(escapeHtml(key))
    + '<p>' + scopeLine + '</p>'
    + (domain ? '<p>Registered website: <strong>' + escapeHtml(domain) + '</strong></p>' : '')
    + '<p><strong>Your embed snippet</strong> — paste this on your website where you want the calculator to appear:</p>'
    + '<pre style="background:#121418;color:#eaf6ea;border-radius:8px;padding:14px;font-size:12px;white-space:pre-wrap;word-break:break-all;">' + escapeHtml(snippet) + '</pre>'
    + extraNote
    + '<p>Your key is active right now — no waiting. If the FigureQuick branding is still showing in your embed, check that the snippet URL includes <strong>?embed=1&amp;wl=' + escapeHtml(key) + '</strong>.</p>'
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>',
    primaryCta: { label: 'Open the white-label page →', url: SITE_URL + '/white-label.html' } });
  const text = 'Hi,\n\nThanks for subscribing to FigureQuick White-Label. Your key:\n\n' + key + '\n\n'
    + (scope.type === 'calculator' ? 'Your key works only on the ' + (calculatorTitle || calculatorSlug) + '.\n'
      : scope.type === 'category' ? 'Your key works on every calculator in ' + categoryName + '.\n'
      : 'Your key works on all 19 FigureQuick calculators.\n')
    + (domain ? 'Registered website: ' + domain + '\n' : '')
    + '\nYour embed snippet — paste this on your website:\n\n' + snippet + '\n\n'
    + (scope.type !== 'calculator' ? 'You can swap the page in the snippet URL for any other calculator your plan covers — the same key works on all of them.\n\n' : '')
    + 'Your key is active right now. If the FigureQuick branding is still showing, check that the snippet URL includes ?embed=1&wl=' + key + '.' + enterpriseTextFooter();
  return { subject, html, text };
}

function wlPendingEmail({ typedText, tier }) {
  const tierLabel = tier === 'Starter' ? 'Legacy Starter (retired)' : tier;
  const subject = 'Your FigureQuick white-label key is being prepared';
  const html = renderEnterpriseEmail({ preheader: 'Your white-label key is being prepared — it will arrive within 24 hours.', badge: 'White-Label', title: 'Your key is being prepared', bodyHtml:
    '<p>Hi,</p>'
    + '<p>Thanks for subscribing to FigureQuick White-Label (' + escapeHtml(tierLabel) + ').</p>'
    + '<p>We could not automatically match the ' + (tier === 'Starter' ? 'calculator' : 'category') + ' you typed (<strong>' + escapeHtml(typedText) + '</strong>), so we are preparing your key by hand. You will get a second email with your key and embed snippet within 24 hours.</p>'
    + '<p>No action is needed from you.</p>' });
  const text = 'Hi,\n\nThanks for subscribing to FigureQuick White-Label (' + tierLabel + ').\n\nWe could not automatically match the ' + (tier === 'Starter' ? 'calculator' : 'category') + ' you typed ("' + typedText + '"), so we are preparing your key by hand. You will get a second email with your key and embed snippet within 24 hours.\n\nNo action is needed from you.' + enterpriseTextFooter();
  return { subject, html, text };
}

function sponsorCustomerEmail({ tier, businessName }) {
  const subject = 'Your FigureQuick sponsorship is confirmed';
  const html = renderEnterpriseEmail({ preheader: 'Your FigureQuick sponsorship is confirmed.', badge: 'Sponsorship', title: 'Your sponsorship is confirmed', bodyHtml:
    '<p>Hi' + (businessName ? ' ' + escapeHtml(businessName) : '') + ',</p>'
    + '<p>Thanks for sponsoring FigureQuick — <strong>' + escapeHtml(tier) + '</strong>.</p>'
    + '<p>What happens next: we place your ad on the site and email you the live link once it is up. If we need anything from you (for example, your ad text or logo), we will reply to this email.</p>'
    + '<p>You can manage or cancel your subscription at any time from the link in your Stripe receipt email.</p>'
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>',
    primaryCta: { label: 'What happens next →', url: SITE_URL + '/thank-you.html' } });
  const text = 'Hi' + (businessName ? ' ' + businessName : '') + ',\n\nThanks for sponsoring FigureQuick — ' + tier + '.\n\nWhat happens next: we place your ad on the site and email you the live link once it is up. If we need anything from you (for example, your ad text or logo), we will reply to this email.\n\nYou can manage or cancel your subscription at any time from the link in your Stripe receipt email.' + enterpriseTextFooter();
  return { subject, html, text };
}

function sponsorJacobEmail({ tier, name, businessName, email, websiteUrl, amount, subscriptionId, sessionId }) {
  const subject = 'New FigureQuick sponsorship — ' + tier + (businessName ? ' (' + businessName + ')' : '');
  const lines = [
    'A new sponsorship just came in.',
    '',
    'Tier: ' + tier,
    'Customer: ' + (name || '(no name given)') + (businessName ? ' / ' + businessName : ''),
    'Email: ' + email,
    'Website URL: ' + (websiteUrl || '(not given)'),
    'Amount: ' + (amount != null ? '$' + (amount / 100).toFixed(2) : '(unknown)') + (subscriptionId ? ' / month' : ''),
    'Checkout session: ' + sessionId,
  ];
  if (subscriptionId) lines.push('Subscription: ' + subscriptionId, 'Stripe: https://dashboard.stripe.com/subscriptions/' + subscriptionId);
  lines.push('', 'Next step: place the ad on the site and email the customer the live link.');
  const html = emailShell('New sponsorship — ' + escapeHtml(tier),
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Jacob notification for a successful Pro purchase. The customer gets their
// unlock code; Jacob gets this so every sale is visible the moment it lands.
// `trial` marks a $0 checkout (free trial starting, or a 100% discount):
// the code is a 30-day trial code, not a permanent one.
function proJacobEmail({ name, email, code, sessionId, subscriptionId, trial }) {
  const subject = trial
    ? 'New FigureQuick Pro trial — ' + email + ' (free trial, $0 today)'
    : 'New FigureQuick Pro purchase — ' + email + ' (' + CONFIG.pro_monthly.price + ')';
  const lines = [
    trial ? 'A new FigureQuick Pro free trial just started.' : 'A new FigureQuick Pro purchase just came in.',
    '',
    'Product: FigureQuick Pro (' + CONFIG.pro_monthly.price + ')',
    'Customer: ' + (name || '(no name given)') + ' <' + email + '>',
    trial ? 'Amount: $0.00 today — free 30-day trial, then ' + CONFIG.pro_monthly.price : 'Amount: ' + CONFIG.pro_monthly.price,
    'Unlock code: ' + code + (trial ? ' (trial — expires in 30 days)' : ''),
    'Checkout session: ' + sessionId,
  ];
  if (subscriptionId) lines.push('Subscription: ' + subscriptionId);
  lines.push('', trial ? 'No action needed — the customer has a trial code. They get a permanent code only if they subscribe for ' + CONFIG.pro_monthly.price + '.' : 'No action needed — the customer already has their code.');
  const html = emailShell(trial ? 'New Pro trial — ' + escapeHtml(email) : 'New Pro purchase — ' + escapeHtml(email),
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Subject amount for white-label Jacob notifications: "$29/mo" or "$290/yr".
// Unknown amounts print with no period rather than guessing one.
function wlSubjectAmount(amount) {
  if (amount == null) return '(unknown)';
  const dollars = '$' + (amount / 100).toFixed(0);
  if (amount === 900 || amount === 9000) return 'Legacy Starter (retired)';
  if (amount === 29000 || amount === 79000) return dollars + '/yr';
  if (amount === 2900 || amount === 7900) return dollars + '/mo';
  return dollars;
}

// Jacob notification for a successful white-label purchase (new key issued).
// Short tier name in the subject; full tier + amount + domain + key in the body.
function wlJacobEmail({ product, name, email, domain, key, scope, calculatorTitle, categoryName, amount, subscriptionId, sessionId }) {
  const shortTier = product === 'wl-single' ? 'Starter'
    : product === 'wl-category' ? 'Professional' : 'Agency';
  const amtLabel = wlSubjectAmount(amount);
  // For $9/$90 Starter amounts the amount label already IS the tier name
  // ('Legacy Starter (retired)') — do not prefix 'Starter, ' or the
  // retired-tier string would be duplicated in the subject.
  const subject = amtLabel === 'Legacy Starter (retired)'
    ? 'New FigureQuick white-label purchase — ' + email + ' (' + amtLabel + ')'
    : 'New FigureQuick white-label purchase — ' + email + ' (' + shortTier + ', ' + amtLabel + ')';
  const lines = [
    'A new FigureQuick white-label purchase just came in.',
    '',
    'Tier: ' + wlTierName(product, amount),
    'Customer: ' + (name || '(no name given)') + ' <' + email + '>',
    'Website domain: ' + (domain || '(not given)'),
    'Amount: ' + wlAmountLabel(amount),
    'Key issued: ' + key,
    'Scope: ' + scopeDesc(scope, { calculatorTitle, categoryName }),
    'Checkout session: ' + sessionId,
  ];
  if (subscriptionId) lines.push('Subscription: ' + subscriptionId, 'Stripe: https://dashboard.stripe.com/subscriptions/' + subscriptionId);
  lines.push('', 'No action needed — the customer already has their key and embed snippet.');
  const html = emailShell('New white-label purchase — ' + escapeHtml(email),
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Amount label for white-label emails. Annual purchases are $90/$290/$790
// per YEAR — labeling one "$90.00/month" would be wrong and would confuse
// the person resolving the escalation. Unknown amounts print with no period.
function wlAmountLabel(amount) {
  if (amount == null) return '(unknown)';
  const dollars = '$' + (amount / 100).toFixed(2);
  if (amount === 900) return '$9.00/month (Legacy Starter — retired)';
  if (amount === 9000) return '$90.00/year (Legacy Starter — retired)';
  if (amount === 29000 || amount === 79000) return dollars + '/year';
  if (amount === 2900 || amount === 7900) return dollars + '/month';
  return dollars;
}

function escalationEmail({ tier, name, email, domain, typedText, suggestions, sessionId, amount }) {
  const subject = 'White-label key needs your confirmation — "' + typedText + '"';
  const suggLines = suggestions && suggestions.length
    ? suggestions.map((s) => '- ' + (s.title || s.name) + ' (' + (s.slug || s.page) + ') — score ' + s.score).join('\n')
    : '(no close matches)';
  const text = 'A white-label customer paid, but the calculator/category they typed could not be matched automatically — no key has been issued yet.\n\n'
    + 'Tier: ' + tier + '\n'
    + 'Customer: ' + (name || '(no name given)') + ' <' + email + '>\n'
    + 'Website domain: ' + (domain || '(not given)') + '\n'
    + 'They typed: "' + typedText + '"\n'
    + 'Amount: ' + wlAmountLabel(amount) + '\n'
    + 'Checkout session: ' + sessionId + '\n\n'
    + 'Closest matches:\n' + suggLines + '\n\n'
    + 'How to resolve: reply with the correct calculator or category name and Muse will issue the key (admin endpoint) and email it to the customer. The customer has been told their key is being prepared and will arrive within 24 hours.';
  const html = emailShell('White-label key needs your confirmation',
    '<p>A white-label customer paid, but the calculator/category they typed could not be matched automatically — no key has been issued yet.</p>'
    + '<p><strong>Tier:</strong> ' + escapeHtml(tier) + '<br><strong>Customer:</strong> ' + escapeHtml(name || '(no name given)') + ' &lt;' + escapeHtml(email) + '&gt;<br><strong>Website domain:</strong> ' + escapeHtml(domain || '(not given)') + '<br><strong>They typed:</strong> "' + escapeHtml(typedText) + '"<br><strong>Amount:</strong> ' + wlAmountLabel(amount) + '<br><strong>Checkout session:</strong> ' + escapeHtml(sessionId) + '</p>'
    + '<p><strong>Closest matches:</strong></p><pre style="background:#f4f7f4;border-radius:8px;padding:12px;font-size:13px;">' + escapeHtml(suggLines) + '</pre>'
    + '<p><strong>How to resolve:</strong> reply with the correct calculator or category name and Muse will issue the key (admin endpoint) and email it to the customer. The customer has been told their key is being prepared and will arrive within 24 hours.</p>');
  return { subject, html, text };
}

function failureNoticeEmail({ orderRef, email, product, codeOrKey, error }) {
  const subject = 'ACTION NEEDED: FigureQuick order email failed to send';
  const text = 'A customer paid but their delivery email could not be sent. Send it manually.\n\n'
    + 'Order: ' + orderRef + '\nCustomer: ' + email + '\nProduct: ' + product + '\n'
    + (codeOrKey ? 'Issued code/key (already stored, still valid): ' + codeOrKey + '\n' : '')
    + 'Error: ' + error + '\n\nThe license is stored and will be reused (not re-issued) if the webhook retries.';
  const html = emailShell('Order email failed — send it manually',
    '<p>A customer paid but their delivery email could not be sent. Send it manually.</p>'
    + '<p><strong>Order:</strong> ' + escapeHtml(orderRef) + '<br><strong>Customer:</strong> ' + escapeHtml(email) + '<br><strong>Product:</strong> ' + escapeHtml(product) + '<br>'
    + (codeOrKey ? '<strong>Issued code/key (already stored, still valid):</strong> ' + escapeHtml(codeOrKey) + '<br>' : '')
    + '<strong>Error:</strong> ' + escapeHtml(error) + '</p>'
    + '<p>The license is stored and will be reused (not re-issued) if the webhook retries.</p>');
  return { subject, html, text };
}

function cancelledEmail({ email, product, subscriptionId }) {
  const subject = 'FigureQuick subscription cancelled — ' + email;
  const text = 'A subscription was cancelled. The license has been revoked.\n\nCustomer: ' + email + '\nProduct: ' + product + '\nSubscription: ' + subscriptionId;
  const html = emailShell('Subscription cancelled',
    '<p>A subscription was cancelled. The license has been revoked.</p>'
    + '<p><strong>Customer:</strong> ' + escapeHtml(email) + '<br><strong>Product:</strong> ' + escapeHtml(product) + '<br><strong>Subscription:</strong> ' + escapeHtml(subscriptionId) + '</p>');
  return { subject, html, text };
}

function paymentFailedEmail({ email, amountDue, subscriptionId, invoiceId }) {
  const subject = 'FigureQuick payment failed — ' + email;
  // Verified in the Stripe Dashboard 2026-11-25: Smart Retries ARE on (up
  // to 8 retries within 2 weeks, then the subscription is cancelled), but
  // ALL customer failed-payment emails are OFF — Stripe does not email the
  // customer. An earlier version of this template claimed Stripe "has
  // emailed the customer"; that was wrong, and FigureQuick emails the
  // customer separately in handlePaymentFailed.
  const text = 'A subscription payment failed. Stripe will retry automatically (Smart Retries are on — up to 8 retries within 2 weeks) and will cancel the subscription if all retries fail. Stripe does NOT email the customer about failed payments, so FigureQuick emails them separately.\n\nCustomer: ' + email + '\nAmount due: ' + (amountDue != null ? '$' + (amountDue / 100).toFixed(2) : '(unknown)') + '\nSubscription: ' + (subscriptionId || '(none)') + '\nInvoice: ' + invoiceId;
  const html = emailShell('Payment failed',
    '<p>A subscription payment failed. Stripe will retry automatically (Smart Retries are on — up to 8 retries within 2 weeks) and will cancel the subscription if all retries fail. Stripe does <strong>not</strong> email the customer about failed payments, so FigureQuick emails them separately.</p>'
    + '<p><strong>Customer:</strong> ' + escapeHtml(email) + '<br><strong>Amount due:</strong> ' + (amountDue != null ? '$' + (amountDue / 100).toFixed(2) : '(unknown)') + '<br><strong>Subscription:</strong> ' + escapeHtml(subscriptionId || '(none)') + '<br><strong>Invoice:</strong> ' + escapeHtml(invoiceId) + '</p>');
  return { subject, html, text };
}

// Customer-facing failed-payment email (P0-3). Stripe never sends this —
// all customer failed-payment emails are off in the Dashboard — so without
// it the customer only learns their card failed when the subscription is
// cancelled after retries are exhausted. Deliberately generic about the
// product: the invoice does not say white-label vs Pro.
function paymentFailedCustomerEmail({ email, name, amountDue, subscriptionId, invoiceId }) {
  const subject = 'Your FigureQuick payment didn\'t go through — please update your card';
  const html = renderEnterpriseEmail({ preheader: 'Your recent FigureQuick payment didn\'t go through — update your card.', badge: 'Billing', title: 'Your payment didn\'t go through', bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Your recent FigureQuick payment' + (amountDue != null ? ' of <strong>$' + (amountDue / 100).toFixed(2) + '</strong>' : '') + ' didn\'t go through — usually a card that expired or was replaced.</p>'
    + '<p><strong>What to do:</strong> update your payment method using the link in your Stripe invoice email. If you can\'t find it, just reply to this email and we will help.</p>'
    + '<p>Stripe will retry the payment automatically over the next two weeks. If the payment isn\'t fixed, your white-label key or Pro unlock code will be paused until a payment succeeds.</p>'
    + '<p>Subscription: ' + escapeHtml(subscriptionId || '(none)') + '<br>Invoice: ' + escapeHtml(invoiceId || '(none)') + '</p>' });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nYour recent FigureQuick payment' + (amountDue != null ? ' of $' + (amountDue / 100).toFixed(2) : '') + ' didn\'t go through — usually a card that expired or was replaced.\n\nWhat to do: update your payment method using the link in your Stripe invoice email. If you can\'t find it, just reply to this email and we will help.\n\nStripe will retry the payment automatically over the next two weeks. If the payment isn\'t fixed, your white-label key or Pro unlock code will be paused until a payment succeeds.' + enterpriseTextFooter();
  return { subject, html, text };
}

// Jacob notification for a refund (P0-1). Outcomes:
// 'revoked' — full refund, the license was found and revoked.
// 'already-revoked' — full refund, the license was already revoked
//   (e.g. the subscription was cancelled first); nothing further to do
//   except check the subscription in Stripe.
// 'partial' — partial refund, the license is deliberately left active;
//   Jacob decides whether the customer should keep access.
// 'unmapped' — full refund, no license matched the charge's payment
//   intent (e.g. a renewal charge, whose payment intent was never stored);
//   Jacob must check Stripe and revoke manually if needed.
// A refund does NOT cancel the subscription in Stripe (the webhook has no
// Stripe API key) — the email says so explicitly in the revoked case.
function refundJacobEmail({ email, product, codeOrKey, chargeId, paymentIntentId, invoiceId, amount, amountRefunded, subscriptionId, outcome }) {
  const dollars = (c) => (c != null ? '$' + (c / 100).toFixed(2) : '(unknown)');
  const subject = outcome === 'revoked' ? 'FigureQuick refund — license revoked — ' + email
    : outcome === 'already-revoked' ? 'FigureQuick refund — license already revoked — ' + email
    : outcome === 'partial' ? 'FigureQuick partial refund — no action taken — ' + email
    : 'FigureQuick refund — license NOT found — ' + email;
  const lines = [
    outcome === 'revoked' ? 'A payment was refunded in full. The license has been revoked and no longer works.'
      : outcome === 'already-revoked' ? 'A payment was refunded in full. The license was already revoked, so nothing changed.'
      : outcome === 'partial' ? 'A payment was partially refunded. The license has been left active — decide whether the customer should keep access.'
      : 'A payment was refunded in full, but no license matched the charge — check Stripe and revoke manually if the customer should lose access.',
    '',
    'Customer: ' + email,
    'Product: ' + (product || 'unknown product'),
    'License: ' + (codeOrKey || '(none found)'),
    'Refunded: ' + dollars(amountRefunded) + ' of ' + dollars(amount),
    'Charge: ' + (chargeId || '(none)'),
    'Payment intent: ' + (paymentIntentId || '(none)'),
    'Invoice: ' + (invoiceId || '(none)'),
  ];
  if (subscriptionId) lines.push('Subscription: ' + subscriptionId, 'Stripe: https://dashboard.stripe.com/subscriptions/' + subscriptionId);
  if (outcome === 'revoked') lines.push('', 'IMPORTANT: the refund did NOT cancel the subscription in Stripe. Cancel it in the Dashboard if it should not bill again.');
  if (outcome === 'already-revoked') lines.push('', 'Check the subscription in the Dashboard — a refund does not cancel it.');
  const html = emailShell(outcome === 'revoked' ? 'Refund — license revoked' : outcome === 'partial' ? 'Partial refund — no action taken' : outcome === 'unmapped' ? 'Refund — license not found' : 'Refund — license already revoked',
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Jacob notification for a chargeback / dispute (P0-1). The license is
// revoked immediately: a disputed payment must not keep working while the
// dispute is open. If the dispute is decided in FigureQuick's favour, issue
// a replacement key/code — the revoked one stays revoked (there is no
// reactivate action; the admin endpoint's rescope requires an active key).
function disputeJacobEmail({ email, product, codeOrKey, disputeId, chargeId, paymentIntentId, amount, reason, status, subscriptionId, revoked }) {
  const subject = revoked ? 'FigureQuick dispute — license revoked — ' + email : 'FigureQuick dispute — license NOT found — ' + email;
  const lines = [
    revoked ? 'A charge was disputed. The license has been revoked and no longer works.'
      : 'A charge was disputed, but no license matched the payment intent — check Stripe and revoke manually if needed.',
    '',
    'Customer: ' + email,
    'Product: ' + (product || 'unknown product'),
    'License: ' + (codeOrKey || '(none found)'),
    'Dispute: ' + (disputeId || '(none)') + ' — ' + (reason || 'no reason given') + ' (' + (status || 'unknown status') + ')',
    'Amount: ' + (amount != null ? '$' + (amount / 100).toFixed(2) : '(unknown)'),
    'Charge: ' + (chargeId || '(none)'),
    'Payment intent: ' + (paymentIntentId || '(none)'),
  ];
  if (subscriptionId) lines.push('Subscription: ' + subscriptionId, 'Stripe: https://dashboard.stripe.com/subscriptions/' + subscriptionId);
  if (revoked) lines.push('', 'If the dispute is decided in your favour, issue a replacement key/code — the revoked one stays revoked.');
  const html = emailShell('Charge dispute — license revoked',
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Jacob notification for a license suspension / restoration (P0-3).
function suspensionJacobEmail({ email, product, codeOrKey, subscriptionId, status, action }) {
  const subject = action === 'restored'
    ? 'FigureQuick license restored — ' + email
    : 'FigureQuick license suspended — ' + email + ' (payment ' + (status || 'past due') + ')';
  const lines = [
    action === 'restored'
      ? 'The subscription is active again, so the license has been restored and works again.'
      : 'The subscription payment is ' + (status || 'past due') + ', so the license has been suspended and no longer works. It will be restored automatically if a payment succeeds.',
    '',
    'Customer: ' + email,
    'Product: ' + (product || 'subscription'),
    'License: ' + (codeOrKey || '(none)'),
    'Subscription: ' + (subscriptionId || '(none)'),
    'Stripe: https://dashboard.stripe.com/subscriptions/' + (subscriptionId || ''),
  ];
  const html = emailShell(action === 'restored' ? 'License restored' : 'License suspended',
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Customer email when a suspended license is restored (P0-3).
function accessRestoredCustomerEmail({ email, name, codeOrKey, kind }) {
  const what = kind === 'pro' ? 'Pro unlock code' : 'white-label key';
  const subject = 'Your FigureQuick access is back on';
  const html = renderEnterpriseEmail({ preheader: 'Your payment went through — your FigureQuick access works again.', badge: 'Billing', title: 'Your access is back on', bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Your payment went through, so your FigureQuick ' + what + ' works again — no need to change anything on your website.</p>'
    + codeBox(escapeHtml(codeOrKey || ''))
    + '<p>If it still doesn\'t work, reply to this email and we will help.</p>' });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nYour payment went through, so your FigureQuick ' + what + ' works again — no need to change anything on your website.\n\n' + (codeOrKey || '') + '\n\nIf it still doesn\'t work, reply to this email and we will help.' + enterpriseTextFooter();
  return { subject, html, text };
}

// Customer-facing revocation notice (Phase 1.5). Sent when a full refund
// or a dispute actually revokes the license, so the customer hears it from
// FigureQuick instead of discovering a dead key/code with no explanation.
function accessRevokedCustomerEmail({ email, name, codeOrKey, kind }) {
  const what = kind === 'pro' ? 'Pro unlock code' : 'white-label key';
  const subject = 'Your FigureQuick access has been revoked following a refund or dispute';
  const html = renderEnterpriseEmail({ preheader: 'Your FigureQuick access was revoked following a refund or dispute.', badge: 'Billing', title: 'Your access has been revoked', bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Following a refund or dispute on your payment, your FigureQuick ' + what + ' has been revoked and no longer works.</p>'
    + (codeOrKey ? codeBox(escapeHtml(codeOrKey)) : '')
    + '<p>If you think this was a mistake, reply to this email and we will help.</p>' });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nFollowing a refund or dispute on your payment, your FigureQuick ' + what + ' has been revoked and no longer works.' + (codeOrKey ? '\n\n' + codeOrKey + '\n' : '') + '\nIf you think this was a mistake, reply to this email and we will help.' + enterpriseTextFooter();
  return { subject, html, text };
}

// Renewal reminder (P1-1, invoice.upcoming). Stripe fires this before the
// renewal charge; the date and amount come from the invoice itself —
// never assumed. Never claims Stripe emailed the customer: Stripe's
// customer emails are all off, so FigureQuick is the one telling them.
function renewalUpcomingCustomerEmail({ email, name, productLabel, amount, currency, renewsAt, subscriptionId }) {
  const date = renewsAt ? fmtDate(renewsAt) : '(date unknown)';
  const dollars = amount != null ? '$' + (amount / 100).toFixed(2) : '(amount unknown)';
  const subject = 'Your FigureQuick subscription renews on ' + date + ' — ' + dollars;
  const html = renderEnterpriseEmail({ preheader: 'Your ' + productLabel + ' renews on ' + date + ' for ' + dollars + ' — no action needed.', badge: 'Billing', title: 'Your subscription renews on ' + date, bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Your <strong>' + escapeHtml(productLabel) + '</strong> renews on <strong>' + escapeHtml(date) + '</strong> for <strong>' + escapeHtml(dollars) + '</strong>' + (currency ? ' ' + escapeHtml(currency) : '') + '.</p>'
    + '<p>No action is needed — your access continues automatically. If your card has changed since you subscribed, reply to this email and we will help.</p>'
    + '<p>Subscription: ' + escapeHtml(subscriptionId || '(none)') + '</p>' });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nYour ' + productLabel + ' renews on ' + date + ' for ' + dollars + (currency ? ' ' + currency : '') + '.\n\nNo action is needed — your access continues automatically. If your card has changed since you subscribed, reply to this email and we will help.' + enterpriseTextFooter();
  return { subject, html, text };
}
function renewalUpcomingJacobEmail({ email, productLabel, amount, currency, renewsAt, subscriptionId, invoiceId }) {
  const date = renewsAt ? fmtDate(renewsAt) : '(date unknown)';
  const dollars = amount != null ? '$' + (amount / 100).toFixed(2) : '(amount unknown)';
  const subject = 'FigureQuick renewal coming up — ' + email + ' (' + date + ')';
  const lines = [
    'A subscription renews soon. The customer has been reminded.',
    '',
    'Customer: ' + email,
    'Product: ' + productLabel,
    'Renews: ' + date + ' — ' + dollars + (currency ? ' ' + currency : ''),
    'Subscription: ' + (subscriptionId || '(none)'),
    'Invoice: ' + (invoiceId || '(none)'),
  ];
  const html = emailShell('Renewal coming up',
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Renewal confirmation (P1-1, invoice.paid with billing_reason
// subscription_cycle). Only renewals — the first payment is already
// covered by the checkout delivery email.
function renewalPaidCustomerEmail({ email, name, productLabel, amount, currency, periodEnd, invoiceUrl, subscriptionId }) {
  const dollars = amount != null ? '$' + (amount / 100).toFixed(2) : '(amount unknown)';
  const until = periodEnd ? fmtDate(periodEnd) : '(date unknown)';
  const subject = 'Your FigureQuick renewal went through — ' + dollars;
  const html = renderEnterpriseEmail({ preheader: 'Your renewal payment of ' + dollars + ' went through — access continues until ' + until + '.', badge: 'Billing', title: 'Your renewal went through', bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Your payment of <strong>' + escapeHtml(dollars) + '</strong>' + (currency ? ' ' + escapeHtml(currency) : '') + ' for <strong>' + escapeHtml(productLabel) + '</strong> went through. Your access continues until <strong>' + escapeHtml(until) + '</strong> — your key or code is unchanged, no need to change anything on your website.</p>'
    + (invoiceUrl ? '<p><a href="' + escapeHtml(invoiceUrl) + '">View your invoice &rarr;</a></p>' : '')
    + '<p>Subscription: ' + escapeHtml(subscriptionId || '(none)') + '</p>',
    primaryCta: invoiceUrl ? { label: 'View your invoice →', url: invoiceUrl } : undefined });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nYour payment of ' + dollars + (currency ? ' ' + currency : '') + ' for ' + productLabel + ' went through. Your access continues until ' + until + ' — your key or code is unchanged.' + (invoiceUrl ? '\n\nView your invoice: ' + invoiceUrl : '') + enterpriseTextFooter();
  return { subject, html, text };
}
function renewalPaidJacobEmail({ email, productLabel, amount, currency, periodEnd, subscriptionId, invoiceId }) {
  const dollars = amount != null ? '$' + (amount / 100).toFixed(2) : '(amount unknown)';
  const until = periodEnd ? fmtDate(periodEnd) : '(date unknown)';
  const subject = 'FigureQuick renewal paid — ' + email + ' (' + dollars + ')';
  const lines = [
    'A subscription renewed and the payment went through.',
    '',
    'Customer: ' + email,
    'Product: ' + productLabel,
    'Amount: ' + dollars + (currency ? ' ' + currency : ''),
    'Access continues until: ' + until,
    'Subscription: ' + (subscriptionId || '(none)'),
    'Invoice: ' + (invoiceId || '(none)'),
  ];
  const html = emailShell('Renewal paid',
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Pro trial-expiry reminder (P1-2). Sent once, TRIAL_REMINDER_DAYS before
// the code expires. The keep-it link is the same $4.99/mo Pro link the
// trial email uses.
function trialReminderCustomerEmail({ email, name, code, expiresAt }) {
  const date = expiresAt ? fmtDate(expiresAt) : '(date unknown)';
  const subject = 'Your FigureQuick Pro trial is ending soon';
  const html = renderEnterpriseEmail({ preheader: 'Your free Pro trial ends on ' + date + ' — keep it for ' + PRO_ANNUAL_PRICE + ' a year.', badge: 'Pro', title: 'Your Pro trial ends in 3 days', bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Your free FigureQuick Pro trial ends on <strong>' + escapeHtml(date) + '</strong>. After that, your trial code stops working:</p>'
    + codeBox(escapeHtml(code || ''))
    + '<p><strong>Want to keep it?</strong> Lock in Annual Pro — ' + PRO_ANNUAL_PRICE + ' (' + CONFIG.pro_annual.savings + ') — and you will get a permanent unlock code by email right after you subscribe. It stays active as long as your subscription is active. Prefer monthly? ' + PRO_MONTHLY_PRICE + ' — cancel anytime: <a href="' + PRO_LINK + '">' + PRO_LINK + '</a>.</p>',
    primaryCta: { label: 'Lock in Annual Pro — ' + PRO_ANNUAL_PRICE + ' (' + CONFIG.pro_annual.savings + ') →', url: PRO_ANNUAL_URL, color: '#0f766e' } });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nYour free FigureQuick Pro trial ends on ' + date + '. After that, your trial code stops working:\n\n' + (code || '') + '\n\nWant to keep it? Lock in Annual Pro — ' + PRO_ANNUAL_PRICE + ' (' + CONFIG.pro_annual.savings + '): ' + PRO_ANNUAL_URL + '. You will get a permanent unlock code by email right after you subscribe. Prefer monthly? ' + PRO_MONTHLY_PRICE + ' — cancel anytime: ' + PRO_LINK + '.' + enterpriseTextFooter();
  return { subject, html, text };
}

// Customer-facing cancellation email (P1-3). Today only Jacob was emailed
// when a subscription was cancelled. The key/code stops working when the
// subscription ends; the resubscribe link is the payment link for the
// product they had.
function cancelledCustomerEmail({ email, name, productLabel, codeOrKey, kind, endedAt, resubscribeLink }) {
  const what = kind === 'pro' ? 'Pro unlock code' : 'white-label key';
  const date = endedAt ? fmtDate(endedAt) : null;
  const subject = 'Your FigureQuick subscription is cancelled';
  const html = renderEnterpriseEmail({ preheader: 'Your ' + productLabel + ' subscription has ended.', badge: 'Billing', title: 'Your subscription is cancelled', bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Your <strong>' + escapeHtml(productLabel) + '</strong> subscription' + (date ? ' ended on <strong>' + escapeHtml(date) + '</strong>' : ' has ended') + ', so your ' + what + ' no longer works.</p>'
    + (codeOrKey ? codeBox(escapeHtml(codeOrKey)) : '')
    + '<p>Want it back? You can subscribe again here: <a href="' + escapeHtml(resubscribeLink) + '">' + escapeHtml(resubscribeLink) + '</a> — we will issue a new code or key right away.</p>'
    + '<p>And if you have a moment, reply and tell us why you left. It helps us make FigureQuick better.</p>',
    primaryCta: resubscribeLink ? { label: 'Subscribe again →', url: resubscribeLink } : undefined });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nYour ' + productLabel + ' subscription' + (date ? ' ended on ' + date : ' has ended') + ', so your ' + what + ' no longer works.' + (codeOrKey ? '\n\n' + codeOrKey + '\n' : '')
    + '\nWant it back? You can subscribe again here: ' + resubscribeLink + ' — we will issue a new code or key right away.\n\nAnd if you have a moment, reply and tell us why you left. It helps us make FigureQuick better.' + enterpriseTextFooter();
  return { subject, html, text };
}

// Customer email when they SCHEDULE a cancellation (P1-3,
// cancel_at_period_end). Access continues until the current period ends —
// the email says exactly that, and when.
function cancelScheduledCustomerEmail({ email, name, productLabel, codeOrKey, kind, periodEnd, resubscribeLink }) {
  const what = kind === 'pro' ? 'Pro unlock code' : 'white-label key';
  const date = periodEnd ? fmtDate(periodEnd) : '(date unknown)';
  const subject = 'Your FigureQuick subscription ends on ' + date;
  const html = renderEnterpriseEmail({ preheader: 'Your ' + productLabel + ' subscription ends on ' + date + ' — nothing changes until then.', badge: 'Billing', title: 'Your subscription ends on ' + date, bodyHtml:
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>You asked to cancel your <strong>' + escapeHtml(productLabel) + '</strong> subscription. Nothing changes right now — your ' + what + ' keeps working until <strong>' + escapeHtml(date) + '</strong>, when the current billing period ends. After that it stops working.</p>'
    + (codeOrKey ? codeBox(escapeHtml(codeOrKey)) : '')
    + '<p>Changed your mind? You can turn the subscription back on from the link in your Stripe receipt email, or subscribe again here: <a href="' + escapeHtml(resubscribeLink) + '">' + escapeHtml(resubscribeLink) + '</a>.</p>'
    + '<p>And if you have a moment, reply and tell us why you are leaving. It helps us make FigureQuick better.</p>',
    primaryCta: resubscribeLink ? { label: 'Subscribe again →', url: resubscribeLink } : undefined });
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nYou asked to cancel your ' + productLabel + ' subscription. Nothing changes right now — your ' + what + ' keeps working until ' + date + ', when the current billing period ends. After that it stops working.' + (codeOrKey ? '\n\n' + codeOrKey + '\n' : '')
    + '\nChanged your mind? You can turn the subscription back on from the link in your Stripe receipt email, or subscribe again here: ' + resubscribeLink + '.\n\nAnd if you have a moment, reply and tell us why you are leaving. It helps us make FigureQuick better.' + enterpriseTextFooter();
  return { subject, html, text };
}

// One-time Jacob alert for a missing or broken automation credential
// (P1-4 / P1-5). Sent at most once per flag (see alertOnce) so a
// missing key does not email Jacob on every single order.
function missingCredentialJacobEmail({ service, envVar, detail }) {
  const subject = 'FigureQuick automation needs a key — ' + service;
  const text = 'A FigureQuick automation is skipped because a credential is missing or broken.\n\nService: ' + service + '\nEnvironment variable: ' + envVar + '\n' + (detail || '') + '\n\nThis alert is sent once. Fix the credential and the automation resumes on the next order — no redeploy needed.';
  const html = emailShell('Automation needs a key — ' + escapeHtml(service),
    '<p>A FigureQuick automation is skipped because a credential is missing or broken.</p>'
    + '<p><strong>Service:</strong> ' + escapeHtml(service) + '<br><strong>Environment variable:</strong> ' + escapeHtml(envVar) + '</p>'
    + (detail ? '<p>' + escapeHtml(detail) + '</p>' : '')
    + '<p>This alert is sent once. Fix the credential and the automation resumes on the next order — no redeploy needed.</p>');
  return { subject, html, text };
}

function wlScopeLine(scope, calculatorTitle, categoryName) {
  if (scope.type === 'calculator') return 'Your key works only on the <strong>' + escapeHtml(calculatorTitle || scope.value) + '</strong> — it will not unbrand any other calculator.';
  if (scope.type === 'category') return 'Your key works on every calculator in <strong>' + escapeHtml(categoryName || scope.value) + '</strong>, including new ones added to the category later.';
  return 'Your key works on <strong>all 19 FigureQuick calculators</strong>, including every new calculator added later.';
}
function scopeDesc(scope, record) {
  if (!scope) return '(no scope)';
  if (scope.type === 'calculator') return 'single calculator: ' + (record.calculatorTitle || scope.value);
  if (scope.type === 'category') return 'category: ' + (record.categoryName || scope.value);
  return 'all 19 calculators';
}
function wlSwitchEmail({ key, scope, domain, calculatorTitle, calculatorSlug, categoryName, categoryPage, oldTierName, newTierName }) {
  let snippetSlug = 'mortgage-calculator';
  let extraNote = '';
  if (scope.type === 'calculator') snippetSlug = calculatorSlug || scope.value;
  else if (scope.type === 'category') {
    snippetSlug = representativeCalculator(categoryPage || scope.value);
    extraNote = '<p>That snippet embeds ' + escapeHtml(calculatorTitle || snippetSlug) + ' as an example. You can swap the page in the snippet URL for any other calculator in ' + escapeHtml(categoryName || scope.value) + ' — the same key works on all of them.</p>';
  } else {
    extraNote = '<p>That snippet embeds the Mortgage Calculator as an example. Swap the page in the snippet URL for any of the 19 calculators — the same key works on all of them.</p>';
  }
  const snippet = embedSnippet(snippetSlug, key);
  const subject = 'Your FigureQuick white-label plan changed';
  // Only a single-calculator (Starter) key has anything to pick: an
  // unlimited key already covers every calculator.
  const switchNoteHtml = scope.type === 'calculator'
    ? '<p>Want a different calculator under your new plan? Reply to this email and we will update your key.</p>'
    : '';
  const switchNoteText = scope.type === 'calculator'
    ? '\nWant a different calculator under your new plan? Reply to this email and we will update your key.\n'
    : '';
  const html = renderEnterpriseEmail({ preheader: 'Your white-label plan changed from ' + oldTierName + ' to ' + newTierName + ' — your key stays the same.', badge: 'White-Label', title: 'Your white-label plan changed', bodyHtml:
    '<p>Hi,</p>'
    + '<p>Your FigureQuick White-Label plan changed from <strong>' + escapeHtml(oldTierName) + '</strong> to <strong>' + escapeHtml(newTierName) + '</strong>.</p>'
    + '<p><strong>Your key stays the same</strong> — no need to change anything already embedded:</p>'
    + codeBox(escapeHtml(key))
    + '<p>' + wlScopeLine(scope, calculatorTitle, categoryName) + '</p>'
    + (domain ? '<p>Registered website: <strong>' + escapeHtml(domain) + '</strong></p>' : '')
    + '<p><strong>Your updated embed snippet:</strong></p>'
    + '<pre style="background:#121418;color:#eaf6ea;border-radius:8px;padding:14px;font-size:12px;white-space:pre-wrap;word-break:break-all;">' + escapeHtml(snippet) + '</pre>'
    + extraNote
    + switchNoteHtml
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>',
    primaryCta: { label: 'What happens next →', url: SITE_URL + '/thank-you.html' } });
  const text = 'Hi,\n\nYour FigureQuick White-Label plan changed from ' + oldTierName + ' to ' + newTierName + '.\n\nYour key stays the same:\n\n' + key + '\n\n'
    + (scope.type === 'calculator' ? 'Your key works only on the ' + (calculatorTitle || scope.value) + '.\n'
      : scope.type === 'category' ? 'Your key works on every calculator in ' + (categoryName || scope.value) + '.\n'
      : 'Your key works on all 19 FigureQuick calculators.\n')
    + (domain ? 'Registered website: ' + domain + '\n' : '')
    + '\nYour updated embed snippet:\n\n' + snippet + '\n' + switchNoteText
    + enterpriseTextFooter();
  return { subject, html, text };
}
function wlSwitchJacobEmail({ email, name, domain, key, oldTierName, newTierName, oldScopeDesc, newScopeDesc, subscriptionId }) {
  const subject = 'White-label plan switched — ' + email + ' (' + oldTierName + ' → ' + newTierName + ')';
  const lines = [
    'A white-label customer switched plans in the customer portal. Their key was re-scoped automatically — same key, new scope.',
    '',
    'Customer: ' + (name || '(no name given)') + ' <' + email + '>',
    'Website domain: ' + (domain || '(not given)'),
    'Key: ' + key,
    'Was: ' + oldTierName + ' — ' + oldScopeDesc,
    'Now: ' + newTierName + ' — ' + newScopeDesc,
    'Subscription: ' + subscriptionId,
    'Stripe: https://dashboard.stripe.com/subscriptions/' + subscriptionId,
  ];
  const html = emailShell('White-label plan switched',
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}
function wlSwitchPendingEmail({ key, newTierName }) {
  const subject = 'Your FigureQuick white-label plan changed — one quick question';
  const html = renderEnterpriseEmail({ preheader: 'Your plan changed to ' + newTierName + ' — reply with the calculator you want.', badge: 'White-Label', title: 'Your plan changed — which calculator or category?', bodyHtml:
    '<p>Hi,</p>'
    + '<p>Your FigureQuick White-Label plan changed to <strong>' + escapeHtml(newTierName) + '</strong>.</p>'
    + '<p>To finish the switch, tell us which calculator you want under your new plan — just reply to this email. We will update your key within 24 hours.</p>'
    + '<p>Meanwhile, your current key keeps working exactly as before:</p>'
    + codeBox(escapeHtml(key))
    + '<p>No action is needed on your website right now.</p>' });
  const text = 'Hi,\n\nYour FigureQuick White-Label plan changed to ' + newTierName + '.\n\nTo finish the switch, tell us which calculator you want under your new plan — just reply to this email. We will update your key within 24 hours.\n\nMeanwhile, your current key keeps working exactly as before:\n\n' + key + '\n\nNo action is needed on your website right now.' + enterpriseTextFooter();
  return { subject, html, text };
}
function wlSwitchEscalationEmail({ email, name, domain, key, oldTierName, newTierName, subscriptionId }) {
  const subject = 'White-label switch needs your pick — ' + email + ' (' + newTierName + ')';
  const text = 'A white-label customer switched plans in the customer portal, but the new scope needs a calculator/category choice — nothing was changed yet. Their current key is still active with its old scope.\n\n'
    + 'Customer: ' + (name || '(no name given)') + ' <' + email + '>\n'
    + 'Website domain: ' + (domain || '(not given)') + '\n'
    + 'Key: ' + key + '\n'
    + 'Was: ' + oldTierName + '\n'
    + 'Now: ' + newTierName + '\n'
    + 'Subscription: ' + subscriptionId + '\nStripe: https://dashboard.stripe.com/subscriptions/' + subscriptionId + '\n\n'
    + 'How to resolve: ask the customer which calculator they want, then call the admin endpoint (no redeploy needed):\n\n'
    + 'POST https://figurequick.com/.netlify/functions/admin-issue-key\n'
    + 'Header: x-admin-secret: <FQ_ADMIN_SECRET>\n'
    + 'Body: {"action": "rescope", "key": "' + key + '", "calculatorSlug": "bmi-calculator"}\n\n'
    + 'The endpoint updates the key scope and emails the customer the updated snippet. It also accepts {"action": "rescope", "key": "...", "scope": "all"} to widen a key to unlimited.';
  const html = emailShell('White-label switch needs your pick',
    '<p>A white-label customer switched plans in the customer portal, but the new scope needs a calculator/category choice — nothing was changed yet. Their current key is still active with its old scope.</p>'
    + '<p><strong>Customer:</strong> ' + escapeHtml(name || '(no name given)') + ' &lt;' + escapeHtml(email) + '&gt;<br><strong>Website domain:</strong> ' + escapeHtml(domain || '(not given)') + '<br><strong>Key:</strong> ' + escapeHtml(key) + '<br><strong>Was:</strong> ' + escapeHtml(oldTierName) + '<br><strong>Now:</strong> ' + escapeHtml(newTierName) + '<br><strong>Subscription:</strong> ' + escapeHtml(subscriptionId) + '</p>'
    + '<p><strong>How to resolve:</strong> ask the customer which calculator they want, then call the admin endpoint (no redeploy needed) with <code>{"action": "rescope", "key": "' + escapeHtml(key) + '", "calculatorSlug": "bmi-calculator"}</code>. The endpoint updates the key scope and emails the customer the updated snippet. It also accepts <code>{"action": "rescope", "key": "...", "scope": "all"}</code> to widen a key to unlimited.</p>');
  return { subject, html, text };
}
function wlSwitchRevokeCustomerEmail({ oldTierName, newPlanName }) {
  const subject = 'Your FigureQuick white-label key was turned off';
  const html = renderEnterpriseEmail({ preheader: 'You switched away from white-label — your key has been turned off.', badge: 'White-Label', title: 'Your white-label key was turned off', bodyHtml:
    '<p>Hi,</p>'
    + '<p>You switched your FigureQuick subscription from <strong>' + escapeHtml(oldTierName) + '</strong> to <strong>' + escapeHtml(newPlanName) + '</strong>, which does not include white-label calculators — so your white-label key has been turned off. Any calculators embedded with it will show FigureQuick branding again.</p>'
    + '<p>Want white-label back? You can subscribe again from <a href="' + SITE_URL + '/white-label.html">the white-label page</a> and we will issue a new key.</p>',
    primaryCta: { label: 'Get white-label again →', url: SITE_URL + '/white-label.html' } });
  const text = 'Hi,\n\nYou switched your FigureQuick subscription from ' + oldTierName + ' to ' + newPlanName + ', which does not include white-label calculators — so your white-label key has been turned off. Any calculators embedded with it will show FigureQuick branding again.\n\nWant white-label back? You can subscribe again from ' + SITE_URL + '/white-label.html and we will issue a new key.' + enterpriseTextFooter();
  return { subject, html, text };
}

function escapeHtml(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

// ---------------------------------------------------------------------------
// Stripe event handling (pure logic; handlers inject stores + mailer)
// ---------------------------------------------------------------------------
async function isEventProcessed(stores, eventId) {
  return (await stores.events.get(eventKey(eventId), { type: 'json' })) !== null;
}
async function markEventProcessed(stores, eventId, type) {
  await stores.events.setJSON(eventKey(eventId), { type, at: new Date().toISOString() });
}
async function findByPayRef(stores, ref) {
  if (!ref) return null;
  return stores.licenses.get(payRefKey(ref), { type: 'json' });
}
async function rememberPayRef(stores, ref, mapping) {
  if (!ref) return;
  await stores.licenses.setJSON(payRefKey(ref), mapping);
}

// Send an email; on failure, notify Jacob (if possible) and rethrow so the
// webhook returns 500 and Stripe retries. The license is already stored by
// then, so a retry reuses it instead of issuing a second one.
async function sendOrNotify(mailer, msg, failureContext) {
  try {
    await mailer.send(msg);
  } catch (err) {
    const notice = failureNoticeEmail({ ...failureContext, error: err.message || String(err) });
    try {
      await mailer.send({ to: CONTACT_EMAIL, subject: notice.subject, html: notice.html, text: notice.text, tags: ['figurequick', 'failure'] });
    } catch (e2) {
      // Even the failure notice could not be sent — log and rethrow; the
      // webhook 500s and Stripe retries.
      console.error('failure notice also failed', e2);
    }
    throw err;
  }
}

const PRODUCT_TIER_NAMES = {
  pro: 'FigureQuick Pro (' + CONFIG.pro_monthly.price + ')',
  'wl-single': 'White-Label — Legacy Starter (retired)',
  'wl-category': 'White-Label — Professional (' + CONFIG.whitelabel_professional_monthly.price + ')',
  'wl-all': 'White-Label — Agency (' + CONFIG.whitelabel_agency_monthly.price + ')',
  'sponsor-single': 'Sponsorship — Single Category (' + CONFIG.advertise_category.price + ')',
  'sponsor-sitewide': 'Sponsorship — Sitewide (' + CONFIG.advertise_sitewide.price + ')',
  'sponsor-unknown': 'Sponsorship (tier unclear — check amount)',
};

// ---------------------------------------------------------------------------
// P1-4: buyer sync (Brevo Contacts + Beehiiv) and P1-5: GA4 purchase event
// ---------------------------------------------------------------------------
// Send a Jacob alert at most once per flag (stored in the events store),
// so a missing key does not email Jacob on every single order. The flag is
// set ONLY after the alert email sends successfully: if the send fails,
// the next order retries the alert instead of silently dropping it.
async function alertOnce(stores, mailer, flag, msg) {
  const key = 'alert:' + flag;
  const existing = await stores.events.get(key, { type: 'json' });
  if (existing) return false;
  await mailer.send({ to: CONTACT_EMAIL, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'alert'] });
  await stores.events.setJSON(key, { at: new Date().toISOString() });
  return true;
}

// Brevo Contacts API. updateEnabled:true upserts — a repeat call for the
// same buyer (e.g. a Stripe webhook retry) updates instead of erroring, so
// this is safe to run on every checkout. The same BREVO_API_KEY the webhook
// already uses for transactional email; the key needs Contacts permission in
// Brevo (Settings → API Keys) or this call fails and Jacob is alerted once.
async function syncBuyerToBrevo({ apiKey, email, name, fetchImpl }) {
  const f = fetchImpl || fetch;
  const firstName = (name || '').split(' ')[0] || undefined;
  const res = await f('https://api.brevo.com/v3/contacts', {
    method: 'POST',
    headers: { 'api-key': apiKey, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({ email, attributes: firstName ? { FIRSTNAME: firstName } : {}, updateEnabled: true }),
  });
  if (!res.ok) {
    const body = await res.text().catch(() => '');
    throw new Error('Brevo contacts sync failed: HTTP ' + res.status + ' ' + String(body).slice(0, 200));
  }
  return true;
}

// Beehiiv API v2 — create a subscription on the FigureQuick publication.
// reactivate_existing:true re-subscribes someone who unsubscribed before;
// send_welcome_email:false because the buyer already got their delivery
// email from FigureQuick. A 409 (already subscribed) counts as success —
// the sync is idempotent, so a Stripe webhook retry never double-subscribes.
async function syncBuyerToBeehiiv({ apiKey, email, fetchImpl }) {
  const f = fetchImpl || fetch;
  const res = await f('https://api.beehiiv.com/v2/publications/' + BEEHIIV_PUBLICATION_ID + '/subscriptions', {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + apiKey, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({ email, reactivate_existing: true, send_welcome_email: false, utm_source: 'figurequick-checkout', utm_medium: 'stripe' }),
  });
  if (res.status === 409) return true;
  if (!res.ok) {
    const body = await res.text().catch(() => '');
    throw new Error('Beehiiv sync failed: HTTP ' + res.status + ' ' + String(body).slice(0, 200));
  }
  return true;
}

// Sync one buyer to Brevo Contacts + Beehiiv. Best effort by design: a sync
// failure is logged (and Jacob alerted once) but never fails the checkout —
// the delivery email above it is what the customer is waiting on.
async function syncBuyerContacts(session, product, deps) {
  const stores = deps.stores;
  const mailer = deps.mailer;
  const env = deps.env || {};
  const fetchImpl = deps.fetchImpl;
  const email = (session.customer_details && session.customer_details.email) || session.customer_email || null;
  if (!email) return { skipped: 'no-email' };
  const name = (session.collected_information && session.collected_information.individual_name)
    || (session.customer_details && session.customer_details.name) || '';
  const results = { brevo: 'skipped', beehiiv: 'skipped' };
  if (env.BREVO_API_KEY) {
    try {
      await syncBuyerToBrevo({ apiKey: env.BREVO_API_KEY, email, name, fetchImpl });
      results.brevo = 'synced';
    } catch (err) {
      console.error('Brevo contacts sync failed', err);
      results.brevo = 'failed';
      try {
        await alertOnce(stores, mailer, 'brevo-sync-failed', missingCredentialJacobEmail({ service: 'Brevo Contacts', envVar: 'BREVO_API_KEY', detail: 'Buyer sync failed: ' + (err.message || err) + ' The key may lack Contacts permission — check it in Brevo → Settings → API Keys.' }));
      } catch (e2) { console.error('brevo failure alert also failed', e2); }
    }
  } else {
    console.error('Brevo contacts sync skipped: BREVO_API_KEY is not set');
  }
  if (env.BEEHIIV_API_KEY) {
    try {
      await syncBuyerToBeehiiv({ apiKey: env.BEEHIIV_API_KEY, email, fetchImpl });
      results.beehiiv = 'synced';
    } catch (err) {
      console.error('Beehiiv sync failed', err);
      results.beehiiv = 'failed';
      try {
        await alertOnce(stores, mailer, 'beehiiv-sync-failed', missingCredentialJacobEmail({ service: 'Beehiiv', envVar: 'BEEHIIV_API_KEY', detail: 'Subscriber sync failed: ' + (err.message || err) }));
      } catch (e2) { console.error('beehiiv failure alert also failed', e2); }
    }
  } else {
    console.error('Beehiiv sync skipped: BEEHIIV_API_KEY is not set');
    try {
      await alertOnce(stores, mailer, 'beehiiv-key-missing', missingCredentialJacobEmail({ service: 'Beehiiv', envVar: 'BEEHIIV_API_KEY', detail: 'Buyer sync is skipped because BEEHIIV_API_KEY is not set in Netlify. Create the key in Beehiiv → Settings → API, then add it as a Netlify environment variable named BEEHIIV_API_KEY. No redeploy needed once it is set.' }));
    } catch (e2) { console.error('beehiiv missing-key alert also failed', e2); }
    results.beehiiv = 'missing-key';
  }
  return results;
}

// GA4 Measurement Protocol purchase event (P1-5), fired server-side from the
// webhook. The webhook payload carries no GA4 web client_id, so a fresh
// UUID is generated per purchase: the event lands in GA4 as a purchase, but
// it will not join to the buyer's web session. That is the honest limit of
// the server-side route — the client-side thank-you page cannot do better,
// because Stripe's payment-link redirect carries no transaction data the
// page could report (no amount, no product, no session id in the URL).
// Best effort: a missing secret logs + skips, a failed send logs — the
// webhook never fails because of analytics.
async function sendGa4Purchase({ apiSecret, session, product, tierLabel, fetchImpl }) {
  if (!apiSecret) {
    console.error('GA4 purchase skipped: GA4_API_SECRET is not set');
    return { skipped: 'no-secret' };
  }
  const f = fetchImpl || fetch;
  const amount = session.amount_total != null ? session.amount_total / 100 : 0;
  const payload = {
    client_id: crypto.randomUUID(),
    events: [{
      name: 'purchase',
      params: {
        transaction_id: session.id,
        value: amount,
        currency: (session.currency || 'usd').toUpperCase(),
        items: [{ item_id: product, item_name: tierLabel || product, price: amount, quantity: 1 }],
      },
    }],
  };
  const url = 'https://www.google-analytics.com/mp/collect?measurement_id=' + GA4_MEASUREMENT_ID + '&api_secret=' + encodeURIComponent(apiSecret);
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 5000);
    try {
      const res = await f(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload), signal: controller.signal });
      if (!res.ok) {
        console.error('GA4 purchase failed: HTTP ' + res.status);
        return { sent: false, status: res.status };
      }
      return { sent: true };
    } finally {
      clearTimeout(timer);
    }
  } catch (err) {
    console.error('GA4 purchase failed', err);
    return { sent: false, error: err.message || String(err) };
  }
}

// Resubscribe link for a cancellation email, from the license record.
function resubscribeLinkFor(rec) {
  if (!rec) return SITE_URL + '/white-label.html';
  if (rec.kind === 'pro') return RESUBSCRIBE_LINKS.pro;
  // Prefer the stored tier: scope 'all' is shared by Professional and
  // Agency, so scope alone cannot tell them apart.
  const tier = rec.tier || scopeTier(rec.scope);
  if (tier && RESUBSCRIBE_LINKS[tier]) {
    const link = RESUBSCRIBE_LINKS[tier];
    // 'wl-category' is a function of the record: annual -> $290/yr link,
    // monthly -> $29/mo link.
    return typeof link === 'function' ? link(rec) : link;
  }
  return SITE_URL + '/white-label.html';
}

// Failure notices name the tier the customer bought. An annual purchase
// must not be labeled with the monthly price.
function wlTierName(product, amount) {
  if (amount === 9000) return 'White-Label — Legacy Starter (retired)';
  if (amount === 29000) return 'White-Label — Professional (' + annualPrice(CONFIG.whitelabel_professional_monthly.price) + ')';
  if (amount === 79000) return 'White-Label — Agency (' + CONFIG.agency_annual.price + ')';
  return PRODUCT_TIER_NAMES[product] || product;
}

// ---------------------------------------------------------------------------
// Plan switches (customer.subscription.updated)
// ---------------------------------------------------------------------------
// The Customer Portal lets a subscriber switch white-label tiers. Stripe
// fires customer.subscription.updated for that — and for many other
// subscription changes (cancel-at-period-end toggles, metadata edits), so
// the handler only acts when the price actually changed. The key string
// NEVER changes on a switch: the customer's existing embeds keep working;
// only the scope stored against the key is updated, and the customer is
// emailed the new scope + snippet. Switching to Professional or Agency
// always re-scopes to 'all' (unlimited) automatically. The only switch
// that cannot be scoped automatically is a downgrade TO Starter — we never
// learned which single calculator they want — so the old scope stays active
// and Jacob is asked to pick; the admin endpoint's `rescope` action applies
// the choice.
// Monthly (900/2900/7900) and annual (9000/29000/79000 = 10x monthly, 2 months
// free) prices map to the same tiers — the billing period is not a tier.
// Portal switches between monthly and annual therefore resolve to the same
// tier, and only a tier change re-scopes the key. Note: Professional and
// Agency both issue scope 'all' (unlimited calculators); only Starter is
// scoped to a single calculator. The internal product ids (wl-single /
// wl-category / wl-all) are unchanged — only the scope they issue changed.
const WL_TIER_BY_AMOUNT = { 900: 'wl-single', 9000: 'wl-single', 2900: 'wl-category', 29000: 'wl-category', 7900: 'wl-all', 79000: 'wl-all' };
const WL_TIER_DISPLAY = {
  'wl-single': 'Legacy Starter (retired)',
  'wl-category': 'Professional (' + CONFIG.whitelabel_professional_monthly.price + ')',
  'wl-all': 'Agency (' + CONFIG.whitelabel_agency_monthly.price + ')',
};
const WL_TIER_ANNUAL_DISPLAY = {
  'wl-single': 'Legacy Starter (retired)',
  'wl-category': 'Professional (' + annualPrice(CONFIG.whitelabel_professional_monthly.price) + ')',
  'wl-all': 'Agency (' + CONFIG.agency_annual.price + ')',
};
// Tier names in switch emails must show the billing period the customer is
// actually on: an annual Single is priced yearly, not monthly.
function tierDisplay(tier, interval) {
  if (interval === 'year') return WL_TIER_ANNUAL_DISPLAY[tier] || WL_TIER_DISPLAY[tier];
  return WL_TIER_DISPLAY[tier];
}
function previousPriceInterval(prev) {
  if (!prev || !prev.items || !Array.isArray(prev.items.data) || !prev.items.data.length) return null;
  const price = prev.items.data[0].price;
  return price && price.recurring ? price.recurring.interval || null : null;
}
const NON_WL_PLAN_BY_AMOUNT = { 9900: 'Sponsorship — Single Category (' + CONFIG.advertise_category.price + ')', 29900: 'Sponsorship — Sitewide (' + CONFIG.advertise_sitewide.price + ')' };

function subscriptionPrice(sub) {
  const items = sub && sub.items && Array.isArray(sub.items.data) ? sub.items.data : [];
  const price = items.length ? items[0].price : null;
  if (!price || price.unit_amount == null) return null;
  return price;
}
function identifySubscriptionProduct(sub) {
  const price = subscriptionPrice(sub);
  if (!price) return null;
  // Monthly and annual prices are both white-label tiers; only the billing
  // period differs. Any other interval (e.g. weekly) is not a plan we sell.
  if (price.recurring && price.recurring.interval && price.recurring.interval !== 'month' && price.recurring.interval !== 'year') return null;
  return WL_TIER_BY_AMOUNT[price.unit_amount] || null;
}
function tierFromPreviousAttributes(prev) {
  if (!prev || !prev.items || !Array.isArray(prev.items.data) || !prev.items.data.length) return null;
  const price = prev.items.data[0].price;
  if (!price || price.unit_amount == null) return null;
  return WL_TIER_BY_AMOUNT[price.unit_amount] || null;
}
function scopeTier(scope) {
  if (!scope) return null;
  if (scope.type === 'calculator') return 'wl-single';
  if (scope.type === 'category') return 'wl-category';
  if (scope.type === 'all') return 'wl-all';
  return null;
}
function resolveNewScope(record, newTier) {
  const old = record.scope || {};
  // Professional (wl-category) and Agency (wl-all) are both unlimited, so a
  // switch to either tier re-scopes the key to 'all' with no choice needed.
  // Only a switch DOWN to Starter (wl-single) needs the customer to pick
  // which single calculator. A legacy category-scoped key switching to Agency
  // just widens to 'all'.
  if (newTier === 'wl-all' || newTier === 'wl-category') return { scope: { type: 'all' } };
  if (newTier === 'wl-single') {
    if (old.type === 'category') {
      const slug = representativeCalculator(old.value);
      const calc = catalog.calculators.find((x) => x.slug === slug);
      return { scope: { type: 'calculator', value: slug }, calculatorTitle: calc ? calc.title : undefined };
    }
    if (old.type === 'calculator') return { scope: { type: 'calculator', value: old.value }, calculatorTitle: record.calculatorTitle };
    return { needsChoice: true };
  }
  return { needsChoice: true };
}

async function handleCheckout(session, deps) {
  const stores = deps.stores;
  const mailer = deps.mailer;
  const email = (session.customer_details && session.customer_details.email) || session.customer_email || null;
  const name = (session.collected_information && session.collected_information.individual_name)
    || (session.customer_details && session.customer_details.name) || '';
  const businessName = (session.collected_information && session.collected_information.business_name) || '';
  const fields = parseCustomFields(session);
  const identified = identifyProduct(session, linkMapFromEnv(deps.env || {}));
  const payRef = session.subscription || session.payment_intent || session.id;
  const orderRef = session.id;

  if (!email) {
    const notice = failureNoticeEmail({ orderRef, email: '(no email on the checkout session)', product: identified.product || 'unknown', codeOrKey: null, error: 'Checkout session has no customer email — cannot deliver the purchase.' });
    await mailer.send({ to: CONTACT_EMAIL, subject: notice.subject, html: notice.html, text: notice.text, tags: ['figurequick', 'failure'] });
    return { received: true, noEmail: true };
  }
  // P1-4: every buyer joins Brevo Contacts + Beehiiv. Best effort — a sync
  // failure is logged (Jacob alerted once) and never blocks delivery.
  await syncBuyerContacts(session, identified.product, { stores, mailer, env: deps.env || {}, fetchImpl: deps.fetchImpl });
  if (!identified.product) {
    const notice = failureNoticeEmail({ orderRef, email, product: 'unknown (payment_link=' + (session.payment_link || 'none') + ', amount=' + session.amount_total + ')', codeOrKey: null, error: 'Product could not be identified from the payment link or custom fields — manual fulfillment needed.' });
    await mailer.send({ to: CONTACT_EMAIL, subject: notice.subject, html: notice.html, text: notice.text, tags: ['figurequick', 'failure'] });
    return { received: true, unknownProduct: true };
  }

  const product = identified.product;
  const tierName = wlTierName(product, session.amount_total);
  const failCtx = { orderRef, email, product: tierName };

  if (product === 'pro') {
    // A $0 checkout means nothing was paid today — a free trial starting
    // (or a 100% discount). Issue a 30-day trial code, not a permanent one:
    // validate-code enforces the expiry, and the trial email points the
    // customer at the $4.99/mo link to keep it. The live Pro link has no
    // trial today (verified in the Stripe Dashboard 2026-11-25), so this is
    // defence in depth — it closes the hole if a trial is ever added to
    // the link or a free Pro checkout is ever offered.
    const isTrialCheckout = session.amount_total === 0;
    const existing = await findByPayRef(stores, payRef);
    let code;
    let isTrial = false;
    let trialExpiresAt = null;
    if (existing && existing.kind === 'pro') {
      code = existing.key;
      const existingRec = await stores.licenses.get(proRecordKey(code), { type: 'json' });
      isTrial = !!(existingRec && existingRec.trial);
      trialExpiresAt = existingRec ? existingRec.expiresAt || null : null;
    } else {
      code = generateProCode();
      const record = {
        kind: 'pro', code, email, name, status: 'active',
        paymentRef: payRef, sessionId: session.id, createdAt: new Date().toISOString(),
      };
      if (isTrialCheckout) {
        record.trial = true;
        trialExpiresAt = proTrialExpiryDate();
        record.expiresAt = trialExpiresAt;
        isTrial = true;
      }
      await stores.licenses.setJSON(proRecordKey(code), record);
      await rememberPayRef(stores, payRef, { kind: 'pro', key: code });
      // Also map the payment intent -> code. A refund/chargeback arrives as
      // charge.refunded / charge.dispute.created carrying the payment intent
      // (P0-1); without this mapping a refunded Pro purchase could not be
      // found. For one-time Pro checkouts payRef already IS the payment
      // intent, so this is a no-op there.
      if (session.payment_intent && session.payment_intent !== payRef) {
        await rememberPayRef(stores, session.payment_intent, { kind: 'pro', key: code });
      }
    }
    const msg = isTrial ? proTrialCodeEmail({ code, name, expiresAt: trialExpiresAt }) : proCodeEmail({ code, name });
    await sendOrNotify(mailer, { to: email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'pro'] }, { ...failCtx, codeOrKey: code });
    const jac = proJacobEmail({ name, email, code, sessionId: session.id, subscriptionId: session.subscription || null, trial: isTrial });
    // Isolated: the customer already has their code — a Jacob-side failure
    // must never throw (Stripe would retry and re-send the code email).
    try {
      await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'pro'] });
    } catch (jacErr) { console.error('pro Jacob notification failed (customer already emailed)', jacErr); }
    return { received: true, product, codeIssued: !existing, trial: isTrial };
  }

  if (product === 'wl-single' || product === 'wl-category' || product === 'wl-all') {
    const existing = await findByPayRef(stores, payRef);
    if (existing && existing.kind === 'wl') {
      const rec = await stores.licenses.get(wlRecordKey(existing.key), { type: 'json' });
      if (rec) {
        const msg = wlKeyEmail({ key: rec.key, scope: rec.scope, domain: rec.domain, calculatorTitle: rec.calculatorTitle, calculatorSlug: rec.scope.value && rec.scope.type === 'calculator' ? rec.scope.value : undefined, categoryName: rec.categoryName, categoryPage: rec.scope.type === 'category' ? rec.scope.value : undefined });
        await sendOrNotify(mailer, { to: email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'white-label'] }, { ...failCtx, codeOrKey: rec.key });
        return { received: true, product, keyReused: true };
      }
    }
    if (existing && existing.kind === 'pending') {
      // Already escalated on a previous attempt — re-attempt the two emails.
      const pend = await stores.licenses.get(pendingKey(session.id), { type: 'json' });
      if (pend) {
        const tier = product === 'wl-single' ? 'Starter' : 'Professional';
        const esc = escalationEmail({ tier, name, email, domain: fields.domain, typedText: pend.typedText, suggestions: pend.suggestions, sessionId: session.id, amount: session.amount_total });
        await mailer.send({ to: CONTACT_EMAIL, subject: esc.subject, html: esc.html, text: esc.text, tags: ['figurequick', 'escalation'] });
        const pendMsg = wlPendingEmail({ typedText: pend.typedText, tier });
        await mailer.send({ to: email, subject: pendMsg.subject, html: pendMsg.html, text: pendMsg.text, tags: ['figurequick', 'white-label'] });
        return { received: true, product, pending: true };
      }
    }

    let scope;
    let calculatorTitle;
    let calculatorSlug;
    let categoryName;
    let categoryPage;
    if (product === 'wl-all' || product === 'wl-category') {
      // Agency and Professional are both unlimited: the key works on every
      // calculator. No category matching and no pending — even if the
      // checkout still carries a category field, it is ignored.
      scope = { type: 'all' };
    } else if (product === 'wl-single') {
      const m = matchCalculator(fields.calculatorText);
      if (!m.confident) {
        return escalatePending(stores, mailer, { session, email, name, fields, tier: 'Starter', typedText: fields.calculatorText, suggestions: m.suggestions, payRef });
      }
      scope = { type: 'calculator', value: m.match.slug };
      calculatorTitle = m.match.title;
      calculatorSlug = m.match.slug;
    }

    const key = generateWhiteLabelKey();
    const record = {
      kind: 'wl', key, scope, tier: product, domain: fields.domain || null, email, name,
      status: 'active', paymentRef: payRef, sessionId: session.id,
      subscriptionId: session.subscription || null, createdAt: new Date().toISOString(),
    };
    // Billing interval from the amount (annual = 10x monthly): the
    // Professional resubscribe link depends on it (annual -> $290/yr link,
    // monthly -> $29/mo link). Tier is stored so scope-'all' records can
    // still be told apart (Professional vs Agency).
    if (session.amount_total === 29000 || session.amount_total === 79000 || session.amount_total === 9000) record.interval = 'year';
    else if (session.amount_total === 2900 || session.amount_total === 7900 || session.amount_total === 900) record.interval = 'month';
    if (calculatorTitle) record.calculatorTitle = calculatorTitle;
    if (categoryName) record.categoryName = categoryName;
    await stores.licenses.setJSON(wlRecordKey(key), record);
    await rememberPayRef(stores, payRef, { kind: 'wl', key });
    // Also map the payment intent -> key (P0-1): a refund/chargeback arrives
    // as charge.refunded / charge.dispute.created carrying the payment
    // intent. For subscriptions payRef is the subscription id, so without
    // this mapping a refunded first payment could not be found.
    if (session.payment_intent && session.payment_intent !== payRef) {
      await rememberPayRef(stores, session.payment_intent, { kind: 'wl', key });
    }
    const msg = wlKeyEmail({ key, scope, domain: fields.domain, calculatorTitle, calculatorSlug, categoryName, categoryPage });
    await sendOrNotify(mailer, { to: email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'white-label'] }, { ...failCtx, codeOrKey: key });
    const jac = wlJacobEmail({ product, name, email, domain: fields.domain, key, scope, calculatorTitle, categoryName, amount: session.amount_total, subscriptionId: session.subscription || null, sessionId: session.id });
    // Isolated: the customer already has their key — a Jacob-side failure
    // must never throw (Stripe would retry and re-send the key email).
    try {
      await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'white-label'] });
    } catch (jacErr) { console.error('white-label Jacob notification failed (customer already emailed)', jacErr); }
    return { received: true, product, keyIssued: true };
  }

  // Sponsorships (single, site-wide, or tier-unclear): no code to deliver.
  const tier = product === 'sponsor-single' ? 'Single Category ($99/month)'
    : product === 'sponsor-sitewide' ? 'Sitewide ($299/month)' : 'Sponsorship (tier unclear — check amount)';
  const jac = sponsorJacobEmail({ tier, name, businessName, email, websiteUrl: fields.websiteUrl, amount: session.amount_total, subscriptionId: session.subscription || null, sessionId: session.id });
  // Mirror image of the Pro/WL fix: the Jacob notification runs BEFORE
  // customer delivery here, so a failure would otherwise throw before the
  // customer is ever emailed. Isolate it the same way.
  try {
    await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'sponsorship'] });
  } catch (jacErr) { console.error('sponsor Jacob notification failed', jacErr); }
  const cust = sponsorCustomerEmail({ tier, businessName });
  await sendOrNotify(mailer, { to: email, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'sponsorship'] }, { ...failCtx, codeOrKey: null });
  return { received: true, product };
}

async function escalatePending(stores, mailer, { session, email, name, fields, tier, typedText, suggestions, payRef }) {
  await stores.licenses.setJSON(pendingKey(session.id), {
    kind: 'pending', tier, email, name, domain: fields.domain || null,
    typedText, suggestions: (suggestions || []).map((s) => ({ title: s.title || s.name, slug: s.slug || s.page, score: s.score })),
    paymentRef: payRef, sessionId: session.id, createdAt: new Date().toISOString(),
  });
  await rememberPayRef(stores, payRef, { kind: 'pending', key: session.id });
  const esc = escalationEmail({ tier, name, email, domain: fields.domain, typedText, suggestions, sessionId: session.id, amount: session.amount_total });
  await mailer.send({ to: CONTACT_EMAIL, subject: esc.subject, html: esc.html, text: esc.text, tags: ['figurequick', 'escalation'] });
  const pendMsg = wlPendingEmail({ typedText, tier });
  await mailer.send({ to: email, subject: pendMsg.subject, html: pendMsg.html, text: pendMsg.text, tags: ['figurequick', 'white-label'] });
  return { received: true, product: tier === 'Starter' ? 'wl-single' : 'wl-category', pending: true };
}

async function handleSubscriptionDeleted(sub, deps) {
  const stores = deps.stores;
  const mailer = deps.mailer;
  const subId = sub.id;
  const email = (sub.customer_details && sub.customer_details.email) || sub.customer_email || null;
  const mapping = await findByPayRef(stores, subId);
  let product = 'subscription';
  let customerRec = null;
  // Revoked is true ONLY when an active license record was actually
  // revoked below — not merely because a pay-ref mapping exists. (The
  // mapping itself carries no status; the license record's status is the
  // authoritative check.)
  let revoked = false;
  if (mapping && mapping.kind === 'wl') {
    const rec = await stores.licenses.get(wlRecordKey(mapping.key), { type: 'json' });
    if (rec && rec.status === 'active') {
      customerRec = rec;
      revoked = true;
      rec.status = 'revoked';
      rec.revokedAt = new Date().toISOString();
      await stores.licenses.setJSON(wlRecordKey(mapping.key), rec);
      // Prefer the subscription's price for the tier label (scope 'all' is
      // shared by Professional and Agency); fall back to the scope for
      // subscriptions without a price.
      const delPrice = subscriptionPrice(sub);
      const delTier = delPrice ? WL_TIER_BY_AMOUNT[delPrice.unit_amount] : null;
      if (delTier) {
        product = 'White-Label — ' + tierDisplay(delTier, delPrice.recurring && delPrice.recurring.interval);
      } else if (rec.tier === 'wl-category') {
        // Scope 'all' is shared by Professional and Agency, so the stored
        // tier — not the scope — decides the label.
        product = 'White-Label — Professional';
      } else if (rec.tier === 'wl-all') {
        product = 'White-Label — Agency';
      } else {
        product = rec.scope && rec.scope.type === 'all' ? 'White-Label — Agency'
          : rec.scope && rec.scope.type === 'category' ? 'White-Label — Professional (' + (rec.categoryName || rec.scope.value) + ')'
          : 'White-Label — Legacy Starter (retired) (' + (rec.calculatorTitle || (rec.scope && rec.scope.value)) + ')';
      }
    }
  } else if (mapping && mapping.kind === 'pro') {
    const rec = await stores.licenses.get(proRecordKey(mapping.key), { type: 'json' });
    if (rec && rec.status === 'active') {
      customerRec = rec;
      revoked = true;
      rec.status = 'revoked';
      rec.revokedAt = new Date().toISOString();
      await stores.licenses.setJSON(proRecordKey(mapping.key), rec);
      product = 'FigureQuick Pro';
    }
  }
  const msg = cancelledEmail({ email: email || '(unknown email)', product, subscriptionId: subId });
  await mailer.send({ to: CONTACT_EMAIL, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'cancellation'] });
  // P1-3: the customer hears about the cancellation too — today only Jacob
  // did. The license record is the reliable email source (the subscription
  // object itself rarely carries one). A sponsorship has no license record,
  // so there is no customer email address to send to — Jacob's email above
  // is the only notice for those.
  let customerEmailed = false;
  if (customerRec && customerRec.email) {
    const cust = cancelledCustomerEmail({
      email: customerRec.email, name: customerRec.name || '', productLabel: product,
      codeOrKey: licenseCodeOrKey(customerRec), kind: customerRec.kind,
      endedAt: sub.ended_at || sub.canceled_at || null,
      resubscribeLink: resubscribeLinkFor(customerRec),
    });
    await sendOrNotify(mailer, { to: customerRec.email, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'cancellation'] }, { orderRef: subId, email: customerRec.email, product, codeOrKey: licenseCodeOrKey(customerRec) });
    customerEmailed = true;
  }
  return { received: true, revoked, customerEmailed };
}

async function handlePaymentFailed(invoice, deps) {
  const mailer = deps.mailer;
  const email = invoice.customer_email || (invoice.customer_details && invoice.customer_details.email) || null;
  const msg = paymentFailedEmail({ email: email || '(unknown email)', amountDue: invoice.amount_due, subscriptionId: invoice.subscription || null, invoiceId: invoice.id });
  await mailer.send({ to: CONTACT_EMAIL, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'payment-failed'] });
  // P0-3: Stripe does NOT email the customer about failed payments (all
  // customer failed-payment emails are off in the Dashboard, verified
  // 2026-11-25), so FigureQuick is the only one telling them. Without this
  // email the customer never learns their card failed until the subscription
  // is cancelled after retries are exhausted.
  if (email) {
    const cust = paymentFailedCustomerEmail({ email, amountDue: invoice.amount_due, subscriptionId: invoice.subscription || null, invoiceId: invoice.id });
    await sendOrNotify(mailer, { to: email, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'payment-failed'] }, { orderRef: invoice.id, email, product: 'subscription' });
  }
  return { received: true, customerEmailed: !!email };
}

// ---------------------------------------------------------------------------
// License lookup / revocation helpers (P0-1 refunds & disputes, P0-3
// suspension). A payRef mapping is { kind: 'wl' | 'pro', key }, where key
// is the white-label key or the Pro code.
// ---------------------------------------------------------------------------
async function licenseRecordForMapping(stores, mapping) {
  if (!mapping) return null;
  if (mapping.kind === 'wl') return stores.licenses.get(wlRecordKey(mapping.key), { type: 'json' });
  if (mapping.kind === 'pro') return stores.licenses.get(proRecordKey(mapping.key), { type: 'json' });
  return null;
}
function licenseStoreKey(rec) {
  return rec.kind === 'wl' ? wlRecordKey(rec.key) : proRecordKey(rec.code);
}
function licenseCodeOrKey(rec) {
  return rec ? (rec.key || rec.code || null) : null;
}
// Human-readable product label for Jacob emails (mirrors the tier labels
// used by handleSubscriptionDeleted).
function licenseLabel(rec) {
  if (!rec) return 'subscription';
  if (rec.kind === 'pro') return 'FigureQuick Pro';
  return 'White-Label — ' + scopeDesc(rec.scope, rec);
}
// Revoke a license record (active or suspended). Returns { rec, revoked } —
// rec is null when no record exists, revoked is false when it was already
// revoked. A suspended record IS revoked here: after a refund the license
// must not come back to life if a payment later succeeds.
async function revokeLicenseRecord(stores, mapping, reason) {
  const rec = await licenseRecordForMapping(stores, mapping);
  if (!rec) return { rec: null, revoked: false };
  if (rec.status === 'revoked') return { rec, revoked: false };
  rec.status = 'revoked';
  rec.revokedAt = new Date().toISOString();
  if (reason) rec.revokedReason = reason;
  await stores.licenses.setJSON(licenseStoreKey(rec), rec);
  return { rec, revoked: true };
}
function stripeIdField(v) {
  if (typeof v === 'string') return v;
  if (v && typeof v.id === 'string') return v.id;
  return null;
}

// P0-1: a charge was refunded. The webhook has no Stripe API key, so the
// license is found only via the payment intent (mapped at checkout time by
// handleCheckout). A full refund revokes the license; a partial refund
// deliberately does not — Jacob decides. A refund that matches nothing is
// escalated to Jacob instead of being silently ignored: the most likely
// case is a renewal charge, whose payment intent was never stored.
async function handleChargeRefunded(charge, deps) {
  const stores = deps.stores;
  const mailer = deps.mailer;
  const amount = charge.amount || 0;
  const refunded = charge.amount_refunded || 0;
  const isFull = amount > 0 && refunded >= amount;
  const email = (charge.billing_details && charge.billing_details.email) || null;
  const paymentIntentId = stripeIdField(charge.payment_intent);
  const invoiceId = stripeIdField(charge.invoice);
  const mapping = paymentIntentId ? await findByPayRef(stores, paymentIntentId) : null;
  if (!isFull) {
    const rec = await licenseRecordForMapping(stores, mapping);
    const jac = refundJacobEmail({ email: email || (rec && rec.email) || '(unknown email)', product: licenseLabel(rec), codeOrKey: mapping ? mapping.key : null, chargeId: charge.id, paymentIntentId, invoiceId, amount, amountRefunded: refunded, subscriptionId: rec ? (rec.subscriptionId || null) : null, outcome: 'partial' });
    await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'refund'] });
    return { received: true, partial: true, revoked: false };
  }
  if (!mapping) {
    const jac = refundJacobEmail({ email: email || '(unknown email)', product: 'unknown product', codeOrKey: null, chargeId: charge.id, paymentIntentId, invoiceId, amount, amountRefunded: refunded, subscriptionId: null, outcome: 'unmapped' });
    await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'refund'] });
    return { received: true, unmapped: true, revoked: false };
  }
  const { rec, revoked } = await revokeLicenseRecord(stores, mapping, 'refunded');
  const jac = refundJacobEmail({ email: (rec && rec.email) || email || '(unknown email)', product: licenseLabel(rec), codeOrKey: licenseCodeOrKey(rec) || mapping.key, chargeId: charge.id, paymentIntentId, invoiceId, amount, amountRefunded: refunded, subscriptionId: rec ? (rec.subscriptionId || null) : null, outcome: revoked ? 'revoked' : 'already-revoked' });
  await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'refund'] });
  // Customer-facing revocation notice, only when the license was actually
  // revoked. Isolated try/catch — a failure here must never 500 the
  // webhook and retry the Jacob email above.
  if (revoked && rec && rec.email) {
    try {
      const cust = accessRevokedCustomerEmail({ email: rec.email, name: rec.name || '', codeOrKey: licenseCodeOrKey(rec), kind: rec.kind });
      await mailer.send({ to: rec.email, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'refund'] });
    } catch (custErr) { console.error('revocation notice failed for ' + rec.email, custErr); }
  }
  return { received: true, revoked };
}

// P0-1: a charge was disputed (chargeback). Revoke the license immediately
// — a disputed payment must not keep working while the dispute is open.
// The payment intent is the only link to the license; a dispute without
// one is escalated to Jacob instead of being ignored.
async function handleChargeDispute(dispute, deps) {
  const stores = deps.stores;
  const mailer = deps.mailer;
  const paymentIntentId = stripeIdField(dispute.payment_intent);
  const chargeId = stripeIdField(dispute.charge);
  const mapping = paymentIntentId ? await findByPayRef(stores, paymentIntentId) : null;
  let rec = null;
  let revoked = false;
  if (mapping) {
    const r = await revokeLicenseRecord(stores, mapping, 'dispute');
    rec = r.rec;
    revoked = r.revoked;
  }
  const jac = disputeJacobEmail({ email: (rec && rec.email) || '(unknown email)', product: licenseLabel(rec), codeOrKey: licenseCodeOrKey(rec) || (mapping ? mapping.key : null), disputeId: dispute.id, chargeId, paymentIntentId, amount: dispute.amount, reason: dispute.reason, status: dispute.status, subscriptionId: rec ? (rec.subscriptionId || null) : null, revoked });
  await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'dispute'] });
  // Customer-facing revocation notice, only when the license was actually
  // revoked. Isolated try/catch — a failure here must never 500 the
  // webhook and retry the Jacob email above.
  if (revoked && rec && rec.email) {
    try {
      const cust = accessRevokedCustomerEmail({ email: rec.email, name: rec.name || '', codeOrKey: licenseCodeOrKey(rec), kind: rec.kind });
      await mailer.send({ to: rec.email, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'refund'] });
    } catch (custErr) { console.error('revocation notice failed for ' + rec.email, custErr); }
  }
  return { received: true, revoked, unmapped: !mapping };
}

async function handleSubscriptionUpdated(sub, previousAttributes, deps, eventId) {
  const stores = deps.stores;
  const mailer = deps.mailer;
  const subId = sub.id;
  const mapping = await findByPayRef(stores, subId);
  const newTier = identifySubscriptionProduct(sub);
  const price = subscriptionPrice(sub);
  const newInterval = price && price.recurring ? price.recurring.interval || null : null;
  const newTierName = newTier ? tierDisplay(newTier, newInterval) : null;
  const email = (sub.customer_details && sub.customer_details.email) || sub.customer_email || null;

  // P0-3: payment-status transitions suspend / restore the license. Stripe
  // leaves a subscription past_due when a payment fails (Smart Retries: up
  // to 8 retries within 2 weeks, then cancel — verified in the Dashboard
  // 2026-11-25) and fires customer.subscription.updated for the status
  // change. A past_due / unpaid / incomplete_expired subscription must not
  // keep a working key/code, so suspend it: validate-key and validate-code
  // only accept status 'active', so 'suspended' already fails validation.
  // When the subscription is active again, restore it and email the
  // customer. This runs before the price-change logic below and covers Pro
  // as well as white-label — the price logic only handles white-label
  // switches. A missing status (older test fixtures) means no transition.
  if (mapping && (mapping.kind === 'wl' || mapping.kind === 'pro')) {
    const statusRec = await licenseRecordForMapping(stores, mapping);
    if (statusRec) {
      const subStatus = sub.status || null;
      if ((subStatus === 'past_due' || subStatus === 'unpaid' || subStatus === 'incomplete_expired') && statusRec.status === 'active') {
        statusRec.status = 'suspended';
        statusRec.suspendedAt = new Date().toISOString();
        statusRec.suspendedReason = subStatus;
        await stores.licenses.setJSON(licenseStoreKey(statusRec), statusRec);
        const jac = suspensionJacobEmail({ email: statusRec.email || email || '(unknown email)', product: licenseLabel(statusRec), codeOrKey: licenseCodeOrKey(statusRec), subscriptionId: subId, status: subStatus, action: 'suspended' });
        await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'suspension'] });
        return { received: true, suspended: true, status: subStatus };
      }
      if (subStatus === 'active' && statusRec.status === 'suspended') {
        statusRec.status = 'active';
        delete statusRec.suspendedAt;
        delete statusRec.suspendedReason;
        statusRec.reactivatedAt = new Date().toISOString();
        await stores.licenses.setJSON(licenseStoreKey(statusRec), statusRec);
        const customerEmail = statusRec.email || email;
        if (customerEmail) {
          const cust = accessRestoredCustomerEmail({ email: customerEmail, name: statusRec.name || '', codeOrKey: licenseCodeOrKey(statusRec), kind: statusRec.kind });
          await sendOrNotify(mailer, { to: customerEmail, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'suspension'] }, { orderRef: subId, email: customerEmail, product: licenseLabel(statusRec), codeOrKey: licenseCodeOrKey(statusRec) });
        }
        const jac = suspensionJacobEmail({ email: customerEmail || '(unknown email)', product: licenseLabel(statusRec), codeOrKey: licenseCodeOrKey(statusRec), subscriptionId: subId, status: subStatus, action: 'restored' });
        await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'suspension'] });
        // Return here rather than falling through to the price logic: a
        // tier switch in the same event arrives as its own updated event
        // and is handled then, and the caller must see reactivated:true.
        return { received: true, reactivated: true };
      }
    }
  }

  // P1-3: the customer SCHEDULED a cancellation (cancel at period end).
  // Access continues until the current period ends — say so, and when.
  // Only fires on the transition: previous_attributes shows it was off
  // before this event, so a later unrelated update does not re-email.
  if (mapping && (mapping.kind === 'wl' || mapping.kind === 'pro') && sub.cancel_at_period_end === true && (!previousAttributes || previousAttributes.cancel_at_period_end !== true)) {
    const cancelRec = await licenseRecordForMapping(stores, mapping);
    if (cancelRec && cancelRec.status === 'active') {
      const customerEmail = cancelRec.email || email;
      const periodEnd = sub.current_period_end || null;
      if (customerEmail) {
        const cust = cancelScheduledCustomerEmail({
          email: customerEmail, name: cancelRec.name || '', productLabel: licenseLabel(cancelRec),
          codeOrKey: licenseCodeOrKey(cancelRec), kind: cancelRec.kind,
          periodEnd, resubscribeLink: resubscribeLinkFor(cancelRec),
        });
        await sendOrNotify(mailer, { to: customerEmail, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'cancellation'] }, { orderRef: subId, email: customerEmail, product: licenseLabel(cancelRec), codeOrKey: licenseCodeOrKey(cancelRec) });
      }
      const jac = cancelledEmail({ email: customerEmail || '(unknown email)', product: licenseLabel(cancelRec) + ' (cancellation scheduled — access until period end)', subscriptionId: subId });
      await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'cancellation'] });
      return { received: true, cancelScheduled: true };
    }
  }

  if (!mapping || mapping.kind !== 'wl') {
    if (newTier) {
      // Switched INTO a white-label tier from something else (e.g. a
      // sponsorship) — no key exists yet and the portal carries no
      // calculator/category choice, so this needs a human.
      const esc = wlSwitchEscalationEmail({ email: email || '(unknown email)', name: '', domain: null, key: '(no key yet)', oldTierName: 'non-white-label plan', newTierName: newTierName, subscriptionId: subId });
      await mailer.send({ to: CONTACT_EMAIL, subject: esc.subject, html: esc.html, text: esc.text, tags: ['figurequick', 'escalation'] });
      return { received: true, noLicense: true, needsChoice: true };
    }
    return { received: true, noLicense: true };
  }
  const rec = await stores.licenses.get(wlRecordKey(mapping.key), { type: 'json' });
  if (!rec || rec.kind !== 'wl') return { received: true, noLicense: true };
  // No current price (e.g. paused/empty subscription) — nothing to compare.
  if (!price) return { received: true, noChange: true };
  const customerEmail = rec.email || email;
  const oldTier = scopeTier(rec.scope);
  const oldTierName = tierDisplay(oldTier, previousPriceInterval(previousAttributes));
  const prevTier = tierFromPreviousAttributes(previousAttributes || {});

  // No price change (cancel-at-period-end toggle, metadata edit, etc.).
  if (prevTier && prevTier === newTier) return { received: true, noChange: true };
  if (newTier === oldTier) return { received: true, noChange: true };

  // Switched AWAY from white-label (e.g. to a sponsorship).
  if (!newTier) {
    const newPlanName = NON_WL_PLAN_BY_AMOUNT[price.unit_amount] || ('a non-white-label plan ($' + (price.unit_amount / 100).toFixed(2) + (price.recurring && price.recurring.interval === 'year' ? '/year' : '/month') + ')');
    if (rec.status === 'active') {
      rec.status = 'revoked';
      rec.revokedAt = new Date().toISOString();
      rec.switchedTo = newPlanName;
      await stores.licenses.setJSON(wlRecordKey(mapping.key), rec);
    }
    const jac = cancelledEmail({ email: customerEmail || '(unknown email)', product: 'White-Label — ' + (oldTierName || oldTier) + ' (customer switched to ' + newPlanName + ', key revoked)', subscriptionId: subId });
    await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'cancellation'] });
    if (customerEmail) {
      const cust = wlSwitchRevokeCustomerEmail({ oldTierName: oldTierName || oldTier, newPlanName });
      await sendOrNotify(mailer, { to: customerEmail, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'white-label'] }, { orderRef: subId, email: customerEmail, product: 'White-Label — ' + (oldTierName || oldTier), codeOrKey: mapping.key });
    }
    return { received: true, revoked: true, switchedTo: newPlanName };
  }

  // Switched between white-label tiers.
  const resolved = resolveNewScope(rec, newTier);
  const oldScopeDesc = scopeDesc(rec.scope, rec);
  if (resolved.needsChoice) {
    rec.status = 'active';
    delete rec.revokedAt;
    rec.pendingSwitch = { newTier, at: new Date().toISOString(), eventId: eventId || null };
    await stores.licenses.setJSON(wlRecordKey(mapping.key), rec);
    const esc = wlSwitchEscalationEmail({ email: customerEmail || '(unknown email)', name: rec.name || '', domain: rec.domain, key: rec.key, oldTierName: oldTierName || oldTier, newTierName: newTierName, subscriptionId: subId });
    await mailer.send({ to: CONTACT_EMAIL, subject: esc.subject, html: esc.html, text: esc.text, tags: ['figurequick', 'escalation'] });
    if (customerEmail) {
      const pend = wlSwitchPendingEmail({ key: rec.key, newTierName: newTierName });
      await mailer.send({ to: customerEmail, subject: pend.subject, html: pend.html, text: pend.text, tags: ['figurequick', 'white-label'] });
    }
    return { received: true, switched: true, needsChoice: true };
  }

  const previousScope = rec.scope;
  rec.scope = resolved.scope;
  rec.tier = newTier;
  if (newInterval) rec.interval = newInterval;
  if (resolved.calculatorTitle !== undefined) rec.calculatorTitle = resolved.calculatorTitle; else delete rec.calculatorTitle;
  if (resolved.categoryName !== undefined) rec.categoryName = resolved.categoryName; else delete rec.categoryName;
  rec.previousScope = previousScope;
  rec.switchedAt = new Date().toISOString();
  rec.status = 'active';
  delete rec.revokedAt;
  delete rec.pendingSwitch;
  await stores.licenses.setJSON(wlRecordKey(mapping.key), rec);
  const newScopeDesc = scopeDesc(rec.scope, rec);
  if (customerEmail) {
    const msg = wlSwitchEmail({
      key: rec.key, scope: rec.scope, domain: rec.domain,
      calculatorTitle: rec.calculatorTitle,
      calculatorSlug: rec.scope.type === 'calculator' ? rec.scope.value : undefined,
      categoryName: rec.categoryName,
      categoryPage: rec.scope.type === 'category' ? rec.scope.value : undefined,
      oldTierName: oldTierName || oldTier,
      newTierName: newTierName,
    });
    await sendOrNotify(mailer, { to: customerEmail, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'white-label'] }, { orderRef: subId, email: customerEmail, product: 'White-Label — ' + newTierName, codeOrKey: rec.key });
  }
  const jac = wlSwitchJacobEmail({ email: customerEmail || '(unknown email)', name: rec.name || '', domain: rec.domain, key: rec.key, oldTierName: oldTierName || oldTier, newTierName: newTierName, oldScopeDesc, newScopeDesc, subscriptionId: subId });
  // Isolated (same pattern as checkout): the customer switch email already
  // went out above — a Jacob-side failure must never retry it.
  try {
    await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'white-label'] });
  } catch (jacErr) { console.error('white-label switch Jacob notification failed (customer already emailed)', jacErr); }
  return { received: true, switched: true, from: oldTier, to: newTier };
}

// ---------------------------------------------------------------------------
// P1-1: renewal emails (invoice.upcoming / invoice.paid)
// ---------------------------------------------------------------------------
// Product label for an invoice, from its first line price (mirrors the
// subscription tier map; Pro is the $4.99 price, sponsorships $99/$299).
function invoiceProduct(invoice) {
  const lines = invoice && invoice.lines && Array.isArray(invoice.lines.data) ? invoice.lines.data : [];
  const price = lines.length && lines[0].price ? lines[0].price : null;
  if (!price || price.unit_amount == null) return { product: null, label: 'FigureQuick subscription' };
  const amount = price.unit_amount;
  if (amount === 499) return { product: 'pro', label: 'FigureQuick Pro (' + CONFIG.pro_monthly.price + ')' };
  if (amount === 3900) return { product: 'pro', label: 'FigureQuick Pro (' + CONFIG.pro_annual.price + ')' };
  const tier = WL_TIER_BY_AMOUNT[amount];
  if (tier) return { product: tier, label: wlTierName(tier, amount) };
  if (amount === 9900) return { product: 'sponsor-single', label: 'Sponsorship — Single Category (' + CONFIG.advertise_category.price + ')' };
  if (amount === 29900) return { product: 'sponsor-sitewide', label: 'Sponsorship — Sitewide (' + CONFIG.advertise_sitewide.price + ')' };
  return { product: null, label: 'FigureQuick subscription' };
}

// invoice.upcoming fires before the renewal charge. The date and amount
// come from the invoice itself (period_end = when the current period ends
// and the renewal bills) — never assumed. Without this email the $790/yr
// Agency plan would renew after a year of silence with no warning at all.
async function handleInvoiceUpcoming(invoice, deps) {
  const mailer = deps.mailer;
  const email = invoice.customer_email || (invoice.customer_details && invoice.customer_details.email) || null;
  const { product, label } = invoiceProduct(invoice);
  const renewsAt = invoice.period_end || invoice.next_payment_attempt || null;
  const amount = invoice.amount_due;
  const currency = (invoice.currency || 'usd').toUpperCase();
  if (email) {
    const cust = renewalUpcomingCustomerEmail({ email, name: invoice.customer_name || '', productLabel: label, amount, currency, renewsAt, subscriptionId: stripeIdField(invoice.subscription) });
    await sendOrNotify(mailer, { to: email, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'renewal'] }, { orderRef: invoice.id, email, product: label });
  }
  const jac = renewalUpcomingJacobEmail({ email: email || '(unknown email)', productLabel: label, amount, currency, renewsAt, subscriptionId: stripeIdField(invoice.subscription), invoiceId: invoice.id });
  await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'renewal'] });
  return { received: true, reminded: !!email, product };
}

// invoice.paid with billing_reason subscription_cycle = a renewal payment.
// The first payment (subscription_create) is skipped: the checkout handler
// already delivered the key/code and its email. A $0 invoice (e.g. a trial
// converting with nothing due yet) gets no renewal email either.
async function handleInvoicePaid(invoice, deps) {
  const stores = deps.stores;
  const mailer = deps.mailer;
  if (invoice.billing_reason && invoice.billing_reason !== 'subscription_cycle') {
    return { received: true, notRenewal: true, billingReason: invoice.billing_reason };
  }
  const amount = invoice.amount_paid != null ? invoice.amount_paid : invoice.amount_due;
  if (amount === 0) {
    return { received: true, zeroAmount: true };
  }
  // P0-1 follow-up: a renewal charge's payment intent was never stored, so
  // a refund of a renewal could not be found. Map it now — the subscription
  // identifies the license, the invoice carries the payment intent — so a
  // future charge.refunded for this renewal revokes the right license.
  const subId = stripeIdField(invoice.subscription);
  const piId = stripeIdField(invoice.payment_intent);
  let mapping = subId ? await findByPayRef(stores, subId) : null;
  let paymentIntentMapped = false;
  if (mapping && piId) {
    await rememberPayRef(stores, piId, mapping);
    paymentIntentMapped = true;
  }
  // A paid renewal for a Pro trial converts the trial code to a permanent
  // code: once the customer has paid, the trial flag and expiry are
  // cleared so the code keeps working as long as the subscription is active.
  if (mapping && mapping.kind === 'pro') {
    const rec = await licenseRecordForMapping(stores, mapping);
    if (rec && rec.trial) {
      rec.trial = false;
      delete rec.expiresAt;
      await stores.licenses.setJSON(licenseStoreKey(rec), rec);
    }
  }
  const email = invoice.customer_email || (invoice.customer_details && invoice.customer_details.email) || null;
  const { product, label } = invoiceProduct(invoice);
  const currency = (invoice.currency || 'usd').toUpperCase();
  const periodEnd = invoice.period_end || null;
  if (email) {
    const cust = renewalPaidCustomerEmail({ email, name: invoice.customer_name || '', productLabel: label, amount, currency, periodEnd, invoiceUrl: invoice.hosted_invoice_url || null, subscriptionId: subId });
    await sendOrNotify(mailer, { to: email, subject: cust.subject, html: cust.html, text: cust.text, tags: ['figurequick', 'renewal'] }, { orderRef: invoice.id, email, product: label });
  }
  const jac = renewalPaidJacobEmail({ email: email || '(unknown email)', productLabel: label, amount, currency, periodEnd, subscriptionId: subId, invoiceId: invoice.id });
  await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'renewal'] });
  return { received: true, renewed: true, product, paymentIntentMapped };
}

// ---------------------------------------------------------------------------
// P1-2: Pro trial-expiry reminders (daily scheduled scan)
// ---------------------------------------------------------------------------
// Trials due for a reminder: active trial codes whose expiry is within
// TRIAL_REMINDER_DAYS and not yet reminded. Expired trials are skipped
// (nothing to remind about), and the reminderSent flag makes the scan
// idempotent — a second run never re-sends.
async function findTrialsDueForReminder(stores, nowMs) {
  const list = await stores.licenses.list({ prefix: 'pro:' });
  const due = [];
  for (const item of (list.blobs || [])) {
    const rec = await stores.licenses.get(item.key, { type: 'json' });
    if (!rec || rec.kind !== 'pro' || !rec.trial || rec.status !== 'active') continue;
    if (!rec.expiresAt || rec.reminderSent) continue;
    const msLeft = Date.parse(rec.expiresAt) - nowMs;
    if (msLeft > 0 && msLeft <= TRIAL_REMINDER_DAYS * 24 * 60 * 60 * 1000) due.push(rec);
  }
  return due;
}
async function sendTrialReminders(deps) {
  const stores = deps.stores;
  const mailer = deps.mailer;
  const nowMs = deps.now != null ? deps.now : Date.now();
  const due = await findTrialsDueForReminder(stores, nowMs);
  let reminded = 0;
  const failures = [];
  for (const rec of due) {
    try {
      const msg = trialReminderCustomerEmail({ email: rec.email, name: rec.name || '', code: rec.code, expiresAt: rec.expiresAt });
      await mailer.send({ to: rec.email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'pro', 'trial'] });
      // Mark reminded only after the email actually went out — a failed
      // send retries on the next daily run while the trial is still inside
      // the 3-day window.
      rec.reminderSent = true;
      rec.reminderSentAt = new Date(nowMs).toISOString();
      await stores.licenses.setJSON(proRecordKey(rec.code), rec);
      reminded++;
    } catch (err) {
      console.error('trial reminder failed for ' + rec.email, err);
      failures.push(rec.email);
    }
  }
  return { checked: due.length, reminded, failures };
}

async function handleStripeEvent(eventObj, deps) {
  const stores = deps.stores || realStores(deps.event);
  const mailer = deps.mailer || mailerFromEnv(deps.env || {});
  const type = eventObj.type;
  const eventId = eventObj.id;
  if (await isEventProcessed(stores, eventId)) {
    return { received: true, duplicate: true };
  }
  let result;
  const data = eventObj.data && eventObj.data.object ? eventObj.data.object : {};
  const subDeps = { stores, mailer, env: deps.env || {}, fetchImpl: deps.fetchImpl };
  if (type === 'checkout.session.completed') {
    result = await handleCheckout(data, subDeps);
    // P1-5: server-side GA4 purchase event (best effort — never fails the
    // webhook). Fires only on a successful checkout with an identified
    // product, so a retried event cannot double-count: the duplicate check
    // above already returned before this point.
    if (result && result.received && result.product && data.amount_total != null) {
      const tierLabel = result.product === 'pro' ? 'FigureQuick Pro (' + CONFIG.pro_monthly.price + ')' : wlTierName(result.product, data.amount_total);
      await sendGa4Purchase({ apiSecret: (deps.env || {}).GA4_API_SECRET, session: data, product: result.product, tierLabel, fetchImpl: deps.fetchImpl });
    }
  } else if (type === 'customer.subscription.deleted') {
    result = await handleSubscriptionDeleted(data, subDeps);
  } else if (type === 'customer.subscription.updated') {
    result = await handleSubscriptionUpdated(data, (eventObj.data && eventObj.data.previous_attributes) || {}, subDeps, eventId);
  } else if (type === 'invoice.payment_failed') {
    result = await handlePaymentFailed(data, subDeps);
  } else if (type === 'invoice.upcoming') {
    result = await handleInvoiceUpcoming(data, subDeps);
  } else if (type === 'invoice.paid') {
    result = await handleInvoicePaid(data, subDeps);
  } else if (type === 'charge.refunded') {
    result = await handleChargeRefunded(data, subDeps);
  } else if (type === 'charge.dispute.created') {
    result = await handleChargeDispute(data, subDeps);
  } else {
    return { received: true, ignored: true, type };
  }
  await markEventProcessed(stores, eventId, type);
  return result;
}

// ---------------------------------------------------------------------------
// Share / embed engagement notifications (client-side GA4 events only)
// ---------------------------------------------------------------------------
// Shares and embeds happen entirely in the browser — without this, the site
// never learns they happened. The client pings
// /.netlify/functions/notify-engagement (fire-and-forget, sendBeacon) and
// this notifies Jacob by email, throttled so the public endpoint cannot
// be used to spam him.
const ENGAGEMENT_NETWORKS = new Set(['reddit', 'x', 'facebook', 'linkedin', 'email', 'messenger']);
const ENGAGEMENT_STATIC_SLUGS = {
  'index': 'FigureQuick — Home',
  'white-label': 'White-Label Calculators',
  'marketplace-fee-comparison-chart': 'Marketplace Fee Comparison Calculator',
};
const ENGAGEMENT_THROTTLE_MS = 5 * 60 * 1000; // 1 email per slug+event per 5 min
const ENGAGEMENT_HOURLY_CAP = 100; // global cap, emails/hour

function engagementPageUrl(slug) {
  return slug === 'index' ? SITE_URL + '/' : SITE_URL + '/' + slug + '.html';
}
function engagementTitle(slug) {
  const c = catalog.calculators.find((x) => x.slug === slug);
  if (c) return c.title;
  return ENGAGEMENT_STATIC_SLUGS[slug] || slug;
}

function engagementJacobEmail({ event, slug, network, pageTitle, at }) {
  const subject = event === 'share'
    ? 'FigureQuick share — ' + network + ' — ' + slug
    : 'FigureQuick embed — ' + slug;
  const lines = [
    event === 'share' ? 'Someone just shared a FigureQuick page.' : 'Someone just embedded a FigureQuick calculator.',
    '',
    'Event: ' + event,
    'Page: ' + (pageTitle || engagementTitle(slug)),
    'Slug: ' + slug,
    'Page URL: ' + engagementPageUrl(slug),
  ];
  if (event === 'share') lines.push('Network: ' + network);
  lines.push('Time: ' + at);
  const html = emailShell(event === 'share' ? 'New share — ' + escapeHtml(network) : 'New embed',
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

function validateEngagementPayload(payload) {
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) return { ok: false, error: 'payload must be a JSON object' };
  const event = typeof payload.event === 'string' ? payload.event.trim().toLowerCase() : '';
  if (event !== 'share' && event !== 'embed' && event !== 'embed_lead' && event !== 'embed_copy_free') return { ok: false, error: 'event must be "share", "embed", "embed_lead", or "embed_copy_free"' };
  const slug = typeof payload.slug === 'string' ? payload.slug.trim().toLowerCase() : '';
  if (!slug || !/^[a-z0-9-]+$/.test(slug)) return { ok: false, error: 'slug is required' };
  const known = catalog.calculators.some((c) => c.slug === slug)
    || Object.prototype.hasOwnProperty.call(ENGAGEMENT_STATIC_SLUGS, slug);
  if (!known) return { ok: false, error: 'unknown slug: ' + slug };
  let network = null;
  if (event === 'share') {
    network = typeof payload.network === 'string' ? payload.network.trim().toLowerCase() : '';
    if (!ENGAGEMENT_NETWORKS.has(network)) return { ok: false, error: 'network must be one of: reddit, x, facebook, linkedin, email, messenger' };
  } else if (payload.network != null && payload.network !== '') {
    network = typeof payload.network === 'string' ? payload.network.trim().toLowerCase() : '';
    if (!ENGAGEMENT_NETWORKS.has(network)) return { ok: false, error: 'network must be one of: reddit, x, facebook, linkedin, email, messenger' };
  }
  let pageTitle = null;
  if (payload.pageTitle != null) {
    if (typeof payload.pageTitle !== 'string') return { ok: false, error: 'pageTitle must be a string' };
    pageTitle = payload.pageTitle.trim().slice(0, 200) || null;
  }
  return { ok: true, event, slug, network, pageTitle };
}

const engagementThrottleKey = (event, slug) => 'eng:' + event + ':' + slug;
const engagementHourKey = (nowMs) => 'eng:hour:' + new Date(nowMs).toISOString().slice(0, 13);

async function handleEngagementNotification(payload, deps = {}) {
  const v = validateEngagementPayload(payload);
  if (!v.ok) return { invalid: true, error: v.error };
  const stores = deps.stores || realStores(deps.event);
  const mailer = deps.mailer || mailerFromEnv(deps.env || {});
  const nowMs = deps.now != null ? deps.now : Date.now();
  const at = new Date(nowMs).toISOString();
  // Per slug+event throttle: at most 1 email per 5 minutes.
  const last = await stores.events.get(engagementThrottleKey(v.event, v.slug), { type: 'json' });
  if (last && typeof last.at === 'number' && nowMs - last.at < ENGAGEMENT_THROTTLE_MS) {
    return { throttled: true, reason: 'per-slug' };
  }
  // Global cap: at most 100 emails/hour.
  const hourRec = await stores.events.get(engagementHourKey(nowMs), { type: 'json' });
  const hourCount = hourRec && typeof hourRec.count === 'number' ? hourRec.count : 0;
  if (hourCount >= ENGAGEMENT_HOURLY_CAP) {
    return { throttled: true, reason: 'hourly-cap' };
  }
  const msg = engagementJacobEmail({ event: v.event, slug: v.slug, network: v.network, pageTitle: v.pageTitle, at });
  await mailer.send({ to: CONTACT_EMAIL, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'engagement'] });
  // Record the throttle state only after the email actually went out, so a
  // failed send does not burn the 5-minute window.
  await stores.events.setJSON(engagementThrottleKey(v.event, v.slug), { at: nowMs });
  await stores.events.setJSON(engagementHourKey(nowMs), { count: hourCount + 1 });
  return { notified: true };
}

module.exports = {
  CONTACT_EMAIL,
  SITE_URL,
  CONFIG,
  PRO_LINK,
  PRO_TRIAL_DAYS,
  BEEHIIV_PUBLICATION_ID,
  GA4_MEASUREMENT_ID,
  TRIAL_REMINDER_DAYS,
  RESUBSCRIBE_LINKS,
  proTrialExpiryDate,
  proTrialCodeEmail,
  fmtDate,
  catalog,
  realStores,
  memoryStores,
  MemoryStore,
  wlRecordKey,
  proRecordKey,
  payRefKey,
  pendingKey,
  eventKey,
  ratingAggKey,
  ratingDedupeKey,
  generateWhiteLabelKey,
  generateProCode,
  verifyStripeSignature,
  normText,
  matchCalculator,
  CALC_ALIASES,
  matchCategory,
  parseCustomFields,
  linkMapFromEnv,
  identifyProduct,
  embedSnippet,
  representativeCalculator,
  sendBrevoEmail,
  mailerFromEnv,
  proCodeEmail,
  renderEnterpriseEmail,
  enterpriseTextFooter,
  annualPrice,
  wlKeyEmail,
  wlPendingEmail,
  sponsorCustomerEmail,
  sponsorJacobEmail,
  proJacobEmail,
  wlJacobEmail,
  escalationEmail,
  failureNoticeEmail,
  cancelledEmail,
  paymentFailedEmail,
  paymentFailedCustomerEmail,
  refundJacobEmail,
  disputeJacobEmail,
  suspensionJacobEmail,
  accessRestoredCustomerEmail,
  accessRevokedCustomerEmail,
  isEventProcessed,
  markEventProcessed,
  findByPayRef,
  licenseRecordForMapping,
  licenseStoreKey,
  licenseCodeOrKey,
  licenseLabel,
  revokeLicenseRecord,
  handleCheckout,
  handleSubscriptionDeleted,
  handleSubscriptionUpdated,
  handlePaymentFailed,
  handleChargeRefunded,
  handleChargeDispute,
  handleStripeEvent,
  identifySubscriptionProduct,
  tierDisplay,
  wlTierName,
  wlSubjectAmount,
  wlAmountLabel,
  invoiceProduct,
  handleInvoiceUpcoming,
  handleInvoicePaid,
  findTrialsDueForReminder,
  sendTrialReminders,
  alertOnce,
  syncBuyerToBrevo,
  syncBuyerToBeehiiv,
  syncBuyerContacts,
  sendGa4Purchase,
  resubscribeLinkFor,
  renewalUpcomingCustomerEmail,
  renewalUpcomingJacobEmail,
  renewalPaidCustomerEmail,
  renewalPaidJacobEmail,
  trialReminderCustomerEmail,
  cancelledCustomerEmail,
  cancelScheduledCustomerEmail,
  missingCredentialJacobEmail,
  wlSwitchEmail,
  wlSwitchJacobEmail,
  wlSwitchPendingEmail,
  wlSwitchEscalationEmail,
  wlSwitchRevokeCustomerEmail,
  engagementJacobEmail,
  validateEngagementPayload,
  handleEngagementNotification,
  engagementThrottleKey,
  engagementHourKey,
  ENGAGEMENT_THROTTLE_MS,
  ENGAGEMENT_HOURLY_CAP,
};
