"""P0 edit for the stock profit calculator (NEW page, audit 2026-11-22).
catalog.json FIRST (entry + Investing & Wealth 12->13), sitemap asserts
402->403, four 240 count asserts -> 241, six 240s in test-automation.js
-> 241 (the '12345' trap applies only to '234'), new spec (DRIP/EPS
pattern: niche 'Investing & Wealth', NO CATS entry) + NEXT_STEPS +
SLUG_TO_CATKEY + keyword-data (health-retire-insurance.json — the
DRIP/EPS file) + the static Investing & Wealth hub hand-edit + the
home.js search entry by hand (the EPS lesson — without it the build
dies on the sections_html <li> count).
"""
import json, re

# --- 1. catalog.json FIRST (raw-text, preserves indent=1 formatting) ---
cj = 'netlify/functions/catalog.json'
ctxt = open(cj).read()
eps_entry = """  {
   "slug": "eps-calculator",
   "title": "EPS Calculator",
   "category": "Investing & Wealth",
   "categoryPage": "investing-calculators"
  },"""
assert ctxt.count(eps_entry) == 1
sp_entry = """
  {
   "slug": "stock-profit-calculator",
   "title": "Stock Profit Calculator",
   "category": "Investing & Wealth",
   "categoryPage": "investing-calculators"
  },"""
open(cj, 'w').write(ctxt.replace(eps_entry, eps_entry + sp_entry))
ctxt = open(cj).read()
iw_count = """   "page": "investing-calculators",
   "count": 12"""
assert ctxt.count(iw_count) == 1
open(cj, 'w').write(ctxt.replace(iw_count, iw_count.replace('"count": 12', '"count": 13')))
c = json.load(open(cj))
assert len(c['calculators']) == 241, len(c['calculators'])
assert sum(x['count'] for x in c['categories']) == 241
print('catalog.json updated (241 calculators, Investing & Wealth 13)')

# --- 2. sitemap asserts 402 -> 403 + four 240 count asserts -> 241 ---
p = 'build_catalog.py'
src = open(p).read()
assert src.count('assert after == 402') == 1
assert src.count("assert sm.count('<url>') == 402") == 1
src = src.replace('assert after == 402', 'assert after == 403')
src = src.replace("assert sm.count('<url>') == 402", "assert sm.count('<url>') == 403")
for old in ["assert sections_html.count('<li>') == 240",
            "assert _pos == 240, _pos",
            "assert len(merged) == 240, len(merged)",
            "assert len({e['u'] for e in merged}) == 240"]:
    assert src.count(old) == 1, old
    src = src.replace(old, old.replace('240', '241'))
src = src.replace('141 main + 99 niche', '141 main + 100 niche')
open(p, 'w').write(src)
print('build asserts bumped (sitemap 403, counts 241)')

# --- 3. six 240s in test-automation.js -> 241 ---
ta = 'tests/test-automation.js'
t = open(ta).read()
assert t.count('240') == 6, t.count('240')
open(ta, 'w').write(t.replace('240', '241'))
print('test-automation.js bumped to 241 (6 lines)')

