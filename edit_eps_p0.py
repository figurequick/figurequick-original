"""P0 edit for the EPS calculator (NEW page, audit 2026-11-22).
catalog.json FIRST (entry + Investing & Wealth 11->12), sitemap asserts
401->402, four 239 count asserts -> 240, six 239s in test-automation.js
-> 240 (the '12345' trap applies only to '234'), new spec (DRIP pattern:
niche 'Investing & Wealth', NO CATS entry) + NEXT_STEPS + SLUG_TO_CATKEY
+ keyword-data (health-retire-insurance.json — the DRIP file) + the
guide's one-sentence update + the static Investing & Wealth hub hand-edit.
"""
import json

# --- 1. catalog.json FIRST (raw-text, preserves indent=1 formatting) ---
cj = 'netlify/functions/catalog.json'
ctxt = open(cj).read()
pi_entry = """  {
   "slug": "percentage-increase-calculator",
   "title": "Percentage Increase Calculator",
   "category": "Math Calculators",
   "categoryPage": "math-calculators"
  },"""
assert ctxt.count(pi_entry) == 1
eps_entry = """
  {
   "slug": "eps-calculator",
   "title": "EPS Calculator",
   "category": "Investing & Wealth",
   "categoryPage": "investing-calculators"
  },"""
open(cj, 'w').write(ctxt.replace(pi_entry, pi_entry + eps_entry))
ctxt = open(cj).read()
iw_count = """   "page": "investing-calculators",
   "count": 11"""
assert ctxt.count(iw_count) == 1
open(cj, 'w').write(ctxt.replace(iw_count, iw_count.replace('"count": 11', '"count": 12')))
c = json.load(open(cj))
assert len(c['calculators']) == 240, len(c['calculators'])
assert sum(x['count'] for x in c['categories']) == 240
print('catalog.json updated (240 calculators, Investing & Wealth 12)')

# --- 2. sitemap asserts 401 -> 402 + four 239 count asserts -> 240 ---
p = 'build_catalog.py'
src = open(p).read()
assert src.count('assert after == 401') == 1
assert src.count("assert sm.count('<url>') == 401") == 1
src = src.replace('assert after == 401', 'assert after == 402')
src = src.replace("assert sm.count('<url>') == 401", "assert sm.count('<url>') == 402")
for old in ["assert sections_html.count('<li>') == 239",
            "assert _pos == 239, _pos",
            "assert len(merged) == 239, len(merged)",
            "assert len({e['u'] for e in merged}) == 239"]:
    assert src.count(old) == 1, old
    src = src.replace(old, old.replace('239', '240'))
src = src.replace('141 main + 98 niche', '141 main + 99 niche')
open(p, 'w').write(src)
print('build asserts bumped (sitemap 402, counts 240)')

# --- 3. six 239s in test-automation.js -> 240 ---
ta = 'tests/test-automation.js'
t = open(ta).read()
assert t.count('239') == 6, t.count('239')
open(ta, 'w').write(t.replace('239', '240'))
print('test-automation.js bumped to 240 (6 lines)')

