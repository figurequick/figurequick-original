// trial-reminder.js — daily Pro trial-expiry reminders (P1-2).
// Netlify Scheduled Function: runs once a day (see netlify.toml
// [functions."trial-reminder"] and the in-file config export below).
// Sends one reminder 3 days before a Pro trial code expires, to trials
// that have not been reminded yet (reminderSent on the license record).
//
// Also callable over plain HTTP for a manual run — the operation is
// idempotent (a trial is reminded at most once), so an unauthenticated
// trigger cannot re-send anything: the worst it can do is run the scan
// early. No admin secret is required for that reason.
'use strict';

const lib = require('./lib');

function json(statusCode, obj) {
  return {
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(obj),
  };
}

exports.handler = async (event) => {
  let stores = null;
  let mailer = null;
  try {
    stores = lib.realStores(event);
    mailer = lib.mailerFromEnv(process.env);
    // Brevo credentials missing: no reminder can go out at all. Alert Jacob
    // once via lib.alertOnce (flag 'trial-reminder-brevo-missing', Brevo
    // email to contact@figurequick.com, at most once per flag) and report
    // not-configured instead of silently returning ok with zero reminders.
    // NOTE: alertOnce itself sends through Brevo, so while BREVO_API_KEY is
    // missing the alert email cannot actually be delivered either — the
    // attempt is logged loudly below and the run reports the misconfiguration.
    if (!process.env.BREVO_API_KEY) {
      console.error('trial-reminder: BREVO_API_KEY is not set — Pro trial reminders cannot be sent');
      try {
        await lib.alertOnce(stores, mailer, 'trial-reminder-brevo-missing', lib.missingCredentialJacobEmail({
          service: 'Brevo (trial reminders)',
          envVar: 'BREVO_API_KEY',
          detail: 'Pro trial-expiry reminders are skipped because BREVO_API_KEY is not set in Netlify. Set it and reminders resume on the next daily run — no redeploy needed.',
        }));
      } catch (alertErr) {
        console.error('trial-reminder brevo-missing alert failed', alertErr);
      }
      return json(200, { ok: false, error: 'brevo_not_configured' });
    }
    const result = await lib.sendTrialReminders({ stores, mailer });
    // A reminder send failure is retried on the next daily run while the
    // trial is still inside the 3-day window (lib only marks reminderSent
    // after a successful send) — but Jacob is alerted once so a silently
    // failing Brevo send does not go unnoticed.
    if (result.failures && result.failures.length) {
      try {
        await lib.alertOnce(stores, mailer, 'trial-reminder-send-failed', lib.missingCredentialJacobEmail({
          service: 'Brevo (trial reminders)',
          envVar: 'BREVO_API_KEY',
          detail: 'Trial reminder email failed for: ' + result.failures.join(', ') + '. The trials will be retried on the next daily run while still inside the 3-day window.',
        }));
      } catch (alertErr) {
        console.error('trial-reminder send-failed alert failed', alertErr);
      }
    }
    return json(200, { ok: true, ...result });
  } catch (err) {
    console.error('trial-reminder failed', err);
    // Best-effort run-failure alert (only possible when stores/mailer were
    // actually obtained — e.g. a Blobs read failed mid-scan).
    if (stores && mailer && process.env.BREVO_API_KEY) {
      try {
        await lib.alertOnce(stores, mailer, 'trial-reminder-run-failed', lib.missingCredentialJacobEmail({
          service: 'Brevo (trial reminders)',
          envVar: 'BREVO_API_KEY',
          detail: 'The trial-reminder run failed: ' + String(err && err.message ? err.message : err).slice(0, 300),
        }));
      } catch (alertErr) {
        console.error('trial-reminder run-failed alert failed', alertErr);
      }
    }
    return json(500, { ok: false, error: 'handler error' });
  }
};

// In-file schedule (read from the bundle by Netlify on deploy). The
// netlify.toml entry carries the same schedule for CLI deploys.
exports.config = { schedule: '@daily' };
