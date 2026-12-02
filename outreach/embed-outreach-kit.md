# FigureQuick Embed Outreach Kit — PRIVATE

**Do not publish this folder.** `outreach/` lives at the project root, outside
`site/`, so it is never deployed to figurequick.com. It is a template kit for
Jacob to use in one-to-one outreach only.

## PERMANENT STANDARD — verbatim Templates A–L (Jacob, Nov 30, 2026, 07:31 order)

Templates A–L below are the **permanent mandatory outreach copy for EVERY
future outreach wave and every automated touchpoint**, replacing ALL older
templates (including the Templates A–H standard set Nov 30, 07:20 AM). Use
them word for word — substitute ONLY the bracketed variables (`{{NAME}}`,
`{{BRAND}}`, `{{PREVIEW_URL}}`, `{{BRAND_HEX}}`, `{{CMS}}`, `{{CALC_NAME}}`,
`{{PLAN_TIER}}`, `{{EMBED_SNIPPET}}`, `{{FREE_EMBED_SNIPPET}}`, `{{EMAIL}}`,
`{{ORIGINAL_SUBJECT}}`). Never rewrite, paraphrase, or add marketing fluff.

Standing rules for every outreach run and every automated send:
- SENDER + RECEIVER ADDRESS (permanent, Jacob Nov 30, 2026): this workflow
  uses contact@figurequick.com ONLY — every email it sends goes FROM
  contact@figurequick.com (Gmail send-as alias; pass
  `--from contact@figurequick.com` on every send), and it only reads, labels,
  or acts on mail addressed TO contact@figurequick.com (outreach replies,
  Stripe conversion mail). It never sends from, and never processes mail
  addressed to, pro.flowify@gmail.com or any other address. (Replies route
  to contact@figurequick.com because that is the From address; its mail
  lands in the Gmail mailbox since contact@ is not a Google account, but
  all workflow polling is scoped to to:contact@figurequick.com.) Verified
  Nov 30: the Nov 20 batch sends already went from contact@figurequick.com,
  so the alias is live. If a send would go out from any other From address,
  fail loudly and send nothing.
- Never open with "I'm Jacob Levy..." — lead immediately with the prospect's
  brand and live preview so the mobile inbox snippet hooks them.
- Never include pricing in Email #1 — hold pricing for Template I once they
  reply with interest.
- `{{NAME}}` = prospect's first name, or `"there"` for generic inboxes like
  `info@` or `hello@`.
- `{{CMS}}` = the prospect's verified platform (WordPress, Squarespace, Wix,
  Webflow, Shopify, or Custom) — never guess it; use only the CRM-verified
  value.
- `{{BRAND_HEX}}` = the prospect's verified 6-digit brand hex (with `#` in
  Template I/K copy, e.g. `#059669`; without `#` in preview URLs).
- Never send a follow-up to FatFIRE (Template E is one-touch only). Never send
  Template G or H to any Template E prospect.
- Template G (Day-4 bump) goes ONLY 4 days after Email #1, ONLY if no reply,
  and ONLY after Jacob's approval (or via the paced sender's due-follow-up
  queue once the sender is live).
- Template H (Day-9 breakup) goes ONLY 9 days after Email #1, ONLY if no
  reply. After H, the prospect is closed (`closed_no_reply`) — no further
  outreach.
- Template I (warm reply / pricing) sends when a prospect replies "yes", asks
  pricing, or shows interest. If they asked a custom technical question not
  covered by Template I, stage a high-priority draft and alert Jacob instead.
- Template J (free-only / budget objection) sends when a prospect says "too
  expensive" or only wants the free version.
- Template K (paid delivery) sends within 5 minutes of a Stripe conversion.
- Template L (day-3 check-in) sends on Conversion_Date + 3 days.
- PRE-SEND HARD GATE (zero exceptions): no email is sent to a prospect unless
  Brand_Hex is a valid 6-digit hex AND Brand_Hex_Verified == TRUE AND
  Preview_HTTP_200 == 200 AND Preview_Visual_Verified == PASS AND the email
  and root domain are NOT in 3_Suppression_OptOut AND the prospect has 0
  replies in Gmail. Any failure = HARD SKIP, Status = preview_failed, reason
  in Notes.

## How to use

1. Pick a real prospect and fill in one row of `1_Prospects_Pipeline` in the
   CRM Sheet (`FigureQuick Outreach & Client CRM`) — the local mirror is
   `outreach/prospect-tracker.csv`. Never email a placeholder address.