# --- 4. new spec, inserted after the last spec (eps-calculator) ---
lines = src.split('\n')
spec_starts = [i for i, l in enumerate(lines) if l == 'SPECS.append({']
end = next(i for i in range(spec_starts[-1], len(lines)) if lines[i] == '})')
assert 'eps-calculator' in lines[spec_starts[-1] + 1], lines[spec_starts[-1]:spec_starts[-1] + 2]
NEW_SPEC = r"""SPECS.append({
 'slug': 'stock-profit-calculator', 'title': 'Stock Profit Calculator 2026',
 'seo_title': 'Stock Profit Calculator — Profit, ROI, Break-Even & After-Tax',
 'desc': 'Work out the profit on a stock trade — long or short — with the return, the break-even price, and the after-tax profit.',
 'catname': 'Investing & Wealth Calculators', 'catpage': 'investing-calculators.html', 'niche': 'Investing & Wealth',
 'blurb': 'Work out the profit, ROI, break-even, and after-tax profit on a stock trade.',
 'wl_line': 'Stock trading blogs, brokerages, and finance educators embed this stock profit calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'shares', 'label': 'Shares', 'value': '100'},
   {'id': 'buyPrice', 'label': 'Buy price', 'value': '50'},
   {'id': 'sellPrice', 'label': 'Sell price', 'value': '65'},
   {'id': 'buyComm', 'label': 'Buy commission', 'value': '10'},
   {'id': 'sellComm', 'label': 'Sell commission', 'value': '10'},
   {'id': 'taxRate', 'label': 'Capital gains tax rate', 'value': '15', 'options': ['0', '15', '20'], 'option_labels': ['0% — no tax', '15% — long-term', '20% — long-term, top bracket']},
   {'id': 'mode', 'label': 'Position', 'value': 'long', 'options': ['long', 'short'], 'option_labels': ['Long — I bought first', 'Short — I sold first']},
 ],
 'js': r'''
function calc(inp){
  var sh = inp.shares || 0, buy = inp.buyPrice || 0, sell = inp.sellPrice || 0;
  var bc = inp.buyComm || 0, sc = inp.sellComm || 0;
  var tax = parseFloat(inp.taxRate) || 0, mode = inp.mode || 'long';
  var cost = buy * sh + bc;
  var proc = sell * sh - sc;
  var gross = (sell - buy) * sh;
  var net = proc - cost;
  var rows = [];
  rows.push(['Total cost', money(cost)]);
  rows.push(['Total proceeds', money(proc)]);
  rows.push(['Gross profit', money(gross)]);
  rows.push(['Net profit', money(net)]);
  rows.push(['Return on investment', num(net / cost * 100, 2) + '%']);
  if (mode === 'short') {
    rows.push(['Break-even buy-back price', money(sell - (bc + sc) / sh)]);
  } else {
    rows.push(['Break-even sell price', money((buy * sh + bc + sc) / sh)]);
  }
  if (net > 0 && tax > 0) {
    var taxAmt = net * tax / 100;
    rows.push(['Capital gains tax', money(taxAmt)]);
    rows.push(['Profit after tax', money(net - taxAmt)]);
  }
  if (net < 0) {
    rows.push(['Wash-sale note', 'If you buy the same stock back within 30 days, this loss may not be deductible.']);
  }
  return rows;
}
''',
 'how': '''<h2>How to calculate stock profit</h2><p>How do I calculate stock profit? Multiply the price difference by the number of shares, then subtract the commissions on both sides. Stock profit = (sell price − buy price) × shares − buy commission − sell commission. A stock profit calculator does that arithmetic for you — enter the buy and sell prices, the shares, and the commissions, and it shows the gross profit, the net profit, the return, and the break-even price. At 100 shares bought at $50 and sold at $65, with a $10 commission each way, the gross profit is ($65 − $50) × 100 = $1,500, and the net profit is $1,500 − $10 − $10 = $1,480. The full treatment, with the worked examples below, is this page — and to see what the profit behind a trade is worth as a return on the money you put in, see the <a href='/roi-calculator'>ROI calculator</a>.</p>
<h2>What is the break-even price?</h2><p>The break-even price is the sell price at which the trade makes exactly nothing — the commissions are covered and the profit is zero. Break-even sell price = (buy price × shares + buy commission + sell commission) ÷ shares, which is the buy price plus total commissions ÷ shares. At 100 shares bought at $50 with $10 of commission each way, the break-even is ($5,000 + $10 + $10) ÷ 100 = $50.20 — sell at $50.20 and the trade is flat; sell above it and it is a profit. When both commissions are $0, the break-even is exactly the buy price.</p>
<h2>How to calculate ROI on a stock trade</h2><p>ROI = net profit ÷ total cost × 100, where the total cost is the buy price × shares + the buy commission — the buy commission counts as capital committed, not as a cost subtracted after the fact. At 100 shares bought at $50 with a $10 buy commission, the total cost is $5,010, and a net profit of $1,480 is a return of $1,480 ÷ $5,010 = 29.54%. At $0 commission the same trade is $1,500 ÷ $5,000 = 30.00%. To calculate stock profit as a percentage, always divide by the total cost including the buy commission — dividing by the buy value alone overstates the return whenever a commission was paid.</p>
<h2>Short selling — profit when the price falls</h2><p>In a short sale the order is reversed: you sell first and buy back later, so the profit comes when the price falls. The arithmetic is the same — net profit = proceeds − cost, where the proceeds are the short-sale price × shares − the sell commission and the cost is the buy-back price × shares + the buy commission. Sell 100 shares at $65 and buy them back at $50, with a $5 commission each way: the proceeds are $6,495, the close cost is $5,005, and the net profit is $1,490 — a return of 29.77%. The break-even works the other way: break-even buy-back price = sell price − total commissions ÷ shares, so at $65 with $10 of total commission the trade is flat if you buy back at $64.90. In this calculator, set the position to "Short — I sold first": the sell price is the price you shorted at and the buy price is the price you bought back at. Short selling has theoretically unlimited risk — a long position can only lose what you paid, but a short position loses more the higher the price goes.</p>
<h2>Capital gains tax on stock profit</h2><p>Whether the profit is taxed as ordinary income or at the lower long-term rates depends on how long you held the stock. A gain on stock held for 1 year or less is short-term and taxed as ordinary income, at 10% to 37%. A gain on stock held for MORE than 1 year is long-term and taxed at 0%, 15%, or 20% by taxable income — for 2026, 0% up to $49,450 single / $98,900 married filing jointly / $66,200 head of household; 15% up to $545,500 / $613,700 / $579,600; 20% above those — plus a 3.8% net investment income tax over $200,000 of modified adjusted gross income ($250,000 joint). Pick the rate that applies in the tax rate field above and the calculator shows the tax and the profit after tax. For the full table, with your own income, see the <a href='/capital-gains-tax-calculator'>capital gains tax calculator</a>. Losses offset gains, and up to $3,000 a year of net loss ($1,500 if married filing separately) can offset ordinary income.</p>
<h2>The wash-sale rule</h2><p>If you sell at a loss and buy substantially identical stock within 30 days before or after the sale — a 61-day window including the sale date — the loss deduction is disallowed and the disallowed loss is added to the cost basis of the replacement shares. If the replacement shares are bought in an IRA, the loss is lost permanently. The rule also covers a spouse or a corporation you control buying the same stock, and dividend reinvestments can trigger it. This calculator flags it: whenever the result is a loss, it shows a wash-sale note under the figures.</p>
<h2>Why commissions still matter at $0</h2><p>Schwab, E*TRADE, Fidelity, and Vanguard all charge $0 commission on online U.S.-listed stock and ETF trades — so for a plain U.S. stock trade the commission fields will usually be $0, and the break-even is exactly the buy price. The fields still matter: options cost $0.65 a contract ($1.00 at Vanguard), and the $0 rate does not apply to OTC equities, transaction-fee mutual funds, futures, fixed income, or foreign-exchange trades — or to foreign brokers. And the tax math is the same whatever the commission: at 100 shares bought at $50 and sold at $65 with $0 commission, the profit is $1,500, the return is 30.00%, and the tax at 15% is $225, leaving $1,275. To see what the profit means per share of a company, see the <a href='/eps-calculator'>EPS calculator</a>.</p>
<p>Worked example: 100 shares bought at $50 and sold at $65, with a $10 commission each way — total cost $5,010.00, total proceeds $6,490.00, gross profit $1,500.00, net profit $1,480.00, return on investment 29.54%, break-even sell price $50.20, capital gains tax at 15% $222.00, profit after tax $1,258.00.</p><p>Sources: stock profit formulas as used by the ranking calculators (PayoffCalculator, CalculateLikeAPro, OnlyCalculators, TodayCalculator, SolveMath); 2026 long-term capital gains thresholds from IRS Rev. Proc. 2025-32, §4.03; holding period from 26 U.S.C. 1222(3); wash-sale rule from 26 U.S.C. §1091; loss offsets from 26 U.S.C. §1211(b); $0 commissions from Schwab and Money.com. The worked-example arithmetic is simple division, checked in Python.</p>''',
 'test': [{'inp': {'shares': 100, 'buyPrice': 50, 'sellPrice': 65, 'buyComm': 10, 'sellComm': 10, 'taxRate': '15', 'mode': 'long'},
           'expect': [['Total cost', '$5,010.00'], ['Total proceeds', '$6,490.00'], ['Gross profit', '$1,500.00'], ['Net profit', '$1,480.00'], ['Return on investment', '29.54%'], ['Break-even sell price', '$50.20'], ['Capital gains tax', '$222.00'], ['Profit after tax', '$1,258.00']]},
   {'inp': {'shares': 100, 'buyPrice': 50, 'sellPrice': 40, 'buyComm': 5, 'sellComm': 5, 'taxRate': '15', 'mode': 'long'},
    'expect': [['Total cost', '$5,005.00'], ['Total proceeds', '$3,995.00'], ['Gross profit', '$-1,000.00'], ['Net profit', '$-1,010.00'], ['Return on investment', '-20.18%'], ['Break-even sell price', '$50.10'], ['Wash-sale note', 'If you buy the same stock back within 30 days, this loss may not be deductible.']]},
   {'inp': {'shares': 100, 'buyPrice': 50, 'sellPrice': 65, 'buyComm': 5, 'sellComm': 5, 'taxRate': '15', 'mode': 'short'},
    'expect': [['Total cost', '$5,005.00'], ['Total proceeds', '$6,495.00'], ['Gross profit', '$1,500.00'], ['Net profit', '$1,490.00'], ['Return on investment', '29.77%'], ['Break-even buy-back price', '$64.90'], ['Capital gains tax', '$223.50'], ['Profit after tax', '$1,266.50']]},
   {'inp': {'shares': 100, 'buyPrice': 50, 'sellPrice': 65, 'buyComm': 0, 'sellComm': 0, 'taxRate': '0', 'mode': 'long'},
    'expect': [['Total cost', '$5,000.00'], ['Total proceeds', '$6,500.00'], ['Gross profit', '$1,500.00'], ['Net profit', '$1,500.00'], ['Return on investment', '30.00%'], ['Break-even sell price', '$50.00']]},
 ],
})"""
lines[end + 1:end + 1] = NEW_SPEC.split('\n')
open(p, 'w').write('\n'.join(lines))
print('new spec inserted')

