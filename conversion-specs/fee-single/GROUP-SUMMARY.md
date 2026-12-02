# fee-single group summary

All 10 single-platform fee calculators converted. Every spec was verified three
ways: the old fee engine extracted verbatim from `app.js` and run in node, an
independent Python recomputation, and the rendered old page DOM (served on
`http://127.0.0.1:8823`, Chrome `--dump-dom`). For the default inputs, all 10
rendered comparison tables (10 rows each) match the old engine exactly, and
every rendered `.aff-title` equals `affiliates[CATKEY].headline` from
`config.js`. Each spec's `js` was run in node against its own test cases with
the build's WIRING helpers: **30/30 cases passed**, including the full
10-platform comparison table in every case (not just the scalar KPIs).

Each spec returns the old page's four KPI labels/values (Platform Fee, Net
Payout, Net Profit / Order, Monthly Net Profit) plus Effective Fee Rate, Net
Margin, Monthly Fees, and Reverse Invoice Amount, plus a `{table}` pair
comparing all 10 platforms (fee, net payout, net profit with margin, monthly
profit, vs-Selected diff). The international and currency-conversion toggles
are Yes/No selects (no checkboxes). Custom rate/fixed fields default to the
primary platform's own rates — the old HTML shows 2.9 / 0.30 for every page,
but `app.js` overwrites those on load with the primary platform's rates
(`i()` is called at startup), and the rendered DOM confirms the platform
rates are what the old page actually computes with.

| slug | converted | catkey | test cases passed |
|---|---|---|---|
| stripe-fee-calculator | yes | mercury | 3/3 |
| paypal-fee-calculator | yes | wise | 3/3 |
| square-fee-calculator | yes | small-business | 3/3 |
| shopify-fee-calculator | yes | shopify | 3/3 |
| etsy-fee-calculator | yes | shopify | 3/3 |
| amazon-fba-fee-calculator | yes | shopify | 3/3 |
| ebay-fee-calculator | yes | shopify | 3/3 |
| tiktok-shop-fee-calculator | yes | shopify | 3/3 |
| gumroad-fee-calculator | yes | sellfy | 3/3 |
| lemonsqueezy-fee-calculator | yes | sellfy | 3/3 |

Blocked pages: none.

Notes for the coordinator:
- CATKEY follows the SPEC-FORMAT fee rule (primary platform's
  `recommendedAffiliate`), so the featured card brand matches the old page's
  rendered card on all 10 pages (verified). Per the spec, the top-3 then falls
  back to the ecommerce top-3 for the brand keys (mercury / wise /
  small-business / sellfy) — that is the formula's defined behavior, not a
  bug in these specs.
- Rounding quirk found and handled: the old page formats margins/rates with
  `toFixed(1)`/`toFixed(2)`, while the WIRING `num()`/`pct()` helpers use
  `toLocaleString`, and the two disagree at exact .x5 boundaries (Etsy T1
  margin: old page and `toFixed(1)` give 65.0%, `num(...,1)` gives 65.1%).
  The specs therefore use `.toFixed(1)` / `.toFixed(2)` for Net Margin,
  Effective Fee Rate, and the table margin column, matching the old page.
  Money values use `money()` (same `toLocaleString` as the old `b()`), with a
  local `m()` wrapper so negatives render as `-$x.xx` exactly like the old
  page instead of `$-x.xx`.
- Independent Python math agrees with the node old engine to the cent on all
  values; the only deviations were 1-cent differences on exact .xx5 boundary
  values (e.g. Stripe T2 net profit $158.035), caused by JS `toLocaleString`
  rounding the shortest decimal representation while Python rounds the exact
  binary value. JS is authoritative here because both the old page and the
  new page run in JS, and the spec expectations use the JS values.
- Test case shapes per page: T1 = old defaults ($100 sale, $25 COGS,
  100 orders/mo); T2 = international + currency conversion ($250 + $12.50
  shipping, $80 COGS, $9.99 shipping cost, 40 orders/mo); T3 = custom rate
  override (2.0% + $0.10 on a $49.99 + $4.99 sale, 250 orders/mo).
