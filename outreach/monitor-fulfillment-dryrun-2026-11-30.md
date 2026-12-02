# FigureQuick Reply Monitor + Paid Fulfillment — Dry-Run Report (c) & (d)

**Date:** Mon Nov 30, 2026 (~13:36–13:50 CST)
**Scope:** Phase 5 Jobs 3–4 + Phase 6 dry-run items (c)–(d) of the Nov 30, 07:31 AM order.
**Mode:** DRY-RUN ONLY. **Zero live sends, zero label changes, zero CRM writes, zero
files created by the tests.** No edits to `site/` HTML/CSS/JS or `netlify/functions/`;
21/21 protected files verified still `chmod 444` at the end of this run.

## Deliverables

| File | Purpose |
|---|---|
| `outreach/fq_outreach_common.py` | Shared helpers: copy-guard send path, From enforcement, send-as verification, Gmail CLI wrappers, brand-hex extraction (Check 4), CMS detection (Check 5), embed-snippet builders, tracker/suppression CSV helpers. Contains **no email-template strings**. |
| `outreach/reply_monitor.py` | Job 3 — inbox/reply monitor (poll every 30 min). Classifier + routing + Template I/J sends + suppression + CRM updates. `--dry-run` default; `--live` performs; `--synthetic-test` runs dry-run (c) offline. |
| `outreach/fulfillment.py` | Job 4 — paid fulfillment (poll every 15 min). Conversion detection, CRM match/organic extraction, 23-column customer row, Template K send, Template L schedule (+3d). `--dry-run` default; `--live` performs; `--synthetic-test` runs dry-run (d) offline. |

## Standing rules enforced in both scripts

### 1. Send side — FROM contact@figurequick.com ONLY (Jacob, Nov 30)
- Every `+send` / `+reply` / `+draft` call passes `--from contact@figurequick.com`.
  The low-level `send_email()` asserts `FROM_ADDRESS == "contact@figurequick.com"`
  before building any command and raises `BlockedSendError` otherwise.
- Before any live send, `verify_send_as()` calls
  `users settings sendAs list` and requires an entry with
  `sendAsEmail == contact@figurequick.com` and `verificationStatus == "accepted"`.
  Any failure FAILS LOUDLY (exact reason logged, nothing sent).
- Every dry-run log line shows the From address, e.g.:
  `[SEND] From: contact@figurequick.com | To: dominick@dominickprevete.com | Subject: Re: DSCR calculator for Dominick Prevete | … NOT sent (dry-run).`
- Evidence the alias is live: the 201 Nov-20 batch sends already carry
  `From: FigureQuick <contact@figurequick.com>` (verified via message metadata
  Nov 30, 07:36 CST). Live API verification of the sendAs list was NOT possible
  in this attempt — see Limitations.

### 2. Receive side — TO contact@figurequick.com ONLY (Jacob, Nov 30)
- Exact poll queries used by both scripts:
  - Reply monitor (Job 3):
    `label:FigureQuick-Outreach -from:me to:contact@figurequick.com`
  - Fulfillment (Job 4):
    `label:FigureQuick-Outreach/4-Converted-Clients to:contact@figurequick.com`
- Every candidate message is re-checked on its `To` header (must contain
  `contact@figurequick.com`) before any classification/action; anything else is
  skipped with the reason logged. The monitor additionally verifies the thread's
  outbound was sent FROM `contact@figurequick.com` before any auto-send; if
  unverifiable, the send is replaced by a locked-draft + Jacob alert.
- Fulfillment additionally requires `From` to be `stripe.com` or
  `contact@figurequick.com` (Filter 3). Buyer-addressed receipts/keys do NOT
  count as conversion signals under this rule — the admin copy addressed to
  `contact@figurequick.com` is the signal.

### 3. Copy lock — Templates A–L ONLY (Jacob, Nov 30)
- Neither script contains any inline email-template string (verified by grep:
  zero hits for "Glad you liked it", "Totally fair", "Welcome to FigureQuick",
  "Checking in—did the calculator" across all three files).