2. Copy the matching template below and replace ONLY the placeholders.
   - Build the preview URL as
     `https://figurequick.com/white-label.html?brand={{BRAND}}&calc={{CALC_KEY}}&color={{BRAND_HEX}}`
     with the brand URL-encoded and the hex WITHOUT the `#`. Omit the color
     parameter ONLY until Brand_Hex is verified — never send a preview with a
     guessed or blank color.
   - Use the exact short key accepted by white-label.html CALC_MAP:
     mortgage, dscr, sba-loan, brrrr, rental-cash-flow, profit-margin, sip,
     coast-fire, or tdee-macro.
3. The preview link opens a live personalized white-label preview of that
   calculator in the prospect's name and colors — no sign-up, no code.
4. Email #1 never mentions pricing. The only ask is the unbranded embed
   snippet to test. Pricing appears ONLY in Template I, after the prospect
   replies with interest.

---

### TOUCHPOINT 1 — DAY 0 INITIAL OUTREACH (65–80 WORDS, ZERO PRICING IN EMAIL #1)

#### TEMPLATE A — MORTGAGE BROKERS (`calc=mortgage`)
Subject: Mortgage calculator for {{BRAND}}

Hi {{NAME}},

I put together a live preview of a PITI + PMI & HOA mortgage calculator matched to {{BRAND}}'s colors so you can see how it looks on your site:

{{PREVIEW_URL}}

It runs 100% in the browser (no popups or lead-stealing ads) and drops into {{CMS}} with one line of code.

Want me to send over the unbranded embed snippet so you can test it on a page?

— Jacob Levy
Founder, FigureQuick
https://figurequick.com

---

#### TEMPLATE B — DSCR & REAL ESTATE INVESTOR LENDERS (`calc=dscr`)
Subject: DSCR calculator for {{BRAND}}

Hi {{NAME}},

I mocked up a live preview of a DSCR calculator matched to {{BRAND}}'s colors so you can see how it feels embedded on your site:

{{PREVIEW_URL}}

Borrowers can plug in rent, expenses, vacancy, and debt service to check monthly NOI, cash flow, and 1.25x lender thresholds instantly—100% in the browser with no popups or competitor ads.

Want me to send over the unbranded embed snippet so you can test it on {{CMS}}?

— Jacob Levy
Founder, FigureQuick
https://figurequick.com

---

#### TEMPLATE C — SBA 7(a) LENDERS & BROKERS (`calc=sba-loan`)
Subject: SBA 7(a) calculator for {{BRAND}}

Hi {{NAME}},

I put together a live preview of an FY2026–FY2027 SBA 7(a) loan calculator matched to {{BRAND}}'s colors:

{{PREVIEW_URL}}

Unlike generic calculators, it applies the current guaranty fee schedule strictly to the guaranteed portion (85% up to $150k, 75% above $150k) and separates the upfront fee from the monthly payment so borrowers get accurate numbers before they call you.

Want me to send over the unbranded embed snippet to test on {{CMS}}?

— Jacob Levy
Founder, FigureQuick
https://figurequick.com

---

#### TEMPLATE D — COAST FIRE / INVESTING / BRRRR CREATORS (`calc=coast-fire`, `brrrr`, `rental-cash-flow`, `sip`, `profit-margin`)
Subject: {{CALC_NAME}} for {{BRAND}}

Hi {{NAME}},

I put together a live preview of a {{CALC_NAME}} matched to {{BRAND}}'s colors so you can see how it looks inside a post or resource page:

{{PREVIEW_URL}}

Readers get instant numbers 100% in the browser—zero sign-up walls, plus a one-click shareable scenario link and downloadable PNG chart.

Want me to send over the embed snippet so you can test it on {{CMS}}?

— Jacob Levy
Founder, FigureQuick
https://figurequick.com

---

#### TEMPLATE E — NO-PITCH / FATFIRE SITES (ONE-TOUCH FREE VALUE ONLY — NEVER FOLLOW UP)
Subject: Free Coast FIRE calculator for {{BRAND}} readers

Hi {{NAME}},

I know you don't reply to cold pitches, so nothing is for sale here.

I built a fast, privacy-first Coast FIRE calculator that runs 100% in the browser (no logins, no popups, no input tracking) with shareable scenario links and chart exports. Here's a quick preview with {{BRAND}} on it in case it's ever useful as a free reader resource:

