"""P0 edit for the net worth calculator (NEW page, audit 2026-11-22).
catalog.json FIRST (entry + Financial 36->37), sitemap asserts 395->396,
new spec + CATS + NEXT_STEPS + SLUG_TO_CATKEY + keyword-data.
P1/P2 are separate scripts.
"""
import json

# --- 1. catalog.json FIRST (raw-text, preserves indent=1 formatting) ---
# NOTE: already applied by the first run of this script (it died at step 3);
# verify rather than re-apply.
cj = 'netlify/functions/catalog.json'
c = json.load(open(cj))
assert len(c['calculators']) == 234, len(c['calculators'])
assert sum(x['count'] for x in c['categories']) == 234
assert any(x['slug'] == 'net-worth-calculator' for x in c['calculators'])
print('catalog.json verified (234 calculators, Financial 37)')

# --- 2. sitemap asserts 395 -> 396 (already applied by the first run) ---
p = 'build_catalog.py'
src = open(p).read()
assert 'assert after == 396' in src and "assert sm.count('<url>') == 396" in src
print('sitemap asserts verified at 396')

# --- 3. new spec, inserted after the last spec (paye-calculator) ---
lines = src.split('\n')
spec_starts = [i for i, l in enumerate(lines) if l == 'SPECS.append({']
end = next(i for i in range(spec_starts[-1], len(lines)) if lines[i] == '})')
assert 'paye-calculator' in lines[spec_starts[-1] + 1], lines[spec_starts[-1]:spec_starts[-1] + 2]
NEW_SPEC = r"""SPECS.append({
 'slug': 'net-worth-calculator', 'title': 'Net Worth Calculator 2026',
 'seo_title': 'Net Worth Calculator — Calculate Your Net Worth',
 'desc': 'Add up your assets, subtract your debts, and see your net worth — with the 2025 Federal Reserve medians by age.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Add up your assets, subtract your debts, and see your net worth.',
 'wl_line': 'Financial advisors, wealth blogs, and banks embed this net worth calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'cash', 'label': 'Cash & savings ($)', 'value': '8000'},
   {'id': 'investments', 'label': 'Investments ($)', 'value': '25000'},
   {'id': 'retirement', 'label': 'Retirement accounts ($)', 'value': '40000'},
   {'id': 'realEstate', 'label': 'Real estate — home value ($)', 'value': '180000'},
   {'id': 'vehicles', 'label': 'Vehicles — resale value ($)', 'value': '15000'},
   {'id': 'otherAssets', 'label': 'Other assets ($)', 'value': '5000'},
   {'id': 'mortgage', 'label': 'Mortgage balance ($)', 'value': '120000'},
   {'id': 'autoLoan', 'label': 'Auto loans ($)', 'value': '9000'},
   {'id': 'studentLoan', 'label': 'Student loans ($)', 'value': '12000'},
   {'id': 'creditCard', 'label': 'Credit card balances ($)', 'value': '2000'},
   {'id': 'otherDebt', 'label': 'Other debts ($)', 'value': '0'},
 ],
 'js': r'''
function calc(inp){
  var cash = inp.cash || 0, inv = inp.investments || 0, ret = inp.retirement || 0;
  var re = inp.realEstate || 0, veh = inp.vehicles || 0, oa = inp.otherAssets || 0;
  var mort = inp.mortgage || 0, auto = inp.autoLoan || 0, stu = inp.studentLoan || 0;
  var cc = inp.creditCard || 0, od = inp.otherDebt || 0;
  var assets = cash + inv + ret + re + veh + oa;
  var liab = mort + auto + stu + cc + od;
  var nw = assets - liab;
  var ratio = assets > 0 ? liab / assets * 100 : 0;
  var equity = re - mort;
  var rows = [];
  rows.push(['Total assets', money(assets)]);
  rows.push(['Total liabilities', money(liab)]);
  rows.push(['Net worth', money(nw)]);
  rows.push(['Debt-to-assets ratio', pct(ratio, 1)]);
  rows.push(['Home equity', money(equity)]);
  rows.push(['Net worth excluding home', money(nw - equity)]);
  rows.push(['Assets and debts', {table: {headers: ['Item', 'Amount'], rows: [
    ['Cash & savings', money(cash)],
    ['Investments', money(inv)],
    ['Retirement accounts', money(ret)],
    ['Real estate', money(re)],
    ['Vehicles', money(veh)],
    ['Other assets', money(oa)],
    ['Mortgage balance', money(mort)],
    ['Auto loans', money(auto)],
    ['Student loans', money(stu)],
    ['Credit card balances', money(cc)],
    ['Other debts', money(od)]]}}]);
  return rows;
}
''',
 'how': '''<h2>What is net worth?</h2><p>Net worth is what you own minus what you owe: total assets − total liabilities. It is a snapshot of your finances at one moment, not your salary — a high earner with big debts can have a lower net worth than a modest earner who saves steadily. Use this net worth calculator to add up everything you own, subtract everything you owe, and see where you stand.</p>
<h2>How to calculate net worth</h2><p>How do you calculate net worth? List every asset with its current value, list every debt with its current balance, and subtract: net worth = total assets − total liabilities. To calculate net worth by hand, value each item at what it would sell for today — not what you paid for it — and use the payoff balance on each loan, not the original amount or the monthly payment. A $200,000 home with a $150,000 mortgage adds $50,000 to your net worth; a car bought for $35,000 and now worth $22,000 counts as $22,000.</p>
<h2>What counts as an asset</h2><p>Cash and savings (checking, savings, money market, certificates of deposit); investments (stocks, bonds, mutual funds, ETFs); retirement accounts (401(k), 403(b), IRA, Roth IRA); real estate at its current market value (your home, rental property, land); vehicles at their current resale value; and other assets such as a business, jewelry, art, or collectibles. Income is not an asset — your salary is what flows in, not what you own. Furniture and clothing are usually left out; they rarely resell for much.</p>
<h2>What counts as a liability</h2><p>Your mortgage balance, auto loans, student loans, credit card balances, personal loans, medical debt, and any other debts. Use the balance you would have to pay to settle the loan today — future interest is not owed yet. A $300,000 mortgage with $240,000 still owed counts as $240,000, not $300,000.</p>
<h2>The home-equity trap</h2><p>Enter your home's full market value as an asset and the full mortgage balance as a liability — never enter only the equity and then subtract the mortgage again, or you count the debt twice. A $300,000 home with a $240,000 mortgage contributes $60,000 of home equity to your net worth. The calculator shows home equity and net worth excluding home as separate lines, so you can see how much of your wealth is tied up in the house.</p>
<h2>What is a good net worth for my age?</h2><p>The Federal Reserve's 2025 Survey of Consumer Finances (released October 2026) gives the median net worth by the age of the family head — the family in the middle, half above and half below. This is the average net worth by age benchmark most worth comparing against, because the mean is pulled up by a small number of very wealthy families.</p><table><tr><th>Age of family head</th><th>Median net worth (2025)</th></tr><tr><td>Under 35</td><td>$33,000</td></tr><tr><td>35–44</td><td>$155,600</td></tr><tr><td>45–54</td><td>$253,700</td></tr><tr><td>55–64</td><td>$411,900</td></tr><tr><td>65–74</td><td>$431,300</td></tr><tr><td>75 and over</td><td>$504,900</td></tr><tr><td>All families</td><td>$215,900</td></tr></table><p>A rough rule of thumb: aim for a net worth of your age × your pre-tax annual salary ÷ 10 — a 30-year-old earning $75,000 would target $225,000. The medians moved since the last survey: the under-35 median fell 23% to $33,000, while the 75-and-over median jumped 37% to $504,900.</p>
<h2>How to grow your net worth</h2><p>Net worth grows two ways: own more, or owe less. Pay down high-interest debt first — every dollar of credit card debt you clear raises your net worth by a dollar — then save and invest the difference. A worked example: $218,000 of assets and $131,000 of debts is a net worth of <b>$87,000</b>; pay down $6,000 of mortgage, save $4,000, and see the home gain 2% ($3,600), and the net worth becomes <b>$100,600</b>. Recalculate twice a year — January and July is a good rhythm — and watch the trend, not any single number. A negative net worth is normal early on, when student loans and a new mortgage outweigh savings; what matters is that the number climbs over time. To put the savings to work, see the <a href='/investment-calculator'>investment calculator</a> and the <a href='/retirement-calculator'>retirement calculator</a>.</p>
<p>Worked example: a home worth $300,000, savings of $12,000, and a car worth $8,000 is <b>$320,000</b> of assets; a $240,000 mortgage and $5,000 of other debts is <b>$245,000</b> of liabilities, for a net worth of <b>$75,000</b> — debts are 76.6% of assets.</p><p>Sources: the Federal Reserve 2025 Survey of Consumer Finances (released October 2026; median net worth by age of the family reference person, Table 2, in 2025 dollars); net worth = total assets minus total liabilities.</p>''',
 'test': [{'inp': {'cash': 8000, 'investments': 25000, 'retirement': 40000, 'realEstate': 180000, 'vehicles': 15000, 'otherAssets': 5000, 'mortgage': 120000, 'autoLoan': 9000, 'studentLoan': 12000, 'creditCard': 2000, 'otherDebt': 0},
           'expect': [['Total assets', '$273,000.00'], ['Total liabilities', '$143,000.00'], ['Net worth', '$130,000.00'], ['Debt-to-assets ratio', '52.4%'], ['Home equity', '$60,000.00'], ['Net worth excluding home', '$70,000.00']]},
   {'inp': {'cash': 8000, 'investments': 25000, 'retirement': 0, 'realEstate': 180000, 'vehicles': 0, 'otherAssets': 5000, 'mortgage': 120000, 'autoLoan': 9000, 'studentLoan': 0, 'creditCard': 2000, 'otherDebt': 0},
    'expect': [['Total assets', '$218,000.00'], ['Total liabilities', '$131,000.00'], ['Net worth', '$87,000.00'], ['Debt-to-assets ratio', '60.1%'], ['Home equity', '$60,000.00'], ['Net worth excluding home', '$27,000.00']]},
   {'inp': {'cash': 12000, 'investments': 0, 'retirement': 0, 'realEstate': 300000, 'vehicles': 8000, 'otherAssets': 0, 'mortgage': 240000, 'autoLoan': 0, 'studentLoan': 0, 'creditCard': 5000, 'otherDebt': 0},
    'expect': [['Total assets', '$320,000.00'], ['Total liabilities', '$245,000.00'], ['Net worth', '$75,000.00'], ['Debt-to-assets ratio', '76.6%'], ['Home equity', '$60,000.00'], ['Net worth excluding home', '$15,000.00']]},
   {'inp': {'cash': 45000, 'investments': 0, 'retirement': 0, 'realEstate': 0, 'vehicles': 0, 'otherAssets': 0, 'mortgage': 0, 'autoLoan': 0, 'studentLoan': 80000, 'creditCard': 0, 'otherDebt': 0},
    'expect': [['Total assets', '$45,000.00'], ['Total liabilities', '$80,000.00'], ['Net worth', '$-35,000.00'], ['Debt-to-assets ratio', '177.8%'], ['Home equity', '$0.00'], ['Net worth excluding home', '$-35,000.00']]},
 ],
})"""
lines[end + 1:end + 1] = NEW_SPEC.split('\n')
open(p, 'w').write('\n'.join(lines))
print('new spec inserted')