- No kit-markdown parsing. Every outbound email is rendered by template ID
  from `outreach/templates.json` (chmod 444, SHA-256
  `bd7855aa4281dc8071b6b5216dfa567f7bc15eeb20083acff345404e7b2f89b4`)
  through `copy_guard.validate_send(template_id, variables, prospect=None)`,
  which checks the locked hash, 0 unresolved `{{...}}` tokens, non-empty
  variables, and — for preview templates A–H — `Brand_Hex_Verified == TRUE`
  and `Preview_Visual_Verified == PASS`. Any failure raises `CopyGuardError`
  → the scripts convert it to `BlockedSendError` (HARD BLOCK, nothing sent).
- `copy_guard.py` self-check passes; its unit test suite passes in this
  environment: **23 passed, 0 failed** (`outreach/test_copy_guard.py`).
- Custom technical questions: NEVER improvised. The monitor saves a draft of
  locked Template I (only if it validates fully) under
  `FigureQuick Outreach/2-Warm-Replies` and logs `ALERT FOR JACOB`. If even a
  locked draft cannot be rendered validly (e.g. no verified Brand_Hex / CMS),
  no draft is saved — label + alert only, Jacob answers directly.

## Gmail groundwork verified (read-only, before the rate limit)

- All 7 hub labels exist (resolved via `users labels list`, Nov 30 07:36 CST):
  `FigureQuick Outreach` = Label_1, `…/1-Sent` = Label_2,
  `…/2-Warm-Replies` = Label_3, `…/3-Follow-Up-Due` = Label_4,
  `…/4-Converted-Clients` = Label_5, `…/5-Free-Embed-Backlinks` = Label_6,
  `…/6-Bounced-OptOut` = Label_7.
- Label query syntax confirmed against Google's own docs (spaces → hyphens,
  slash for nested labels) and live: `label:FigureQuick-Outreach` returns the
  201 Nov-20 sent messages; adding `-from:me` correctly returns 0 (all labeled
  mail so far is outbound — no inbound replies yet). `users messages list`
  with `labelIds: ["Label_1"]` also returns 201; `Label_5` returns 0.
- Gmail Filters: **0 exist yet** (main chat's Phase 1 work still in flight at
  check time). The scripts do not depend on filters — they poll by label +
  `to:` scope and re-check headers.
- CLI request shapes validated via the CLI's own `--dry-run` (no live calls):
  `users messages modify` → `POST /gmail/v1/users/me/messages/{id}/modify`
  with `{addLabelIds, removeLabelIds}`; `+reply` → threaded multipart POST;
  `+send` → `POST /upload/gmail/v1/users/me/messages/send`.
- Embed snippet formats taken from the live site (read-only):
  free = `<iframe src="https://figurequick.com/<slug>.html?embed=1&accent=<HEX>" width="100%" height="600" style="border:0" title="<Title> — FigureQuick" loading="lazy"></iframe>`;
  paid = same with `&wl=YOUR-LICENSE-KEY`, height 680, `border:1px solid #243252;border-radius:14px;`
  (matches `site/white-label.html` customizer output).

## Dry-run (c) — reply classifier on 4 synthetic replies

Command: `python3 reply_monitor.py --synthetic-test` → exit 0, **4/4 routed as expected**.
Zero Gmail calls. Rendering used the REAL locked `templates.json` + REAL
`copy_guard.py`. Brand resolution used a deterministic stub
(hex `1F6FEB`, CMS WordPress) — the live extractor is proven separately below.

