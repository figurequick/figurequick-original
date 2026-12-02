// email-results.js — "Email me my results" for calculator pages.
// The visitor enters their email below a calculator's results; this
// endpoint emails them their calculation (inputs + results summary) and
// notifies Jacob so the lead is captured.
//
// POST /.netlify/functions/email-results
//   Body: { "email": "user@example.com", "slug": "mortgage-payment-calculator",
//           "title": "Mortgage Calculator",
//           "inputs": "Home price: $425,000\nDown payment: 20%\n...",
//           "results": "Total Monthly Payment: $2,655.94\n...",
//           "beehiiv_optin": true }
//
// Beehiiv opt-in (Phase 4, Step 1c): when beehiiv_optin is true, the
// address is also subscribed to the FigureQuick weekly brief on the
// Beehiiv publication (pub_15e9bb02-9ad0-4240-880a-db0d4d5cb9fe) via
// lib.syncBuyerToBeehiiv. Best effort: a Beehiiv failure is logged
// but never fails the report send; the response reports the outcome
// as beehiiv: 'synced' | 'failed' | 'missing-key' | 'skipped'.
//
// Guards: email must be a valid address, results must be non-empty, and
// inputs/results are length-capped so the public endpoint cannot be used
// to send large or empty messages. Invalid payloads return 400 and send
// no email. The user email goes via Brevo (sender contact@figurequick.com);
// Jacob gets a short lead notification at the same address.
//
// Anti-abuse guards (Phase 1.3, 2026-11-29 — closes the open relay):
//  1. Strict origin: only Origin/Referer https://figurequick.com is
//     accepted (missing headers are rejected too); anything else is 403.
//  2. Honeypot: a non-empty `company_url` or `website_hp` field gets a
//     silent 200 and no email is sent.
//  3. Slug allowlist: `slug` must be one of the 19 live calculator slugs
//     in catalog.json (lib.catalog); anything else is 400.
//  4. Rate limits (Netlify Blobs store 'figurequick-email-rate-limits',
//     counters keyed by UTC hour window, keys hold SHA-256 hashes only —
//     the raw IP / email is never stored): max 5 sends/hour per IP hash,
//     max 2 sends/hour per recipient-email hash; exceeded is 429 with
//     body { error: "Rate limit exceeded. Please try again later." }.
//     If the Blobs store itself is unavailable the check logs and the
//     request proceeds (fail-open, same posture as the founder hook) —
//     in production Netlify always provides the Blobs environment.
//  5. Payload cap: inputs and results are each capped at 5000 chars
//     (combined max 10000). PDF text is transliterated to ASCII before
//     escaping, and a PDF with more than 44 lines carries a visible
//     truncation notice instead of silently dropping lines.
'use strict';

const crypto = require('crypto');
const lib = require('./lib');
const founderEvents = require('./_founder-events');
const founderNotify = require('./_founder-notify');
const CONFIG = require('../../config.json');

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const MAX_EMAIL_LEN = 254;
const MAX_TEXT_LEN = 5000;
const ALLOWED_ORIGIN = 'https://figurequick.com';
const RATE_LIMIT_STORE = 'figurequick-email-rate-limits';
const RATE_LIMIT_IP_PER_HOUR = 5;
const RATE_LIMIT_EMAIL_PER_HOUR = 2;
const PDF_MAX_LINES = 44;
const PDF_TRUNCATED_NOTICE = '[Additional lines truncated — view full breakdown on figurequick.com]';
// Live calculator slugs, read at runtime from catalog.json (single source
// of truth). Verified 2026-11-29: catalog.json holds exactly the 19 live
// slugs — 401k, bmi, brrrr, coast-fire, compound-interest, dscr, height,
// heloc, lcm, mortgage, mortgage-payoff, personal-loan, profit-margin,
// rental-cash-flow, retirement, sba-loan, sip, swp, tdee-macro.
const LIVE_SLUGS = new Set((lib.catalog.calculators || []).map((c) => c.slug));

function headerValue(headers, name) {
  const h = headers || {};
  if (h[name] !== undefined) return h[name];
  const want = String(name).toLowerCase();
  for (const k of Object.keys(h)) {
    if (k.toLowerCase() === want) return h[k];
  }
  return undefined;
}

