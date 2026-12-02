# Construction group — conversion summary

All 16 pages converted. CATKEY is `construction` for every page (verified: the old
pages' rendered `.aff-title` is "Compare 3 Licensed Local Contractor Bids, Free",
which equals `affiliates['construction'].headline` in config.js — Angi card).

Verification per page: old engine run in node + independent Python recomputation
(all agree) + rendered old-page DOM check (local http server + headless Chrome
dump-dom) + the spec's own `js` run in node against its test cases. The 3 mains'
`{table}` pairs were also compared cell-by-cell against the old engine's
headers/rows for both test inputs — exact match.

| slug | converted | catkey | test cases passed |
|---|---|---|---|
| concrete-calculator | yes | construction | 2/2 |
| roofing-calculator | yes | construction | 2/2 |
| flooring-tile-calculator | yes | construction | 2/2 |
| concrete-calculator-10x10-slab | yes | construction | 2/2 |
| concrete-calculator-12x12-slab | yes | construction | 2/2 |
| concrete-calculator-16x20-slab | yes | construction | 2/2 |
| concrete-calculator-20x20-slab | yes | construction | 2/2 |
| concrete-calculator-24x24-slab | yes | construction | 2/2 |
| concrete-calculator-24x30-slab | yes | construction | 2/2 |
| concrete-calculator-30x40-slab | yes | construction | 2/2 |
| concrete-calculator-40x60-slab | yes | construction | 2/2 |
| roof-replacement-cost-1500-sq-ft | yes | construction | 2/2 |
| roof-replacement-cost-1800-sq-ft | yes | construction | 2/2 |
| roof-replacement-cost-2200-sq-ft | yes | construction | 2/2 |
| roof-replacement-cost-2800-sq-ft | yes | construction | 2/2 |
| roof-replacement-cost-3500-sq-ft | yes | construction | 2/2 |

Total: 32/32 test cases pass. No blocked pages.

## Notes for the coordinator

- `concrete-calculator` uses the mandated title `'Concrete Calculator'` with
  catname `'Other Calculators'` / catpage `'other-calculators.html'` and no
  `niche` (CATS-linked page). `roofing-calculator` and
  `flooring-tile-calculator` use `'Construction & Home Improvement Calculators'`
  / `'construction-calculators.html'` with niche `'Construction & Home Improvement'`.
  All three have `data-niche="construction"` on the old page, confirmed from
  pages-meta.json and the old HTML.
- Roofing pitch is a `select` field, so the generator's WIRING passes it as a
  string (`data-f="str"`); the spec's `js` does `parseFloat(inp.pitch)` and the
  test inputs pass pitch as a string (`'1.118'`, `'1.202'`) to mirror the browser.
- Variant presets come from each old variant page's `data-prefill` attribute
  (concrete slabs preset length/width only; roof variants preset footprint only;
  all other fields keep the base defaults). Preset test case 1 in every variant
  spec is the preset itself, verified against the rendered old DOM.
- Variant titles are the old H1s verbatim (e.g. "How Many Yards & Bags of
  Concrete for a 10' × 10' Slab?"); `seo_title` is omitted for variants since
  the old `<title>` is just the H1 + " | FigureQuick".
- The old KPI "sub" lines (e.g. "211.2 cu ft (576 sq ft)", "Or 470 × 60-lb
  bags", "$6.74 per sq ft") are not separate pairs; the same information is
  carried in the `{table}` pair, which reproduces the old breakdown table
  exactly (headers + all 5 rows, verified against the old engine).