# --- 4. CATS Financial entry (after salary) ---
src = open(p).read()
old_cats = """     {'slug': 'salary-calculator', 'title': 'Salary to Hourly Calculator 2026',
      'blurb': 'Convert an annual salary to an hourly rate — or an hourly wage to an annual salary.'},"""
assert src.count(old_cats) == 1
new_cats = old_cats + """
     {'slug': 'net-worth-calculator', 'title': 'Net Worth Calculator 2026',
      'blurb': 'Add up your assets, subtract your debts, and see your net worth.'},"""
open(p, 'w').write(src.replace(old_cats, new_cats))
print('CATS entry added')

# --- 5. NEXT_STEPS entry (after va-disability) ---
src = open(p).read()
old_ns = "    'va-disability-calculator': ['bah-calculator', 'va-mortgage-calculator', 'salary-calculator', 'take-home-pay-calculator'],"
assert src.count(old_ns) == 1
new_ns = old_ns + "\n    'net-worth-calculator': ['investment-calculator', 'retirement-calculator', 'savings-calculator', 'compound-interest-calculator'],"
open(p, 'w').write(src.replace(old_ns, new_ns))
print('NEXT_STEPS entry added')

# --- 6. SLUG_TO_CATKEY entry (after retirement) ---
src = open(p).read()
old_ck = " 'retirement-calculator': 'shopify',"
assert src.count(old_ck) == 1
open(p, 'w').write(src.replace(old_ck, old_ck + "\n 'net-worth-calculator': 'shopify',"))
print('SLUG_TO_CATKEY entry added')

# --- 7. keyword-data entry ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
assert 'net-worth-calculator' not in kd
kd['net-worth-calculator'] = {
  'primary': 'net worth calculator',
  'variants': ['how to calculate net worth', 'calculate net worth', 'how do you calculate net worth', 'net worth', 'average net worth by age'],
  'meta': 'Free net worth calculator: total your assets, subtract your debts, and compare with the 2025 Federal Reserve medians by age. No sign-up.',
  'intro': 'Use this free net worth calculator to add up everything you own, subtract everything you owe, and see your net worth — then compare it with the median for your age from the Federal Reserve 2025 Survey of Consumer Finances.',
  'faq': [],
}
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data entry added')