# --- 4. new spec, inserted after the last spec (percentage-increase) ---
lines = src.split('\n')
spec_starts = [i for i, l in enumerate(lines) if l == 'SPECS.append({']
end = next(i for i in range(spec_starts[-1], len(lines)) if lines[i] == '})')
assert 'percentage-increase-calculator' in lines[spec_starts[-1] + 1], lines[spec_starts[-1]:spec_starts[-1] + 2]
NEW_SPEC = r"""SPECS.append({
 'slug': 'eps-calculator', 'title': 'EPS Calculator 2026',
 'seo_title': 'EPS Calculator — Basic & Diluted Earnings Per Share + P/E Ratio',
 'desc': 'Calculate basic and diluted earnings per share from the numbers in a company\'s earnings report — with the P/E ratio and EPS growth.',
 'catname': 'Investing & Wealth Calculators', 'catpage': 'investing-calculators.html', 'niche': 'Investing & Wealth',
 'blurb': 'Calculate basic and diluted EPS, the P/E ratio, and EPS growth.',
 'wl_line': 'Investing blogs, brokerages, and finance educators embed this EPS calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'netIncome', 'label': 'Net income', 'value': '4800000'},
   {'id': 'prefDiv', 'label': 'Preferred dividends', 'value': '300000'},
   {'id': 'shares', 'label': 'Weighted average common shares', 'value': '10000000'},
   {'id': 'dilShares', 'label': 'Diluted weighted average shares', 'value': '10500000'},
   {'id': 'price', 'label': 'Share price', 'value': '18'},
   {'id': 'priorEps', 'label': 'Prior period EPS', 'value': '0.40'},
 ],
 'js': r'''
function calc(inp){
  var ni = inp.netIncome || 0, pref = inp.prefDiv || 0;
  var sh = inp.shares || 0, dsh = inp.dilShares || 0;
  var price = inp.price || 0, prior = inp.priorEps || 0;
  var avail = ni - pref;
  var rows = [];
  rows.push(['Income available to common', money(avail)]);
  var basic = sh > 0 ? avail / sh : 0;
  rows.push(['Basic EPS', money(basic)]);
  var dil = null;
  if (dsh > 0) {
    // Anti-dilution rule: in a loss year diluted EPS equals basic EPS.
    dil = avail < 0 ? basic : avail / dsh;
    rows.push(['Diluted EPS', money(dil)]);
  }
  if (price > 0 && basic > 0) rows.push(['P/E ratio (basic)', num(price / basic, 2) + '×']);
  if (price > 0 && dil !== null && dil > 0) rows.push(['P/E ratio (diluted)', num(price / dil, 2) + '×']);
  if (prior > 0 && sh > 0) rows.push(['EPS growth', num((basic - prior) / prior * 100, 2) + '%']);
  return rows;
}
''',
 'how': '''<h2>How to calculate basic EPS</h2><p>How do I calculate EPS? Subtract preferred dividends from net income, then divide by the weighted average common shares outstanding. Basic EPS = (Net Income − Preferred Dividends) / Weighted Average Common Shares Outstanding. An earnings per share calculator does the division for you — enter the numbers from the earnings report and it shows basic and diluted EPS, the P/E ratio, and EPS growth. At $4,800,000 of net income and $300,000 of preferred dividends, $4,500,000 is available to common shareholders — and with 10,000,000 weighted average shares, basic EPS is $0.45. The share count is a weighted average because shares can be issued or bought back during the year: a share issued on July 1 carries half the weight of one outstanding since January 1. To calculate EPS the right way, use the weighted average from the earnings report, not the year-end count — using the year-end count misstates EPS whenever shares were issued or bought back during the year. This page is the reference for how to calculate eps — the basic formula, the diluted methods, and the worked examples below. The full treatment, with the common mistakes, is in our guide: <a href='/how-to-calculate-earnings-per-share'>How to Calculate Earnings Per Share (EPS)</a>.</p>
<h2>How to calculate diluted EPS — the treasury stock method</h2><p>Diluted EPS answers a harder question: what would EPS be if every security that could become a share actually did — stock options, warrants, and convertible bonds? The denominator adds the extra shares those securities would create. For options and warrants, the treasury stock method counts only the shares the options would add after the company buys back shares with the exercise money: incremental shares = options × (1 − exercise price / average market price). At 60,000 options with a $20 strike and a $50 market price, the incremental shares are 60,000 × (1 − 20/50) = 36,000 — and with 1,200,000 basic shares, diluted EPS is $4,500,000 / 1,236,000 = $3.64, against basic EPS of $3.75. Options that are out of the money — exercise price above the market price — add nothing, because no one would exercise them.</p>
<h2>The if-converted method</h2><p>Convertible bonds are handled differently: if they converted, the company would no longer pay interest on them, so the after-tax interest is added back to the numerator and the conversion shares are added to the denominator. At $1,000,000 of 7% convertibles and a 25% tax rate, the add-back is $1,000,000 × 0.07 × 0.75 = $52,500 — and with 25,000 conversion shares, diluted EPS is ($4,500,000 + $52,500) / (1,200,000 + 25,000) = $3.72. Diluted EPS is always equal to or lower than basic EPS, and it is the figure analysts normally quote, because it counts the shares that would exist if every convertible security converted.</p>
<h2>What is the P/E ratio — and why diluted EPS changes it</h2><p>EPS is the denominator of the price-to-earnings ratio: P/E = Share Price / EPS. A share trading at $18 with EPS of $0.45 has a P/E of 40 — investors are paying $40 for each $1 of annual earnings. The same $18 share with EPS of $0.90 would have a P/E of 20. The choice of basic or diluted EPS shifts the ratio, not just the per-share figure: at a $60 share price, basic EPS of $3.75 gives a P/E of 16.0, while diluted EPS of $3.64 gives 16.48. Enter a share price above to see both. How to calculate EPS growth: (current EPS − prior EPS) / prior EPS × 100 — at $3.75 against a prior $3.30, growth is 13.6%.</p>
<h2>Can EPS be negative?</h2><p>Yes. When a company reports a net loss, EPS is negative — the loss divided by the shares outstanding. A negative EPS means each share's claim is on a loss rather than a profit, and the P/E ratio has no meaning for that period. Diluted EPS is not reported separately when EPS is negative, because adding shares would make the loss per share look smaller — so in a loss year, diluted EPS equals basic EPS. This calculator follows that rule: enter a loss and the diluted figure matches the basic figure.</p>
<h2>GAAP vs non-GAAP (adjusted) EPS</h2><p>Companies report adjusted EPS alongside GAAP EPS: Koppers Holdings reported diluted EPS of $0.35 for Q1 2026 against adjusted EPS of $0.57 (press release, May 8, 2026). Adjusted EPS excludes items management considers non-recurring, and companies must reconcile it to GAAP. When a filing shows two EPS figures, the GAAP figure is the one this calculator computes — use the adjusted figure only when you know what was excluded. To see what the profit behind each share is worth as a return, see the <a href='/dividend-calculator'>dividend calculator</a>; to project what the investment earns over the years, see the <a href='/investment-calculator'>investment calculator</a>; to plan the retirement the earnings fund, see the <a href='/retirement-calculator'>retirement calculator</a>.</p>
<p>Worked example: net income of $10,000,000, preferred dividends of $500,000, and 5,000,000 weighted average shares — basic EPS is ($10,000,000 − $500,000) / 5,000,000 = $1.90. With a share price of $38, the P/E ratio is 38 / 1.90 = 20.0. The eps calculation is simple division — the work is reading the profit and the share count from the earnings report.</p><p>Sources: EPS definition and the diluted EPS method: the standard accounting treatment for earnings per share (IAS 33 and ASC 260), as used in company earnings reports. The worked-example arithmetic is simple division, checked in Python.</p>''',
 'test': [{'inp': {'netIncome': 4800000, 'prefDiv': 300000, 'shares': 10000000, 'dilShares': 0, 'price': 0, 'priorEps': 0},
           'expect': [['Income available to common', '$4,500,000.00'], ['Basic EPS', '$0.45']]},
   {'inp': {'netIncome': 4800000, 'prefDiv': 300000, 'shares': 10000000, 'dilShares': 10500000, 'price': 18, 'priorEps': 0.40},
    'expect': [['Income available to common', '$4,500,000.00'], ['Basic EPS', '$0.45'], ['Diluted EPS', '$0.43'], ['P/E ratio (basic)', '40.00×'], ['P/E ratio (diluted)', '42.00×'], ['EPS growth', '12.50%']]},
   {'inp': {'netIncome': 10000000, 'prefDiv': 500000, 'shares': 5000000, 'dilShares': 0, 'price': 0, 'priorEps': 0},
    'expect': [['Income available to common', '$9,500,000.00'], ['Basic EPS', '$1.90']]},
   {'inp': {'netIncome': 4800000, 'prefDiv': 300000, 'shares': 1200000, 'dilShares': 1236000, 'price': 60, 'priorEps': 3.30},
    'expect': [['Income available to common', '$4,500,000.00'], ['Basic EPS', '$3.75'], ['Diluted EPS', '$3.64'], ['P/E ratio (basic)', '16.00×'], ['P/E ratio (diluted)', '16.48×'], ['EPS growth', '13.64%']]},
   {'inp': {'netIncome': -30000000, 'prefDiv': 1000000, 'shares': 15000000, 'dilShares': 0, 'price': 0, 'priorEps': 0},
    'expect': [['Income available to common', '$-31,000,000.00'], ['Basic EPS', '$-2.07']]},
 ],
})"""
lines[end + 1:end + 1] = NEW_SPEC.split('\n')
open(p, 'w').write('\n'.join(lines))
print('new spec inserted')

