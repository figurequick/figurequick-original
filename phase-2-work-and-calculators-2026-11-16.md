# Phase 2 — Work List & Calculators to Add

**Created:** Mon Nov 16, 2026
**Status:** LIST ONLY — nothing here is built yet. Building the calculators and doing the Phase 2 work needs Jacob's approval (and deploys need the Netlify upgrade first).
**Source for the calculator list:** calculator.net's sitemap (222 URLs, fetched Nov 16) compared against FigureQuick's 93 calculators. Duplicates, category pages, and off-brand items were removed — see "Not adding" at the bottom.

## Part A — Ranking-plan Phase 2 work (content depth)

This is the Phase 2 from the Google ranking plan: make the pages already on the site deeper and better linked.

### A1. Deepen the top 20 calculators
Add a short "How it works" section (2–3 sentences explaining the formula in plain words) and one worked example with real numbers to each of these 20. The calculator itself and its math do not change — content only.

1. Mortgage Payment Calculator
2. Loan Calculator
3. BMI Calculator
4. Age Calculator
5. GPA Calculator
6. Scientific Calculator
7. Compound Interest Calculator
8. Amortization Calculator
9. Income Tax Calculator
10. 401(k) Calculator
11. Auto Loan Calculator
12. Retirement Calculator
13. Salary Calculator
14. Sales Tax Calculator
15. Calorie (TDEE) Calculator
16. Body Fat Calculator
17. Mortgage Refinance Calculator
18. Debt Payoff Calculator
19. FIRE Retirement Calculator
20. Investment Calculator

### A2. How-to guides (8 new pages)
Short guide pages (400–700 words each) that answer the questions people search around the calculators. Each guide links to its calculator and the calculator links back. Each gets FAQPage JSON-LD and is added to the sitemap.

1. How to Calculate a Mortgage Payment
2. How Much House Can I Afford?
3. How to Price an Etsy Listing (fees + profit)
4. 401(k) Contribution Limits 2026 — How Much Should You Save?
5. How to Calculate Compound Interest (with examples)
6. Debt Snowball vs Avalanche — Which Pays Off Faster?
7. How to Calculate Your BMI (and What It Means)
8. LLC vs S-Corp — Which Saves More Tax?

### A3. Related calculators on every page
Add a "Related calculators" block (3–5 links) to each calculator page, using the other calculators in its category. This spreads ranking strength across the site and keeps visitors on it. Applies to the 93 existing pages and to every new calculator added in Part B.

---

## Part B — Calculators to add (catalog Phase 2)

**Total: 120 new calculators.** The site goes from 93 calculators to 213, and the sitemap from 188 URLs to about 308. The homepage "93 free online calculators" intro and the "Browse All 93 Calculators" button will need updating to 213.
**Format for each (same as Phase 1):** unit toggles where relevant, simple input tables, Calculate button, big results, and a full original educational explainer below. Do NOT copy calculator.net's text.
**Per-page SEO (same as the existing pages):** title 30–60 characters with the keyword first, meta description 120–155 characters, one h1, keyword intro, 2–3 FAQs + FAQPage JSON-LD, affiliate slot mapped to its category.
**Build method:** add specs to `build_catalog.py` in batches, verify the math with independent Python calculations BEFORE fixing the test expectations, run the full test suite (must stay 1694+ passing), deploy per batch, verify live via curl.

### Batch 1 — Money pages (40 calculators)
Financial, Real Estate, Retirement, Investing. Highest search volume and affiliate value — build first.

**Financial (18)**
Annuity Calculator · Annuity Payout Calculator · APR Calculator · Budget Calculator · College Cost Calculator · Credit Card Calculator · Credit Card Payoff Calculator · Debt Consolidation Calculator · Debt-to-Income Ratio Calculator · Discount Calculator · Future Value Calculator · Personal Loan Calculator · Present Value Calculator · Repayment Calculator · Savings Calculator · Simple Interest Calculator · Student Loan Calculator · Take-Home Pay Calculator

**Real Estate & Mortgages (9)**
Down Payment Calculator · FHA Loan Calculator · HELOC Calculator · Home Equity Loan Calculator · House Affordability Calculator · Mortgage Payoff Calculator · Rent Calculator · Rent vs Buy Calculator · VA Mortgage Calculator

**Personal Finance & Retirement (5)**
IRA Calculator · Pension Calculator · Required Minimum Distribution (RMD) Calculator · Roth IRA Calculator · Social Security Calculator

**Investing & Wealth (8)**
Average Return Calculator · Bond Calculator · CD Calculator (Certificate of Deposit) · IRR Calculator (Internal Rate of Return) · Margin Calculator · Mutual Fund Calculator · Payback Period Calculator · ROI Calculator

### Batch 2 — Health + Math core (32 calculators)

