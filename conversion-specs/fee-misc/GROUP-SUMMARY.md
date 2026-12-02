# fee-misc group summary

All four pages are fee-engine pages (the `r(...)` fee function in `app.js`, driven by the page's `data-primary` platform). None of them has separate per-page math in `app.js` — digital-product-profit and ecommerce-profit-margin run the identical fee block as the other two; only the primary platform differs (Lemon Squeezy / Shopify). All four specs return the same four KPI lines (Platform Fee, Net Payout, Net Profit / Order, Monthly Net Profit) plus Effective Fee Rate, Net Margin, Monthly Fees, Reverse Invoice Amount, and a 10-platform comparison table identical in shape to the old page's table. The reverse page returns Reverse Invoice Amount first, since that page centers on it.

Verification for every page: old engine run in node (fee function extracted verbatim from `app.js` + platforms from `config.js`), independent Python recomputation (0 KPI mismatches), rendered old-page DOM via headless Chrome on a local server (case-1 KPIs and table rows match the DOM exactly), and the spec's own `js` run in node with the `build_catalog.py` WIRING helpers against its test cases (all pass, including full 10-row table comparisons).

- international-payment-fee-calculator — converted yes — catkey `mercury` — 2 test cases, 16 scalar expectations passed (+ table + headers)
- reverse-invoice-fee-calculator — converted yes — catkey `mercury` — 2 test cases, 16 scalar expectations passed (+ table + headers)
- digital-product-profit-calculator — converted yes — catkey `sellfy` — 2 test cases, 16 scalar expectations passed (+ table + headers)
- ecommerce-profit-margin-calculator — converted yes — catkey `shopify` — 2 test cases, 16 scalar expectations passed (+ table + headers)

Total: 80/80 node checks passed (64 scalar expectations + 8 full-table comparisons + 8 header checks).

## Notes

- CATKEYs verified against the rendered old pages: the `.aff-title` text matches `affiliates[CATKEY].headline` for all four (mercury: "Earn 4.5%+ Yield & Pay $0 Wire Fees on Your Payouts"; sellfy: "Launch Your Storefront in Minutes"; shopify: "Cut Marketplace Referral Fees to 0% With Your Own Store"). Per the SPEC-FORMAT formula, the top-3 then falls back to the ecommerce top-3 for the brand keys (mercury/sellfy/shopify) — that is the formula's defined behavior, not a per-page choice.
- Field defaults for `customPercent`/`customFixed` are the primary platform's own rates, because `app.js` overwrites the form fields with the primary platform's rates on load (confirmed by the rendered DOM: Lemon Squeezy shows a $5.50 fee even though the static HTML says 2.9 / 0.30). Stripe/Shopify: 2.9 / 0.30; Lemon Squeezy: 5 / 0.50.
- The old page's two checkboxes became `select` fields (`isIntl`, `isCurrencyConv`, default `no`) per SPEC-FORMAT; the international page's case 2 exercises both toggles (Stripe 2.9% + 1.5% intl + 1% FX = 5.4%).
- One real rounding divergence found and fixed during verification: the old engine formats margins/rates with `toFixed`, while the WIRING `num()`/`pct()` helpers use `toLocaleString`, which rounds half-up on the shortest decimal form — e.g. Etsy's 65.05% margin renders "65.0%" in the old page but "65.1%" via `num()`. The specs therefore format Effective Fee Rate and Net Margin (KPI lines and table) with `toFixed(2)` / `toFixed(1)` to match the old engine exactly. `money()` matches in both (both use `toLocaleString` 2dp).
- No pages blocked. Nothing was faked: every test expectation comes from the old engine + independent Python math + the rendered old DOM.
