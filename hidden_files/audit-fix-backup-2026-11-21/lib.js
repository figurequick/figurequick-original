// lib.js — shared helpers for FigureQuick post-sale automation.
// Pure functions (signature verification, product identification, fuzzy
// matching, email templates) are exported for unit tests. Blobs access
// goes through a `stores` object so tests can inject an in-memory store.
'use strict';

const crypto = require('crypto');
const catalog = require('./catalog.json');

const CONTACT_EMAIL = 'contact@figurequick.com';
const SITE_URL = 'https://figurequick.com';
const PRO_LINK = 'https://pay.figurequick.com/b/00weVcgq89Oacvq896fYY0a';
const PRO_TRIAL_DAYS = 30;
const LICENSE_STORE = 'figurequick-licenses';
const EVENT_STORE = 'figurequick-events';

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
  return { licenses: new MemoryStore(), events: new MemoryStore() };
}

// License record keys in the licenses store.
const wlRecordKey = (key) => 'wl:' + String(key).toUpperCase();
const proRecordKey = (code) => 'pro:' + String(code).toUpperCase();
const payRefKey = (ref) => 'pay:' + String(ref);
const pendingKey = (sessionId) => 'pending:' + String(sessionId);
const eventKey = (eventId) => 'evt:' + String(eventId);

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
  mortgage: 'mortgage-payment-calculator',
  emi: 'emi-calculator',
  bmi: 'bmi-calculator',
  apr: 'apr-calculator',
  '401k': '401k-calculator',
  tdee: 'tdee-calorie-calculator',
  tip: 'gratuity-calculator',
  gratuity: 'gratuity-calculator',
  roi: 'roi-calculator',
  cagr: 'cagr-investment-calculator',
  dti: 'debt-ratio-calculator',
  vat: 'vat-calculator',
  gst: 'gst-calculator',
  'roth ira': 'roth-ira-calculator',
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
// fallback needs mode 'payment' with no fields at all; white-label
// checkouts are mode 'subscription' with a domain field. So an annual
// purchase falls through to exactly the same wl-single / wl-category /
// wl-all result as its monthly twin.
// ---------------------------------------------------------------------------
const LINK_ENV_VARS = [
  ['FQ_LINK_PRO', 'pro'],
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
  if (!f.domain && !f.calculatorText && !f.categoryText && !f.websiteUrl && mode === 'payment') {
    return { product: 'pro', method: 'fields' };
  }
  return { product: null, method: 'unknown' };
}