// Strict origin check: a same-origin browser POST always carries Origin.
// Referer is the fallback for clients that omit Origin. Missing headers
// are rejected — there is no legitimate non-browser caller of this
// endpoint (the only client is the on-page fetch in calculator pages).
function isAllowedOrigin(event) {
  const headers = (event && event.headers) || {};
  const origin = headerValue(headers, 'origin');
  if (origin !== undefined && origin !== null && String(origin) !== '') {
    return String(origin) === ALLOWED_ORIGIN;
  }
  const referer = headerValue(headers, 'referer');
  if (referer !== undefined && referer !== null && String(referer) !== '') {
    const ref = String(referer);
    return ref === ALLOWED_ORIGIN || ref.startsWith(ALLOWED_ORIGIN + '/');
  }
  return false;
}

function sha256Hex(s) {
  return crypto.createHash('sha256').update(String(s)).digest('hex');
}

// Same IP source order as submit-rating.js; only the hash is ever stored.
function clientIpHash(event) {
  const headers = (event && event.headers) || {};
  const raw = headerValue(headers, 'x-nf-client-connection-ip')
    || (String(headerValue(headers, 'x-forwarded-for') || '').split(',')[0] || '').trim()
    || headerValue(headers, 'x-real-ip')
    || 'no-ip';
  return sha256Hex(raw);
}

// UTC hour window, e.g. "2026-11-29T14" — counters rotate each hour.
function rateLimitWindow(now) {
  return new Date(now).toISOString().slice(0, 13);
}

function rateLimitKey(kind, hash, window) {
  return 'rl:' + kind + ':' + hash + ':' + window;
}

// Check-and-increment both counters against `store` (a Blobs store, or
// any store with get(key, {type:'json'}) / setJSON). Returns
// { limited: true, reason: 'ip' | 'email' } when a cap is hit, otherwise
// { limited: false } after incrementing both counters. Exported for tests.
async function checkRateLimit(store, ipHash, emailHash, now) {
  const window = rateLimitWindow(now === undefined ? Date.now() : now);
  const ipKey = rateLimitKey('ip', ipHash, window);
  const emailKey = rateLimitKey('email', emailHash, window);
  const ipRec = (await store.get(ipKey, { type: 'json' })) || { count: 0 };
  if ((ipRec.count || 0) >= RATE_LIMIT_IP_PER_HOUR) {
    return { limited: true, reason: 'ip' };
  }
  const emailRec = (await store.get(emailKey, { type: 'json' })) || { count: 0 };
  if ((emailRec.count || 0) >= RATE_LIMIT_EMAIL_PER_HOUR) {
    return { limited: true, reason: 'email' };
  }
  await store.setJSON(ipKey, { count: (ipRec.count || 0) + 1, window });
  await store.setJSON(emailKey, { count: (emailRec.count || 0) + 1, window });
  return { limited: false };
}

// Dedicated Blobs store for the rate-limit counters. Mirrors the guarded
// connectLambda pattern in lib.realStores: V1 Lambda handlers need the
// Blobs context connected from the event before getStore() works.
function rateLimitStore(event) {
  const { getStore, connectLambda } = require('@netlify/blobs');
  if (event && event.blobs) {
    connectLambda(event);
  }
  return getStore(RATE_LIMIT_STORE);
}

// Transliterate characters the single-byte PDF font cannot render into
// plain ASCII equivalents, BEFORE pdfEscape (which would turn them into
// '?'). Exported for tests.
function transliterateForPdf(s) {
  return String(s)
    .replace(/\u2014/g, '-')
    .replace(/\u00D7/g, 'x')
    .replace(/\u00F7/g, '/')
    .replace(/\u2019/g, "'");
}