{{PREVIEW_URL}}

Anyone can grab the free iframe embed straight from the calculator page in 30 seconds. No reply needed.

— Jacob Levy
Founder, FigureQuick
https://figurequick.com

---

#### TEMPLATE F — FITNESS & NUTRITION COACHES (`calc=tdee-macro`)
Subject: TDEE & macro calculator for {{BRAND}}

Hi {{NAME}},

I put together a live preview of a TDEE & Macro calculator matched to {{BRAND}}'s colors so you can see how it looks on your site:

{{PREVIEW_URL}}

Clients pick Male or Female (Mifflin-St Jeor), enter their stats and goal, and get their BMR, TDEE, and daily protein/carb/fat targets instantly in the browser—no popups or forced email walls.

Want me to send over the unbranded embed snippet to test on {{CMS}}?

— Jacob Levy
Founder, FigureQuick
https://figurequick.com

---

### TOUCHPOINT 2 — DAY 4 FOLLOW-UP BUMP (AUTO-SENT IF NO REPLY; NEVER FOR TEMPLATE E)

#### TEMPLATE G — DAY-4 BUMP
Subject: Re: {{ORIGINAL_SUBJECT}}

Hi {{NAME}},

Quick bump in case this got buried—did you get a chance to click the {{BRAND}} calculator preview?

{{PREVIEW_URL}}

Happy to send over either the free embed code or an unbranded version matched to your site colors if you'd like to test it.

— Jacob Levy

---

### TOUCHPOINT 3 — DAY 9 FINAL BREAKUP + FREE BACKLINK CAPTURE (AUTO-SENT IF NO REPLY; NEVER FOR TEMPLATE E)

#### TEMPLATE H — DAY-9 BREAKUP / FREE EMBED FALLBACK
Subject: Re: {{ORIGINAL_SUBJECT}}

Hi {{NAME}},

Last note from me so I don't clutter your inbox.

If an unbranded calculator isn't on your radar right now, you're still welcome to embed the free version on {{BRAND}} anytime (no account needed—it just keeps a small "Powered by FigureQuick" link underneath):

{{PREVIEW_URL}}

Wishing you a great rest of the month, and feel free to reply anytime if you ever want it unbranded.

— Jacob Levy
Founder, FigureQuick

---

### TOUCHPOINT 4 — AUTOMATED WARM-REPLY RESPONSES

#### TEMPLATE I — PROSPECT REPLIES "YES" / ASKS PRICING / SHOWS INTEREST
Subject: Re: {{ORIGINAL_SUBJECT}}

Hi {{NAME}},

Glad you liked it—here's how it works:

- **White-Label Professional ($29/mo with a 14-day free trial, or $290/yr — save 2 months):** Completely unbranded embed matched to {{BRAND}}'s exact colors (`{{BRAND_HEX}}`), custom CTA button linking straight to your booking/application page, URL pre-fill, and access to all 19 FigureQuick calculators.
- **White-Label Agency ($79/mo or $790/yr — save $158/yr):** Same unbranded access across up to 5 websites.

**Zero risk:** Cancel anytime in 1 click—nothing on your site ever breaks (it simply reverts to the free attribution version). And as one of our first founding clients, I'll match your colors and help drop it into {{CMS}} in 5 minutes free.

