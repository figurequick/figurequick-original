"""P0 edit for the dividend calculator (NEW page, audit 2026-11-22).
catalog.json FIRST (entry + Financial 37->38), sitemap asserts 396->397,
four 234 count asserts -> 235, six 234s in test-automation.js -> 235,
new spec + CATS + NEXT_STEPS + SLUG_TO_CATKEY + keyword-data.
P1/P2 are separate scripts.
"""
import json

# --- 1. catalog.json FIRST (raw-text, preserves indent=1 formatting) ---
# NOTE: already applied by the first run of this script (it died at step 3);
# verify rather than re-apply.
cj = 'netlify/functions/catalog.json'
c = json.load(open(cj))
assert len(c['calculators']) == 235, len(c['calculators'])
assert sum(x['count'] for x in c['categories']) == 235
assert any(x['slug'] == 'dividend-calculator' for x in c['calculators'])
print('catalog.json verified (235 calculators, Financial 38)')

# --- 2. sitemap asserts 396 -> 397 + four 234 count asserts -> 235 ---
# (already applied by the first run; verify)
p = 'build_catalog.py'
src = open(p).read()
assert 'assert after == 397' in src and "assert sm.count('<url>') == 397" in src
assert "assert sections_html.count('<li>') == 235" in src
assert '137 main + 98 niche' in src
print('build asserts verified (sitemap 397, counts 235)')

# --- 3. six 234s in test-automation.js -> 235 (the 7th '234' is inside
# '12345' on line 945 — a subscription test ID, NOT a count; leave it) ---
ta = 'tests/test-automation.js'
t = open(ta).read()
assert t.count('234') == 7, t.count('234')
assert '12345' in t
for old in ['assert.equal(lib.catalog.calculators.length, 234);',
            'assert.match(sent[0].html, /all 234/);',
            'assert.match(toCustomer.html, /all 234/);',
            'assert.match(wlAll.html, /all 234/);']:
    assert t.count(old) >= 1, old
    t = t.replace(old, old.replace('234', '235'))
assert t.count('234') == 1 and '12345' in t  # only the test ID remains
open(ta, 'w').write(t)
print('test-automation.js bumped to 235 (6 lines)')

