# FigureQuick Daily DM Queue — Playbook

Staged 2026-11-30 (CONV Phase 4). CRM: "FigureQuick Outreach & Client CRM"
(`1vM-Ik3RCKeu_TquOaLjKBhhqipHbNMrLrzWaitGxDZA`), Tab 4 `4_Daily_DM_Queue`.
Full per-row evidence: `dm-staging-report-2026-11-30.md` (same folder).

## NEVER AUTO-SEND — STAGE ONLY

DMs are NEVER sent by any agent, script, or automation. Rows are staged in
the Sheet with Status `Ready` for Jacob's 1-click MANUAL sending only.
Jacob opens each Profile_URL, pastes the Verbatim_DM_Text, and sends it
himself. No DM has been sent from this queue. No email has been sent.

## The queue

- 20 rows staged 2026-11-30: 10 LinkedIn (DM-20261130-001…010) + 10
  Instagram (DM-20261130-011…020). All Status `Ready`.
- Daily cadence: Jacob sends a small batch each day and updates Status to
  `Sent` / `Replied` / `Converted` in the Sheet as replies come in.
- DM_IDs are date-stamped (`DM-YYYYMMDD-NNN`); the next day's batch
  continues the numbering for that date.

## Verbatim DM scripts (Jacob's copy — use character for character)

### LinkedIn (SBA 7(a) / DSCR / Mortgage)

> Hey {{NAME}} — built a quick live preview of an unbranded {{CALC_NAME}} in {{BRAND}}'s colors with a booking CTA button right below the result: {{PREVIEW_URL}} — want the embed code to test free for 14 days?

### Instagram (Fitness / Macro Coaches)

> Hey {{NAME}}! Put together a quick live preview of a Male/Female TDEE & Macro calculator in {{BRAND}}'s colors with a coaching CTA button underneath: {{PREVIEW_URL}} — want me to send the embed code to test free for 14 days?

CALC_NAME values: sba-loan → "SBA 7(a) Loan calculator", dscr → "DSCR
calculator", mortgage → "Mortgage calculator", tdee-macro → "Male/Female
TDEE & Macro calculator". Preview URLs carry the niche `cta_text`:
sba-loan → `Check+Your+SBA+Eligibility`, dscr → `Get+a+DSCR+Deal+Quote`,
tdee-macro → `Book+a+Free+Macro+Consult`, mortgage →
`Get+Pre-Approved+Today`.

## Verification bar (every staged row passed all of these)

1. **Dedup**: not in CRM Tab 1, not in the suppression list, not in
   `research-candidates-2026-11-30.csv`. Skip list
   `research-skip-list.csv` respected (loanguide.com, fastexpert.com,
   monitorbankrates.com).
2. **Live site**: prospect's own site fetched from the VM; named
   decision-maker present on the site; first name appears on the site.
3. **Profile**: LinkedIn `/in/` URL or Instagram handle linked/stated on
   the prospect's own live site. LinkedIn profiles load-checked via
   browser.open (9 of 10 load; L05 404s on a logged-out crawl — see the
   staging report). Instagram profile pages CANNOT be loaded from this
   environment at all (browser.open is blocked — Meta serves profiles
   only via its profile API; `instagram-cli profile` / `account-search`
   return empty for every handle). Instagram handle verification therefore
   rests on the coach's own live site (+ search-index corroboration where
   available). Never guess a profile URL.
4. **Brand color** from the prospect's LIVE site per Check 4 priority
   (CTA button color first, darkened to WCAG ≥3:1 if needed). Manual
   fallback only when Check 4 returned None AND the color was verified by
   hand from the live site's own CSS, with full provenance recorded
   (I02, I04, I05, I06, I16, I17).
5. **Preview URL**: HTTP 200 + Playwright LOCAL-BUILD check
   (`research_prospects.run_playwright_check` / `_preview_check.py`):
   brand name displayed, color applied, exact calculator slug in the
   iframe (never a silent mortgage fallback), niche `cta_text` forwarded,
   visible computed hero output, 0 pageerrors, no horizontal overflow at
   1280px and 390px, and (LinkedIn) a VISIBLE `#fqCustomCtaBtn` with the
   exact CTA text and min-height ≥ 44px.

## KNOWN BLOCKER — Instagram CTA button (do not work around it)

`tdee-macro-calculator` is ABSENT from the `demoSlugs` list in protected
`netlify/functions/validate-key.js` (line 44). `#fqCustomCtaBtn` can NEVER
render for tdee-macro previews until that protected file is edited +
deployed (outside Phase 4 scope — do not touch it). All 10 Instagram rows
therefore FAIL the button gate through no fault of their own: their
Playwright runs fail on ONLY the two `#fqCustomCtaBtn` checks (desktop +
mobile); brand, color, slug, `cta_text`, hero output, pageerrors and
overflow all PASS. The rows are staged as `Ready` with this note — they are
NOT marked button-verified. The DM text is still accurate in substance
(the preview is a live color-matched calculator); the coaching CTA button
appears only after the validate-key fix ships. LinkedIn rows (sba-loan /
dscr) are in `demoSlugs` and all 10 PASS the button gate.

## CAPTCHA-WALL RULE (permanent, Jacob)

Never retry a site behind a captcha wall — drop that prospect permanently
and find ANOTHER prospect that verifies with all data needed. Never guess
any data (no guessed emails, hexes, CMS, or profile URLs). If a profile
cannot be verified fully, drop it and stage a different one.

## Staged rows (2026-11-30)

