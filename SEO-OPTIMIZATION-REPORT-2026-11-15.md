# FigureQuick SEO + Performance Optimization — Report (2026-11-15)

Work done in place in `~/workspace/feepilot-calcvault/site/` (136 HTML files).
Backup of the pre-optimization site: `~/workspace/feepilot-calcvault/site-backup-pre-seo-2026-11-15/` (151 files).
Scripts used (kept for re-runs): `seo-fix-2026-11-15.py`, `seo-repair-2026-11-15.py` (repair pass — see note below).
Deploy zip rebuilt: `~/workspace/feepilot-calcvault/figurequick-site-deploy.zip` — 1,792,460 bytes, 151 files, integrity verified (`unzip -t`: no errors; file list matches `site/` exactly).

## 1. Fabricated ratings removed (Google policy risk) — DONE
- Removed `"aggregateRating": {"@type": "AggregateRating", "ratingValue": "4.9", "ratingCount": "148"}` from the SoftwareApplication JSON-LD on all 130 pages that had it.
- Verification: `grep -l aggregateRating *.html` = **0**. All JSON-LD blocks still parse as valid JSON (validated programmatically on all 136 pages). No replacement rating was invented.

## 2. Homepage JSON-LD suite name — DONE
- "Enterprise E-Commerce & Payment Calculator Suite" → "FigureQuick" in all 10 occurrences in `index.html` (JSON-LD name, BreadcrumbList item, 4 FAQ question names, plus the 3 matching visible FAQ/H2 headings so the visible page and its structured data agree). FAQ answer substance (fee formula etc.) unchanged.

## 3. "Niche" word in user-visible text — DONE
- `index.html` og:title and twitter:title: "57+ Enterprise Calculators Across 11 Financial & Business Niches" → "FigureQuick — 57+ Free Calculators for Finance & Business".
- Audit found the word "niche" appears in user-visible text ONLY in those two tags (body text, titles, descriptions, JSON-LD name/description were already clean).
- Verification: user-visible "niche" hits = **0** (title/meta/OG/JSON-LD/body-text check). Internal `data-niche` attributes and CSS class names untouched (1,620 attributes remain, not user-visible).

