# Phase 4 keywords — group summary (2026-11-19)

7 new calculators, all mains, merged with `python3 merge_group.py phase4-keywords`.
SDLT was NOT built: the site already has stamp-duty-calculator with the
current April 2025 bands, first-time relief and the additional-property
surcharge, and "sdlt calculator" is already a variant in its keyword-data
(verified against GOV.UK 2026-11-19). A second SDLT page would be a
duplicate that splits the same search intent.

| slug | converted | catkey | test cases passed |
| --- | --- | --- | --- |
| graphing-calculator | yes | ecommerce | 3 cases, 12 checks (dry run) |
| integral-calculator | yes | ecommerce | 3 cases, 6 checks (dry run) |
| derivative-calculator | yes | ecommerce | 3 cases, 6 checks (dry run) |
| algebra-calculator | yes | ecommerce | 5 cases, 14 checks (dry run) |
| gfr-calculator | yes | health | 4 cases, 12 checks (dry run) |
| bah-calculator | yes | real-estate | 2 cases, 10 checks (dry run) |
| paye-calculator | yes | tax | 4 cases, 28 checks (dry run) |

Notes:
- Graphing is the site's first canvas page: custom_body with a 600x400
  canvas, custom_script with a whitelisted expression parser (same pattern
  as sciEval in scientific-calculator) and Simpson/central-difference
  helpers shared with the integral and derivative pages. Trigonometry uses
  radians on all three (stated on the pages), unlike the scientific
  calculator, which uses degrees.
- GFR is genuinely distinct from eGFR (CKD-EPI 2021 only) and creatinine
  clearance (Cockcroft-Gault): it shows CKD-EPI 2021 AND MDRD side by side
  with CKD stage. Race is an input for the MDRD result only; CKD-EPI 2021
  is race-free. The "gfr calculator" variant was removed from the eGFR
  keyword-data entry so the two pages do not compete for the same term.
- BAH takes the user's official monthly rate (from the DoD BAH calculator)
  and computes annual totals plus the with/without-dependents difference.
  No rates are embedded or invented.
- PAYE uses the 2026-27 tax year (6 April 2026 to 5 April 2027) figures
  verified on GOV.UK 2026-11-19: personal allowance 12,570 (tapered above
  100,000), income tax 20%/40%/45% on taxable-income widths 37,700 /
  74,870, NI Class 1 8% from 12,570 to 50,270 and 2% above. Bands are
  England/Wales/Northern Ireland; Scotland differs (noted on the page).
  NI is annualised (per pay period in reality — noted on the page).
- Algebra overlaps the existing quadratic-formula page on quadratics, but
  adds linear equations (ax + b = 0), step-by-step working, and the a = 0
  fallback to the linear equation.
- All math was verified twice: independent Python recomputation AND a node
  dry run of the spec JS (88 checks, 0 failures). One dry-run failure was
  a wrong test expectation (algebra discriminant for x^2+1 is -4.00, not
  -1.00) — the code was right, the expectation was fixed.
