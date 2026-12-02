# business-insurance — group summary

All 8 pages converted. Every spec was verified three ways: the old engine in node
(`computeSpecializedFormula`, both test cases per page), an independent Python
recomputation of the same inputs, and the old page's rendered DOM (served from
`conversion-specs/_reference/old-site` on port 8823, dumped with headless Chrome).
Field defaults/steps/select options were checked against the old schemas, and each
page's rendered old `.aff-title` was checked against `affiliates[CATKEY].headline`
from `config.js`. Spec JS was run in node with the generator's WIRING helpers
against its test cases — 160 checks, 0 failures — including a full-output diff
(KPI labels/values + breakdown table headers/rows) against the old engine.

| slug | converted | catkey | test cases passed |
|---|---|---|---|
| business-breakeven-calculator | yes | small-business | 2/2 (8 KPI checks + full table diff) |
| business-valuation-calculator | yes | small-business | 2/2 (8 KPI checks + full table diff) |
| life-insurance-calculator | yes | insurance | 2/2 (8 KPI checks + full table diff) |
| homeowners-insurance-calculator | yes | insurance | 2/2 (8 KPI checks + full table diff) |
| insurance-deductible-calculator | yes | insurance | 2/2 (8 KPI checks + full table diff) |
| freelance-hourly-rate-calculator | yes | freelance | 2/2 (8 KPI checks + full table diff) |
| gig-driver-profit-calculator | yes | freelance | 2/2 (8 KPI checks + full table diff) |
| ecommerce-roas-calculator | yes | ecommerce | 2/2 (8 KPI checks + full table diff) |

No blocked pages. Nothing was faked; no page's math failed to reproduce.

## Notes for the coordinator

- **SPEC-FORMAT.md's node call is wrong for these pages.** It says to call
  `computeSpecializedFormula(calc_id, values, money_fn, 0)`, but the 4th argument
  is a number formatter, not 0 — app.js passes `Me`, i.e.
  `e => isFinite(e) ? Math.round(e).toLocaleString("en-US") : "0"`. Passing 0
  throws `TypeError: h is not a function` on any page whose engine uses `h(...)`
  (breakeven, homeowners, freelance, gig, and others). I used the `Me` equivalent.
- **Negative money formats old-style.** The old money fn renders negatives as
  `-$5,984.50` (minus before the $); the generator's WIRING `money()` renders
  `$-5,984.50`. Each spec's `js` therefore defines a local `m()` helper that
  reproduces the old format exactly, and uses it for all money values. This
  matters for breakeven (the "50% of Break-Even" row is always negative),
  life insurance (the assets row), freelance/gig (the negative table rows are
  built with `"-" + m(...)` as in the old engine), and ROAS (negative profits).
  WIRING `num0()` was verified equivalent to the old `Me()` integer formatter
  (113.5 → "114", 226.5 → "227").
- **ROAS CATKEY is `ecommerce`, and the old card is the Shopify card.** There is
  no `affiliates.ecommerce` key in config.js, so both the old page (app.js:
  `affiliates[Ue] || affiliates.shopify`) and the new page (affiliate-cards.js:
  same fallback) render the Shopify featured card — verified: the rendered old
  `.aff-title` is "Cut Marketplace Referral Fees to 0% With Your Own Store", the
  Shopify headline. The top-3 uses `top3Matrix.ecommerce`, which exists.
- **One Python-vs-JS formatting artifact (not a formula difference).** In the
  gig-driver table, monthly mileage write-off is 569.50 × 4.33 = 2465.935; JS
  `toLocaleString` rounds it to "$2,465.94" (matching the old engine and the old
  DOM) while Python's `:.2f` gives "$2,465.93" (round-half-even on the binary
  double). The spec's JS is JavaScript, so it produces the old value.
- **Dropped old KPI sub-labels.** The new format returns label/value pairs only,
  so the old KPI `sub` strings are not carried over (e.g. the deductible
  calculator's "✅ Emergency fund covers risk" / "⚠️ Build emergency fund first"
  verdict, which depends on savings ≥ 2× the new deductible). The `how` text on
  the deductible page states the emergency-fund rule instead.
- **Select fields:** valuation multiple, homeowners liability/deductible are
  `select` fields; the spec JS coerces them with `Number(...)` because the live
  page delivers them as strings (`data-f="str"`). Test inputs pass strings for
  those fields to mirror the live page.