# --- 5. NEXT_STEPS entry (after percentage-increase) ---
src = open(p).read()
old_ns = "    'percentage-increase-calculator': ['percentage-calculator', 'percent-off-calculator', 'percent-error-calculator', 'gratuity-calculator'],"
assert src.count(old_ns) == 1
new_ns = old_ns + "\n    'eps-calculator': ['dividend-calculator', 'investment-calculator', 'retirement-calculator', 'dividend-drip-calculator'],"
open(p, 'w').write(src.replace(old_ns, new_ns))
print('NEXT_STEPS entry added')

# --- 6. SLUG_TO_CATKEY entry (after percentage-increase, 'shopify' like DRIP) ---
src = open(p).read()
old_ck = " 'percentage-increase-calculator': 'ecommerce',"
assert src.count(old_ck) == 1
open(p, 'w').write(src.replace(old_ck, old_ck + "\n 'eps-calculator': 'shopify',"))
print('SLUG_TO_CATKEY entry added')

# --- 7. keyword-data entry (health-retire-insurance.json — the DRIP file) ---
kf = 'keyword-data/health-retire-insurance.json'
kd = json.load(open(kf))
assert 'eps-calculator' not in kd
kd['eps-calculator'] = {
  'primary': 'eps calculator',
  'variants': ['how to calculate eps', 'eps calculation', 'how do i calculate eps', 'earnings per share calculator'],
  'meta': 'Free EPS calculator: basic and diluted earnings per share, the P/E ratio, and EPS growth — from the numbers in a company\'s earnings report. No sign-up.',
  'intro': 'Use this free EPS calculator to work out basic and diluted earnings per share, the P/E ratio, and EPS growth — from the numbers in a company\'s earnings report.',
  'faq': [],
}
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data entry added')