# --- 5. NEXT_STEPS entry (after eps-calculator) ---
src = open(p).read()
old_ns = "    'eps-calculator': ['dividend-calculator', 'investment-calculator', 'retirement-calculator', 'dividend-drip-calculator'],"
assert src.count(old_ns) == 1
new_ns = old_ns + "\n    'stock-profit-calculator': ['roi-calculator', 'investment-calculator', 'dividend-calculator', 'eps-calculator'],"
open(p, 'w').write(src.replace(old_ns, new_ns))
print('NEXT_STEPS entry added')

# --- 6. SLUG_TO_CATKEY entry (after eps-calculator, 'shopify' like DRIP/EPS) ---
src = open(p).read()
old_ck = " 'eps-calculator': 'shopify',"
assert src.count(old_ck) == 1
open(p, 'w').write(src.replace(old_ck, old_ck + "\n 'stock-profit-calculator': 'shopify',"))
print('SLUG_TO_CATKEY entry added')

# --- 7. keyword-data entry (health-retire-insurance.json — the DRIP/EPS file) ---
kf = 'keyword-data/health-retire-insurance.json'
kd = json.load(open(kf))
assert 'stock-profit-calculator' not in kd
kd['stock-profit-calculator'] = {
  'primary': 'stock profit calculator',
  'variants': ['how to calculate stock profit', 'stock gain calculator', 'stock profit margin calculator'],
  'meta': 'Free stock profit calculator: work out the profit on a stock trade, the return, the break-even price, and the after-tax profit — long or short. No sign-up.',
  'intro': 'Use this free stock profit calculator to work out the profit on a stock trade, the return on your money, the break-even price, and the profit after tax — whether you went long or short.',
  'faq': [],
}
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data entry added')

