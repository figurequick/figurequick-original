# Batch 3 group summary — FigureQuick Phase 2 (35 calculators)

All 35 specs converted cleanly. No page was left blocked or unconverted.
Coordinator's independent harness (exact WIRING helpers from build_catalog.py,
TZ=UTC): **107/107 test cases pass, 0 fail.** All math independently verified
in Python + Node before expectations were written.

## Math (17) — Math Calculators, CATKEY 'ecommerce'

| Slug | Tests |
|---|---|
| permutation-combination-calculator | 3 |
| prime-factorization-calculator | 3 |
| probability-calculator | 3 |
| pythagorean-theorem-calculator | 3 |
| quadratic-formula-calculator | 3 |
| ratio-calculator | 3 |
| right-triangle-calculator | 3 |
| root-calculator | 3 |
| rounding-calculator | 3 |
| sample-size-calculator | 3 |
| scientific-notation-calculator | 3 |
| slope-calculator | 3 |
| statistics-calculator | 2 |
| surface-area-calculator | 4 |
| volume-calculator | 5 |
| z-score-calculator | 3 |
| big-number-calculator | 2 |

## Other (12) — Other Calculators, CATKEY 'ecommerce'

| Slug | Tests |
|---|---|
| day-counter-calculator | 3 |
| day-of-the-week-calculator | 3 |
| density-calculator | 3 |
| distance-calculator | 3 |
| gdp-calculator | 3 |
| molarity-calculator | 3 |
| molecular-weight-calculator | 4 |
| speed-calculator | 3 |
| time-card-calculator | 3 |
| time-duration-calculator | 3 |
| time-zone-calculator | 3 |
| currency-calculator | 3 |

## Construction (6) — Construction & Home Improvement Calculators, CATKEY 'construction'

| Slug | Tests |
|---|---|
| btu-calculator | 3 |
| electricity-calculator | 3 |
| gravel-calculator | 3 |
| mulch-calculator | 3 |
| square-footage-calculator | 3 |
| stair-calculator | 3 |

## Corrections made during verification

- **Slope (math):** equation expectations fixed from `y = 2x + 0.00` to
  `y = 2.00x + 0.00` — the JS formats the slope with `num(m, 2)`.
- **Electricity (construction):** daily cost $0.075 → expectation `$0.08`.
  Python float formatting gave $0.07 (round-half-even on the binary double);
  exact Decimal 0.075 rounds half-up to $0.08, agreeing with the generator's
  `money()` (toLocaleString).
- **Currency (other):** the spec as first written used `''' + WIRING` in
  `custom_script`, which raises `NameError` when merge_group.py execs the
  spec file (WIRING is not in scope there). Fixed by inlining the full
  WIRING text (2,782 chars) into `custom_script`; merge-style exec now
  passes. The currency page uses `custom_body`/`custom_script` (height
  pattern) because a plain spec has no hook for the rates fetch; it has no
  `js` key and its `calc` lives in `custom_script`.
- **Molecular weight (other):** H2O = 18.02 (exact 18.015), confirmed before
  writing — not 18.01.

## Flags for the merge

- **Time-zone tests are TZ-dependent.** The three expectations assume the
  harness runs in UTC (local offset 0). The calculator itself is correct in
  any timezone (it reads `getTimezoneOffset()` at runtime), but run the test
  harness with `TZ=UTC` or those three cases will fail on a non-UTC machine.
- **Currency API:** open.er-api.com (`https://open.er-api.com/v6/latest/USD`,
  verified with curl — returns `{"result":"success","rates":{...}}` with all
  20 select currencies). Frankfurter also works but lacks AED. No key or
  signup. The rate field is always shown and editable: the page script fills
  it from fetched rates on load / on From-To change, and if the fetch fails
  it stays at 1 for manual entry. Tests pass a fixed rate in `inp`, so no
  test depends on the network.
- **Construction is an old niche** (not a CATS main): needs home.js
  pre-seeding and a hand-added list on the static
  construction-calculators.html page, as in Batch 1. Math (17) and Other
  (12) are CATS mains — add them to CATS['Math Calculators'] and
  CATS['Other Calculators'].
- Counts to update: all-calculators `<li>` 165 → 200, home.js merged
  165 → 200, sitemap 260 → 295, homepage intro "165 free online
  calculators" → "200". Build must run twice to converge.
