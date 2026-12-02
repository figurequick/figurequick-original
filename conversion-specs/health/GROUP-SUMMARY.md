# Health group — conversion summary

CATKEY for all 9 pages is `health` (old `data-niche` = `health`; rendered old
`.aff-title` on all three mains is "Turn Your Exact TDEE & Macro Numbers Into
an Automated Meal Plan", which equals `affiliates['health'].headline` in
config.js — MyFitnessPal card).

| slug | converted | catkey | test cases passed |
|---|---|---|---|
| tdee-calorie-calculator | yes | health | 3/3 |
| macro-calculator | yes | health | 3/3 |
| one-rep-max-calculator | yes | health | 3/3 |
| tdee-calories-for-140-lb-weight-loss | yes | health | 2/2 |
| tdee-calories-for-160-lb-weight-loss | yes | health | 2/2 |
| tdee-calories-for-180-lb-weight-loss | yes | health | 2/2 |
| tdee-calories-for-200-lb-weight-loss | yes | health | 2/2 |
| tdee-calories-for-220-lb-weight-loss | yes | health | 2/2 |
| tdee-calories-for-240-lb-weight-loss | yes | health | 2/2 |

No pages blocked. All 21 test cases pass in node against the spec JS + WIRING
helpers, and every expectation was verified three ways: the old engine
(`computeSpecializedFormula` in node), an independent Python recomputation,
and the rendered old-page DOM (headless Chrome dump of the old-site snapshot,
port 8823) — including full breakdown-table rows, not just KPIs.

Notes for the coordinator:
- `tdee-calorie-calculator` uses the mandated title `Calorie Calculator` with
  catname `Fitness & Health Calculators` / catpage
  `fitness-health-calculators.html` and no `niche` (CATS-linked page).
- `macro-calculator` / `one-rep-max-calculator` use the old niche:
  catname `Health & Fitness Calculators`, catpage `health-calculators.html`,
  niche `Health & Fitness` (home.js `n` value; pages-meta.json niche `health`).
- Variants inherit the base via `base: 'tdee-calorie-calculator'` and contain
  only slug/title/seo_title/desc/blurb/fields/test. Presets come from each old
  variant page's `data-prefill`: sex 5 (male), weight 140/160/180/200/220/240,
  height 70, age 32, activity 1.55, goal -500. Variant test case 2 switches
  the goal to 0 (maintenance) and was verified against the old engine.
- Select-sourced inputs are `parseFloat`ed inside each `js` because the
  generator's WIRING reads selects as strings (`data-f="str"`); without this,
  `BMR + sex` would string-concatenate in the live page.
- `one-rep-max-calculator` returns one extra pair, `Exact Average 1RM`
  (e.g. `257.8 lbs`), because that unrounded average only exists as the old
  KPI 1 sub-label and appears nowhere in the table; all other pairs are the
  old KPI labels/values verbatim, plus the old breakdown table as a `{table}`
  pair.
- TDEE rounding trap (checked, not a bug): fat/carbs are computed from the
  unrounded target (e.g. 240 lb maintenance target is 3169.55, not 3170, so
  carbs are 345g, not 346g). The spec ports the engine's unrounded math.