# --- 8. Update the guide's one sentence (static page; the build does not regenerate it) ---
gp = 'site/how-to-calculate-earnings-per-share.html'
gh = open(gp).read()
old_sentence = "FigureQuick does not have a dedicated EPS calculator, because the formula above is the whole calculation: the work is reading the profit and the share count from the earnings report, not the division."
assert gh.count(old_sentence) == 1
new_sentence = "Use the <a href=\"/eps-calculator\">EPS calculator</a> to work out basic and diluted EPS, the P/E ratio, and EPS growth from the numbers in the earnings report — the formula above is the whole calculation, and the calculator does the division for you."
open(gp, 'w').write(gh.replace(old_sentence, new_sentence))
print('guide sentence updated')

# --- 9. Hand-edit the static Investing & Wealth hub (after the DRIP entry) ---
hp = 'site/investing-calculators.html'
hh = open(hp).read()
drip_line = """  <li><a href="./dividend-drip-calculator.html">Dividend Reinvestment (DRIP) &amp; Passive Income Calculator</a><span>Project your future monthly dividend income stream, Yield on Cost, and portfolio value with automatic dividend reinvestment.</span></li>"""
assert hh.count(drip_line) == 1
eps_line = """
  <li><a href="./eps-calculator.html">EPS Calculator</a><span>Calculate basic and diluted earnings per share, the P/E ratio, and EPS growth.</span></li>"""
open(hp, 'w').write(hh.replace(drip_line, drip_line + eps_line))
print('static hub entry added')
