# Tax group — conversion summary

20 pages, all converted. Every spec's `js` was run in node (with the real
WIRING helpers from `build_catalog.py`) against its test cases, and every
case's full output — KPI labels/values AND breakdown-table headers/rows —
was compared against the old `computeSpecializedFormula` engine for the same
inputs. All test expectations were also recomputed independently in Python;
Python and the old engine agreed on every value.

Verification notes:
- Rendered old DOMs (local http server on port 8823 + headless Chrome
  `--dump-dom`) confirmed the default KPI values and table rows for all
  4 mains, and for the 40k SE and 80k LLC variants (preset rendering + KPIs).
- Rendered `.aff-title` on the old pages: "Find Every Tax Write-Off You're
  Missing" (all tax-niche pages) = `affiliates['tax'].headline` (Keeper Tax);
  "Send Invoices, Track Expenses & Mileage, Built for 1099s" (1099-vs-w2) =
  `affiliates['freelance'].headline` (FreshBooks). CATKEY equals the old
  page's `data-niche` in every case.
- Variant presets were read from each old variant page's `data-prefill`
  attribute. SE variants: write-offs = 12% of gross, Single $14,600 std
  deduction, 4.5% state, $0 credits. LLC variants: salary = 42% of profit,
  $1,800 admin cost, 22% tax rate.
- The new `js` uses a local `m()` formatter matching the old engine's money
  formatter (minus sign before the `$`, e.g. `-$1,234.56`) because the
  WIRING `money()` puts the minus after the `$`; table rows can go negative
  (e.g. 1099-vs-W2 gross-earnings advantage, capital-gains net profit).
- Faithful ports of old-engine quirks: the 1099-vs-W2 break-even rate
  multiplies the W-2 package by 1.08; its federal tax is a flat 20% after
  half the SE tax, QBI, and the $14,600 standard deduction; the SE
  calculator uses single-filer 2026 brackets; the capital-gains holding
  saving compares the long-term rate against a 24% marginal rate (or 15%
  for short-term holdings). None of these were "fixed" — they are the old
  page's math.

| slug | converted | catkey | test cases passed |
|---|---|---|---|
| self-employment-tax-calculator | yes | tax | 3/3 |
| 1099-vs-w2-calculator | yes | freelance | 3/3 |
| llc-vs-scorp-tax-calculator | yes | tax | 3/3 |
| capital-gains-tax-calculator | yes | tax | 3/3 |
| 1099-self-employment-tax-on-40k | yes | tax | 2/2 |
| 1099-self-employment-tax-on-50k | yes | tax | 2/2 |
| 1099-self-employment-tax-on-60k | yes | tax | 2/2 |
| 1099-self-employment-tax-on-75k | yes | tax | 2/2 |
| 1099-self-employment-tax-on-90k | yes | tax | 2/2 |
| 1099-self-employment-tax-on-110k | yes | tax | 2/2 |
| 1099-self-employment-tax-on-140k | yes | tax | 2/2 |
| 1099-self-employment-tax-on-200k | yes | tax | 2/2 |
| llc-vs-scorp-tax-on-80k-profit | yes | tax | 2/2 |
| llc-vs-scorp-tax-on-100k-profit | yes | tax | 2/2 |
| llc-vs-scorp-tax-on-120k-profit | yes | tax | 2/2 |
| llc-vs-scorp-tax-on-150k-profit | yes | tax | 2/2 |
| llc-vs-scorp-tax-on-175k-profit | yes | tax | 2/2 |
| llc-vs-scorp-tax-on-200k-profit | yes | tax | 2/2 |
| llc-vs-scorp-tax-on-250k-profit | yes | tax | 2/2 |
| llc-vs-scorp-tax-on-350k-profit | yes | tax | 2/2 |

Total: 44/44 test cases passed. No blocked pages.