**Fitness & Health (12)**
BAC Calculator (Blood Alcohol Content) · Body Surface Area Calculator · Calories Burned Calculator · Carbohydrate Calculator · Fat Intake Calculator · Lean Body Mass Calculator · Ovulation Calculator · Period Calculator · Pregnancy Weight Gain Calculator · Protein Calculator · Sleep Calculator · Target Heart Rate Calculator

**Math, first half (20)**
Area Calculator · Average Calculator · Binary Calculator · Circle Calculator · Common Factor Calculator · Confidence Interval Calculator · Exponent Calculator · Factor Calculator · GCF Calculator (Greatest Common Factor) · Half-Life Calculator · Hex Calculator (Hexadecimal) · LCM Calculator (Least Common Multiple) · Log Calculator (Logarithm) · Long Division Calculator · Matrix Calculator · Mean, Median, Mode & Range Calculator · Number Sequence Calculator · P-Value Calculator · Percent Error Calculator · Percent Off Calculator

### Batch 3 — Math rest + Other + Construction (35 calculators)

**Math, second half (17)**
Permutation & Combination Calculator · Prime Factorization Calculator · Probability Calculator · Pythagorean Theorem Calculator · Quadratic Formula Calculator · Ratio Calculator · Right Triangle Calculator · Root Calculator · Rounding Calculator · Sample Size Calculator · Scientific Notation Calculator · Slope Calculator · Statistics Calculator · Surface Area Calculator · Volume Calculator · Z-Score Calculator · Big Number Calculator (low priority)

**Other (12)**
Currency Calculator* · Day Counter · Day of the Week Calculator · Density Calculator · Distance Calculator · GDP Calculator (low priority) · Molarity Calculator (low priority — chemistry) · Molecular Weight Calculator (low priority — chemistry) · Speed Calculator · Time Card Calculator · Time Duration Calculator · Time Zone Calculator

**Construction & Home Improvement (6)**
BTU Calculator (low priority) · Electricity Calculator (low priority) · Gravel Calculator · Mulch Calculator · Square Footage Calculator · Stair Calculator

\* Currency Calculator needs a decision: live exchange rates (needs a rate source) or a manual rate the visitor types in. Flag it before building.

### Batch 4 — Business + Auto + Tax (13 calculators)

**Small Business Finance (3)**
Business Loan Calculator · Commission Calculator · Depreciation Calculator

**Tax & S-Corp Strategy (2)**
Estate Tax Calculator · VAT Calculator (low priority — VAT is mainly outside the US)

**Auto Loan & Lease (8)**
Auto Lease Payment Calculator (standalone — the site already has Lease vs Buy) · Boat Loan Calculator · Cash-Back or Low-Interest Calculator · Fuel Cost Calculator · Gas Mileage Calculator · Horsepower Calculator (low priority) · Mileage Calculator · Tire Size Calculator

---

## Not adding (and why)

- **Anorexic BMI Calculator** — promotes disordered eating. Will not add.
- **Love Calculator, Marriage Calculator, Dice Roller** — gimmicks, off-brand.
- **Bra Size Calculator** — off-brand.
- **Canadian Mortgage, UK Mortgage** — non-US; the site is US-focused.
- **Golf Handicap, Army Body Fat** — too niche.
- **Weight Watchers Points** — trademarked, proprietary system.
- **GFR (kidney function)** — clinical/medical; would need careful disclaimers. Skip for now.
- **URL Encode/Decode, Base64, Bandwidth, Ohm's Law, Resistor, Voltage Drop** — developer/engineering tools, off-brand.
- **Roman Numeral Converter, Shoe Size Conversion** — converters, low value.
- **Dew Point, Heat Index, Wind Chill** — weather, off-brand.
- **Basic Calculator, Math Calculator** — already covered (homepage generic calculator + Scientific Calculator).
- **Weight Calculator** — mostly a unit converter; covered by the Conversion Calculator.
- **Body Type, Overweight, Healthy Weight** — covered by BMI / Ideal Weight / Body Fat.

**Already on the site (not new, despite a different name on calculator.net):** Pregnancy Conception, TDEE/Calorie, Percentage, Tile (in Flooring & Tile), Mortgage Refinance, Rental Property ROI, Amortization, Income Tax, Finance Calculator, and the Fitness & Health and Other category pages.

## What happens when this is approved

1. Jacob approves the list (all of it, or specific batches).
2. Muse builds Batch 1 first (specs → build → test → deploy → verify live), then Batch 2, 3, 4 in order.
3. Part A work (top-20 depth, guides, related links) runs alongside the batches.
4. Each batch updates the homepage count (93 → 213 by the end), the sitemap, and the search index.
5. Nothing deploys until the Netlify upgrade is done.
