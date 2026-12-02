# Keyword data schema — FigureQuick landing-page pass (2026-11-16)

One JSON file per group in `keyword-data/`. Keyed by page slug. The generator
(`build_catalog.py`) loads every `keyword-data/*.json` at build time and uses
the data in `render_calc_page` for that slug. Pages with no entry keep their
current blurb/desc and get no FAQ section.

## Schema (per slug)

```json
{
  "loan-calculator": {
    "primary": "loan calculator",
    "variants": ["monthly loan payment calculator", "personal loan calculator", "loan payment calculator"],
    "intro": "Use this free loan calculator to work out your monthly payment, total interest, and total cost before you borrow. Enter the amount, rate, and term to see your monthly loan payment in seconds.",
    "meta": "Free loan calculator: work out your monthly loan payment, total interest, and total cost. Try the monthly loan payment calculator — no sign-up.",
    "faq": [
      {"q": "How do I calculate my monthly loan payment?", "a": "Enter the loan amount, the annual interest rate, and the term in months, then click Calculate. The calculator shows your monthly payment, total interest, and total amount paid."},
      {"q": "What is the total cost of a loan?", "a": "The total cost is your monthly payment times the number of months. The calculator shows it as Total Paid, alongside Total Interest, so you can compare loan options side by side."}
    ]
  }
}
```

## Field rules

- `primary` (required): the head term, lowercase, as users type it. Usually the
  page title lowercased — or the best-known variant when it differs
  (e.g. the mortgage-payment page's primary is `mortgage calculator`).
- `variants` (required, 2–4): long-tail terms, lowercase, phrased as real
  searches a person would type. Must be genuinely related to what this
  calculator computes.
- `intro` (required): 1–2 sentences, 200–300 chars. Uses `primary` + 1–2
  variants naturally. Says what the calculator does, drawn from the spec's
  desc/blurb/how. It REPLACES the spec blurb as the visible intro under the
  H1 on the calculator page only (niche-list descriptions keep the original
  blurb). Must not repeat the blurb verbatim.
- `meta` (required): the meta description, **≤ 160 characters**, complete
  sentence(s). Includes `primary` + at least one variant. Replaces the spec
  desc in the meta tag, og:description, twitter:description, and JSON-LD.
- `faq` (required, 2–3 items): questions real users ask about THIS calculator.
  Answers 1–3 sentences, plain language, **only from the spec** (title, desc,
  blurb, how, fields, result labels). No invented rates, fees, laws, dates,
  or external claims. No medical/financial advice beyond describing what the
  calculator computes (results are estimates — say so where relevant). No
  "according to…" citations. No volume/competition figures anywhere.

## Hard rules (no exceptions)

- **No Google Trends fetching.** Live Trends queries return HTTP 429 from this
  environment (Google rate-limits the shared egress IP) — do not attempt them
  through any tool. **Never invent search-volume ranges, competition figures,
  or popularity claims.** If a term's popularity is unknown, say nothing about it.
- **No invented facts.** Every claim in intro/meta/faq must be checkable
  against the page's spec. When in doubt, leave it out.
- **Amount-specific variant pages** (e.g. `mortgage-payment-on-250k-house`,
  `tdee-calories-for-140-lb-weight-loss`, `shopify-vs-etsy-fees-on-25-dollar-item`):
  intro/meta/faq MUST name the specific amount or figure. Do not paste
  identical copy across the variants — vary the amount and at least one FAQ.
- **Every slug in your assigned group appears exactly once; no extra slugs.**
  Valid JSON (`json.load` must pass). ASCII apostrophes only in text
  (avoid curly quotes); no double quotes inside `intro`/`meta`/`faq` strings
  unless escaped — simplest is to avoid `"` in the text entirely.
- Read the spec for each page BEFORE writing: CATS specs live in
  `build_catalog.py` (title/desc/blurb/how/fields); converted specs live in
  `conversion-specs/<group>/*.py` (a `SPEC = {...}` dict per file).
