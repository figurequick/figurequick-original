# Wave 1 Brand-Color & Live-Preview Proof — 2026-11-30

**Method:** Brand_Hex extracted from each prospect's live website per Check 4 priority (primary CTA button background → header/navbar accent → logo/SVG fill → theme-color → CSS --primary/--brand vars), rejected #FFFFFF / near-white (luminance > 0.85) / #000000 / #0000EE, WCAG contrast ≥ 3:1 vs white (computed programmatically; where the live CTA color failed 3:1, the site's own darker same-hue variant was used). Preview URLs verified live HTTP 200 via curl (re-checked Nov 30). Display checks run in Playwright against the LOCAL byte-identical build (site/ served via route interception; live Playwright is blocked by the VM egress proxy — this is LOCAL-BUILD verification, not live-browser verification). Viewports 1280px and 390px; 19 checks per prospect per viewport (brand name exact, color input exact, calc select, iframe slug, iframe &accent= param, hero computed, inputs visible, --fq-accent var, #calcBtn background, hero color, no overflow parent + iframe, zero pageerrors, zero site console errors, zero site failed requests).

**Result: 9 of 10 passed all checks. 1 FAIL (Casey Fleming — live site unreachable, no color verified). Matt Mergo verified PASS but is HELD (already contacted Nov 20).**

## Verification table

| Prospect | Website | Verified Brand_Hex & Source | Preview URL | Correct Calc Loaded | Color Applied | Display/Console Status |
|---|---|---|---|---|---|---|
| Casey Fleming | https://loanguide.com | FAIL — no hex. Live site returns a Sucuri captcha wall (`/.well-known/sgcaptcha/`, HTTP 202, 169-byte challenge page) on `/`, `/about-us/`, www and http variants alike. No color guessed. | — (no preview URL without a verified hex) | Not run | Not run | FAIL — site unreachable |
| Brandon Huynh | https://www.brandonhuynh.net | #059669 — site's own `--accent-dark`. Live primary CTA `.btn-primary` bg is the site's `--accent` #10B981 (contrast 2.54, fails 3:1); final hex is the site's own darker green. Contrast 3.77. | https://figurequick.com/white-label.html?brand=Brandon%20Huynh&calc=mortgage&color=059669 | Yes — mortgage-calculator.html, hero "Total Monthly Payment $2,655.94" | Yes — `--fq-accent` #059669, #calcBtn `rgb(5, 150, 105)` at 1280 + 390 | PASS 1280 + 390. 0 site console errors, 0 pageerrors, 0 overflow |
| Dominick Prevete | https://dominickprevete.com | #8A6A1F — site's own `--pp-gold-dark`. Live primary CTA `.btn-primary` bg is gold `rgb(201,164,76)` = #C9A44C (contrast 2.36, fails 3:1); final hex is the site's own darker gold. Contrast 5.05. | https://figurequick.com/white-label.html?brand=Dominick%20Prevete&calc=dscr&color=8A6A1F | Yes — dscr-calculator.html, hero "Debt Service Coverage Ratio 1.27" | Yes — `--fq-accent` #8A6A1F, #calcBtn `rgb(138, 106, 31)` at 1280 + 390 | PASS 1280 + 390. 0 site console errors, 0 pageerrors, 0 overflow |
| Matt Mergo (Forest Hills Mortgage) — HELD | https://www.foresthillsmortgage.com | #E05414 — WordPress/Astra `.ast-button` bg = `--ast-global-color-0`. Contrast 3.85. | https://figurequick.com/white-label.html?brand=Matt%20Mergo&calc=dscr&color=E05414 | Yes — dscr-calculator.html, hero "Debt Service Coverage Ratio 1.27" | Yes — `--fq-accent` #E05414, #calcBtn `rgb(224, 84, 20)` at 1280 + 390 | PASS 1280 + 390 (verified, HELD — already emailed Fri Nov 20, 2026, Gmail id 1a1f9efc273bbf9a; do NOT send). 0 site console errors, 0 pageerrors, 0 overflow |
| SBA Loan Guy | https://sbaloanguy.com | #DA2128 — Webflow `.button-primary` / `.button` / `.button-2` `background-color: #DA2128`. Contrast 4.97. | https://figurequick.com/white-label.html?brand=SBA%20Loan%20Guy&calc=sba-loan&color=DA2128 | Yes — sba-loan-calculator.html, hero "Monthly Principal & Interest $6,747" | Yes — `--fq-accent` #DA2128, #calcBtn `rgb(218, 33, 40)` at 1280 + 390 | PASS 1280 + 390. 0 site console errors, 0 pageerrors, 0 overflow |
| Adelante Group | https://www.adelantegroupsbf.com | #0A66C2 — `.btn-primary { background: var(--blue); }`, `--blue: #0A66C2`. Contrast 5.69. | https://figurequick.com/white-label.html?brand=Adelante%20Group&calc=sba-loan&color=0A66C2 | Yes — sba-loan-calculator.html, hero "Monthly Principal & Interest $6,747" | Yes — `--fq-accent` #0A66C2, #calcBtn `rgb(10, 102, 194)` at 1280 + 390 | PASS 1280 + 390. 0 site console errors, 0 pageerrors, 0 overflow |
| The FIRE Pathway | https://www.thefirepathway.com | #B75000 — site's own `--color-amber-700`. Primary CTA buttons use `bg-amber-500` = `--color-amber-500` #F99C00 (contrast 2.15, fails 3:1); final hex is the site's own darker amber. Contrast 5.05. | https://figurequick.com/white-label.html?brand=The%20FIRE%20Pathway&calc=coast-fire&color=B75000 | Yes — coast-fire-calculator.html, hero "Coast FIRE Number $161,488" | Yes — `--fq-accent` #B75000, #calcBtn `rgb(183, 80, 0)` at 1280 + 390 | PASS 1280 + 390. 0 site console errors, 0 pageerrors, 0 overflow |
| FatFIRE | https://fatfire.com | #B8862A — site's own active-state gold `active:bg-[#B8862A]`. Primary CTA uses `bg-brand-gold` = `rgb(174,152,119)` #AE9877 (contrast 2.78, fails 3:1); final hex is the site's own darker gold. Contrast 3.24. | https://figurequick.com/white-label.html?brand=FatFIRE&calc=coast-fire&color=B8862A | Yes — coast-fire-calculator.html, hero "Coast FIRE Number $161,488" | Yes — `--fq-accent` #B8862A, #calcBtn `rgb(184, 134, 42)` at 1280 + 390 | PASS 1280 + 390. 0 site console errors, 0 pageerrors, 0 overflow |
| Gut Check Coaching | https://thegutcheck.org | #C85400 — site's own `--orange-dim`. `.btn { background: var(--orange); }`, `--orange: #FF6B00` (contrast 2.86, fails 3:1); final hex is the site's own darker orange. Contrast 4.45. | https://figurequick.com/white-label.html?brand=Gut%20Check%20Coaching&calc=tdee-macro&color=C85400 | Yes — tdee-macro-calculator.html, hero "Daily Calories 2,170 kcal" | Yes — `--fq-accent` #C85400, #calcBtn `rgb(200, 84, 0)` at 1280 + 390 | PASS 1280 + 390. 0 site console errors, 0 pageerrors, 0 overflow |
| Nelly F Fitness | https://www.nellyf.fitness | #293B97 — Wix "TRY THE CALCULATOR" button `.style-mv8dpruw__root { background: #293B97 }`. Contrast 9.69. | https://figurequick.com/white-label.html?brand=Nelly%20F%20Fitness&calc=tdee-macro&color=293B97 | Yes — tdee-macro-calculator.html, hero "Daily Calories 2,170 kcal" | Yes — `--fq-accent` #293B97, #calcBtn `rgb(41, 59, 151)` at 1280 + 390 | PASS 1280 + 390. 0 site console errors, 0 pageerrors, 0 overflow |

All 9 preview URLs above curl-verified HTTP 200 live on Nov 30.

## Per-prospect notes

### Casey Fleming — FAIL
Live site loanguide.com returns a Sucuri captcha wall (`/.well-known/sgcaptcha/`, HTTP 202, 169-byte challenge page) on `/`, `/about-us/`, www and http variants alike. The live site cannot be fetched, so no Brand_Hex was verified and no color was guessed, per the task spec. No preview URL was built and no Playwright check was run. Email loanguide@outlook.com was verified on https://loanguide.com/about-us/ (per tracker) — the address stands; only the brand color is blocked. Retry later in case the captcha wall lifts; do not send without a verified hex.

### Matt Mergo — verified PASS, HELD
All checks passed (see table), but the prospect is HELD — already emailed Fri Nov 20, 2026, 11:10 AM CST (Gmail id 1a1f9efc273bbf9a, tracker status=sent). Verified anyway per the task order. Do NOT send.

### Flake note — SBA Loan Guy, FatFIRE, Nelly F Fitness (all now PASS)
During the full-suite runs, three checks failed transiently with the same symptom (`iframe_loaded_accent_doc` timeout after 30s): SBA Loan Guy at both viewports in run 2c, Nelly F Fitness @1280 in run 2c, FatFIRE @1280 in run 2d, Nelly F Fitness @390 in run 2d. Diagnostics showed the cause: the demo iframe is `loading="lazy"` — in the failing loads the iframe began loading its default src (mortgage-calculator, no accent) and the frame never navigated to the accent URL within the 30s poll, even though the parent's iframe src attribute already held the correct accent URL (a lazy-iframe vs src-update timing race in the harness). This is NOT a per-prospect or per-calculator defect: the same prospect/viewport flipped to PASS on re-run with no code change (SBA PASS/PASS in run 2d; FatFIRE @1280 PASS and Nelly @390 PASS on targeted re-runs), and the same calculator passed for other prospects in the same runs. A standalone probe of SBA and Nelly also showed the accent document loading immediately with the correct hero ($6,747 / 2,170 kcal) and correct validate-key slug. Final verdicts above reflect the confirmed passing runs (full-suite runs 2c and 2d, plus targeted re-runs of the two remaining failures, all recorded in the Nov 30 session results; the /tmp scratch logs were lost to a VM /tmp wipe, but every verdict above was observed in the run outputs delivered to this session).

### Local-serving artifact (not a site error)
In the local harness, `/.netlify/functions/validate-key?key=FIGUREQUICK-WL-DEMO…` returns 404 because Netlify Functions are not static files and are not served by the local build. All 11 live functions were verified live Nov 29. These 404s were recorded as a local-serving artifact and excluded from the site-error verdict. Third-party requests (GTM, Google Fonts, CookieYes, Impact, Clarity, Bing, LinkedIn, Facebook) were deterministically aborted in the harness and are also excluded; no site (figurequick.com) requests failed.

## CMS + gap intel

| Prospect | CMS | Gap intel |
|---|---|---|
| Casey Fleming | Unknown (site unreachable) | Unknown — site behind Sucuri captcha |
| Brandon Huynh | Custom | Already has a live mortgage payment calculator on the homepage |
| Dominick Prevete | Custom (Next.js/Tailwind) | Already has a /calculators hub |
| Matt Mergo | WordPress (Astra) | Already has /mortgage-calculator/ and /calculators/ pages |
| SBA Loan Guy | Webflow | No calculator on site (0 mentions) |
| Adelante Group | Custom (static) | No calculator on site |
| The FIRE Pathway | Custom (Next.js) | Already has free FIRE calculators |
| FatFIRE | Custom (Next.js) | Already has a Calculators & Tools section |
| Gut Check Coaching | Custom (static) | Links out to calculator.net for macros ("Use Free Calculator →") |
| Nelly F Fitness | Wix | Already has a /macro-calculator page |

**Zero emails sent. Zero edits to site/ HTML/CSS/JS or netlify/functions/. Local-build + live-HTTP verification only — no live-browser verification claimed.**

## ADDENDUM — Nov 30, 2026 ~08:15 AM (captcha-wall rule applied)
- Casey Fleming (W1-001) is DROPPED, not retried, per Jacob's Nov 30
  captcha-wall rule. CRM row (Sheet + CSV): Status `dropped_unverifiable`,
  Next_Action "DO NOT RETRY — captcha wall; replaced by a new prospect".
  loanguide.com is on the worker's permanent skip list
  (outreach/research-skip-list.csv) and in the fixed dedup sets.
- REPLACEMENT STAGED: Paxton Fellers (W1-011, paxton@argentlending.net,
  #4285F4, Custom, mortgage, Template A) — all 7 checks PASS Nov 30
  (worker RQ-20261130-002; email + hex independently verified on the live
  site by Muse). Held at `staged_verified` like the other 9 passers,
  pending the CTA-button re-verification after CONV Phase 1.
- The Paxton run also ran a full Tier-all discovery pass (36 processed):
  10 ready_to_send rows in the candidates file, of which 1 was a
  DuckDuckGo artifact (RQ-20261130-003, the search engine staged as a
  mortgage broker) — BLOCKED by Muse to `preview_failed`, never sendable.
  The other 9 ready rows (Medina, Independent Mortgage Corp, DSCR Direct,
  LendingOne, Defy Mortgage, The Investors Loan, Free TDEE & Macro
  Calculator, Free AI Macro Calculator, Promealplan) stay in the candidates
  file for future waves; only Paxton moved into the tracker.
- Worker note: `--seed` does NOT isolate to the seed — it runs full
  discovery too. DDG discovery worked on this run (intermittent block
  lifted for now). Two data-quality notes: the email extractor matched a
  filename (`flags@2x.png`, RQ-017, already failed) and one brand carried
  an HTML entity (`&amp;`, RQ-029, fixed to `&`).
