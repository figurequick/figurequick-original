# FigureQuick — Full-Site SEO Optimization List

**Scan date:** Mon Nov 16, 2026 (after the 15:14 deploy)
**Pages scanned:** 189 HTML pages (188 in sitemap) + sitemap.xml + robots.txt + 58 image files
**Method:** automated scan of every page — title, meta description, h1, canonical, Open Graph, Twitter card, JSON-LD, image alt text, internal links, word count, file size — plus a live check of figurequick.com.

## What is already healthy (no action needed)

- **0 missing titles, 0 duplicate titles, 0 duplicate meta descriptions.**
- **0 missing h1, 0 duplicate h1 text** (one exception: media-kit.html has 4 h1 — see item 8).
- **0 missing canonical** (except 404.html, which should not be indexed anyway); all canonicals are absolute figurequick.com URLs.
- **0 missing Open Graph / Twitter / viewport** on any page.
- **0 JSON-LD parse errors.** Every calculator page has FAQPage JSON-LD.
- **0 missing image alt text** — all 229 images have descriptive alt (after the image-SEO pass).
- **Sitemap correct:** 188 URLs, 32 image entries, all valid. **robots.txt correct** (allows all, including AI crawlers).
- **No broken internal links.** Only 3 orphan pages (see item 5).
- **Speed is already strong:** Lighthouse Performance 99–100 locally (Nov 16 audit).

## Fixed in this pass (done locally, NOT live — deploys are paused, see bottom)

1. **All-Calculators logo — investigated and resolved.** The live page is CORRECT: header image is 1004×282, CSS is 46px, and the live logo file is byte-identical to local. The stretched/unreadable logo Jacob saw is a cached copy on his phone (old 424×120 logo / old CSS from before the 15:14 deploy). Fix on his end: hard-refresh the page. No site change needed.
2. **Organization structured data with logo — ADDED.** The site had WebSite/WebPage/SoftwareApplication/BreadcrumbList JSON-LD but no Organization node, so Google had no logo to pick up for search results. Added to the homepage `<head>` (persists across rebuilds): Organization, name FigureQuick, url figurequick.com, **logo https://figurequick.com/figurequick-header-light.png**, sameAs LinkedIn. Tests 1694/0, JSON-LD validates.

## Prioritized optimization list

### 1. Trim long page titles — HIGH impact, MEDIUM effort
**Finding:** 116 of 189 pages have titles over 60 characters (Google truncates these in search results, cutting off the end). 51 pages are 71+ characters.
**Examples:** "401(k) Retirement Growth & Employer Match Calculator (2026) — FigureQuick" (73), "1099 Independent Contractor vs W-2 Salary Calculator (2026) — FigureQuick" (73), "Mortgage Payment, Taxes, PMI & Amortization Calculator (2026) — FigureQuick" (73).
**Fix:** shorten the longest calculator names in the build (e.g. "401(k) Retirement Calculator (2026) — FigureQuick"), keeping the keyword at the front. Rebuild + redeploy. The 51 pages at 71+ characters go first.

### 2. Enrich the 14 category pages — HIGH impact, MEDIUM effort
**Finding:** the category pages (Financial, Fitness & Health, Math, etc.) are the thinnest pages on the site — 161–277 words each — and 10 of them have short meta descriptions (52–69 characters). These pages are the landing pages for broad search terms like "financial calculators", so thin content limits how well they can rank.
**Fix:** write a 150–300 word useful intro for each of the 14 category pages (what the category covers, who it is for, 2–3 example uses) and lengthen their meta descriptions to 120–155 characters. The calculator pages themselves are fine (median 598 words).

### 3. Convert images to WebP — MEDIUM impact, LOW–MEDIUM effort
**Finding:** 0 WebP files on the site. The 14 category photos (28 JPGs, ~35–45 KB each) and the header logo PNGs are served as JPG/PNG. WebP would shrink them roughly 25–35% with no visible quality loss.
**Fix:** convert the category photos and header logos to WebP and update the references (keep JPG/PNG as fallback if needed). This is already queued as a decision for Wed Nov 18.

### 4. Remove dead-weight images from the deploy — LOW impact, LOW effort
**Finding:** 22 image files (406 KB total) ship in the deploy zip but are not referenced by any page: old logo versions (v2/v3/v4, figurequick-com-logo-1024/512, figurequick-wordmark-*), the FQ icon PNGs, and brand assets uploaded manually elsewhere (v5-1024 profile pic, PartnerStack logo). They do not hurt ranking directly, but they bloat every deploy.
**Fix:** move the source-only brand assets out of `site/` into a brand-assets folder (keep them, just stop shipping them). Keep the files the site actually uses.

### 5. Fix the 3 orphan pages — LOW impact, LOW effort
**Finding:** 3 pages have no internal link pointing to them: `health-calculators.html` (legacy page left over from the fitness merge — still in the sitemap), `media-kit.html` (in the sitemap, but nothing links to it), `404.html` (expected, no action).
**Fix:** redirect `health-calculators.html` to `fitness-health-calculators.html` (or remove it from the sitemap), and add a footer link to the media kit page.

### 6. Enrich the 10 short titles — LOW impact, LOW effort
**Finding:** 10 pages have titles under 30 characters (Age, BMI, BMR, GPA, Loan, Date, Pace, Time, All Calculators, Media Kit). Short titles are not wrong, but they waste ranking space.
**Fix:** add a short keyword phrase, e.g. "Age Calculator — How Old Am I? | FigureQuick".

### 7. Add FAQ sections to category pages — LOW–MEDIUM impact, MEDIUM effort
**Finding:** the 16 pages flagged as "calculator pages without FAQPage" are all category/listing pages, not individual calculators — every real calculator already has FAQPage JSON-LD. Category pages have no FAQs.
**Fix (optional):** add 2–3 FAQs to each category page for a chance at FAQ rich results. Nice to have, not urgent.

### 8. Small cleanups — trivial
- `404.html`: add a meta description, canonical, and JSON-LD (it currently has none).
- `media-kit.html`: it has 4 h1 tags — reduce to one h1.

## Already queued (do not duplicate)

- **WebP decision** — Wed Nov 18 reminder (item 3 above).
- **Cache (1-day) + render-blocking CSS** — Fri Nov 20 reminder.
- **Backlinks** — Thu Nov 19 reminder (directories / embed feature / Reddit-Quora). This is the biggest off-page lever.
- **Catalog Phase 2 (~140 more calculators)** — more pages = more ranking surface. Awaiting Jacob's call.
- **Keyword Planner data** — still blocked for Muse; if Jacob runs Planner himself and sends an export, the numbers get applied.

## Deploy status

**Nothing in this list is live yet.** Netlify credits are exhausted (310.5/300 used; production deploys paused). The Organization JSON-LD fix and the centered homepage-calculator logo are done locally and ride with the next deploy once deploys resume — either by upgrading to Personal ($9/mo, 1,000 credits) or when credits reset Dec 14.
