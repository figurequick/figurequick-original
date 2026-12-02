# Loans group — conversion summary

All 26 pages converted. Every test expectation was verified three ways: the old
engine (`computeSpecializedFormula` in `specialized-engines.js`, run in node),
an independent Python recomputation (standard amortization / month-by-month
simulation), and the old page's rendered DOM (served from
`conversion-specs/_reference/old-site` on port 8823, dumped with headless
Chrome). Rendered `.aff-title` on the old pages matches
`affiliates[CATKEY].headline` from `config.js` for all 8 main pages.

Test harness: each spec's `js` (+ the generator's WIRING helpers) run in node
against its test cases — **208/208 assertions pass** (8 mains × 2 cases × 4 KPIs
+ 18 variants × 2 cases × 4 KPIs). The breakdown `{table}` pairs were also
compared cell-for-cell against the old engine's headers/rows for all 16 main
test cases — all match.

## Main calculators (8)

- mortgage-payment-calculator — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-refinance-calculator — yes — real-estate — 2 cases (8 assertions) passed
- rental-property-roi-calculator — yes — real-estate — 2 cases (8 assertions) passed
- house-flipping-calculator — yes — real-estate — 2 cases (8 assertions) passed
- auto-loan-calculator — yes — auto — 2 cases (8 assertions) passed
- auto-lease-vs-buy-calculator — yes — auto — 2 cases (8 assertions) passed
- auto-refinance-calculator — yes — auto — 2 cases (8 assertions) passed
- sba-business-loan-calculator — yes — small-business — 2 cases (8 assertions) passed

## Mortgage variants (10, base: mortgage-payment-calculator)

- mortgage-payment-on-250k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-300k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-350k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-400k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-450k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-500k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-600k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-700k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-800k-house — yes — real-estate — 2 cases (8 assertions) passed
- mortgage-payment-on-900k-house — yes — real-estate — 2 cases (8 assertions) passed

Variant presets read from each old variant page's `data-prefill` attribute
(price, 20% down, 6.25% APR, 30 yr, taxes = 1.2% of price/yr, $1,650 insurance,
$0 HOA). Second test case per variant is the same preset at 6.75% APR.

## Auto-loan variants (8, base: auto-loan-calculator)

- auto-loan-payment-on-15k-car — yes — auto — 2 cases (8 assertions) passed
- auto-loan-payment-on-20k-car — yes — auto — 2 cases (8 assertions) passed
- auto-loan-payment-on-25k-car — yes — auto — 2 cases (8 assertions) passed
- auto-loan-payment-on-30k-car — yes — auto — 2 cases (8 assertions) passed
- auto-loan-payment-on-35k-car — yes — auto — 2 cases (8 assertions) passed
- auto-loan-payment-on-45k-car — yes — auto — 2 cases (8 assertions) passed
- auto-loan-payment-on-55k-car — yes — auto — 2 cases (8 assertions) passed
- auto-loan-payment-on-65k-car — yes — auto — 2 cases (8 assertions) passed

Variant presets read from each old variant page's `data-prefill` attribute
(price, 12% down, $0 trade-in, 6.49% APR, 60 months, 7% tax). Second test case
per variant is the same preset at 6.99% APR.

## Blocked pages

None. No page's math failed to reproduce exactly.

## Faithful-port notes (quirks carried over from the old engine, not bugs in the specs)

- **auto-refinance-calculator**: the old engine reads the "Optional Extra
  Monthly Principal Payment" field into a variable that is never used — the
  extra payment has zero effect on the old page's results (verified: the
  $100/mo-extra preset case gives the same $30.87/mo drop as with $0 extra).
  The spec keeps the field and faithfully ignores it; the `how` text says so.
  If the coordinator wants the field to actually do something, that is a
  product decision, not a conversion fix.
- **auto-lease-vs-buy-calculator**: the old engine hard-codes 7% sales tax on
  the financed amount (`price * 1.07 − down`) and a $495 lease-end fee in the
  lease net cost. Both constants are baked into the spec's `js` with a comment.
- **rental-property-roi-calculator**: cash-in is down payment + 3% of price in
  closing costs (a hard-coded 3% in the old engine); mortgage is always 30-year.
- **mortgage-payment-calculator**: PMI is estimated at 0.65% of the loan
  amount per year whenever down payment is under 20%.
- **house-flipping-calculator**: financing cost assumes 80% of
  (purchase + rehab) borrowed at the hard-money APR for the holding period.
- Term fields that are selects in the old schema (`term` / `newTerm`) are
  select fields in the specs, so `calc` receives them as strings and parses
  them with `parseFloat` (matching the generator's WIRING, which reads selects
  as strings); test inputs use the same string form.