You can start your 14-day trial here (your license key emails automatically right after checkout):
[https://figurequick.com/white-label.html](https://figurequick.com/white-label.html)

And if you'd rather test the free version first, you can grab the free embed code straight from any calculator page anytime.

— Jacob Levy
Founder, FigureQuick

---

#### TEMPLATE J — PROSPECT SAYS "TOO EXPENSIVE" OR "ONLY WANT FREE"
Subject: Re: {{ORIGINAL_SUBJECT}}

Hi {{NAME}},

Totally fair—you're welcome to use the free version on {{BRAND}} for as long as you want. Here is your ready-to-paste embed snippet (works right inside a {{CMS}} HTML/Code block):

{{FREE_EMBED_SNIPPET}}

It runs 100% in the browser with no popups or competitor ads—it just keeps the small "Powered by FigureQuick" credit underneath. Let me know once it's live if you'd like me to double-check how it looks on mobile.

— Jacob Levy
Founder, FigureQuick

---

### TOUCHPOINT 5 — AUTOMATED PAID CUSTOMER DELIVERY, ONBOARDING & RECEIPT (TRIGGERED ON STRIPE CONVERSION)

#### TEMPLATE K — PAID CLIENT WHITE-GLOVE DELIVERY & INSTALL KIT
*(Sent automatically within 5 minutes of Stripe conversion—complements the instant `stripe-webhook.js` license key email and Stripe receipt.)*

Subject: Your unbranded {{BRAND}} calculator embed kit + receipt details

Hi {{NAME}},

Welcome to FigureQuick—thank you for signing up for **{{PLAN_TIER}}**!

Your Stripe payment receipt and license key email have already been sent to {{EMAIL}}. To save you time, here is your ready-to-paste unbranded embed snippet pre-matched to {{BRAND}}'s brand color (`{{BRAND_HEX}}`)—just replace `YOUR-LICENSE-KEY` with the key from your license email:

{{EMBED_SNIPPET}}

**Quick 60-Second Install ({{CMS}}):**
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

---

### TOUCHPOINT 6 — DAY 3 POST-PURCHASE CHECK-IN (RETENTION + EXPANSION)

#### TEMPLATE L — DAY-3 CLIENT CHECK-IN
Subject: Re: Your unbranded {{BRAND}} calculator embed kit + receipt details

Hi {{NAME}},

Checking in—did the calculator drop into {{BRAND}} cleanly?

If you want to adjust the accent color, resize the embed, or add a second calculator from the 19 included in your plan, just reply with the page link and I'll format the exact snippet for you.

— Jacob Levy

---

## Staging — 2026-11-29 (10 verified prospects, NO emails sent)

On 2026-11-29 the first 10 verified prospects were staged in
`prospect-tracker.csv` (Status `staged_verified`, replacing the first two
placeholder rows of each niche group). Source:
`~/workspace/your_files/outreach-prospects-verified-2026-11-29.csv` — every
name, email, website, calc key, and preview URL was copied exactly from that
file; preview URLs omit the color parameter (no colour was guessed) and
`Brand_Hex` is blank on all 10 staged rows. The other 20 tracker rows are
still placeholders. NO outreach emails were sent — stage only; the send
decision is still with Jacob.

Staged prospects:
- Mortgage Loan Officers: Casey Fleming (loanguide@outlook.com, calc=mortgage), Brandon Huynh (Brandon.H@LockItMtg.com, calc=mortgage).
- DSCR / Real Estate Investor Blogs: Dominick Prevete (dominick@dominickprevete.com, calc=dscr), Matt Mergo (Forest Hills Mortgage) (matt@foresthillsmortgage.com, calc=dscr).
- SBA Loan Brokers: SBA Loan Guy (info@sbaloanguy.com, calc=sba-loan), Adelante Group (info@adelantegroupsbf.com, calc=sba-loan).
- FIRE / Personal Finance Creators: The FIRE Pathway (hello@thefirepathway.com, calc=coast-fire), FatFIRE (hello@fatfire.com, calc=coast-fire).
- Fitness / Nutrition Coaches: Gut Check Coaching (thegutcheckcoaching@gmail.com, calc=tdee-macro), Nelly F Fitness (nelly.flaque@gmail.com, calc=tdee-macro).

## Staging addendum — 2026-11-30

- **CORRECTION — Matt Mergo HELD:** the Nov 29 "DEDUP COMPLETE … CLEAR TO
  SEND" note covered Batches 7–8 only. Matt was already emailed Fri Nov 20,
  2026, 11:10 AM CST (Gmail Sent id 1a1f9efc273bbf9a; master tracker
  status=sent, date_sent=2026-11-20) with the old Batch 1–4 pitch. His
  Template B draft is rendered for review only — send only if Jacob approves
  it as a follow-up. The other 9 Wave 1 prospects are clean first contacts.
- **Wave 2 staged Nov 30:** top 15 highest-fit unsent mortgage brokers from
  Batches 7–8 (Found-on-site email + named contact + independent broker,
  list order): Russell Stout, Joel (Champion), David J. Perez, Marshall
  Moody, Craig Turley, Tyler Arnaiz, Didier Malagies, Clint (High Lakes),
  Dave Stephens, Pauline (IND Mortgage), Brock Sheldon, Adriana Bates,
  Trish (Planted), Linda A. Turner, Kim Peterson. Deduped against Wave 1
  and the 224-row master tracker (125 sent / 99 not_sent) — 0 duplicates.
  All 15 preview URLs verified HTTP 200 Nov 30.
- **Templates A–H replaced the old kit templates on Nov 30, 2026 ~07:20**
  (permanent standard at the time). **Templates A–L replaced A–H on Nov 30,
  2026 ~07:35** (this order) — the current permanent standard above. The 25
  drafts rendered Nov 30 ~07:14 AM (old templates, pricing in Email #1) and
  ~07:20 AM (Templates A–F without {{CMS}} / color) are BOTH SUPERSEDED —
  re-render only after Brand_Hex + CMS verification, using Templates A–F
  above. Nothing has been sent.
- **CRM live Nov 30:** Google Sheet `FigureQuick Outreach & Client CRM`
  (https://docs.google.com/spreadsheets/d/1vM-Ik3RCKeu_TquOaLjKBhhqipHbNMrLrzWaitGxDZA/edit)
  with 3 tabs; Tab 1 seeded with 54 rows (Wave 1 10 + Batches 7–8 44),
  Tab 3 with 125 already-contacted suppression rows. Local mirror:
  `outreach/prospect-tracker.csv` (28-col schema, 54 rows).

## Tracking

Log every send in `1_Prospects_Pipeline` (CRM Sheet + local mirror):
set `Status`, fill `Touch_1_Date` / `Touch_2_Date` / `Touch_3_Date`,
`Next_Action_Date`, and `Gmail_Thread_Link`. Follow-up dates: Template G =
Touch_1 + 4 days (only if no reply; NEVER for FatFIRE / Template E);
Template H = Touch_1 + 9 days (only if no reply; NEVER for Template E).
After Template H, mark `closed_no_reply` and move on. When a prospect
replies with interest, present Template I (or stage a draft + alert Jacob
for custom technical questions). When a prospect converts, mark
`Status = converted`, stop all follow-ups, create the full
`2_Converted_Customers` row (License_Key_Last4 only — never a full key),
send Template K within 5 minutes, and schedule Template L for
Conversion_Date + 3 days.

---

## PERMANENT COPY LOCK — Templates A–L Only (Jacob, Nov 30, 2026)

- The ONLY authorized outreach copy is Templates A–L in
  `outreach/templates.json` (locked `chmod 444`, SHA-256
  `5dbfd4d4bc27f54420a267922c8c742de1ad9bf84bf48e10ff6ee8e7e3fa41a1`). This kit
  mirrors them verbatim.
- NEVER write ad-hoc, improvised, paraphrased, or AI-rewritten outreach
  emails. Never alter any subject line, opening sentence, body wording, CTA,
  or signature. Never open Touchpoint 1 with "I'm Jacob Levy..." or include
  pricing in Touchpoint 1. Never send Template G or H to Template E
  (No-Pitch / FatFIRE) prospects.
- Every automated sender renders ONLY by `template_id` (A–L) from
  `templates.json` through `outreach/copy_guard.py`, which hard-blocks on:
  SHA-256 mismatch, unresolved `{{...}}` tokens, missing/empty variables,
  or (for A–H) a failed Brand_Hex / Preview gate. No code path may construct
  outbound email strings inline or call an LLM to draft copy.
- Custom technical questions: do NOT improvise an auto-reply — save a draft
  in Gmail under `FigureQuick Outreach/2-Warm-Replies`, alert Jacob
  immediately, and wait for his approval.
- Copy changes ONLY on Jacob's explicit order: rebuild `templates.json` via
  `outreach/build_templates_json.py`, update the locked hash in
  `copy_guard.py` in the same change, re-run `outreach/test_copy_guard.py`
  (must be 0 failures), and re-lock `templates.json` `chmod 444`.
- Unit test proof (Nov 30, 2026): `outreach/test_copy_guard.py` — 23 passed,
  0 failed (12 valid renders + 11 hard-block cases: missing/empty variables,
  unknown/freeform template ids, tampered-file hash mismatch, 3 preview-gate
  failures).

---

## PROSPECTING RULE — Captcha Walls (Jacob, Nov 30, 2026)

- Never retry a site behind a captcha wall. A prospect whose site cannot be
  verified (captcha / challenge page) is dropped permanently — find another
  prospect that can be verified with ALL data needed for an accurate outreach
  email (verified email, brand color, CMS, working preview). Never guess any
  of it, and never retry the blocked site later without Jacob's explicit
  approval — ever.
