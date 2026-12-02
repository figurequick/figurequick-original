# FigureQuick — Plan to Maximize Google Ranking for Every Page

**Created:** Mon Nov 16, 2026
**Status:** PLAN ONLY — do not execute until Jacob approves.
**Goal:** bring every page on figurequick.com as high in Google search results as it can go for the search its visitors actually type.

## How to read this plan

- Each phase is a batch of work. **Nothing is executed until Jacob approves the plan.** After approval, phases run in order; a phase's deploy happens only when there is a meaningful batch to ship (the batching rule still stands — do not burn Netlify credits on tiny deploys).
- **Owner:** Muse does the site work (edits, builds, tests, deploys, verification). Jacob does the parts only he can do (Netlify upgrade, Planner export, payments, his own accounts).
- **Honest limits:** no one can guarantee a #1 ranking — Google decides, and re-ranking takes weeks after changes go live. What this plan does is maximize every factor Google measures: relevance (the right words on the right page), technical health (fast, crawlable, structured data), and authority (links from other sites). Keyword volume data is still missing (Google Keyword Planner blocks AI-agent access, and Trends is blocked from this environment), so targeting uses each calculator's natural search term until Jacob runs Planner himself and sends an export — then the numbers get applied.

## Current state (Nov 16, ~15:55)

- **Live site:** the 15:14 deploy (6afb72325229e52fb719c95d). 188 pages, 93 calculators, 14 categories.
- **Already done and live:** SEO 10/10 build (Sep 16, 13:53) — keyword intros, enriched meta, FAQs + FAQPage JSON-LD on all 164 calculator pages, OG/Twitter + JSON-LD on 181 pages, canonical fixes, alt text on all 229 images, image sitemap (32 entries), Search Console + Bing verified, sitemap submitted.
- **Done locally, NOT live (held for the next deploy):** descriptive alt text + image sitemap, centered FigureQuick logo on the homepage calculator, Organization JSON-LD with logo (homepage).
- **Deploy status:** BLOCKED. Netlify credits exhausted (310.5/300). Jacob will upgrade to Personal ($9/mo, 1,000 credits) himself when he gets home, after transferring money into his checking account. Deploys resume after that.
- **Scan baseline (Nov 16):** 0 missing/duplicate titles, 0 missing/duplicate meta descriptions, 0 missing h1, 0 missing canonical (except 404), 0 missing OG/Twitter/viewport, 0 JSON-LD errors, 0 missing alt text, no broken internal links. The gaps are listed in Phase 1–4 below.

---

## Phase 0 — Unblock and ship the held batch

**Owner:** Jacob (upgrade) → Muse (deploy + verify).
**Depends on:** Jacob upgrading Netlify when home.

1. Jacob upgrades the Netlify team to Personal ($9/mo) and adds a payment method.
2. Muse rebuilds the deploy zip from the current `site/` (image SEO + centered calculator logo + Organization JSON-LD) and deploys it via the browser drag-and-drop route.
3. Muse independently verifies live via curl: homepage (calc-logo present, Organization JSON-LD present), all-calculators (46px logo), sitemap (32 image entries), and one category page's new alt text.
4. Report the new deploy ID and what is live.

**Done when:** the held batch is live and verified.

---

## Phase 1 — On-page fixes (every page's title, description, and structure)

**Owner:** Muse. **Applies to:** all 189 pages.

### 1A. Titles — trim the long ones, enrich the short ones
- **116 pages have titles over 60 characters** (Google cuts these off in results). **51 are 71+ characters.** Fix by shortening the calculator name in the title while keeping the main keyword first. Example: "401(k) Retirement Growth & Employer Match Calculator (2026) — FigureQuick" (73) → "401(k) Retirement Calculator (2026) — FigureQuick".
- **10 pages have titles under 30 characters** (Age, BMI, BMR, GPA, Loan, Date, Pace, Time, All Calculators, Media Kit). Add a short keyword phrase, e.g. "Age Calculator — How Old Am I? | FigureQuick".
- Rule going forward: every title 30–60 characters, primary keyword first, one title per page, no duplicates. The build enforces this (titles come from the page specs).
- **Verify:** re-run the scan; 0 titles over 60, 0 under 30.