// ---------------------------------------------------------------------------
// Embed snippet
// ---------------------------------------------------------------------------
function embedSnippet(slug, key) {
  return '<iframe src="' + SITE_URL + '/' + slug + '.html?embed=1&wl=' + key + '" width="100%" height="680" style="border:1px solid #243252;border-radius:14px;" loading="lazy"></iframe>';
}
function representativeCalculator(categoryPage) {
  const c = catalog.calculators.find((x) => x.categoryPage === categoryPage);
  return c ? c.slug : 'mortgage-payment-calculator';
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
function codeBox(value) {
  return '<p style="background:#eaf6ea;border:1px solid #199d17;border-radius:8px;padding:14px 16px;font-family:monospace;font-size:17px;font-weight:bold;letter-spacing:0.5px;word-break:break-all;">' + value + '</p>';
}

function proCodeEmail({ code, name }) {
  const subject = 'Your FigureQuick Pro unlock code';
  const html = emailShell('Your Pro unlock code is here',
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Thanks for getting FigureQuick Pro. Your unlock code:</p>'
    + codeBox(escapeHtml(code))
    + '<p><strong>How to use it:</strong></p>'
    + '<ol><li>Open the <a href="' + SITE_URL + '/marketplace-fee-comparison-chart.html">Marketplace Fee Comparison Calculator</a>.</li>'
    + '<li>Click the <strong>Pro</strong> button.</li>'
    + '<li>Paste your code and click Unlock.</li></ol>'
    + '<p>Your code unlocks unlimited CSV and report exports across all 231 FigureQuick calculators, on any device where you enter it.</p>'
    + '<p>Keep this code somewhere safe — it is yours and should not be shared.</p>'
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>');
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nThanks for getting FigureQuick Pro. Your unlock code:\n\n' + code + '\n\nHow to use it:\n1. Open ' + SITE_URL + '/marketplace-fee-comparison-chart.html\n2. Click the Pro button.\n3. Paste your code and click Unlock.\n\nYour code unlocks unlimited CSV and report exports across all 231 FigureQuick calculators.\n\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
  return { subject, html, text };
}

// Trial version of the Pro code email. A trial code works exactly like a
// permanent code for PRO_TRIAL_DAYS from issuance, then stops working.
// The keep-it link is the existing $4.99/month Pro payment link — after
// the trial expires the customer subscribes there and the webhook issues an
// unlock code exactly as it does for any Pro purchase.
function proTrialCodeEmail({ code, name, expiresAt }) {
  const expiryDate = (() => {
    try {
      return new Date(expiresAt).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
    } catch (e) { return expiresAt; }
  })();
  const subject = 'Your FigureQuick Pro free trial — 30 days of unlimited reports';
  const html = emailShell('Your Pro free trial starts now',
    '<p>Hi' + (name ? ' ' + escapeHtml(name) : '') + ',</p>'
    + '<p>Here is your free 30-day FigureQuick Pro trial code:</p>'
    + codeBox(escapeHtml(code))
    + '<p><strong>How to use it:</strong></p>'
    + '<ol><li>Open the <a href="' + SITE_URL + '/marketplace-fee-comparison-chart.html">Marketplace Fee Comparison Calculator</a>.</li>'
    + '<li>Click the <strong>Pro</strong> button.</li>'
    + '<li>Paste your code and click Unlock.</li></ol>'
    + '<p>Your code unlocks unlimited CSV and report exports across all 231 FigureQuick calculators until <strong>' + escapeHtml(expiryDate) + '</strong>. After that it stops working.</p>'
    + '<p><strong>Want to keep it?</strong> It’s $4.99/month — cancel anytime — here: <a href="' + PRO_LINK + '">' + PRO_LINK + '</a>. You will get an unlock code by email right after you subscribe. It stays active as long as your subscription is active.</p>'
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>');
  const text = 'Hi' + (name ? ' ' + name : '') + ',\n\nHere is your free 30-day FigureQuick Pro trial code:\n\n' + code + '\n\nHow to use it:\n1. Open ' + SITE_URL + '/marketplace-fee-comparison-chart.html\n2. Click the Pro button.\n3. Paste your code and click Unlock.\n\nYour code unlocks unlimited CSV and report exports across all 231 FigureQuick calculators until ' + expiryDate + '. After that it stops working.\n\nWant to keep it? It’s $4.99/month — cancel anytime — here: ' + PRO_LINK + '. You will get an unlock code by email right after you subscribe. It stays active as long as your subscription is active.\n\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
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
    scopeLine = 'Your key works on <strong>all 231 FigureQuick calculators</strong>, including every new calculator added later.';
    snippetSlug = 'mortgage-payment-calculator';
    extraNote = '<p>That snippet embeds the Mortgage Payment Calculator as an example. Swap the page in the snippet URL for any of the 231 calculators — the same key works on all of them.</p>';
  }
  const snippet = embedSnippet(snippetSlug, key);
  const subject = 'Your FigureQuick white-label key';
  const html = emailShell('Your white-label key is here',
    '<p>Hi,</p>'
    + '<p>Thanks for subscribing to FigureQuick White-Label. Your key:</p>'
    + codeBox(escapeHtml(key))
    + '<p>' + scopeLine + '</p>'
    + (domain ? '<p>Registered website: <strong>' + escapeHtml(domain) + '</strong></p>' : '')
    + '<p><strong>Your embed snippet</strong> — paste this on your website where you want the calculator to appear:</p>'
    + '<pre style="background:#121418;color:#eaf6ea;border-radius:8px;padding:14px;font-size:12px;white-space:pre-wrap;word-break:break-all;">' + escapeHtml(snippet) + '</pre>'
    + extraNote
    + '<p>Your key is active right now — no waiting. If the FigureQuick branding is still showing in your embed, check that the snippet URL includes <strong>?embed=1&amp;wl=' + escapeHtml(key) + '</strong>.</p>'
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>');
  const text = 'Hi,\n\nThanks for subscribing to FigureQuick White-Label. Your key:\n\n' + key + '\n\n'
    + (scope.type === 'calculator' ? 'Your key works only on the ' + (calculatorTitle || calculatorSlug) + '.\n'
      : scope.type === 'category' ? 'Your key works on every calculator in ' + categoryName + '.\n'
      : 'Your key works on all 231 FigureQuick calculators.\n')
    + (domain ? 'Registered website: ' + domain + '\n' : '')
    + '\nYour embed snippet — paste this on your website:\n\n' + snippet + '\n\n'
    + (scope.type !== 'calculator' ? 'You can swap the page in the snippet URL for any other calculator your plan covers — the same key works on all of them.\n\n' : '')
    + 'Your key is active right now. If the FigureQuick branding is still showing, check that the snippet URL includes ?embed=1&wl=' + key + '.\n\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
  return { subject, html, text };
}

function wlPendingEmail({ typedText, tier }) {
  const subject = 'Your FigureQuick white-label key is being prepared';
  const html = emailShell('Your key is being prepared',
    '<p>Hi,</p>'
    + '<p>Thanks for subscribing to FigureQuick White-Label (' + escapeHtml(tier) + ').</p>'
    + '<p>We could not automatically match the ' + (tier === 'Starter' ? 'calculator' : 'category') + ' you typed (<strong>' + escapeHtml(typedText) + '</strong>), so we are preparing your key by hand. You will get a second email with your key and embed snippet within 24 hours.</p>'
    + '<p>No action is needed from you.</p>');
  const text = 'Hi,\n\nThanks for subscribing to FigureQuick White-Label (' + tier + ').\n\nWe could not automatically match the ' + (tier === 'Starter' ? 'calculator' : 'category') + ' you typed ("' + typedText + '"), so we are preparing your key by hand. You will get a second email with your key and embed snippet within 24 hours.\n\nNo action is needed from you.\n\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
  return { subject, html, text };
}

function sponsorCustomerEmail({ tier, businessName }) {
  const subject = 'Your FigureQuick sponsorship is confirmed';
  const html = emailShell('Your sponsorship is confirmed',
    '<p>Hi' + (businessName ? ' ' + escapeHtml(businessName) : '') + ',</p>'
    + '<p>Thanks for sponsoring FigureQuick — <strong>' + escapeHtml(tier) + '</strong>.</p>'
    + '<p>What happens next: we place your ad on the site and email you the live link once it is up. If we need anything from you (for example, your ad text or logo), we will reply to this email.</p>'
    + '<p>You can manage or cancel your subscription at any time from the link in your Stripe receipt email.</p>'
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>');
  const text = 'Hi' + (businessName ? ' ' + businessName : '') + ',\n\nThanks for sponsoring FigureQuick — ' + tier + '.\n\nWhat happens next: we place your ad on the site and email you the live link once it is up. If we need anything from you (for example, your ad text or logo), we will reply to this email.\n\nYou can manage or cancel your subscription at any time from the link in your Stripe receipt email.\n\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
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
function proJacobEmail({ name, email, code, sessionId, subscriptionId }) {
  const subject = 'New FigureQuick Pro purchase — ' + email + ' ($4.99/mo)';
  const lines = [
    'A new FigureQuick Pro purchase just came in.',
    '',
    'Product: FigureQuick Pro ($4.99/month)',
    'Customer: ' + (name || '(no name given)') + ' <' + email + '>',
    'Amount: $4.99 / month',
    'Unlock code: ' + code,
    'Checkout session: ' + sessionId,
  ];
  if (subscriptionId) lines.push('Subscription: ' + subscriptionId);
  lines.push('', 'No action needed — the customer already has their code.');
  const html = emailShell('New Pro purchase — ' + escapeHtml(email),
    lines.map((l) => '<p style="margin:4px 0;">' + escapeHtml(l) + '</p>').join(''));
  return { subject, html, text: lines.join('\n') };
}

// Subject amount for white-label Jacob notifications: "$29/mo" or "$290/yr".
// Unknown amounts print with no period rather than guessing one.
function wlSubjectAmount(amount) {
  if (amount == null) return '(unknown)';
  const dollars = '$' + (amount / 100).toFixed(0);
  if (amount === 9000 || amount === 29000 || amount === 79000) return dollars + '/yr';
  if (amount === 900 || amount === 2900 || amount === 7900) return dollars + '/mo';
  return dollars;
}

// Jacob notification for a successful white-label purchase (new key issued).
// Short tier name in the subject; full tier + amount + domain + key in the body.
function wlJacobEmail({ product, name, email, domain, key, scope, calculatorTitle, categoryName, amount, subscriptionId, sessionId }) {
  const shortTier = product === 'wl-single' ? 'Starter'
    : product === 'wl-category' ? 'Professional' : 'Agency';
  const subject = 'New FigureQuick white-label purchase — ' + email + ' (' + shortTier + ', ' + wlSubjectAmount(amount) + ')';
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
// per YEAR — labelling one "$90.00/month" would be wrong and would confuse
// the person resolving the escalation. Unknown amounts print with no period.
function wlAmountLabel(amount) {
  if (amount == null) return '(unknown)';
  const dollars = '$' + (amount / 100).toFixed(2);
  if (amount === 9000 || amount === 29000 || amount === 79000) return dollars + '/year';
  if (amount === 900 || amount === 2900 || amount === 7900) return dollars + '/month';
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
  const text = 'A subscription payment failed. Stripe will retry automatically (Smart Retries are on) and has emailed the customer.\n\nCustomer: ' + email + '\nAmount due: ' + (amountDue != null ? '$' + (amountDue / 100).toFixed(2) : '(unknown)') + '\nSubscription: ' + (subscriptionId || '(none)') + '\nInvoice: ' + invoiceId;
  const html = emailShell('Payment failed',
    '<p>A subscription payment failed. Stripe will retry automatically (Smart Retries are on) and has emailed the customer.</p>'
    + '<p><strong>Customer:</strong> ' + escapeHtml(email) + '<br><strong>Amount due:</strong> ' + (amountDue != null ? '$' + (amountDue / 100).toFixed(2) : '(unknown)') + '<br><strong>Subscription:</strong> ' + escapeHtml(subscriptionId || '(none)') + '<br><strong>Invoice:</strong> ' + escapeHtml(invoiceId) + '</p>');
  return { subject, html, text };
}

function wlScopeLine(scope, calculatorTitle, categoryName) {
  if (scope.type === 'calculator') return 'Your key works only on the <strong>' + escapeHtml(calculatorTitle || scope.value) + '</strong> — it will not unbrand any other calculator.';
  if (scope.type === 'category') return 'Your key works on every calculator in <strong>' + escapeHtml(categoryName || scope.value) + '</strong>, including new ones added to the category later.';
  return 'Your key works on <strong>all 231 FigureQuick calculators</strong>, including every new calculator added later.';
}
function scopeDesc(scope, record) {
  if (!scope) return '(no scope)';
  if (scope.type === 'calculator') return 'single calculator: ' + (record.calculatorTitle || scope.value);
  if (scope.type === 'category') return 'category: ' + (record.categoryName || scope.value);
  return 'all 231 calculators';
}
function wlSwitchEmail({ key, scope, domain, calculatorTitle, calculatorSlug, categoryName, categoryPage, oldTierName, newTierName }) {
  let snippetSlug = 'mortgage-payment-calculator';
  let extraNote = '';
  if (scope.type === 'calculator') snippetSlug = calculatorSlug || scope.value;
  else if (scope.type === 'category') {
    snippetSlug = representativeCalculator(categoryPage || scope.value);
    extraNote = '<p>That snippet embeds ' + escapeHtml(calculatorTitle || snippetSlug) + ' as an example. You can swap the page in the snippet URL for any other calculator in ' + escapeHtml(categoryName || scope.value) + ' — the same key works on all of them.</p>';
  } else {
    extraNote = '<p>That snippet embeds the Mortgage Payment Calculator as an example. Swap the page in the snippet URL for any of the 231 calculators — the same key works on all of them.</p>';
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
  const html = emailShell('Your white-label plan changed',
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
    + '<p><a href="' + SITE_URL + '/thank-you.html">What happens next &rarr;</a></p>');
  const text = 'Hi,\n\nYour FigureQuick White-Label plan changed from ' + oldTierName + ' to ' + newTierName + '.\n\nYour key stays the same:\n\n' + key + '\n\n'
    + (scope.type === 'calculator' ? 'Your key works only on the ' + (calculatorTitle || scope.value) + '.\n'
      : scope.type === 'category' ? 'Your key works on every calculator in ' + (categoryName || scope.value) + '.\n'
      : 'Your key works on all 231 FigureQuick calculators.\n')
    + (domain ? 'Registered website: ' + domain + '\n' : '')
    + '\nYour updated embed snippet:\n\n' + snippet + '\n' + switchNoteText
    + '\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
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
  const html = emailShell('Your plan changed — which calculator or category?',
    '<p>Hi,</p>'
    + '<p>Your FigureQuick White-Label plan changed to <strong>' + escapeHtml(newTierName) + '</strong>.</p>'
    + '<p>To finish the switch, tell us which calculator you want under your new plan — just reply to this email. We will update your key within 24 hours.</p>'
    + '<p>Meanwhile, your current key keeps working exactly as before:</p>'
    + codeBox(escapeHtml(key))
    + '<p>No action is needed on your website right now.</p>');
  const text = 'Hi,\n\nYour FigureQuick White-Label plan changed to ' + newTierName + '.\n\nTo finish the switch, tell us which calculator you want under your new plan — just reply to this email. We will update your key within 24 hours.\n\nMeanwhile, your current key keeps working exactly as before:\n\n' + key + '\n\nNo action is needed on your website right now.\n\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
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
  const html = emailShell('Your white-label key was turned off',
    '<p>Hi,</p>'
    + '<p>You switched your FigureQuick subscription from <strong>' + escapeHtml(oldTierName) + '</strong> to <strong>' + escapeHtml(newPlanName) + '</strong>, which does not include white-label calculators — so your white-label key has been turned off. Any calculators embedded with it will show FigureQuick branding again.</p>'
    + '<p>Want white-label back? You can subscribe again from <a href="' + SITE_URL + '/white-label.html">the white-label page</a> and we will issue a new key.</p>');
  const text = 'Hi,\n\nYou switched your FigureQuick subscription from ' + oldTierName + ' to ' + newPlanName + ', which does not include white-label calculators — so your white-label key has been turned off. Any calculators embedded with it will show FigureQuick branding again.\n\nWant white-label back? You can subscribe again from ' + SITE_URL + '/white-label.html and we will issue a new key.\n\nQuestions? Reply to this email or write to ' + CONTACT_EMAIL + '.';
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
  pro: 'FigureQuick Pro ($4.99/month)',
  'wl-single': 'White-Label — Starter ($9/month)',
  'wl-category': 'White-Label — Professional ($29/month)',
  'wl-all': 'White-Label — Agency ($79/month)',
  'sponsor-single': 'Sponsorship — Single Category ($99/month)',
  'sponsor-sitewide': 'Sponsorship — Sitewide ($299/month)',
  'sponsor-unknown': 'Sponsorship (tier unclear — check amount)',
};

// Failure notices name the tier the customer bought. An annual purchase
// must not be labelled with the monthly price.
function wlTierName(product, amount) {
  if (amount === 9000) return 'White-Label — Starter ($90/year)';
  if (amount === 29000) return 'White-Label — Professional ($290/year)';
  if (amount === 79000) return 'White-Label — Agency ($790/year)';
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
  'wl-single': 'Starter ($9/month)',
  'wl-category': 'Professional ($29/month)',
  'wl-all': 'Agency ($79/month)',
};
const WL_TIER_ANNUAL_DISPLAY = {
  'wl-single': 'Starter ($90/year)',
  'wl-category': 'Professional ($290/year)',
  'wl-all': 'Agency ($790/year)',
};
// Tier names in switch emails must show the billing period the customer is
// actually on: an annual Single is $90/year, not $9/month.
function tierDisplay(tier, interval) {
  if (interval === 'year') return WL_TIER_ANNUAL_DISPLAY[tier] || WL_TIER_DISPLAY[tier];
  return WL_TIER_DISPLAY[tier];
}
function previousPriceInterval(prev) {
  if (!prev || !prev.items || !Array.isArray(prev.items.data) || !prev.items.data.length) return null;
  const price = prev.items.data[0].price;
  return price && price.recurring ? price.recurring.interval || null : null;
}
const NON_WL_PLAN_BY_AMOUNT = { 9900: 'Sponsorship — Single Category ($99/month)', 29900: 'Sponsorship — Sitewide ($299/month)' };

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
  if (!identified.product) {
    const notice = failureNoticeEmail({ orderRef, email, product: 'unknown (payment_link=' + (session.payment_link || 'none') + ', amount=' + session.amount_total + ')', codeOrKey: null, error: 'Product could not be identified from the payment link or custom fields — manual fulfilment needed.' });
    await mailer.send({ to: CONTACT_EMAIL, subject: notice.subject, html: notice.html, text: notice.text, tags: ['figurequick', 'failure'] });
    return { received: true, unknownProduct: true };
  }

  const product = identified.product;
  const tierName = wlTierName(product, session.amount_total);
  const failCtx = { orderRef, email, product: tierName };

  if (product === 'pro') {
    const existing = await findByPayRef(stores, payRef);
    let code;
    if (existing && existing.kind === 'pro') {
      code = existing.key;
    } else {
      code = generateProCode();
      await stores.licenses.setJSON(proRecordKey(code), {
        kind: 'pro', code, email, name, status: 'active',
        paymentRef: payRef, sessionId: session.id, createdAt: new Date().toISOString(),
      });
      await rememberPayRef(stores, payRef, { kind: 'pro', key: code });
    }
    const msg = proCodeEmail({ code, name });
    await sendOrNotify(mailer, { to: email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'pro'] }, { ...failCtx, codeOrKey: code });
    const jac = proJacobEmail({ name, email, code, sessionId: session.id, subscriptionId: session.subscription || null });
    await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'pro'] });
    return { received: true, product, codeIssued: !existing };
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
      kind: 'wl', key, scope, domain: fields.domain || null, email, name,
      status: 'active', paymentRef: payRef, sessionId: session.id,
      subscriptionId: session.subscription || null, createdAt: new Date().toISOString(),
    };
    if (calculatorTitle) record.calculatorTitle = calculatorTitle;
    if (categoryName) record.categoryName = categoryName;
    await stores.licenses.setJSON(wlRecordKey(key), record);
    await rememberPayRef(stores, payRef, { kind: 'wl', key });
    const msg = wlKeyEmail({ key, scope, domain: fields.domain, calculatorTitle, calculatorSlug, categoryName, categoryPage });
    await sendOrNotify(mailer, { to: email, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'white-label'] }, { ...failCtx, codeOrKey: key });
    const jac = wlJacobEmail({ product, name, email, domain: fields.domain, key, scope, calculatorTitle, categoryName, amount: session.amount_total, subscriptionId: session.subscription || null, sessionId: session.id });
    await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'white-label'] });
    return { received: true, product, keyIssued: true };
  }

  // Sponsorships (single, sitewide, or tier-unclear): no code to deliver.
  const tier = product === 'sponsor-single' ? 'Single Category ($99/month)'
    : product === 'sponsor-sitewide' ? 'Sitewide ($299/month)' : 'Sponsorship (tier unclear — check amount)';
  const jac = sponsorJacobEmail({ tier, name, businessName, email, websiteUrl: fields.websiteUrl, amount: session.amount_total, subscriptionId: session.subscription || null, sessionId: session.id });
  await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'sponsorship'] });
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
  if (mapping && mapping.kind === 'wl') {
    const rec = await stores.licenses.get(wlRecordKey(mapping.key), { type: 'json' });
    if (rec && rec.status === 'active') {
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
      } else {
        product = rec.scope && rec.scope.type === 'all' ? 'White-Label — Agency'
          : rec.scope && rec.scope.type === 'category' ? 'White-Label — Professional (' + (rec.categoryName || rec.scope.value) + ')'
          : 'White-Label — Starter (' + (rec.calculatorTitle || (rec.scope && rec.scope.value)) + ')';
      }
    }
  } else if (mapping && mapping.kind === 'pro') {
    const rec = await stores.licenses.get(proRecordKey(mapping.key), { type: 'json' });
    if (rec && rec.status === 'active') {
      rec.status = 'revoked';
      rec.revokedAt = new Date().toISOString();
      await stores.licenses.setJSON(proRecordKey(mapping.key), rec);
      product = 'FigureQuick Pro';
    }
  }
  const msg = cancelledEmail({ email: email || '(unknown email)', product, subscriptionId: subId });
  await mailer.send({ to: CONTACT_EMAIL, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'cancellation'] });
  return { received: true, revoked: !!mapping };
}

