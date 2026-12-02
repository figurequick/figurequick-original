# FigureQuick Prospect Research Worker — Dry-Run Report (Nov 30, 2026)

**Worker built and dry-run verified. ZERO emails sent. ZERO edits to
`site/` HTML/CSS/JS or `netlify/functions/`. All 21 protected files
still `chmod 444`.**

## Deliverables

| File | What it is |
|---|---|
| `outreach/research_prospects.py` | The research worker (Python 3, stdlib + `requests`). Discovery, all 7 checks, pre-send gate, CSV output, daily quota. |
| `outreach/_preview_check.py` | Playwright LOCAL-BUILD preview display check (run by the worker via the Playwright venv python). |
| `outreach/research-candidates-2026-11-30.csv` | Output: 2 rows — 1 `ready_to_send` (dry-run a) + 1 `preview_failed` GATE-TEST (dry-run b). Exact 28-column Tab 1 schema. |
| `outreach/research-dryrun-a-2026-11-30.log` | Raw log of the passing dry-run (a). |
| `outreach/suppression.csv` | Pre-existing (seeded by parallel Phase 2 work, 125 Already-Contacted rows). The worker only reads it; it created the file only if missing. |

## How the worker works

- **Discovery:** DuckDuckGo HTML search (`https://html.duckduckgo.com/html/?q=…`,
  browser UA, parses `result__a` / `uddg=` links), tiered niche queries
  (Tier 1 mortgage / DSCR / SBA; Tier 2 fitness / BRRRR / rental; Tier 3
  FIRE / small-business). `--seed <file>` (one domain per line) and
  `--max N` supported. If DDG yields 0 domains and no seed is given, it
  exits with an actionable message.
- **Check 1 — Decision maker:** blocklists giant banks / aggregators
  (domain + keyword lists); requires small-business signals.
- **Check 2 — Verified email:** `mailto:` links + visible addresses on the
  prospect's own homepage /contact /about pages. Prefers same-domain
  personal (`firstname.lastname@`), never `noreply@`.
- **Check 3 — Strict dedup:** email AND root domain against
  `prospect-tracker.csv` + the 224-row master `outreach-tracker.csv` +
  `suppression.csv` + the candidates file itself (125 emails / 125 domains
  loaded in this run).