# --- 4. new spec, inserted after the last spec (net-worth) ---
lines = src.split('\n')
spec_starts = [i for i, l in enumerate(lines) if l == 'SPECS.append({']
end = next(i for i in range(spec_starts[-1], len(lines)) if lines[i] == '})')
assert 'net-worth-calculator' in lines[spec_starts[-1] + 1], lines[spec_starts[-1]:spec_starts[-1] + 2]
NEW_SPEC = r"""SPECS.append({
 'slug': 'dividend-calculator', 'title': 'Dividend Calculator 2026',
 'seo_title': 'Dividend Calculator — Project Dividend Income & DRIP Growth',
 'desc': 'Project your dividend income year by year, with or without reinvestment, and see what your portfolio is worth — with the income-goal table for $1,000 a month.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Project your dividend income year by year, with or without reinvestment.',
 'wl_line': 'Investing blogs, brokerages, and financial advisors embed this dividend calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'investment', 'label': 'Initial investment ($)', 'value': '10000'},
   {'id': 'monthly', 'label': 'Monthly contribution ($)', 'value': '0'},
   {'id': 'yield', 'label': 'Dividend yield (%)', 'value': '4'},
   {'id': 'divGrowth', 'label': 'Dividend growth per year (%)', 'value': '5'},
   {'id': 'priceGrowth', 'label': 'Share price growth per year (%)', 'value': '5'},
   {'id': 'years', 'label': 'Years', 'value': '20'},
   {'id': 'reinvest', 'label': 'Reinvest dividends (DRIP)', 'type': 'select', 'value': 'yes',
    'options': [['yes', 'Yes — reinvest dividends (DRIP)'], ['no', 'No — take dividends as cash']]},
   {'id': 'tax', 'label': 'Tax on dividends (%)', 'type': 'select', 'value': '0',
    'options': [['0', '0%'], ['15', '15%'], ['20', '20%']]},
 ],
 'js': r'''
function calc(inp){
  var inv = inp.investment || 0, mon = inp.monthly || 0;
  var y = inp.yield || 0, dg = inp.divGrowth || 0, pg = inp.priceGrowth || 0;
  var years = Math.max(1, inp.years || 0);
  var reinvest = inp.reinvest === 'yes';
  var tax = parseFloat(inp.tax) || 0;
  var price = 100, dps = price * y / 100, shares = inv / 100;
  var totalDiv = 0, firstDiv = 0, finalDiv = 0, contrib = inv;
  var trows = [];
  for (var yr = 1; yr <= years; yr++) {
    shares += (mon * 12) / price;
    contrib += mon * 12;
    var div = shares * dps;
    if (yr === 1) firstDiv = div;
    finalDiv = div;
    totalDiv += div;
    if (reinvest) shares += div / price;
    price *= (1 + pg / 100); dps *= (1 + dg / 100);
    trows.push([yr, money(div), money(shares * price)]);
  }
  var finalValue = shares * price;
  var yoc = contrib > 0 ? finalDiv / contrib * 100 : 0;
  var rows = [];
  rows.push(['Annual dividend income (year 1)', money(firstDiv)]);
  rows.push(['Annual dividend income (year ' + years + ')', money(finalDiv)]);
  rows.push(['Monthly dividend income (year ' + years + ')', money(finalDiv / 12)]);
  rows.push(['Total dividends over ' + years + ' years', money(totalDiv)]);
  rows.push(['Total dividends after tax', money(totalDiv * (1 - tax / 100))]);
  rows.push(['Portfolio value after ' + years + ' years', money(finalValue)]);
  rows.push(['Yield on cost (year ' + years + ')', num(yoc, 2) + '%']);
  rows.push(['Year by year', {table: {headers: ['Year', 'Dividends', 'Portfolio value'], rows: trows}, collapseKeep: [0, -1]}]);
  return rows;
}
''',
 'how': '''<h2>What is dividend yield?</h2><p>Dividend yield is the annual dividend a stock pays, divided by its share price, times 100: yield = annual dividend per share ÷ share price × 100. A stock paying $2.40 a year per share at a $60 price yields 4.0%. The yield tells you the income return on the price you pay — the same $2.40 dividend is a 4.0% yield at $60 and a 6.0% yield at $40, which is why a very high yield can be a warning sign, not a bargain.</p>
<h2>How to calculate dividend yield</h2><p>How do you calculate dividend yield? Take the annual dividend per share — the quarterly payment × 4, or the monthly payment × 12 — divide it by the current share price, and multiply by 100. This dividend calculator does the same math from the other direction: enter the amount invested and the yield, and it works out the income. A dividend yield calculator is the same tool with the inputs the other way round — enter the dividend per share and the price, and the yield is the answer. A dividend growth calculator is the same tool with the dividend growth rate as the headline input — enter the yield and the growth rate, and the calculator projects the income year by year.</p>
<h2>How dividend reinvestment (DRIP) works</h2><p>A dividend reinvestment plan (DRIP) uses each dividend payment to buy more shares automatically, so the next payment is bigger — the shares you bought with the last dividend pay a dividend of their own. That is compounding, and it is why reinvested dividends and compounding accounted for 85% of the S&amp;P 500's cumulative total return since 1960 (Hartford Funds). This page is a dividend reinvestment calculator as well as a dividend calculator: switch reinvestment on and the dividends buy more shares automatically. The calculator's reinvest switch runs the same inputs both ways so you can compare. For a dedicated DRIP projector with monthly contributions, see the <a href='/dividend-drip-calculator'>dividend DRIP calculator</a>.</p>
<h2>DRIP vs cash dividends</h2><p>The same $10,000 at a 4% yield with 5% dividend growth over 20 years ends in two very different places. Reinvested, the portfolio is worth <b>$58,137.02</b> and pays $2,129.56 in year 20; taken as cash, it is worth <b>$26,532.98</b> and pays $1,010.78 — the reinvested portfolio pays $20,929.14 in total dividends against $13,226.38 in cash. The trade-off is income today against income later: cash dividends are money you can spend now, reinvested dividends are money that earns more dividends.</p>
<h2>What is a good dividend yield?</h2><p>For established payers, 2–4% is typical. The S&amp;P 500 yields about 1.1% (November 2026, near multi-decade lows; the 10-year average is 1.63% and the 20-year average 1.86%), Dividend Aristocrats — S&amp;P 500 companies that have raised their dividend for 25+ consecutive years, about 65 of them — yield about 2.5%, and the median forward yield among US dividend payers is 2.59%. A yield above 6% often signals stress: check the payout ratio — sustainable is generally below 60%, above 80% (outside REITs) suggests a cut may come. The S&amp;P 500's aggregate payout ratio is about 34–36% recently, against a historical median near 50%.</p>
<h2>How much do I need invested for $1,000 a month?</h2><p>The question behind the table is how much dividend income a portfolio can pay — divide the annual income you want by the yield: capital needed = (monthly goal × 12) ÷ yield. At 4%, $1,000 a month needs $300,000 invested; at 5%, $240,000; at 3%, $400,000; at 6%, $200,000 (before tax).</p>
<h2>How to grow your dividend income</h2><p>Three levers: invest more, pick a higher yield, or reinvest and let the growth compound. The Gordon growth model gives the valuation angle: a stock's value is its next dividend divided by (required return − dividend growth), P = D₁ ÷ (r − g) — a $2.50 dividend growing at 5% with an 11% required return is worth $41.67. Dividend income contributed an average of 33% of the S&amp;P 500's total return from 1940 to 2025, so the income half of the return is not a side show. To put the income to work, see the <a href='/investment-calculator'>investment calculator</a> and the <a href='/retirement-calculator'>retirement calculator</a>.</p>
<p>Worked example: $1,000 at a 7% yield pays $70 in the first year — the portfolio is worth $1,070 after one year counting the dividend, and $1,144.90 after two years if the dividend is reinvested at the same 7%.</p><p>Sources: dividend yield = annual dividend per share ÷ share price × 100; S&amp;P 500 dividend yield ~1.1% (November 2026, near multi-decade lows; 10-year average 1.63%, 20-year average 1.86%); Hartford Funds: reinvested dividends and compounding accounted for 85% of the S&amp;P 500's cumulative total return since 1960.</p>''',
 'test': [{'inp': {'investment': 10000, 'monthly': 0, 'yield': 4, 'divGrowth': 5, 'priceGrowth': 5, 'years': 20, 'reinvest': 'yes', 'tax': 0},
           'expect': [['Annual dividend income (year 1)', '$400.00'], ['Annual dividend income (year 20)', '$2,129.56'], ['Monthly dividend income (year 20)', '$177.46'], ['Total dividends over 20 years', '$20,929.14'], ['Total dividends after tax', '$20,929.14'], ['Portfolio value after 20 years', '$58,137.02'], ['Yield on cost (year 20)', '21.30%']]},
   {'inp': {'investment': 10000, 'monthly': 0, 'yield': 4, 'divGrowth': 5, 'priceGrowth': 5, 'years': 20, 'reinvest': 'no', 'tax': 0},
    'expect': [['Annual dividend income (year 1)', '$400.00'], ['Annual dividend income (year 20)', '$1,010.78'], ['Monthly dividend income (year 20)', '$84.23'], ['Total dividends over 20 years', '$13,226.38'], ['Total dividends after tax', '$13,226.38'], ['Portfolio value after 20 years', '$26,532.98'], ['Yield on cost (year 20)', '10.11%']]},
   {'inp': {'investment': 10000, 'monthly': 200, 'yield': 4, 'divGrowth': 5, 'priceGrowth': 5, 'years': 20, 'reinvest': 'yes', 'tax': 15},
    'expect': [['Annual dividend income (year 1)', '$496.00'], ['Annual dividend income (year 20)', '$7,152.55'], ['Monthly dividend income (year 20)', '$596.05'], ['Total dividends over 20 years', '$59,680.32'], ['Total dividends after tax', '$50,728.27'], ['Portfolio value after 20 years', '$195,264.74'], ['Yield on cost (year 20)', '12.33%']]},
   {'inp': {'investment': 1000, 'monthly': 0, 'yield': 7, 'divGrowth': 0, 'priceGrowth': 0, 'years': 2, 'reinvest': 'no', 'tax': 0},
    'expect': [['Annual dividend income (year 1)', '$70.00'], ['Annual dividend income (year 2)', '$70.00'], ['Monthly dividend income (year 2)', '$5.83'], ['Total dividends over 2 years', '$140.00'], ['Total dividends after tax', '$140.00'], ['Portfolio value after 2 years', '$1,000.00'], ['Yield on cost (year 2)', '7.00%']]},
 ],
})"""
lines[end + 1:end + 1] = NEW_SPEC.split('\n')
open(p, 'w').write('\n'.join(lines))
print('new spec inserted')