### 1B. Meta descriptions — lengthen the short ones
- **10 category pages have meta descriptions of 52–69 characters.** Rewrite each to 120–155 characters that name what the category covers and include its main keyword.
- **404.html has no meta description.** Add one (it should not be indexed, but completeness matters).
- Rule: every page 120–155 characters, unique, keyword included once, no duplicates.

### 1C. Category pages — make them real landing pages
- **The 14 category pages are the thinnest on the site (161–277 words each).** They are the landing pages for broad searches like "financial calculators", so thin content caps how well they can rank.
- Write a 150–300 word useful intro for each category page: what the category covers, who it is for, 2–3 example uses, and a link to the most popular calculator in that category.
- Add 2–3 FAQs to each category page (with FAQPage JSON-LD) for a chance at FAQ rich results.

### 1D. Orphans and small cleanups
- **health-calculators.html** (legacy, left over from the fitness merge): redirect it to fitness-health-calculators.html (via a Netlify `_redirects` file) or remove it from the sitemap. Do not leave a live page Google can index with no links to it.
- **media-kit.html**: add a footer link to it so it is no longer an orphan; reduce its 4 h1 tags to one.
- **404.html**: add a meta description, canonical, and JSON-LD.
- **Dead-weight images:** move the 22 unreferenced image files (406 KB — old logo versions v2/v3/v4, FQ icon PNGs, brand assets uploaded manually elsewhere) out of `site/` into a brand-assets folder. They stay kept, they just stop shipping in every deploy.

**Done when:** the scan shows 0 titles over 60, 0 under 30, 0 short meta descriptions, 0 thin category pages, 0 orphans, 0 dead-weight images. Deploy as one batch.

---

## Phase 2 — Content depth (make each page the best answer)

**Owner:** Muse (writing + build). **Applies to:** calculator pages, category pages, homepage.

### 2A. Calculator pages — deepen the top pages first
- The 164 calculator pages already have a keyword intro, 2–3 FAQs, and FAQPage JSON-LD. The next step is depth on the pages most likely to rank: the 20 highest-traffic-potential calculators (mortgage, loan, BMI, compound interest, amortization, income tax, 401k, refinance, auto loan, tip, GPA, age, BMR, salary, freelance rate, Shopify/Etsy/eBay fees, debt payoff, FIRE).
- For each of those 20: add one short "How it works" section (2–3 sentences explaining the formula in plain words) and one worked example with real numbers. Keep the calculator itself unchanged.
- Do not touch the math or the test expectations — content only.

### 2B. How-to guides (new pages)
- Create 6–10 short how-to guide pages that target the questions people search around the calculators (e.g. "How to calculate a mortgage payment", "How much house can I afford", "How to price an Etsy listing", "401(k) contribution limits 2026"). Each guide links to its calculator and the calculator links back.
- Each guide: 400–700 words, one h1, one primary keyword, FAQPage JSON-LD, internal links to 3–5 related calculators.
- Add the new pages to the sitemap and to the homepage's "Browse All" structure.

### 2C. Internal linking — connect every page
- Every calculator page already links to its category. Add a "Related calculators" block (3–5 links) to each calculator page, using the category's other calculators — this spreads ranking strength across the site and keeps visitors on it.
- Every category page links to all its calculators (already true). Add a link from each category page to its 2–3 most relevant guides (Phase 2B).

**Done when:** top 20 calculators have a "How it works" + worked example, 6–10 guides are live, and every calculator page has a related-calculators block. Deploy in batches.

---

## Phase 3 — Technical (speed, crawlability, structured data)

**Owner:** Muse. **Applies to:** site-wide.

