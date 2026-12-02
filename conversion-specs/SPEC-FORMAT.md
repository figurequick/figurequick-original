# Conversion spec format — FigureQuick old → new format

You are writing specs that convert old-format calculator pages to the new
calculator.net-style format. You write SPEC FILES ONLY. Do NOT edit
`build_catalog.py` or anything under `site/`. The coordinator merges your
specs, runs the build + tests, and verifies in headless Chrome.

## Ground truth sources (read these, nothing else, for old-page facts)
- Old pages: `conversion-specs/_reference/old-site/<slug>.html` — the
  pre-conversion pages. NEVER read the live `site/<slug>.html` for facts:
  it may already be a converted page.
- Old engines: `conversion-specs/_reference/specialized-engines.js`
  (`window.SPECIALIZED_SCHEMAS` + `window.computeSpecializedFormula`) and
  `conversion-specs/_reference/app.js` (fee engine — see "Fee pages" below).
- Config: `conversion-specs/_reference/config.js`
  (`window.FIGUREQUICK_CONFIG`, `window.FIGUREQUICK_PLATFORMS`).
- Per-page metadata: `conversion-specs/_reference/pages-meta.json`
  (slug, calc_id, niche, data-primary, data-secondary, title, desc, h1).
- Search index: `conversion-specs/_reference/homejs-entries.json`
  (93 entries; the pages in it are the MAIN calculators, the rest are variants).

## One file per page
Path: `conversion-specs/<group>/<slug>.py`. The file MUST define exactly two
things: `SPEC = {...}` and `CATKEY = '...'`. Nothing else (no imports needed).

## SPEC fields
- `slug`: filename without `.html`. MUST equal the old page's filename.
- `title`: SHORT H1, e.g. `'Stripe Fee Calculator'`. Five pages MUST use
  these exact titles (they are already linked under them):
  `mortgage-payment-calculator` → `'Mortgage Calculator'`,
  `auto-loan-calculator` → `'Auto Loan Calculator'`,
  `compound-interest-calculator` → `'Compound Interest Calculator'`,
  `tdee-calorie-calculator` → `'Calorie Calculator'`,
  `concrete-calculator` → `'Concrete Calculator'`.
- `seo_title` (OPTIONAL): the old page's full `<title>` text WITHOUT the
  ` — FigureQuick` suffix, e.g.
  `'Debt Snowball & Avalanche Payoff + Interest Savings Calculator (2026)'`.
  Use it when the old title is a long SEO title. Omit it when the old title
  is already short — then `<title>` = `title`.
- `desc`: meta description. Copy the old page's meta description verbatim
  (fix only clear typos).
- `catname` / `catpage`: the back-link at the top of the page.
  - The 5 CATS-linked pages above: `catname`/`catpage` are the MAIN category:
    mortgage/auto-loan/compound-interest → `'Financial Calculators'` /
    `'financial-calculators.html'`; tdee → `'Fitness & Health Calculators'` /
    `'fitness-health-calculators.html'`; concrete → `'Other Calculators'` /
    `'other-calculators.html'`.
  - Every other MAIN page: the OLD niche: `catname` =
    `'<Niche> Calculators'` (e.g. `'Tax & S-Corp Strategy Calculators'`),
    `catpage` = `'<niche>-calculators.html'` (e.g. `'tax-calculators.html'`).
    The 11 old-niche names/pages: E-Commerce & Seller Tools /
    ecommerce-calculators, Small Business Finance / small-business-calculators,
    Freelance & Gig Work / freelance-calculators, Real Estate & Mortgages /
    real-estate-calculators, Insurance / insurance-calculators, Construction &
    Home Improvement / construction-calculators, Tax & S-Corp Strategy /
    tax-calculators, Personal Finance & Retirement / retirement-calculators,
    Investing & Wealth / investing-calculators, Health & Fitness /
    health-calculators, Auto Loan & Lease / auto-calculators.
  - Variants: OMIT both (inherited from the base page).
- `niche`: REQUIRED for every non-CATS MAIN page: the home.js `'n'` value for
  that page, e.g. `'Tax & S-Corp Strategy'`. (The 5 CATS-linked pages do not
  need it.) Variants: OMIT (inherited).
- `base`: VARIANTS ONLY — slug of the main calculator this page reuses, e.g.
  `'mortgage-payment-calculator'`. A variant spec contains ONLY: slug, title,
  seo_title (if the old variant title is long), desc, blurb, fields (same
  field ids as the base, different `value` defaults = the variant's presets),
  test. It OMITs js/how/catname/catpage/niche (inherited from the base).
- `blurb`: one-line intro under the H1. Mains: use the old niche-page or
  home.js description when it fits, else write a fresh one-liner. Variants:
  name the preset, e.g. `'Stripe vs PayPal fees on a $100 sale.'`
- `fields`: the form. Each field: `{'id', 'label', 'value'}` plus optional
  `'type'` (`'number'` default; `'select'` with `'options'` as
  `[[value, label], ...]`; `'textarea'`; `'date'`; `'text'`), `'step'`,
  `'grp'` (`'us'`/`'metric'` for unit-toggle rows — see the BMI spec in
  build_catalog.py). Labels carry units: `'Loan amount ($)'`,
  `'Annual interest rate (%)'`. Field `id`s MUST match the ids used in `js`.
  Defaults MUST be the old page's defaults: for specialized pages, the schema
  `def` values; for fee pages, the old HTML input `value`s; for variants, the
  variant's preset values (read them from the old variant HTML — check the
  rendered input values and any preset script in that file).