async function handlePaymentFailed(invoice, deps) {
  const mailer = deps.mailer;
  const email = invoice.customer_email || (invoice.customer_details && invoice.customer_details.email) || '(unknown email)';
  const msg = paymentFailedEmail({ email, amountDue: invoice.amount_due, subscriptionId: invoice.subscription || null, invoiceId: invoice.id });
  await mailer.send({ to: CONTACT_EMAIL, subject: msg.subject, html: msg.html, text: msg.text, tags: ['figurequick', 'payment-failed'] });
  return { received: true };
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
    const newPlanName = NON_WL_PLAN_BY_AMOUNT[price.unit_amount] || ('a non-white-label plan ($' + (price.unit_amount / 100).toFixed(2) + '/month)');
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
  await mailer.send({ to: CONTACT_EMAIL, subject: jac.subject, html: jac.html, text: jac.text, tags: ['figurequick', 'white-label'] });
  return { received: true, switched: true, from: oldTier, to: newTier };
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
  const subDeps = { stores, mailer, env: deps.env || {} };
  if (type === 'checkout.session.completed') {
    result = await handleCheckout(data, subDeps);
  } else if (type === 'customer.subscription.deleted') {
    result = await handleSubscriptionDeleted(data, subDeps);
  } else if (type === 'customer.subscription.updated') {
    result = await handleSubscriptionUpdated(data, (eventObj.data && eventObj.data.previous_attributes) || {}, subDeps, eventId);
  } else if (type === 'invoice.payment_failed') {
    result = await handlePaymentFailed(data, subDeps);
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
  if (event !== 'share' && event !== 'embed') return { ok: false, error: 'event must be "share" or "embed"' };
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
  PRO_LINK,
  PRO_TRIAL_DAYS,
  proTrialExpiryDate,
  proTrialCodeEmail,
  catalog,
  realStores,
  memoryStores,
  MemoryStore,
  wlRecordKey,
  proRecordKey,
  payRefKey,
  pendingKey,
  eventKey,
  generateWhiteLabelKey,
  generateProCode,
  verifyStripeSignature,
  normText,
  matchCalculator,
  matchCategory,
  parseCustomFields,
  linkMapFromEnv,
  identifyProduct,
  embedSnippet,
  representativeCalculator,
  sendBrevoEmail,
  mailerFromEnv,
  proCodeEmail,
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
  isEventProcessed,
  markEventProcessed,
  findByPayRef,
  handleCheckout,
  handleSubscriptionDeleted,
  handleSubscriptionUpdated,
  handlePaymentFailed,
  handleStripeEvent,
  identifySubscriptionProduct,
  tierDisplay,
  wlTierName,
  wlAmountLabel,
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
