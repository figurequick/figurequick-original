// stripe-webhook.js — Stripe webhook endpoint for FigureQuick post-sale automation.
// Receives checkout.session.completed, customer.subscription.deleted,
// invoice.payment_failed, customer.subscription.updated (plan switches),
// charge.refunded and charge.dispute.created (license revocation),
// invoice.upcoming and invoice.paid (renewal reminders + confirmations).
// Verifies the Stripe signature (no Stripe SDK),
// provisions Pro codes / white-label keys / sponsorship notifications and
// delivers them by Brevo email. Idempotent: Stripe retries reuse the stored
// license instead of issuing a second one.
//
// Deploy note: this only goes live with a Netlify CLI deploy
// (`netlify deploy --prod`). Drag-and-drop zip deploys do NOT deploy functions.
'use strict';

const lib = require('./lib');
const founderEvents = require('./_founder-events');
const founderNotify = require('./_founder-notify');

// Founder-dashboard hook (non-blocking, never changes the response):
// after a Stripe event is handled, log it as a founder event and alert
// Jacob for the revenue-critical types. Failures here are swallowed.
async function founderHook(event, parsed, result) {
  try {
    const type = parsed.type;
    const obj = (parsed.data && parsed.data.object) || {};
    const email = obj.customer_email
      || (obj.customer_details && obj.customer_details.email)
      || obj.email || null;
    const amountCents = Number.isFinite(Number(obj.amount_total))
      ? Number(obj.amount_total)
      : (Number.isFinite(Number(obj.amount_due)) ? Number(obj.amount_due) : null);
    let category = null;
    let kind = null;
    let title = null;
    if (type === 'checkout.session.completed') {
      category = result && result.trial ? 'trial' : 'sale';
      kind = category;
      title = (category === 'trial' ? 'New Pro trial started' : 'New sale') + (email ? ' — ' + email : '');
    } else if (type === 'customer.subscription.deleted') {
      category = 'cancellation'; kind = 'cancellation';
      title = 'Subscription cancelled' + (email ? ' — ' + email : '');
    } else if (type === 'invoice.payment_failed') {
      category = 'payment_failure'; kind = 'payment_failure';
      title = 'Payment failed' + (email ? ' — ' + email : '');
    } else if (type === 'charge.refunded') {
      category = 'refund'; kind = 'refund';
      title = 'Refund issued' + (email ? ' — ' + email : '');
    } else if (type === 'charge.dispute.created') {
      category = 'dispute'; kind = 'dispute';
      title = 'Charge dispute opened' + (email ? ' — ' + email : '');
    }
    if (!category) return;
    const stores = lib.realStores(event);
    await founderEvents.logFounderEvent(stores, {
      threadId: parsed.id || ('stripe:' + type + ':' + Date.now()),
      category,
      type: 'stripe:' + type,
      direction: 'inbound',
      email,
      subject: title,
      amountCents,
      plan: result && result.product ? String(result.product) : null,
      metadata: { stripeEventId: parsed.id || null, stripeEventType: type },
    });
    if (kind) {
      await founderNotify.notifyFounder(process.env, stores, {
        kind,
        title,
        body: 'Stripe event: ' + type + (email ? '\nCustomer: ' + email : '')
          + (amountCents != null ? '\nAmount: $' + (amountCents / 100).toFixed(2) : '')
          + (result && result.product ? '\nProduct: ' + result.product : ''),
        url: 'https://figurequick.com/hq/',
      });
    }
  } catch (err) {
    console.error('stripe-webhook founder hook failed', err && err.message ? err.message : err);
  }
}

function header(event, name) {
  const headers = event.headers || {};
  const wanted = name.toLowerCase();
  for (const k of Object.keys(headers)) {
    if (k.toLowerCase() === wanted) return headers[k];
  }
  return undefined;
}

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') {
    return { statusCode: 405, body: 'Method not allowed' };
  }
  const secret = process.env.STRIPE_WEBHOOK_SECRET;
  if (!secret) {
    console.error('STRIPE_WEBHOOK_SECRET is not set');
    return { statusCode: 500, body: 'webhook secret not configured' };
  }
  const rawBody = event.isBase64Encoded
    ? Buffer.from(event.body || '', 'base64').toString('utf8')
    : (event.body || '');
  const signature = header(event, 'stripe-signature');
  if (!lib.verifyStripeSignature(rawBody, signature, secret)) {
    console.error('Stripe signature verification failed');
    return { statusCode: 400, body: 'invalid signature' };
  }
  let parsed;
  try {
    parsed = JSON.parse(rawBody);
  } catch (e) {
    return { statusCode: 400, body: 'invalid JSON' };
  }
  try {
    const result = await lib.handleStripeEvent(parsed, { env: process.env, event });
    await founderHook(event, parsed, result);
    return { statusCode: 200, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(result) };
  } catch (err) {
    console.error('webhook handling failed', err);
    try {
      await founderEvents.logFounderEvent(lib.realStores(event), {
        category: 'system_error',
        type: 'stripe_webhook_error',
        subject: 'stripe-webhook handler error',
        message: String(err && err.message ? err.message : err).slice(0, 1000),
        metadata: { stripeEventType: parsed && parsed.type ? parsed.type : null },
      });
    } catch (logErr) { console.error('system_error log failed', logErr); }
    return { statusCode: 500, body: 'handler error' };
  }
};