- **Check 4 — Brand color:** priority order CTA button background →
  header/navbar accent → logo/SVG fill → `<meta theme-color>` → CSS
  `--primary/--brand` vars. Handles Tailwind/utility sites (resolves
  `bg-<name>` classes through the site's own `--color-*` variables) and
  `rgb()` values. Rejects `#FFFFFF`, near-white (luminance > 0.85),
  `#000000`, `#0000EE`; requires WCAG contrast ≥ 3:1 vs white, darkening
  slightly (same hue) only if needed. `Brand_Hex_Verified=TRUE` only when
  confirmed from the live site.
- **Check 5 — CMS + gap:** generator meta / HTML markers (WordPress,
  Squarespace, Wix, Webflow, Shopify, else Custom) + 1-line gap note
  (calculator present/absent).
- **Check 6 — Preview URL:** `https://figurequick.com/white-label.html?brand=<url-encoded>&calc=<key>&color=<hex>`
  using only the 9 valid `CALC_MAP` keys.
- **Check 7 — Verification:** live HTTP 200 (urllib/requests through the
  proxy) PLUS Playwright display check at 1280px and 390px against the
  LOCAL byte-identical build (`site/` served over localhost; the iframe's
  absolute `figurequick.com/<slug>.html` src is routed to the matching
  local file). Verifies brand input value, demo brand line, color input +
  picker, button-preview background, iframe src = exact intended slug
  (never a silent mortgage fallback) with `&accent=<HEX>`, `#resultsSection`
  with visible computed output, 0 pageerrors, no horizontal overflow.
- **Gate:** `pre_send_gate()` re-validates calc key, hex + `Brand_Hex_Verified`,
  live HTTP 200, then Playwright — before any row may send. Any failure →
  `Preview_Visual_Verified=FAIL`, `Status=preview_failed`, reason in Notes.
- **Quota:** adds 10–15/day only while `ready_to_send` count (tracker +
  candidates file) is < 30. This worker never sends email (no SMTP/Gmail
  code at all — verified by grep).

## Dry-run (a) — one fresh prospect, end to end: PASS

**Prospect: Medina Mortgage LLC — medinamortgage.co (Dallas, TX)**
Independent broker, owner Jason Boley (NMLS #393036). Found via public web
search (DDG was returning 202s at the time); fed to the worker via `--seed`.
Row `RQ-20261130-001`, `Status=ready_to_send`.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Real decision maker | PASS | Owner/founder/loan-officer/independent signals on site; not blocklisted |
| 2 | Verified direct email | PASS | `jason@medinamortgage.co` from `https://medinamortgage.co/` (same-domain personal, score 4.0) |
| 3 | Strict dedup | PASS | Email + `medinamortgage.co` in none of tracker / master tracker / suppression / candidates |
| 4 | Brand color | PASS | `#A7842B` — live site primary CTA button (`Tailwind bg-gold -> #EEBC3D`), darkened slightly for ≥3:1 contrast on white (3.51:1). `Brand_Hex_Verified=TRUE` |
| 5 | CMS + gap | PASS | CMS `Custom` (Next.js site); gap note "Has a calculator on site — verify depth vs FigureQuick PITI + PMI & HOA mortgage calculator" |
| 6 | Preview URL | PASS | `https://figurequick.com/white-label.html?brand=Medina+Mortgage+LLC&calc=mortgage&color=A7842B` |
| 7a | Live HTTP 200 | PASS | Live preview URL returned HTTP 200 |
| 7b | Playwright LOCAL-BUILD | PASS | 1280px + 390px: brand shown, color applied, iframe src `mortgage-calculator.html` with `&accent=A7842B`, hero output visible, 0 pageerrors, no overflow |

Full staged row (28 columns, header verified against the spec):

```
Prospect_ID=RQ-20261130-001 | Date_Added=2026-11-30
Niche=Independent Mortgage Brokers | Calc_Key=mortgage
Contact_First_Name=Jason | Contact_Full_Name=Jason
Company_Brand=Medina Mortgage LLC | Email=jason@medinamortgage.co
Email_Verified_Source=https://medinamortgage.co/
Website_URL=https://medinamortgage.co
Brand_Hex=A7842B | Brand_Hex_Source=Live site primary CTA button (Tailwind bg-gold -> #EEBC3D) (darkened slightly for >=3:1 contrast on white)
Brand_Hex_Verified=TRUE | CMS_Platform=Custom
Gap_Intel_Note=Has a calculator on site — verify depth vs FigureQuick PITI + PMI & HOA mortgage calculator
Preview_URL=https://figurequick.com/white-label.html?brand=Medina+Mortgage+LLC&calc=mortgage&color=A7842B
Preview_HTTP_200=200 | Preview_Visual_Verified=PASS | Status=ready_to_send
Next_Action=Send Touchpoint 1 (Template A)
```

**Emails sent: 0.** The row is staged only; sending is the parent's
Phase 5 gate, not this worker.

## Dry-run (b) — pre-send gate on a synthetic broken prospect: HARD SKIP PROVEN

Synthetic record (`RQ-20261130-GATE-TEST`, `Broken Test Co`,
`gate-test@example.com` — `.example.com`, never a real domain):
invalid `Calc_Key='wrongcalc'`, blank `Brand_Hex`,
`Brand_Hex_Verified=FALSE`, bad preview URL
(`https://figurequick.com/no-such-page-404.html?...`).

| Gate check | Result |
|---|---|
| Calc_Key valid in CALC_MAP | FAIL — `invalid Calc_Key 'wrongcalc' (not in CALC_MAP)` |
| Brand_Hex valid 6-digit hex | FAIL — `Brand_Hex blank or not a valid 6-digit hex` |
| Brand_Hex_Verified == TRUE | FAIL — `Brand_Hex_Verified=FALSE (must be TRUE)` |
| Preview_URL live HTTP 200 | FAIL — `Preview_URL live HTTP 404 (expected 200)` |
| Playwright verification | SKIPPED — gate already failed (defense in depth, not wasted) |
| **Final** | **Gate passed: False → `Status=preview_failed`, `Preview_Visual_Verified=FAIL`, all 4 reasons in Notes. Emails sent: 0.** |

## Bugs found and fixed during the dry runs (honest log)

Three Playwright-API bugs in `_preview_check.py`, all found by the dry
runs and fixed — the first full run's 10 staged rows were discarded as
tainted (5 had failed only on the helper bug) and the runs repeated clean:

1. `page.evaluate(fn, locator)` — Playwright rejects a Locator as an
   `evaluate()` arg. Fixed to `locator.evaluate(fn)`.
2. `frame.evaluate(...)` on a `FrameLocator` — `FrameLocator` has no
   `.evaluate()`. Fixed to `frame.locator("html").evaluate(...)`.
3. `Locator.content_frame()` — in Playwright Python `content_frame` is a
   PROPERTY, not a method; calling it raised
   `TypeError: 'FrameLocator' object is not callable`. Fixed by using
   `page.frame_locator(...)` throughout.

After the fixes, dry-run (a) passed on the first clean attempt. The
color extractor also gained Tailwind/utility-class resolution during the
run (Medina's colors live in `--color-*` CSS variables, not inline
styles) — verified against 4 other real sites in the first run
(Cleverence `#FC534F` via `bg-[#FC534F]`, VantaInsights `#0F172A` via
`bg-navy`, Consulting Success `#0070AD` via stylesheet `.btn`).

## Limitations — what could NOT be verified live

- **DDG discovery is blocked from this VM.** `html.duckduckgo.com` returns
  HTTP 202 + the DDG homepage (bot-mitigation for the egress proxy IP),
  verified across 5 direct probes (GET/POST, full browser headers) and 35
  queries in 4 worker runs. It is intermittent: one earlier full run did
  return 9 domains from the Tier 3 profit-margin queries, but Tier 1–2
  queries consistently returned 202 in the clean runs. The worker
  implements DDG per spec, logs every query result, and falls back to
  `--seed`. Unattended daily discovery from this VM is unreliable until
  DDG is reachable (non-proxied host or an approved search API).
- **Playwright is LOCAL-BUILD only.** Live Playwright is blocked by the VM
  egress proxy (Chromium gets `ERR_TUNNEL_CONNECTION_FAILED`); live
  verification is HTTP 200 only. The display check runs against the
  byte-identical local `site/` with the iframe's absolute
  `figurequick.com` src routed to local files, and is labeled
  `LOCAL-BUILD` in code and output.
- **Third-party requests fail in the sandbox** (GTM, Google Fonts, Impact,
  CookieYes → `ERR_TUNNEL_CONNECTION_FAILED` / `ERR_ABORTED`). Recorded as
  expected sandbox noise, never counted as page failures; `fq-track.js`
  and the `validate-key` endpoint are likewise unreachable from Chromium.
  Immaterial to the display checks (brand/color/iframe/output/overflow).
- **Contact full name falls back to the email local part** ("Jason", not
  "Jason Boley") — the first name is correct for templates; parsing full
  names from About pages is a future improvement.
- **CMS "Custom" for Medina** is correct per spec (Next.js is none of the
  five named platforms).
- **The daily 8:00 AM cron (Job 1) is NOT wired here** — that is Phase 5
  (parent scope). The worker is ready to be scheduled as
  `python3 outreach/research_prospects.py --tier all --max 10`.