function json(statusCode, obj) {
  return {
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(obj),
  };
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function nl2br(s) {
  return escapeHtml(s).replace(/\n/g, '<br>');
}

// Minimal single-page PDF (no dependencies): the calculation title, inputs
// and results as plain text lines. Used when the visitor asks for
// "Email my results + PDF".
function pdfEscape(s) {
  return transliterateForPdf(s).replace(/\\/g, '\\\\').replace(/\(/g, '\\(').replace(/\)/g, '\\)')
    .replace(/[^\x20-\x7E]/g, '?');
}

function wrapText(text, maxLen) {
  const lines = [];
  String(text || '').split('\n').forEach((para) => {
    let line = '';
    para.split(/\s+/).forEach((w) => {
      if (!w) return;
      const t = line ? line + ' ' + w : w;
      if (t.length > maxLen) { if (line) lines.push(line); line = w; }
      else line = t;
    });
    if (line) lines.push(line);
  });
  return lines;
}

function makeResultsPdf(title, inputs, results) {
  const bodyLines = [];
  if (inputs) {
    bodyLines.push('Your inputs:');
    wrapText(inputs, 80).forEach((l) => bodyLines.push(l));
    bodyLines.push('');
  }
  bodyLines.push('Your results:');
  wrapText(results, 80).forEach((l) => bodyLines.push(l));
  bodyLines.push('');
  bodyLines.push('FigureQuick - https://figurequick.com');
  const truncated = bodyLines.length > PDF_MAX_LINES;
  const shown = bodyLines.slice(0, PDF_MAX_LINES);
  if (truncated) {
    // Visible notice (transliterated to ASCII by pdfEscape) instead of
    // silently dropping lines past the page. It renders as the 45th line
    // at y=56pt, still inside the 792pt page.
    shown.push(PDF_TRUNCATED_NOTICE);
  }
  let stream = 'BT\n/F1 16 Tf\n72 740 Td\n(' + pdfEscape(String(title).slice(0, 80)) + ') Tj\n/F1 11 Tf\n';
  shown.forEach((ln, idx) => {
    stream += '0 -' + (idx === 0 ? 24 : 15) + ' Td\n(' + pdfEscape(ln) + ') Tj\n';
  });
  stream += 'ET';
  const objects = [
    '<< /Type /Catalog /Pages 2 0 R >>',
    '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
    '<< /Length ' + Buffer.byteLength(stream, 'utf8') + ' >>\nstream\n' + stream + '\nendstream',
  ];
  let pdf = '%PDF-1.4\n';
  const offsets = [0];
  objects.forEach((obj, i) => {
    offsets.push(Buffer.byteLength(pdf, 'utf8'));
    pdf += (i + 1) + ' 0 obj\n' + obj + '\nendobj\n';
  });
  const xrefPos = Buffer.byteLength(pdf, 'utf8');
  pdf += 'xref\n0 ' + (objects.length + 1) + '\n';
  pdf += '0000000000 65535 f \n';
  for (let i = 1; i <= objects.length; i++) {
    pdf += String(offsets[i]).padStart(10, '0') + ' 00000 n \n';
  }
  pdf += 'trailer\n<< /Size ' + (objects.length + 1) + ' /Root 1 0 R >>\nstartxref\n' + xrefPos + '\n%%EOF';
  return Buffer.from(pdf, 'utf8');
}

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') return json(405, { error: 'method not allowed' });
  // 1.3(1) Strict origin: only https://figurequick.com may call this
  // endpoint. Missing Origin/Referer is rejected too — the only
  // legitimate caller is the on-page browser fetch, which always sends
  // Origin on a POST.
  if (!isAllowedOrigin(event)) {
    return json(403, { error: 'forbidden: requests must come from figurequick.com' });
  }
  let body;
  try {
    const raw = event.isBase64Encoded
      ? Buffer.from(event.body || '', 'base64').toString('utf8')
      : (event.body || '');
    body = JSON.parse(raw);
  } catch (e) {
    return json(400, { error: 'invalid JSON' });
  }
  // 1.3(2) Honeypot: bots filling a hidden `company_url` / `website_hp`
  // field get a silent success and no email is ever sent.
  const honeypot = String((body && (body.company_url || body.website_hp)) || '').trim();
  if (honeypot) {
    return json(200, { sent: true });
  }
  const email = String((body && body.email) || '').trim();
  const slug = String((body && body.slug) || '').trim();
  const title = String((body && body.title) || '').trim();
  const inputs = String((body && body.inputs) || '').trim();
  const results = String((body && body.results) || '').trim();
  const wantPdf = !!(body && body.pdf === true);
  const beehiivOptin = !!(body && body.beehiiv_optin === true);
  if (!email || email.length > MAX_EMAIL_LEN || !EMAIL_RE.test(email)) {
    return json(400, { error: 'a valid email address is required' });
  }
  if (!slug || !title) {
    return json(400, { error: 'calculator slug and title are required' });
  }
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug)) {
    return json(400, { error: 'invalid calculator slug' });
  }
  // 1.3(3) Slug allowlist: only the 19 live calculator slugs in
  // catalog.json may receive a results email.
  if (!LIVE_SLUGS.has(slug)) {
    return json(400, { error: 'unknown calculator slug' });
  }
  if (!results) {
    return json(400, { error: 'run the calculation first — there are no results to send yet' });
  }
  if (inputs.length > MAX_TEXT_LEN || results.length > MAX_TEXT_LEN) {
    return json(400, { error: 'results are too long to email' });
  }
  // Combined cap (10,000 chars): implied by the per-field caps above,
  // stated explicitly so a future cap change cannot silently double it.
  if (inputs.length + results.length > MAX_TEXT_LEN * 2) {
    return json(400, { error: 'results are too long to email' });
  }
  // 1.3(4) Rate limits, checked after all 400-validations so invalid
  // payloads never burn quota. Counts attempts (a later Brevo failure
  // still counts) to stop retry-spam.
  try {
    const rl = await checkRateLimit(
      rateLimitStore(event),
      clientIpHash(event),
      sha256Hex(email.toLowerCase()),
    );
    if (rl.limited) {
      return json(429, { error: 'Rate limit exceeded. Please try again later.' });
    }
  } catch (rlErr) {
    // Blobs unavailable (e.g. local dev without Netlify env): log and
    // proceed rather than blocking every legitimate send. In production
    // Netlify always provides the Blobs environment.
    console.error('email-results rate-limit check unavailable, proceeding', rlErr && rlErr.message ? rlErr.message : rlErr);
  }
  const calcUrl = lib.SITE_URL + '/' + slug + '.html';
  const calcUrlEsc = escapeHtml(calcUrl);
  const mailer = lib.mailerFromEnv(process.env);

  // --- Row 1: results email (Phase 2 redesign) ---
  const COMMERCIAL_SLUGS = new Set(['dscr-calculator', 'brrrr-calculator', 'rental-cash-flow-calculator', 'sba-loan-calculator', 'profit-margin-calculator']);
  const NEXT_TOOL = {
    'mortgage-calculator': 'mortgage-payoff-calculator',
    'mortgage-payoff-calculator': 'mortgage-calculator',
    'dscr-calculator': 'brrrr-calculator',
    'brrrr-calculator': 'rental-cash-flow-calculator',
    'rental-cash-flow-calculator': 'dscr-calculator',
    'sba-loan-calculator': 'profit-margin-calculator',
    'profit-margin-calculator': 'sba-loan-calculator',
    'sip-calculator': 'coast-fire-calculator',
    'coast-fire-calculator': 'sip-calculator',
    'compound-interest-calculator': 'retirement-calculator',
    'retirement-calculator': '401k-calculator',
    '401k-calculator': 'retirement-calculator',
    'personal-loan-calculator': 'mortgage-calculator',
    'heloc-calculator': 'mortgage-payoff-calculator',
    'tdee-macro-calculator': 'bmi-calculator',
    'bmi-calculator': 'tdee-macro-calculator',
    'swp-calculator': 'sip-calculator',
    'lcm-calculator': 'height-calculator',
    'height-calculator': 'lcm-calculator',
  };
  const isCommercial = COMMERCIAL_SLUGS.has(slug);
  const utm = (content) => '?utm_source=email&utm_medium=transactional&utm_campaign=' + slug + '&utm_content=' + content;
  function parseLines(text) {
    return String(text || '').split('\n').map((line) => {
      const idx = line.indexOf(': ');
      if (idx === -1) return { label: line, value: '' };
      return { label: line.slice(0, idx), value: line.slice(idx + 2) };
    }).filter((r) => r.label !== '' || r.value !== '');
  }
  function zebraTable(rows) {
    return '<table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="border:1px solid #e2e8f0;border-radius:8px;font-size:15px;">'
      + rows.map((r, i) => {
        const bg = i % 2 === 0 ? '#ffffff' : '#f8fafc';
        const bold = /total/i.test(r.label) ? 'font-weight:bold;' : '';
        return '<tr style="background:' + bg + ';"><td style="padding:10px 12px;color:#0f172a;' + bold + '">' + escapeHtml(r.label) + '</td><td style="padding:10px 12px;text-align:right;font-variant-numeric:tabular-nums;color:#0f172a;' + bold + '">' + escapeHtml(r.value) + '</td></tr>';
      }).join('')
      + '</table>';
  }
  const resultRows = parseLines(results);
  const hero = resultRows[0] || { label: '', value: '' };
  const heroLine = hero.value ? hero.label + ': ' + hero.value : hero.label;
  const heroHtml = '<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:20px;margin:4px 0 20px;text-align:center;">'
    + (hero.value ? '<div style="font-size:13px;color:#475569;text-transform:uppercase;letter-spacing:0.5px;">' + escapeHtml(hero.label) + '</div>' : '')
    + '<div style="font-size:28px;font-weight:bold;color:#0f172a;font-variant-numeric:tabular-nums;margin-top:6px;">' + escapeHtml(hero.value || hero.label) + '</div>'
    + '</div>';
  const inputsHtml = inputs
    ? '<h2 style="font-size:16px;margin:18px 0 8px;color:#0f172a;">Your inputs</h2>' + zebraTable(parseLines(inputs))
    : '';
  const nextSlug = NEXT_TOOL[slug];
  const nextCalc = nextSlug ? lib.catalog.calculators.find((c) => c.slug === nextSlug) : null;
  const nextUrl = nextSlug ? lib.SITE_URL + '/' + nextSlug + '.html' + utm('next_tool') : null;
  const nextHtml = nextCalc
    ? '<p style="margin:20px 0 0;">Next step: try the <a href="' + escapeHtml(nextUrl) + '" style="color:#0f766e;">' + escapeHtml(nextCalc.title) + ' &rarr;</a></p>'
    : '';
  const nextText = nextCalc ? '\nNext step: try the ' + nextCalc.title + ' — ' + nextUrl + '\n' : '';
  const reopenUrl = calcUrl + utm('reopen');
  const proAnnualUrl = CONFIG.pro_annual.url + utm('pro_annual');
  const pricingUrl = lib.SITE_URL + '/pricing.html' + utm('pro_monthly');
  const upsellHeadlineText = isCommercial
    ? 'Export lender-ready PDF & Excel deal sheets in 1 click'
    : 'Compare scenarios & export a clean PDF in 1 click';
  const upsellHeadline = upsellHeadlineText.replace(/&/g, '&amp;');
  const upsellHtml = '<p style="font-size:16px;font-weight:bold;margin:0 0 8px;color:#0f172a;">' + upsellHeadline + '</p>'
    + '<table role="presentation" cellpadding="0" cellspacing="0" style="margin:4px 0 8px;"><tr><td align="center" bgcolor="#0f766e" style="border-radius:8px;"><a href="' + escapeHtml(proAnnualUrl) + '" style="display:inline-block;line-height:44px;padding:0 24px;color:#ffffff;text-decoration:none;font-weight:bold;font-size:16px;">Start 30-Day Free Trial — ' + escapeHtml(CONFIG.pro_annual.price) + ' (' + escapeHtml(CONFIG.pro_annual.savings) + ') &rarr;</a></td></tr></table>'
    + '<p style="font-size:13px;color:#475569;margin:8px 0 0;">30 days free, cancel in 1 click &middot; Prefer monthly? <a href="' + escapeHtml(pricingUrl) + '" style="color:#0f766e;">' + escapeHtml(CONFIG.pro_monthly.price) + ' on figurequick.com/pricing.html</a></p>';
  const agencyUrl = lib.SITE_URL + '/white-label.html' + utm('agency_ps');
  const psHtml = isCommercial
    ? '<p style="margin:0;"><strong>P.S.</strong> Broker, lender, advisor, or agency? Embed all 19 calculators on your website under your own brand in 5 minutes — <a href="' + escapeHtml(agencyUrl) + '" style="color:#0f766e;">Agency Plan (' + escapeHtml(CONFIG.agency_annual.price) + ', save $158/yr) &rarr;</a></p>'
    : '';
  const userHtml = lib.renderEnterpriseEmail({
    preheader: heroLine + ' — Full breakdown & next steps inside.',
    badge: 'Your results',
    title: 'Your ' + title + ' report',
    introHtml: '<p>Here are the results from the <strong>' + escapeHtml(title) + '</strong> on FigureQuick:</p>',
    bodyHtml: heroHtml + inputsHtml
      + '<h2 style="font-size:16px;margin:18px 0 8px;color:#0f172a;">Your results</h2>' + zebraTable(resultRows)
      + nextHtml,
    primaryCta: { label: 'Re-Open & Adjust Your Numbers →', url: reopenUrl },
    upsellBlock: upsellHtml,
    psHtml: psHtml || undefined,
  });
  const userText =
    'Here are the results from the ' + title + ' on FigureQuick:\n\n'
    + heroLine + '\n\n'
    + (inputs ? 'Your inputs:\n' + inputs + '\n\n' : '')
    + 'Your results:\n' + results + '\n'
    + nextText
    + '\nRe-Open & Adjust Your Numbers: ' + reopenUrl + '\n'
    + '\n--- FigureQuick Pro ---\n'
    + upsellHeadlineText + '\n'
    + 'Start 30-Day Free Trial — ' + CONFIG.pro_annual.price + ' (' + CONFIG.pro_annual.savings + '): ' + proAnnualUrl + '\n'
    + '30 days free, cancel in 1 click · Prefer monthly? ' + CONFIG.pro_monthly.price + ' on figurequick.com/pricing.html: ' + pricingUrl + '\n'
    + (isCommercial ? '\nP.S. Broker, lender, advisor, or agency? Embed all 19 calculators on your website under your own brand in 5 minutes — Agency Plan (' + CONFIG.agency_annual.price + ', save $158/yr): ' + agencyUrl + '\n' : '')
    + '\nYou asked for these results to be emailed to you. No account was created.'
    + lib.enterpriseTextFooter();

  // --- Row 17: internal admin lead alert (stays a compact admin alert) ---
  const FREEMAIL = new Set(['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'icloud.com', 'aol.com', 'proton.me', 'protonmail.com', 'live.com', 'msn.com']);
  const emailDomain = (email.split('@')[1] || '').toLowerCase();
  const slugStemCommercial = ['dscr', 'brrrr', 'rental-cash-flow', 'sba', 'profit-margin'].some((stem) => slug.toLowerCase().startsWith(stem));
  const isB2B = !FREEMAIL.has(emailDomain) || slugStemCommercial;
  const leadSubject = (isB2B ? '[B2B LEAD] ' : '[Lead] ') + 'New results-email lead: ' + email + ' — ' + title;
  const leadHtml =
    '<p><strong>' + escapeHtml(email) + '</strong> asked for their results to be emailed from the <strong>' + escapeHtml(title) + '</strong> (' + escapeHtml(slug) + ').</p>'
    + '<p><a href="' + calcUrlEsc + '">' + calcUrlEsc + '</a></p>'
    + '<p><strong>Headline result:</strong> ' + escapeHtml(heroLine) + '</p>'
    + '<p><strong>Weekly brief opt-in:</strong> ' + (beehiivOptin ? 'Yes' : 'No') + '</p>'
    + (results ? '<p style="white-space:pre-wrap;">' + nl2br(results) + '</p>' : '');
  const leadText =
    email + ' asked for their results to be emailed from the ' + title + ' (' + slug + ').\n\n'
    + calcUrl + '\n\n'
    + 'Headline result: ' + heroLine + '\n'
    + 'Weekly brief opt-in: ' + (beehiivOptin ? 'Yes' : 'No') + '\n\n' + results;
  try {
    const attachments = wantPdf
      ? [{ content: makeResultsPdf(title, inputs, results).toString('base64'), name: slug + '-results.pdf' }]
      : [];
    await mailer.send({
      to: email,
      subject: 'Your ' + title + ' Report — FigureQuick',
      html: userHtml,
      text: userText,
      tags: ['email-results'],
      attachments,
    });
    await mailer.send({
      to: lib.CONTACT_EMAIL,
      subject: leadSubject,
      html: leadHtml,
      text: leadText,
      tags: ['email-results-lead'],
    });
    // Beehiiv opt-in (Phase 4, Step 1c): best effort — a Beehiiv
    // failure is logged but never fails the report send.
    let beehiiv = 'skipped';
    if (beehiivOptin) {
      if (!process.env.BEEHIIV_API_KEY) {
        beehiiv = 'missing-key';
      } else {
        try {
          await lib.syncBuyerToBeehiiv({ apiKey: process.env.BEEHIIV_API_KEY, email });
          beehiiv = 'synced';
        } catch (bErr) {
          console.error('email-results beehiiv opt-in failed', bErr);
          beehiiv = 'failed';
        }
      }
    }
    // Founder-dashboard hook (non-blocking, never changes the response):
    // log the report email; a commercial slug or a non-freemail domain is
    // a warm embed lead, so alert Jacob as well.
    try {
      const stores = lib.realStores(event);
      await founderEvents.logFounderEvent(stores, {
        threadId: 'report:' + email.toLowerCase() + ':' + slug,
        category: 'report_email',
        type: 'report_email',
        direction: 'outbound',
        email,
        subject: 'Results emailed: ' + title,
        calculatorSlug: slug,
        message: heroLine,
        metadata: { domain: emailDomain, commercial: isCommercial, b2b: isB2B, beehiiv },
      });
      if (isB2B) {
        await founderEvents.logFounderEvent(stores, {
          threadId: 'report:' + email.toLowerCase() + ':' + slug,
          category: 'embed_lead',
          type: 'embed_lead:report_email',
          direction: 'inbound',
          email,
          website: emailDomain,
          subject: 'Warm embed lead: ' + email + ' — ' + title,
          calculatorSlug: slug,
          metadata: { domain: emailDomain, commercial: isCommercial, source: 'report_email' },
        });
        await founderNotify.notifyFounder(process.env, stores, {
          kind: 'embed_lead',
          title: 'Warm embed lead: ' + email + ' — ' + title,
          body: email + ' asked for ' + title + ' results by email.\nDomain: ' + emailDomain
            + (isCommercial ? '\nCommercial calculator: ' + slug : '')
            + '\nHeadline result: ' + heroLine,
          url: 'https://figurequick.com/hq/',
        });
      }
    } catch (hookErr) {
      console.error('email-results founder hook failed', hookErr && hookErr.message ? hookErr.message : hookErr);
    }
    return json(200, { sent: true, beehiiv });
  } catch (err) {
    console.error('email-results failed', err);
    try {
      await founderEvents.logFounderEvent(lib.realStores(event), {
        category: 'system_error',
        type: 'email_results_error',
        subject: 'email-results handler error',
        message: String(err && err.message ? err.message : err).slice(0, 1000),
        metadata: { calculatorSlug: slug || null },
      });
    } catch (logErr) { console.error('system_error log failed', logErr); }
    return json(500, { error: 'could not send the email — please try again' });
  }
};

// Test-only exports (no production effect): the harness in /tmp exercises
// the rate-limit counter and transliteration logic without Netlify.
exports._checkRateLimit = checkRateLimit;
exports._rateLimitWindow = rateLimitWindow;
exports._rateLimitKey = rateLimitKey;
exports._transliterateForPdf = transliterateForPdf;
exports._isAllowedOrigin = isAllowedOrigin;
exports._liveSlugs = LIVE_SLUGS;
exports._rateLimits = { ipPerHour: RATE_LIMIT_IP_PER_HOUR, emailPerHour: RATE_LIMIT_EMAIL_PER_HOUR };