## 4. OG/Twitter image — DONE
- Created `site/og-image.png` — 1200×630, 34,245 bytes (under the 200 KB target). Navy #0F2A44 background, gold #F2C14E FQ ring badge + "FigureQuick" wordmark (Anton), tagline "Get the exact number behind every dollar decision.", footer "57+ FREE CALCULATORS • NO SIGN-UP • NO PAYWALLS". Visually verified.
- Added `og:image` + `og:image:width` (1200) + `og:image:height` (630) + `twitter:image` (absolute https://figurequick.com/og-image.png) to all 136 pages.
- Verification: og:image on 136/136, twitter:image on 136/136, no duplicates.
- Note: `~/workspace/your_files/jacob-the-car-guy-assets/brand/fonts/Montserrat-Bold.ttf` is actually an HTML document (a bad download from earlier work), so the tagline uses Liberation Sans Bold instead. Not a site issue; flagging only.

## 5. Theme color — DONE
- `theme-color` #0b1020 → #0F2A44 on all pages (was 134/136; added the tag to `404.html` and `advertise.html`, which lacked it).
- Verification: #0F2A44 on 136/136, #0b1020 on 0.

## 6. 404.html — ALREADY CORRECT, VERIFIED
- Already had `<meta name="robots" content="noindex, follow" />` and no meta description — left as-is. Confirmed not in sitemap.xml.

## 7. Minified assets — DONE (esbuild, verified working)
| File | Before | After | Saving |
|---|---|---|---|
| styles.css | 44,084 | 33,831 | −23% |
| app.js | 52,031 | 32,858 | −37% |
| guide.js | 8,840 | 5,993 | −32% |
| config.js | 18,963 | 16,469 | −13% |
| specialized-engines.js | 106,986 | 67,143 | −37% |
| sw.js | 1,203 | 805 | −33% |
| **Total** | **232,107** | **157,099** | **−32%** |

- `specialized-engines.js` (107 KB, loaded on every page) and `sw.js` were minified too, beyond the four listed — reported here for completeness.
- config.js placeholder values untouched (verified: `buy.stripe.com/test_placeholder`, `test_sponsor_99mo`, `YOUR_BEEHIIV_ID`, 19× `YOUR_AFFILIATE_ID`, `FIGUREQUICK-PRO-2026` all intact).
- Verification (headless Chrome, local server, real Chrome binary): homepage + Stripe page + 401k + mortgage + TDEE pages — **zero uncaught JS errors on all 5**. Stripe $100 check on both index and stripe-fee-calculator: fee **$3.20**, net **$96.80**, profit **$71.80** (exact). Guide bot present (guideFab/guideTip rendered); 3-step next-step banner present (`.next-step-bar`); exactly 1 `<h1>` per page.

## 8. Caching/security headers — DONE
New `site/_headers` (844 bytes):
```
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  # NOTE: No X-Frame-Options header is set on purpose — the site's embed widget
  # lets other sites frame the calculators, and SAMEORIGIN/DENY would break it.
/*.css  Cache-Control: public, max-age=86400
/*.js   Cache-Control: public, max-age=86400
/*.png  Cache-Control: public, max-age=604800
/*.jpg  Cache-Control: public, max-age=604800
/manifest.webmanifest  Content-Type: application/manifest+json; Cache-Control: public, max-age=86400
```
- Deliberate deviations, with reasons: (a) **no X-Frame-Options** — the embed widget requires third-party framing; SAMEORIGIN/DENY would break it (constraint: do not break embedding). (b) **no `immutable`, 1-day cache for CSS/JS** — filenames are unhashed, so `immutable` + 1 year (the old setting) would serve stale files for up to a year after a redeploy. (c) **no Content-Security-Policy** — a strict CSP risks breaking inline handlers/dynamic script loading; skipped rather than risk breaking the calculator/bot.

## 9. Cross-page checks — DONE (all scripted, grep-verified after)
- Exactly one `<h1>` per page: verified on all 136.
- Titles: removed the " — Free Precision Calculator" boilerplate suffix (~40 pages) and fixed "(2026) (2026)" duplicates (19 files). Targeted trims on the genuinely over-long programmatic titles: 1099 pages "(2026 Quarterly Estimator)"→"(2026)", auto-loan pages "(36, 48, 60 & 72 Months)"→"(2026)", mortgage pages "(2026 PITI Breakdown)"→"(2026)", stripe-vs-paypal-fee pages "— Exact Payout & Reverse Invoice Amount"→"— Exact Payout", TDEE pages "(Maintenance & Fat Loss)"→"(2026)", FIRE pages "(4% Safe Withdrawal Rule)"→"(2026)". Longest title is now 75 chars (was 103). 103 pages remain 61–70 chars — keyword-rich, brand-suffixed titles; trimming further would mangle good titles, so left as-is (Google truncates display only; no ranking penalty).
- Meta descriptions: all present (except 404, by design) and 120–160 chars after fixes. Index rewritten 220→~155 chars; privacy-policy 184→149; affiliate-disclosure 165→~155. Short ones extended with factual appends (28 pages).
- Canonicals: all absolute `https://figurequick.com/<page>` (homepage `https://figurequick.com`). **Fixed ~75 og:url mismatches** (programmatic pages pointed og:url at the parent calculator instead of their own canonical). og:title/twitter:title now equal the page `<title>`; og:description/twitter:description equal the meta description.
- **Found and fixed a real defect: 13 pages had a corrupted meta description** — a nested `<meta name="description" ...>` tag (the parent Stripe-vs-PayPal description) had been pasted inside their description attribute, breaking the HTML and swallowing "$0" from "$0.30"/"$0.49". Affected: 8× stripe-vs-paypal-fee-on-*.html, 5× shopify-vs-etsy-fees-on-*.html. Reconstructed the intended descriptions (with "$0.30"/"$0.49" restored) and verified lengths 120–160.
- **Also fixed:** `stripe-vs-paypal-calculator.html` had lost its meta description entirely in the first fix pass (its description text exactly equalled the nested-meta string being removed) — restored (127 chars).
- No remaining "feepilot"/"calcvault"/"FeePilot"/"CalcVault" in any user-visible text or URL: **0**. No "FigureQuick & FigureQuick": **0**. No placeholder text found.

## 10. Sitemap — DONE
- All 135 `<loc>` URLs verified against actual files in `site/` (0 missing). 404.html NOT in it (verified). Added `<lastmod>2026-11-15</lastmod>` to all 135 URLs (verified count 135 in the zip).
- robots.txt unchanged (already correct: allows all, AI crawlers whitelisted, sitemap declared).

## 11. Fonts — DONE (nothing to change)
- System font stacks only: Inter/system sans for body, Georgia serif stack (`--font-display`) for display text. No Google Fonts or other webfonts loaded, no render-blocking font requests, no `@font-face`. Nothing to preconnect; no new font dependency added.

## 12. Images — DONE (nothing to change)
- Only images are `icons/icon16.png`, `icon48.png`, `icon128.png` (favicons/manifest). There are **zero `<img>` tags** in any HTML file, so there is no layout shift from images and no missing alt text. Icons are referenced only via `<link rel="icon">` / `<link rel="apple-touch-icon">` / manifest.

## Process note (honest): the fix script was run twice by mistake
The first run was executed, then re-run to capture its log to a file. The script was not idempotent for description appends, so the second run double-appended extensions on 28 pages (and mangled a few via the length trim) and deleted `stripe-vs-paypal-calculator.html`'s description. Caught by the verification greps before any zip was built. Repaired with `seo-repair-2026-11-15.py`: restored the affected descriptions from the pre-optimization backup, re-applied each extension exactly once, restored the "$0" amounts, trimmed privacy-policy to 149 chars, and added theme-color to 404/advertise. Final verification (item 9) shows **0 issues** across all checks. The backup (`site-backup-pre-seo-2026-11-15/`) is untouched and available if anything needs reverting.

## What was NOT done (out of scope / needs the parent agent)
- Nothing was deployed. The zip is ready to deploy.
- No analytics, ads, or tracking code added. (The 138 grep hits for "adsense" are pre-existing disclosure copy in the cookie-consent footer — "may display contextual partner offers or Google AdSense ads" — not code. There are zero external `<script src>` tags in the site.)
- No Google Search Console verification/submission — that needs the live site + browser sign-in (parent agent's job).
- No Lighthouse numeric score is reported here: Lighthouse itself was not run (no Lighthouse runner in this environment); the performance work (minification −32%, no render-blocking fonts, scripts at end of body, no layout-shift images, caching headers) is the substantive optimization. The parent should run Lighthouse/PageSpeed against the deployed URL for the scored result.