# --- 8. Hand-edit the static Investing & Wealth hub (after the EPS entry) ---
hp = 'site/investing-calculators.html'
hh = open(hp).read()
eps_line = """  <li><a href="./eps-calculator.html">EPS Calculator</a><span>Calculate basic and diluted earnings per share, the P/E ratio, and EPS growth.</span></li>"""
assert hh.count(eps_line) == 1
sp_line = """
  <li><a href="./stock-profit-calculator.html">Stock Profit Calculator</a><span>Work out the profit, ROI, break-even, and after-tax profit on a stock trade.</span></li>"""
open(hp, 'w').write(hh.replace(eps_line, eps_line + sp_line))
print('static hub entry added')

# --- 9. Hand-add the home.js search entry (after the EPS entry) ---
hj = 'site/home.js'
hjs = open(hj).read()
m = re.search(r'var FIGUREQUICK_CALCULATORS = (\[.*?\]);', hjs, re.S)
entries = json.loads(m.group(1))
eps_e = [e for e in entries if 'eps-calculator' in e['u']]
assert len(eps_e) == 1
eps_json = json.dumps(eps_e[0], ensure_ascii=True, separators=(',', ':'))
assert hjs.count(eps_json) == 1
sp_e = {'t': 'Stock Profit Calculator', 'u': './stock-profit-calculator.html', 'n': 'Investing & Wealth',
 'k': 'break buy capital commission even gain loss long price profit return sell shares short tax trade',
 'p': 'stock profit calculator how to calculate stock profit stock gain calculator stock profit margin calculator Use this free stock profit calculator to work out the profit on a stock trade, the return on your money, the break-even price, and the profit after tax — whether you went long or short. Enter your'}
sp_json = json.dumps(sp_e, ensure_ascii=True, separators=(',', ':'))
open(hj, 'w').write(hjs.replace(eps_json, eps_json + ',' + sp_json))
entries2 = json.loads(re.search(r'var FIGUREQUICK_CALCULATORS = (\[.*?\]);', open(hj).read(), re.S).group(1))
assert len(entries2) == 241, len(entries2)
assert any('stock-profit' in e['u'] for e in entries2)
print('home.js entry added (241 entries)')