### 3A. Images — WebP
- Convert the 14 category photos and the header logos to WebP (roughly 25–35% smaller, no visible quality loss). Keep JPG/PNG as fallback where needed. This is already queued as a decision for Wed Nov 18 — the plan assumes Jacob approves it here or then.

### 3B. Speed — cache and render-blocking CSS
- Set a 1-day cache on static assets and fix the render-blocking CSS flagged in the audit (already queued as a decision for Fri Nov 20).
- Re-run Lighthouse locally after the change; target Performance 99–100, Best Practices 100 (live), Accessibility 100, SEO 100.

### 3C. Structured data — complete the coverage
- Organization JSON-LD with logo is done (Phase 0, homepage).
- Add WebSite JSON-LD with a SearchAction (lets Google show a site-search box) on the homepage — only if the homepage search is a real site search (it is: it searches the 93 calculators).
- Confirm every calculator page carries WebPage + BreadcrumbList + FAQPage (already true for the 164; verify after any template change).
- Validate all JSON-LD with a parser after every build (the test suite already does this implicitly; add an explicit JSON-LD validation step to the build checks).

### 3D. Crawlability — sitemap and robots
- Keep the sitemap at 188 URLs plus new guide pages; regenerate it on every build (already automatic).
- Keep robots.txt as-is (allows all, including AI crawlers).
- After each deploy, re-submit the sitemap in Search Console and Bing if the URL count changed.

**Done when:** images are WebP, cache + CSS fixes are live, Lighthouse is 99–100 Performance / 100 Best Practices live, and JSON-LD validates on every page.

---

## Phase 4 — Authority (links from other sites)

**Owner:** Muse (research + drafts) + Jacob (approvals where his accounts or money are involved). **This is the biggest off-page lever and the slowest to pay off.**

### 4A. Directories and listings
- Submit figurequick.com to free calculator/finance directories and listing sites (the ones that accept a free calculator site). No paid listings without Jacob's approval.
- Already queued as a decision for Thu Nov 19 (directories / embed feature / Reddit-Quora) — this phase is that decision, executed.

### 4B. Embeddable calculators
- Build a simple "Embed this calculator" feature (the site already has an embed drawer — promote it): each calculator page gets a visible "Embed on your site" button that copies the embed code. Every embed is a backlink when the host site publishes it.
- Add an "Embed" link to the homepage and the media kit page.

### 4C. Community answers (Reddit / Quora)
- Answer real questions on Reddit and Quora where a FigureQuick calculator directly answers them, linking to the specific calculator (not the homepage). Only where the link genuinely helps — no spam, no link-dropping without an answer.
- Jacob approves the accounts and the approach before any posting (these are his brand accounts).

### 4D. Social profiles (already in progress separately)
- The FigureQuick social accounts (LinkedIn exists; X is still being created by Jacob; the platform set is awaiting his choice) post the calculators and guides regularly. Social links do not directly raise Google ranking, but they bring the visitors whose behaviour Google does measure.

**Done when:** directory submissions are in, the embed feature is promoted on every calculator page, and community posting is running on an approved schedule. This phase runs in parallel with Phases 1–3 and continues after them.

---

## Phase 5 — Measure, apply keyword data, and expand

**Owner:** Muse (monitoring + reports) + Jacob (Planner export when he runs it).

### 5A. Search Console + Bing — weekly check
- Every Tuesday (the existing reminder crons already cover this): check Search Console coverage — how many pages are indexed, which are not, and why. Request indexing for any page that is not indexed. Same for Bing.
- Track which queries the site already shows up for, and which pages get clicks. Use that to pick the next pages to deepen (Phase 2A).

