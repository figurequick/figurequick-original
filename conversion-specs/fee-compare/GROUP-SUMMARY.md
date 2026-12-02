# fee-compare — group summary

23 pages: 10 two-platform comparison calculators (MAIN) + 13 amount variants.
Every test expectation was computed with the old fee engine from app.js (run in node)
and cross-checked against an independent Python recomputation of the same inputs
and against the rendered old page DOM (345 numeric checks: KPI fee / reverse invoice /
monthly fees / effective rate / margin + all 10 comparison-table rows per page — 0 mismatches).

Notes:
- Field defaults for customPercent/customFixed are the PRIMARY platform’s own rates,
  because the old page’s JS overwrites the HTML defaults (2.9/0.30) with the primary
  platform’s rates on load (verified in the rendered DOM: e.g. paypal-vs-square shows
  a 3.98% effective rate at defaults, i.e. PayPal’s 3.49% + $0.49).
- Variant salePrice presets come from each variant page’s data-prefill attribute and
  are confirmed by the rendered old DOM (table rows use the preset gross, e.g. $150).
- The comparison table’s net-profit cell formats the margin with toFixed(1), matching
  the old page; the WIRING num() helper would round the Etsy margin 65.05% to 65.1%
  where the old page shows 65.0%.
- CATKEY is the primary platform’s recommendedAffiliate; the rendered old card brand
  (.aff-title) was checked against affiliates[CATKEY].headline from config.js for every
  page and matches. The top-3 then falls back to the ecommerce top-3 for the brand keys
  (mercury/wise/small-business/sellfy) per the spec formula’s defined behavior.
- Money values use the WIRING money() format, so negative amounts render as e.g. $-1.02
  (old page showed -$1.02); the numeric values are identical.

| slug | converted | catkey | test cases |
|---|---|---|---|
| stripe-vs-paypal-calculator | yes | mercury | 2 |
| paypal-vs-square-calculator | yes | wise | 2 |
| stripe-vs-square-calculator | yes | mercury | 2 |
| shopify-vs-etsy-calculator | yes | shopify | 2 |
| shopify-vs-amazon-calculator | yes | shopify | 2 |
| shopify-vs-tiktok-shop-calculator | yes | shopify | 2 |
| etsy-vs-ebay-calculator | yes | shopify | 2 |
| amazon-vs-ebay-calculator | yes | shopify | 2 |
| gumroad-vs-lemonsqueezy-calculator | yes | sellfy | 2 |
| gumroad-vs-shopify-calculator | yes | sellfy | 2 |
| stripe-vs-paypal-fee-on-50-dollars | yes | mercury | 2 |
| stripe-vs-paypal-fee-on-100-dollars | yes | mercury | 2 |
| stripe-vs-paypal-fee-on-250-dollars | yes | mercury | 2 |
| stripe-vs-paypal-fee-on-500-dollars | yes | mercury | 2 |
| stripe-vs-paypal-fee-on-1000-dollars | yes | mercury | 2 |
| stripe-vs-paypal-fee-on-2500-dollars | yes | mercury | 2 |
| stripe-vs-paypal-fee-on-5000-dollars | yes | mercury | 2 |
| stripe-vs-paypal-fee-on-10000-dollars | yes | mercury | 2 |
| shopify-vs-etsy-fees-on-25-dollar-item | yes | shopify | 2 |
| shopify-vs-etsy-fees-on-50-dollar-item | yes | shopify | 2 |
| shopify-vs-etsy-fees-on-75-dollar-item | yes | shopify | 2 |
| shopify-vs-etsy-fees-on-150-dollar-item | yes | shopify | 2 |
| shopify-vs-etsy-fees-on-300-dollar-item | yes | shopify | 2 |

Blocked pages: none. All 23 converted cleanly.