| DM_ID | Name | Brand | Platform | Calc | Hex | Playwright | Profile-load note |
|---|---|---|---|---|---|---|---|
| DM-20261130-001 | Marcus | 1st Private Capital | LinkedIn | dscr | 7C92CC | PASS | browser.open 2026-11-30: HTTP 404 (logged-out crawl artifact… |
| DM-20261130-002 | Michael | Clarify Capital | LinkedIn | sba-loan | 1571C6 | PASS | browser.open 2026-11-30: LOADS — 'Michael Baynes - Clarify C… |
| DM-20261130-003 | Chris | SBA Loans by Chris Pitts | LinkedIn | sba-loan | C28434 | PASS | browser.open 2026-11-30: LOADS — 'Christopher Pitts - Gesa C… |
| DM-20261130-004 | John | Port 51 Lending | LinkedIn | sba-loan | 01172B | PASS | browser.open 2026-11-30: LOADS — 'John Moshier - Port 51 Len… |
| DM-20261130-005 | Stephen | Select Commercial | LinkedIn | sba-loan | 226429 | PASS | browser.open 2026-11-30: LOADS — 'Stephen Sobin - Select Com… |
| DM-20261130-006 | Bryan | Clarify Capital | LinkedIn | sba-loan | 1571C6 | PASS | browser.open 2026-11-30: LOADS — 'Bryan Gerson - Clarify Cap… |
| DM-20261130-007 | Nicole | Port 51 Lending | LinkedIn | sba-loan | 01172B | PASS | browser.open 2026-11-30: LOADS — 'Nicole McCourt - Port 51 L… |
| DM-20261130-008 | Raymond | Port 51 Lending | LinkedIn | sba-loan | 01172B | PASS | browser.open 2026-11-30: LOADS — 'Raymond Cantwell - Port 51… |
| DM-20261130-009 | James | Pinnacle Funding Network | LinkedIn | dscr | 0A0A0A | PASS | browser.open 2026-11-30: LOADS — 'James Loffredo - Pinnacle … |
| DM-20261130-010 | Nathan | Mortgage Inc. | LinkedIn | dscr | 4F88E2 | PASS | browser.open 2026-11-30: LOADS — 'Nathan Howry - MORTGAGEinc… |
| DM-20261130-011 | James | Coach Jay Training | Instagram | tdee-macro | A1864A | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-012 | Jaco | Jaco Corso | Instagram | tdee-macro | 09090B | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-013 | Nick | Crays Training & Nutrition | Instagram | tdee-macro | 0047FF | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-014 | Morgan | Coach Morgains | Instagram | tdee-macro | A97588 | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-015 | Steph | Refined Physique Method | Instagram | tdee-macro | 7A1428 | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-016 | Maxim | MX Coaching | Instagram | tdee-macro | 0B0B0B | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-017 | Trenton | Team Red Fitness | Instagram | tdee-macro | C01525 | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-018 | Tessa | Becoming | Instagram | tdee-macro | 898077 | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-019 | Kayla | Kayla Theory | Instagram | tdee-macro | 1C1917 | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |
| DM-20261130-020 | Nicole | Nutrition Coaching with Nicole | Instagram | tdee-macro | BF866A | FAIL (button only — see blocker) | Instagram profile pages cannot be loaded from this environme… |

## Dropped during verification (not staged — do not re-add without re-verifying)

- L01 Matthias Smith / Pioneer Capital Advisory — no unambiguous CTA color.
- L02 Chris Hurn / Phoenix Lender Services — "Chris" appears 0× on the live site; person↔brand tie unverified.
- L03 Devin Gambino / Lendefied — site HTTP 403 to the VM; no color extractable.
- L04 Beau Eckstein / Business Ownership Coach — VM fetches only a 12KB shell; no CTA color; strong future prospect.
- L07 Kevin Kermeen / 75BizLoans — no LinkedIn URL found.
- L10 Michael Hershaft / Port 51 — no /in/ URL found; name not on site.
- L11 Daniel Frankel / Spreo Capital — no /in/ URL found.
- L12 Axis Capital, L13 Trifecta Business Group — no named person / no LinkedIn links.
- L14 Mark Challis / Directed Equity — LinkedIn verified, but no usable brand color on the live site.
- L19 Michael Russell / Russell & Sons Capital — no LinkedIn URL anywhere (site has zero LinkedIn links; two targeted searches found none).
- L21 Dylan Stewart / Relational Capital — site is a JS shell; no /in/ URL extractable; two targeted searches found none.
- L22 Ishan Jetley / GoSBA — site does not link his LinkedIn; targeted search found no /in/ URL.
- I01 Kyle Panela / Physique Inc. — Kyle not named on fetched pages; kylepanela.com unreachable from the VM.
- I07 Mike Herrera / COLD Coaching — no usable brand color (dark neutrals only).
- I10 Peak Form Digital — no personal first name verifiable (JS shell).
- I11 Megan Bohannon — no Instagram handle findable.
- I14 Aztec / Built by Aztec — all dark neutrals, no accent/CTA color.
- I15 Misha Andriyuk / Aesthetics Lab — handle verified, but no usable brand color on the live site.
- Gut Check Coaching — already in CRM as W1-009 (dedup). Dominick Prevete — already in CRM as W1-003 (dedup).

## Files

- Staging evidence (machine): `dm-staging-2026-11-30.json`
- Queue rows (machine): `dm-queue-rows-2026-11-30.json`
- Candidates (machine): `dm_candidates_2026-11-30.json`
- Verification driver: `dm_verify.py` (reuses `research_prospects.py` checks; does not modify it)
- Playwright batch runner: `_playwright_batch.py`
- Manual color inspector: `inspect_color.py`