| # | Synthetic reply | Classified | Route (proven in dry-run log) |
|---|---|---|---|
| 1 | Dominick Prevete: "Yes — this looks great. How much is the unbranded version? Send it over, I'm interested." | `warm` (matched: how much, send it, interested, i'm in, yes) | Label `FigureQuick Outreach/2-Warm-Replies` (Label_3) → send Template I, From `contact@figurequick.com`, in-thread reply → CRM `Status=replied_warm`, `Reply_Sentiment=Warm`, `Next_Action=Template I sent — await signup` |
| 2 | Nelly F Fitness: "this is too expensive … I only want the free version — can you send the free embed snippet?" | `free_only` (matched: too expensive, free version) | Label `FigureQuick Outreach/5-Free-Embed-Backlinks` (Label_6) → send Template J with free iframe snippet, From `contact@figurequick.com` → CRM `Status=replied_free_only`, `Reply_Sentiment=Free-Only` |
| 3 | SBA Loan Guy: "Please unsubscribe me and do not contact me again." | `unsubscribe` (matched: unsubscribe, do not contact) | Suppress `info@sbaloanguy.com` (Unsubscribed) → Label `FigureQuick Outreach/6-Bounced-OptOut` (Label_7) → CRM `Status=suppressed` → **NO send** |
| 4 | mailer-daemon: "Delivery Status Notification (Failure) … dominick@dominickprevete.com … 550 5.1.1" | `bounce` (matched: delivery status notification, delivery to the following recipient failed, account does not exist) | Suppress **`dominick@dominickprevete.com`** (the FAILED recipient parsed from the body — NOT mailer-daemon) (Bounced) → Label_7 → CRM row for Dominick Prevete `Status=suppressed` → **NO send** |

Classifier precedence (documented in code): bounce > unsubscribe > free_only >
warm > unclassified. A warm reply that also asks a custom technical question
routes to `custom_question` (locked-Template-I draft + Jacob alert, never
auto-send); an unmatched reply with a "?" does the same; an unmatched reply
with no question is logged for manual review with no action.

### Rendering proof — Template I (case 1, via copy guard)
Subject: `Re: DSCR calculator for Dominick Prevete` — body 812 chars, 0 unresolved tokens:
```
Hi Dominick,

Glad you liked it—here's how it works:

- **White-Label Professional ($29/mo or $290/yr — save 2 months):** Completely unbranded embed matched to Dominick Prevete's exact colors (`1F6FEB`), with access to all 19 FigureQuick calculators on your site.
- **White-Label Agency ($79/mo or $790/yr — save $158/yr):** Same unbranded access across up to 5 websites.

You can activate your license key in 60 seconds here (your key and receipt send automatically right after checkout):
https://figurequick.com/white-label.html

As soon as you sign up, I'll also email you your ready-to-paste WordPress embed snippet pre-styled for Dominick Prevete. And if you'd rather test the free version first, you can grab the free embed code straight from any calculator page anytime.

— Jacob Levy
Founder, FigureQuick
```

### Rendering proof — Template J (case 2, via copy guard)
Subject: `Re: TDEE & macro calculator for Nelly F Fitness` — body 649 chars, 0 unresolved tokens:
```
Hi Nelly,

Totally fair—you're welcome to use the free version on Nelly F Fitness for as long as you want. Here is your ready-to-paste embed snippet (works right inside a WordPress HTML/Code block):

<iframe src="https://figurequick.com/tdee-macro-calculator.html?embed=1&accent=1F6FEB" width="100%" height="600" style="border:0" title="TDEE & Macro Calculator — FigureQuick" loading="lazy"></iframe>

It runs 100% in the browser with no popups or competitor ads—it just keeps the small "Powered by FigureQuick" credit underneath. Let me know once it's live if you'd like me to double-check how it looks on mobile.

— Jacob Levy
Founder, FigureQuick
```

### Live brand-extraction evidence (real site, plain HTTPS, no Gmail)
`dominickprevete.com` → hex **`0A2540`** (source: live site `<meta theme-color>`,
contrast-checked) | CMS **Custom** | fetch HTTP 200. (The synthetic cases used
the `1F6FEB` stub for determinism; the extractor itself is proven live here.)

## Dry-run (d) — conversion fulfillment on a synthetic conversion

Command: `python3 fulfillment.py --synthetic-test` → exit 0, **PASS**.
Zero Gmail calls. Synthetic admin copy: Alex Morgan, `alex@sunsetmortgageco.com`,
Sunset Mortgage Co, White-Label Professional, $29.00/month,
`cus_TEST1234` / `sub_TEST5678`, key `FIGUREQUICK-WL-2026-TEST1234` (fake).

- Parse assertions ALL PASS: buyer, plan, $29.00, Monthly, cus/sub IDs,
  License_Key_Last4 = `1234`, name = Alex Morgan.
- Tracker match: none → acquisition_source = `organic`; brand extraction via
  stub (hex `0E7490`, CMS WordPress) — the live extractor is proven in (c).
- Template K rendered via the REAL copy guard (COPY-GUARD PASS logged),
  From `contact@figurequick.com`, subject
  `Your unbranded Sunset Mortgage Co calculator embed kit + receipt details`,
  body 1,534 chars, NOT sent. Jacob alert logged:
  `NEW PAYING CLIENT: Alex Morgan — White-Label Professional — $29.00 — Onboarding kit delivered & logged in CRM.`
- Template L validated via the copy guard and scheduled for **2026-12-03**
  (Conversion_Date + 3 days), subject
  `Re: Your unbranded Sunset Mortgage Co calculator embed kit + receipt details`.

### Rendering proof — Template K (via copy guard)
```
Hi Alex,

Welcome to FigureQuick—thank you for signing up for **White-Label Professional**!

Your Stripe payment receipt and license key email have already been sent to alex@sunsetmortgageco.com. To save you time, here is your ready-to-paste unbranded embed snippet pre-matched to Sunset Mortgage Co's brand color (`0E7490`)—just replace `YOUR-LICENSE-KEY` with the key from your license email:

<iframe src="https://figurequick.com/mortgage-calculator.html?embed=1&wl=YOUR-LICENSE-KEY&accent=0E7490" width="100%" height="680" style="border:1px solid #243252;border-radius:14px;" loading="lazy"></iframe>

**Quick 60-Second Install (WordPress):**
1. Open the page where you want the calculator to appear.
2. Add a **Custom HTML** / **Embed Code** block.
3. Paste the snippet above and publish—it auto-sizes cleanly on desktop and mobile with zero FigureQuick branding.

**Your Account & All 19 Calculators:**
- Swap the calculator slug in the URL anytime to embed any of our 19 calculators (`mortgage-calculator`, `dscr-calculator`, `sba-loan-calculator`, `brrrr-calculator`, `tdee-macro-calculator`, `coast-fire-calculator`, and more).
- Manage billing, invoices, or download past receipts anytime via your Stripe Customer Portal:
  https://pay.figurequick.com/p/login/6oU7sK1ve5xUfHC4WUfYY00

Reply directly to this email with the URL once it's live (or if you want me to generate snippets for any of the other 18 calculators)—I'm happy to inspect it on mobile for you.

Best,
Jacob Levy
Founder, FigureQuick
https://figurequick.com
```

### Complete 2_Converted_Customers row (23 columns, generated)
| Column | Value |
|---|---|
| Customer_ID | CUS-20261130-001 |
| Conversion_Date | 2026-11-30 |
| Contact_Full_Name | Alex Morgan |
| Company_Brand | Sunset Mortgage Co |
| Email | alex@sunsetmortgageco.com |
| Website_URL | https://sunsetmortgageco.com |
| Plan_Tier | White-Label Professional |
| Billing_Interval | Monthly |
| Amount_USD | 29.00 |
| MRR_Equivalent | 29.00 |
| Stripe_Customer_ID | cus_TEST1234 |
| Stripe_Sub_ID | sub_TEST5678 |
| License_Key_Last4 | 1234 (full key NEVER stored — asserted absent from the row JSON) |
| Calculators_Requested | all 19 |
| Brand_Hex | 0E7490 |
| CMS_Platform | WordPress |
| Onboarding_Email_Sent_Date | (empty in dry-run; set on live send) |
| Embed_Live_URL | (empty — not live yet) |
| Day3_Checkin_Date | 2026-12-03 |
| Receipt_Portal_Confirmed | pending |
| Acquisition_Source | organic |
| Gmail_Thread_Link | synthetic-test (no thread) |
| Notes | (empty — K not blocked) |

Template L scheduled entry: `send_date 2026-12-03`, subject as above, body
opens `Hi Alex,` — 0 unresolved tokens.

### Cleanup proof
The fulfillment test snapshots the whole `outreach/` directory (SHA-256 per
file) before and after and asserts byte-identical; it also asserts
`converted-customers.csv`, `scheduled-fulfillment.json`, and
`fulfillment-state.json` were NOT created. Verified after both tests:
none of `converted-customers.csv`, `scheduled-fulfillment.json`,
`monitor-state.json`, `fulfillment-state.json` exist; `suppression.csv`
contains 0 synthetic addresses; `prospect-tracker.csv` unmodified by the
tests (dry-run writes nothing).

## Limitations / what was NOT proven in this attempt

1. **Gmail connector rate limit (hard stop, this attempt).** A `+triage` call at
   ~07:37 CST returned `connector_rate_limited` with `terminal_for_attempt:
   true` (201 weighted units used). Per the hard-stop rule, NO further Gmail
   calls were made in this attempt. Consequences:
   - The real `--dry-run` poll (read-only triage) was NOT executed — only the
     offline `--synthetic-test` paths ran. First live run should be
     `reply_monitor.py --dry-run` / `fulfillment.py --dry-run`, then `--live`.
   - The nested-label query `label:FigureQuick-Outreach/4-Converted-Clients`
     was NOT live-tested (that was the rate-limited call). The documented
     syntax (slash for nested labels) is used, AND `fulfillment.py` falls back
     to `users messages list` with the resolved label ID (Label_5) when triage
     returns nothing — that list path WAS verified live (Label_5 → 0 messages).
   - The send-as alias was NOT live-verified via `users settings sendAs list`
     this attempt (the check is implemented in `verify_send_as()` and runs
     before any live send). Supporting evidence only: the Nov-20 batch already
     sent from `contact@figurequick.com`.
2. **Live preview verification (Playwright) is out of scope here** — it belongs
   to Job 1 / Phase 3 (`research_prospects.py`, main chat's parallel work).
   These two scripts consume `Preview_Visual_Verified` / `Brand_Hex_Verified`
   from the tracker; they do not run Playwright.
3. **Wave 1 tracker rows currently have blank `Brand_Hex` / `CMS_Platform`**
   (`Brand_Hex_Verified=FALSE`, `Preview_Visual_Verified` blank). At runtime the
   scripts extract both live from the prospect's website (Check 4/5 — proven
   above on dominickprevete.com); if extraction fails, Template I/K sends are
   HELD (label + Jacob alert) rather than sent with a guessed color.
4. **The conversion parser is best-effort.** Real Stripe receipt / admin-copy
   formats may differ from the synthetic fixture; unparseable signals are
   logged and skipped (never fabricated). The first real conversion should be
   watched in `--dry-run` and the parser tightened if fields come back empty.
5. **Keyword classifier edge cases.** Substring matching can over-match
   (e.g. "i'm in" fires inside "i'm interested" — harmless, still warm). A
   reply that is BOTH warm and free-only routes free-only (Template J), by
   design — the budget objection is the more specific intent.

## Running live (when Jacob approves)

```bash
cd ~/workspace/feepilot-calcvault/outreach
python3 reply_monitor.py --dry-run        # read-only poll, logs the plan
python3 reply_monitor.py --live           # performs labels/sends/CRM writes
python3 fulfillment.py --dry-run
python3 fulfillment.py --live
python3 reply_monitor.py --synthetic-test # offline regression (no Gmail)
python3 fulfillment.py --synthetic-test   # offline regression (no Gmail)
```

Suggested cron (Phase 5): Job 3 `reply_monitor.py --live` every 30 min;
Job 4 `fulfillment.py --live` every 15 min. Both are idempotent via the
processed-IDs state files (`monitor-state.json`, `fulfillment-state.json`).