- `js`: a raw Python string (`r'''...'''`) defining
  `function calc(inp){ ... }` that returns `[[label, value], ...]` pairs.
  Helpers available at runtime (defined by the generator's WIRING):
  `money(v)` → `'$1,234.56'`, `num(v, d)` (d=2 default), `num0(v)`,
  `pct(v, d)`, `parseDate(s)`, `fmtDate(d)`, `addDays(d, n)`,
  `daysBetween(a, b)`. A pair's value may also be
  `{table: {headers: [...], rows: [[...], ...]}}` for a breakdown table
  (see the amortization spec in build_catalog.py). For pages with several
  independent sub-calculators, define named functions instead
  (`calcParents`, `calcDouble`, …) and use `custom_body`/`custom_script`
  exactly like the height-calculator spec — only if the single-form layout
  genuinely cannot express the page; prefer the single form.
  Variants: OMIT `js` (inherited).
- `how`: HTML explainer, 2–4 `<p>` paragraphs, ORIGINAL wording. Carry the
  substance of the old page's "Verified Formula, Methodology & FAQ" section
  in the site's own words (state the formula; explain what the numbers mean;
  one practical tip). NEVER copy calculator.net text. Variants: OMIT
  (inherited).
- `test`: at least 2 cases per page. Each case:
  `{'inp': {...}, 'expect': [[label, expected], ...]}` where `expected` is a
  string (exact match) or a number (tolerance 0.02, or a third element
  `pair[2]` for a custom tolerance). For named functions:
  `{'fn': 'calcParents', 'inp': {...}, 'expect': [...]}`.
  The `inp` keys MUST be the field ids (plus `unitSel` when the page has
  unit-toggle groups — the test harness passes `inp` straight to `calc`,
  so include every id the function reads, using the same defaults as the
  page's fields for ids you are not varying).
  EXPECTATIONS MUST BE VERIFIED BEFORE YOU WRITE THEM DOWN: run the OLD
  engine in node (see "Verifying math" below) AND an independent Python
  recomputation, and confirm they agree. If they disagree, find out why —
  never adjust an expectation to match new code without an independent check.
  (Phase 1 lesson: 3 of 4 test failures were wrong expectations, 1 was a
  real bug.)

## CATKEY (the second thing in the file)
`CATKEY = '<key>'` — the affiliate category key for the page. Rules:
- Specialized (non-fee) pages: the old page's `data-niche` value, e.g.
  `'tax'`, `'retirement'`, `'real-estate'`, `'ecommerce'`, `'health'`.
- Fee pages (single-platform and comparisons): the PRIMARY platform's
  `recommendedAffiliate` key from `FIGUREQUICK_PLATFORMS`:
  stripe → `'mercury'`, paypal → `'wise'`, square → `'small-business'`,
  shopify / etsy / amazon / ebay / tiktok → `'shopify'`,
  gumroad / lemonsqueezy → `'sellfy'`.
  (This makes the new page's featured card name the same brand as the old
  page's card. The top-3 then falls back to the ecommerce top-3 for the
  brand keys — that is the formula's defined behavior; note it in your
  group summary, do not invent a different key.)
- `fee-misc` pages: use `data-niche` unless the old page's rendered card
  names a platform brand — check the rendered old page (below) and match it.
- Variants: same CATKEY as their base page.

## Verifying math (do this for EVERY page)
1. Old engine in node: load the reference JS in a sandbox and call it.
   Specialized: `computeSpecializedFormula(calc_id, values_in_field_order,
   money_fn, 0)` returns `{kpis, rows, ...}` — the KPI labels/values and
   table rows are your expectations. Fee pages: the `r(platform, gross,
   shippingCost, cogs, monthlyOrders, isIntl, isCurrencyConv, customPct,
   customFixed)` function in app.js — extract it (it is the `r=function(a,c,
   s,h,f,v,y,I,g){...}` near `primaryPlatform` in app.js) and call it with
   the platform object from `FIGUREQUICK_PLATFORMS`.
2. Independent Python recomputation of the same inputs. The two MUST agree.
3. Old page rendered output (strongest check): serve the snapshot and dump
   the DOM in headless Chrome:
   ```
   cd conversion-specs/_reference/old-site && python3 -m http.server 8823 --bind 127.0.0.1 &
   /home/hatch/workspace/.render-scratch/chrome-extract/opt/google/chrome/chrome \
     --headless=new --no-sandbox --disable-gpu --virtual-time-budget=9000 \
     --dump-dom http://127.0.0.1:8823/<slug>.html > /tmp/<slug>-old.html
   ```
   Read the KPI labels/values and table rows from the DOM. They must match
   your test expectations. (Chrome binary path above is exact; use a fresh
   port if 8823 is busy. `file://` will NOT work — use the http server.)
4. Your spec's `js`: extract it and run it in node against your test cases
   (a small script that loads the spec file's js + the WIRING helpers from
   build_catalog.py). All cases must pass before you hand the spec in.
5. Rendered card check: from the old page's DOM, read the `.aff-title`
   text. Then in node, load `config.js` and confirm
   `affiliates[CATKEY].headline` is the same text. If it is not, your CATKEY
   is wrong — fix it, do not change the headline.

## Fee pages — the engine (read this carefully)
The fee function from app.js (minified names expanded):
```
function feeFor(platform, gross, shippingCost, cogs, monthlyOrders, isIntl, isCurrencyConv, customPct, customFixed){
  var pct = (typeof customPct === 'number') ? customPct : platform.percentFee;
  var fix = (typeof customFixed === 'number') ? customFixed : platform.fixedFee;
  if (isIntl) pct += platform.intlExtraPercent || 0;
  if (isCurrencyConv) pct += platform.currencyConvPercent || 0;
  var fee = gross > 0 ? gross * (pct/100) + fix : 0;
  var netPayout = gross - fee;
  var netProfit = netPayout - shippingCost - cogs;
  var margin = gross > 0 ? netProfit / gross * 100 : 0;
  var effectiveFeePct = gross > 0 ? fee / gross * 100 : 0;
  var reverseGross = (pct < 100 && gross > 0) ? (gross + fix) / (1 - pct/100) : gross;
  var monthlyFees = fee * monthlyOrders;
  var monthlyProfit = netProfit * monthlyOrders - (platform.subscriptionFeeMonthly || 0);
  return {fee, netPayout, netProfit, margin, effectiveFeePct, reverseGross, monthlyFees, monthlyProfit};
}
```
`gross` = salePrice + shippingCharged. The page's PRIMARY platform uses the
form's custom percent/fixed (which default to that platform's own rates);
every OTHER platform in the comparison table uses its own percentFee/fixedFee.
The old fee page's form fields (from the old HTML): `salePrice`,
`shippingCharged`, `cogs`, `shippingCost`, `monthlyOrders`, `customPercent`,
`customFixed`, `isIntl` (checkbox), `isCurrencyConv` (checkbox).
The new form has NO checkboxes (the generator's WIRING cannot read them):
use `select` fields for the two toggles:
`{'id': 'isIntl', 'label': 'International card?', 'type': 'select', 'value': 'no', 'options': [['no','No'],['yes','Yes']]}` (same for
`isCurrencyConv`), and in `js` treat `inp.isIntl === 'yes'` as true.
The old page's KPIs (verify per page in the DOM): Platform Fee, Net Payout,
Net Profit / Order, Monthly Net Profit (with Effective Fee Rate, Net Margin,
Monthly Fees as sub-labels). Your new `calc` MUST return the same four KPI
labels/values, plus the Reverse Invoice Amount (`reverseGross`) and Monthly
Fees as their own lines, plus a `{table}` pair comparing ALL 10 platforms
(fee, net payout, net profit per order, monthly profit) for the same inputs
— that table is the old page's comparison table, and it is core to the page.
For comparison pages (stripe-vs-paypal etc.): return both platforms' fee /
payout / profit lines plus the same all-platform table. The page's platform
is FIXED (the old page's platform dropdown goes away — the page IS the
Stripe calculator); the custom rate/fixed fields stay so users can override.
Platform objects: read `percentFee`, `fixedFee`, `intlExtraPercent`,
`currencyConvPercent`, `subscriptionFeeMonthly` from
`FIGUREQUICK_PLATFORMS` in config.js and hard-code those numbers into your
`js` (with a comment naming the platform). Fee rates are baked into the old
code the same way — do not fetch live rates.

## Worked example (copy this shape)
The pilot spec the coordinator already merged is `debt-payoff-calculator` in
build_catalog.py (search for `debt-payoff-calculator`): short title + long
`seo_title`, `desc` from the old meta, `catname`/`catpage`/`niche` from the
old niche, 4 fields, a `js` that ports the engine's month-by-month simulation
and returns the old KPI labels plus a `{table}` pair, a 3-paragraph original
`how`, 2 test cases verified against the old engine AND independent Python
math, `CATKEY = 'retirement'`. Your specs must look like that.

## Also write
`conversion-specs/<group>/GROUP-SUMMARY.md`: one line per page (slug,
converted yes/no, catkey, test cases passed), plus any page you could NOT
convert cleanly and why. If a page's math cannot be reproduced exactly,
write the spec file anyway with the problem noted in the summary and mark it
blocked — do NOT fake the numbers. The coordinator will leave that page in
the old format.

## Hard rules
- Original wording only for `how` — never copy calculator.net text.
- Never invent a price, rate, fee, or formula constant — every number comes
  from the old engine, the old page, or config.js.
- Same filenames/URLs. Do not add pages to the search index or sitemap
  (the coordinator handles the build; variants stay out of the index).
- Do not touch `build_catalog.py`, `site/`, or any other group's directory.