### 5B. Keyword Planner data — apply when Jacob sends it
- Jacob runs Google Keyword Planner himself (Muse cannot — Google blocks AI-agent access) and sends the export. Muse applies the real search-volume numbers: re-target titles and intros where the data shows a better term, and report the ranges as-is (Planner's free tier shows ranges, not exact numbers).

### 5C. Live PageSpeed — after every technical change
- Run live PageSpeed (homepage + loan calculator + one category page, mobile + desktop) after each Phase 3 change. The existing Tuesday reminder covers the first check.

### 5D. Catalog Phase 2 — more pages, more ranking surface
- Build the remaining ~140 calculators from the catalog in batches (the same generator, same format, same tests). Each batch is a new set of pages that can rank. This is a separate decision Jacob has not made yet — the plan includes it as the last lever, not as a commitment.

**Done when:** indexing is clean, Planner data (if provided) is applied, and ranking is tracked week to week. There is no final "done" for this phase — it is the ongoing loop.

---

## Per-page-type checklist (what "highest possible" means for each page)

| Page type | Count | Primary target | Title | Meta | H1 | JSON-LD | Content | Links |
|---|---|---|---|---|---|---|---|---|
| Homepage | 1 | "free online calculators" | ≤60, keyword first | 120–155 | 1, keyword | Organization + WebSite (+ SearchAction) + FAQPage | Intro + 4 categories + search | To all categories |
| Calculator page | 164 | Its natural term (e.g. "mortgage payment calculator") | ≤60, keyword first | 120–155 | 1, keyword | WebPage + BreadcrumbList + FAQPage | Intro + formula + How it works + example | Category + related calculators |
| Category page | 14 | Broad term (e.g. "financial calculators") | ≤60 | 120–155 | 1 | WebPage + BreadcrumbList + FAQPage | 150–300w intro + FAQs | All its calculators + guides |
| All Calculators | 1 | "all calculators" | ≤60 | 120–155 | 1 | WebPage + BreadcrumbList | Intro + 14 sections | All 93 calculators |
| Guide page (new) | 6–10 | Its question (e.g. "how to calculate a mortgage payment") | ≤60 | 120–155 | 1 | WebPage + FAQPage | 400–700w + example | Its calculator + related |
| Info page | 7 | Its topic | ≤60 | 120–155 | 1 | WebPage | As-is, plus footer links | Site nav |
| Media kit | 1 | "FigureQuick media kit" | ≤60 | 120–155 | 1 (fix the 4) | WebPage | As-is | Footer link in |
| 404 | 1 | — (do not index) | ≤60 | Add one | 1 | Add WebPage | As-is | Home link |

## Dependencies and approval gates

- **Gate 1 (this plan):** Jacob approves the plan before anything in Phases 1–5 is executed. (Phase 0's deploy is also held until the Netlify upgrade is done.)
- **Gate 2 (Netlify upgrade):** Jacob upgrades when home. No deploy can happen before this.
- **Gate 3 (money):** no paid directory listing, no paid tool, no paid ad without Jacob's explicit approval and a price he has seen.
- **Gate 4 (his accounts):** no posting from his social or community accounts without his approval of the account and the approach.
- **Gate 5 (Planner data):** only Jacob can run Keyword Planner; the plan proceeds on natural terms until he sends an export.

## Timeline (rough, in work — not a calendar promise)

- **Phase 0:** the day the upgrade lands (deploy + verify, one session).
- **Phase 1:** 2–3 sessions (titles + meta + category content + cleanups, one deploy batch).
- **Phase 2:** 3–4 sessions (top-20 depth, guides, related links, batched deploys).
- **Phase 3:** 2 sessions (WebP + cache/CSS + structured data, one deploy batch).
- **Phase 4:** ongoing, in parallel (directories first, then embed + community).
- **Phase 5:** weekly, ongoing.
- **Ranking itself:** Google re-crawls and re-ranks over weeks, not days. Expect the first movement 2–4 weeks after a batch goes live, and the full effect over 2–3 months.

## What this plan does not do

- It does not buy traffic, buy links, or click the site's own ads (all against Google's rules and useless for ranking).
- It does not invent keyword volume numbers. Where the plan says "target term", that is the calculator's natural term until Planner data arrives.
- It does not change the calculator math, the prices, or the affiliate links.
- It does not deploy anything until the Netlify upgrade is done and Jacob has approved the plan.