# --- 5. CATS Financial entry (after net-worth) ---
src = open(p).read()
old_cats = """     {'slug': 'net-worth-calculator', 'title': 'Net Worth Calculator 2026',
      'blurb': 'Add up your assets, subtract your debts, and see your net worth.'},"""
assert src.count(old_cats) == 1
new_cats = old_cats + """
     {'slug': 'dividend-calculator', 'title': 'Dividend Calculator 2026',
      'blurb': 'Project your dividend income year by year, with or without reinvestment.'},"""
open(p, 'w').write(src.replace(old_cats, new_cats))
print('CATS entry added')

# --- 6. NEXT_STEPS entry (after net-worth) ---
src = open(p).read()
old_ns = "    'net-worth-calculator': ['investment-calculator', 'retirement-calculator', 'savings-calculator', 'compound-interest-calculator'],"
assert src.count(old_ns) == 1
new_ns = old_ns + "\n    'dividend-calculator': ['dividend-drip-calculator', 'investment-calculator', 'retirement-calculator', 'savings-calculator'],"
open(p, 'w').write(src.replace(old_ns, new_ns))
print('NEXT_STEPS entry added')

# --- 7. SLUG_TO_CATKEY entry (after net-worth) ---
src = open(p).read()
old_ck = " 'net-worth-calculator': 'shopify',"
assert src.count(old_ck) == 1
open(p, 'w').write(src.replace(old_ck, old_ck + "\n 'dividend-calculator': 'shopify',"))
print('SLUG_TO_CATKEY entry added')

# --- 8. keyword-data entry ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
assert 'dividend-calculator' not in kd
kd['dividend-calculator'] = {
  'primary': 'dividend calculator',
  'variants': ['dividend yield calculator', 'how to calculate dividend yield', 'dividend growth calculator', 'dividend reinvestment calculator', 'how much dividend income'],
  'meta': 'Free dividend calculator: project your dividend income year by year, with or without reinvestment, and see what your portfolio is worth. No sign-up.',
  'intro': 'Use this free dividend calculator to project your dividend income year by year — with dividends reinvested or paid out in cash — and see what your portfolio is worth at the end.',
  'faq': [],
}
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data entry added')
