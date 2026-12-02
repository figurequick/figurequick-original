# retire-invest group summary

All 11 pages converted. Every test expectation was verified three ways: the old
engine in node (`computeSpecializedFormula`), an independent Python
recomputation (exact agreement on all cases), and the rendered old page DOM
(served from `conversion-specs/_reference/old-site` on port 8823, dumped with
headless Chrome — KPI labels/subs and breakdown tables match). Rendered card
brands also verified: fire/401k pages show the Empower headline
("Uncover Hidden 401(k) Fees & Plan Retirement Free" = affiliates.retirement.headline);
compound/dividend/cagr pages show the Moomoo headline
("Invest With $0 Commissions, Free DRIP & 5.1% Cash Sweep APY" =
affiliates.investing.headline). Spec `js` was run in node against all test
cases — 22/22 pass — and a full-output comparison of my `calc` vs the old
engine (KPI labels/values + table headers/rows) shows 0 mismatches across all
22 cases. Variant presets were read from each variant's `data-prefill`
attribute (spending, 120000 portfolio, 2500/mo, 7.5% return, 4% SWR).

| slug | converted | catkey | test cases passed |
|---|---|---|---|
| fire-retirement-calculator | yes | retirement | 2/2 |
| 401k-calculator | yes | retirement | 2/2 |
| compound-interest-calculator | yes | investing | 2/2 |
| dividend-drip-calculator | yes | investing | 2/2 |
| cagr-investment-calculator | yes | investing | 2/2 |
| fire-retirement-number-for-40k-yr | yes | retirement | 2/2 |
| fire-retirement-number-for-50k-yr | yes | retirement | 2/2 |
| fire-retirement-number-for-60k-yr | yes | retirement | 2/2 |
| fire-retirement-number-for-80k-yr | yes | retirement | 2/2 |
| fire-retirement-number-for-100k-yr | yes | retirement | 2/2 |
| fire-retirement-number-for-150k-yr | yes | retirement | 2/2 |

Notes:
- `compound-interest-calculator` uses the required title 'Compound Interest
  Calculator' with catname 'Financial Calculators' / catpage
  'financial-calculators.html' and no `niche` (CATS-linked page).
- `fire-retirement-calculator` and `401k-calculator` use niche 'Personal
  Finance & Retirement' (retirement-calculators.html);
  `dividend-drip-calculator` and `cagr-investment-calculator` use niche
  'Investing & Wealth' (investing-calculators.html).
- Faithful-port quirks preserved from the old engine: the compound-interest
  milestone table rows compound the principal monthly regardless of the
  chosen compounding frequency (only the KPI uses the frequency); the 401(k)
  KPI label is dynamic ("401(k) Balance at Age N" with retirement age clamped
  to at least current age + 1); the FIRE time-to-freedom simulation caps at
  720 months.
- No blocked pages.
