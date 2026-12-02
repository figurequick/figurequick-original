"""P0 edit for the closing cost calculator (NEW page, audit 2026-11-22).
catalog.json FIRST (entry + Financial 38->39), sitemap asserts 397->398,
four 235 count asserts -> 236, six 235s in test-automation.js -> 236
(NOT the '12345' subscription test ID), new spec + CATS + NEXT_STEPS +
SLUG_TO_CATKEY + keyword-data. P1/P2 are separate scripts.
"""
import json

# --- 1. catalog.json FIRST (raw-text, preserves indent=1 formatting) ---
# NOTE: already applied by the first run of this script (it died at step 3);
# verify rather than re-apply.
cj = 'netlify/functions/catalog.json'
c = json.load(open(cj))
assert len(c['calculators']) == 236, len(c['calculators'])
assert sum(x['count'] for x in c['categories']) == 236
assert any(x['slug'] == 'closing-cost-calculator' for x in c['calculators'])
print('catalog.json verified (236 calculators, Financial 39)')

# --- 2. sitemap asserts 397 -> 398 + four 235 count asserts -> 236 ---
# (already applied by the first run; verify)
p = 'build_catalog.py'
src = open(p).read()
assert 'assert after == 398' in src and "assert sm.count('<url>') == 398" in src
assert "assert sections_html.count('<li>') == 236" in src
assert '138 main + 98 niche' in src
print('build asserts verified (sitemap 398, counts 236)')

# --- 3. six 235s in test-automation.js -> 236 ---
# (the '12345' trap from the dividend P0 does NOT apply here: '12345'
# contains '234', not '235' — all 6 '235' substrings are real count asserts)
ta = 'tests/test-automation.js'
t = open(ta).read()
assert t.count('235') == 6, t.count('235')
open(ta, 'w').write(t.replace('235', '236'))
print('test-automation.js bumped to 236 (6 lines)')

# --- 4. new spec, inserted after the last spec (dividend) ---
lines = src.split('\n')
spec_starts = [i for i, l in enumerate(lines) if l == 'SPECS.append({']
end = next(i for i in range(spec_starts[-1], len(lines)) if lines[i] == '})')
assert 'dividend-calculator' in lines[spec_starts[-1] + 1], lines[spec_starts[-1]:spec_starts[-1] + 2]
NEW_SPEC = r"""SPECS.append({
 'slug': 'closing-cost-calculator', 'title': 'Closing Cost Calculator 2026',
 'seo_title': 'Closing Cost Calculator — Estimate Closing Costs & Cash to Close',
 'desc': 'Estimate your closing costs item by item, see the total as a percentage of the price, and find your cash to close — with the state averages for 2025.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Estimate your closing costs item by item and find your cash to close.',
 'wl_line': 'Real estate agents, mortgage brokers, and home-buying blogs embed this closing cost calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'homePrice', 'label': 'Home price ($)', 'value': '400000'},
   {'id': 'downPayment', 'label': 'Down payment ($)', 'value': '80000'},
   {'id': 'rate', 'label': 'Interest rate (%)', 'value': '6.5'},
   {'id': 'origination', 'label': 'Origination fee ($)', 'value': '3200'},
   {'id': 'appraisal', 'label': 'Appraisal ($)', 'value': '600'},
   {'id': 'creditReport', 'label': 'Credit report ($)', 'value': '50'},
   {'id': 'title', 'label': 'Title & settlement ($)', 'value': '2000'},
   {'id': 'transferTax', 'label': 'Transfer tax ($)', 'value': '400'},
   {'id': 'recording', 'label': 'Recording fees ($)', 'value': '150'},
   {'id': 'inspection', 'label': 'Home inspection ($)', 'value': '450'},
   {'id': 'prepaidDays', 'label': 'Days to month-end (prepaid interest)', 'value': '15'},
   {'id': 'taxEscrow', 'label': 'Property tax escrow ($)', 'value': '1100'},
   {'id': 'insurance', 'label': 'Homeowners insurance, first year ($)', 'value': '1500'},
 ],
 'js': r'''
function calc(inp){
  var price = inp.homePrice || 0, down = inp.downPayment || 0;
  var rate = inp.rate || 0;
  var loan = Math.max(0, price - down);
  var prepaid = loan * rate / 100 / 365 * (inp.prepaidDays || 0);
  var total = (inp.origination || 0) + (inp.appraisal || 0) + (inp.creditReport || 0) + (inp.title || 0) + (inp.transferTax || 0) + (inp.recording || 0) + (inp.inspection || 0) + prepaid + (inp.taxEscrow || 0) + (inp.insurance || 0);
  var cash = down + total;
  var pct = price > 0 ? total / price * 100 : 0;
  var rows = [];
  rows.push(['Loan amount', money(loan)]);
  rows.push(['Prepaid interest', money(prepaid)]);
  rows.push(['Total closing costs', money(total)]);
  rows.push(['Closing costs as % of home price', num(pct, 2) + '%']);
  rows.push(['Cash to close', money(cash)]);
  rows.push(['Itemized breakdown', {table: {headers: ['Fee', 'Amount'], rows: [
    ['Origination fee', money(inp.origination || 0)],
    ['Appraisal', money(inp.appraisal || 0)],
    ['Credit report', money(inp.creditReport || 0)],
    ['Title & settlement', money(inp.title || 0)],
    ['Transfer tax', money(inp.transferTax || 0)],
    ['Recording fees', money(inp.recording || 0)],
    ['Home inspection', money(inp.inspection || 0)],
    ['Prepaid interest', money(prepaid)],
    ['Property tax escrow', money(inp.taxEscrow || 0)],
    ['Homeowners insurance (first year)', money(inp.insurance || 0)],
    ['Total closing costs', money(total)],
  ]}, collapseKeep: [0, -1]}]);
  return rows;
}
''',
 'how': '''<h2>What are closing costs?</h2><p>Closing costs are the fees and charges you pay when a home purchase closes — on top of the down payment. They fall into four categories: lender fees (origination, discount points, underwriting), third-party services (appraisal, credit report, title search, inspection), government taxes and fees (transfer tax, recording fees), and prepaid items (prepaid interest, property tax escrow, homeowners insurance). This closing costs calculator for home buyers adds them up line by line so you can see where the money goes.</p>
<h2>How much are closing costs?</h2><p>Closing costs typically run 2–5% of the home price (Bankrate, Zillow) or 2–5% of the loan amount (Freddie Mac). The national average is $4,661 including recording and taxes — about 1.6% of the $438,236 average sales price — or $3,042 without them (LodeStar via Bankrate, September 2025). On a $400,000 home with 20% down, the calculator's default case comes to $10,304.79, or 2.58% of the price. How much are closing costs in your state? The averages range from $1,386 in South Dakota to $13,836 in Washington, D.C. — the state table is below.</p>
<h2>What is cash to close?</h2><p>Cash to close is the total amount you bring to the closing table: down payment + closing costs − seller or lender credits. On the default case it is $90,304.79 — $80,000 down plus $10,304.79 in closing costs. It is the number your lender puts on the Closing Disclosure, and it is the number you have to have in the bank on closing day. A cash to close calculator is the same tool with the down payment as the headline — this calculator shows both the costs and the cash to close.</p>
<h2>Can you negotiate closing costs?</h2><p>Some of them. Origination fees are negotiable — ask the lender to match a competitor's Loan Estimate. Title and appraisal services can be shopped: the lender has to give you a list of approved providers, and you can choose your own. Government fees, property taxes, and insurance premiums are not negotiable. And seller concessions can cover part of the buyer's costs — ask the seller to pay a share of the closing costs as part of the offer.</p>
<h2>What do sellers pay?</h2><p>Seller closing costs run 8–10% of the sale price (Zillow) — mostly agent commissions, plus transfer taxes, property taxes, attorney fees, and other fees. On a $400,000 sale that is $32,000–$40,000. The buyer's and seller's costs are separate: the buyer pays the lender fees, appraisal, and prepaids; the seller pays the commissions and, in some states, the transfer taxes.</p>
<h2>Do I pay closing costs on a refinance?</h2><p>Yes — a refinance has closing costs too, averaging $2,403 with recording and taxes ($1,870 without, LodeStar via Bankrate 2025). The same fees apply — origination, appraisal, title, recording — but there is no down payment and no home inspection, so the total is lower. A no-closing-cost refinance rolls the fees into the loan or a higher rate instead.</p>
<h2>How to lower your closing costs</h2><p>Three levers: shop the services you can choose (title, appraisal, inspection), negotiate the origination fee with your lender, and ask the seller for concessions. Compare Loan Estimates from at least three lenders — the lender must send one within three business days of your application — and check the Closing Disclosure at least three business days before closing to make sure the numbers did not move. To see the monthly payment after closing, use the <a href='/mortgage-payment-calculator'>mortgage payment calculator</a>; to check what price you can afford before you start, see the <a href='/house-affordability-calculator'>house affordability calculator</a>; VA borrowers should also check the <a href='/va-mortgage-calculator'>VA mortgage calculator</a> for the funding fee.</p>
<p>Worked example: $400,000 home, 20% down, $320,000 loan at 6.5% — origination $3,200 + appraisal $600 + credit report $50 + title &amp; settlement $2,000 + transfer tax $400 + recording $150 + home inspection $450 + prepaid interest $854.79 (15 days) + property tax escrow $1,100 + homeowners insurance $1,500 = $10,304.79 total, 2.58% of the price; cash to close $90,304.79. (Computezy's published total for the same case is $10,305 — it rounds the prepaid interest to $855 first.)</p><p>Sources: closing costs typically 2–5% of the home price (Bankrate, Zillow) or 2–5% of the loan amount (Freddie Mac); national average $4,661 including recording and taxes (LodeStar via Bankrate, September 2025); the lender must send a Loan Estimate within three business days of your application and a Closing Disclosure at least three business days before closing (CFPB).</p>''',
 'test': [{'inp': {'homePrice': 400000, 'downPayment': 80000, 'rate': 6.5, 'origination': 3200, 'appraisal': 600, 'creditReport': 50, 'title': 2000, 'transferTax': 400, 'recording': 150, 'inspection': 450, 'prepaidDays': 15, 'taxEscrow': 1100, 'insurance': 1500},
           'expect': [['Loan amount', '$320,000.00'], ['Prepaid interest', '$854.79'], ['Total closing costs', '$10,304.79'], ['Closing costs as % of home price', '2.58%'], ['Cash to close', '$90,304.79']]},
   {'inp': {'homePrice': 350000, 'downPayment': 70000, 'rate': 6.5, 'origination': 2800, 'appraisal': 500, 'creditReport': 50, 'title': 1750, 'transferTax': 350, 'recording': 150, 'inspection': 450, 'prepaidDays': 15, 'taxEscrow': 962.50, 'insurance': 1200},
    'expect': [['Loan amount', '$280,000.00'], ['Prepaid interest', '$747.95'], ['Total closing costs', '$8,960.45'], ['Closing costs as % of home price', '2.56%'], ['Cash to close', '$78,960.45']]},
   {'inp': {'homePrice': 250000, 'downPayment': 50000, 'rate': 6.0, 'origination': 2000, 'appraisal': 400, 'creditReport': 50, 'title': 1250, 'transferTax': 0, 'recording': 100, 'inspection': 400, 'prepaidDays': 10, 'taxEscrow': 500, 'insurance': 1000},
    'expect': [['Loan amount', '$200,000.00'], ['Prepaid interest', '$328.77'], ['Total closing costs', '$6,028.77'], ['Closing costs as % of home price', '2.41%'], ['Cash to close', '$56,028.77']]},
   {'inp': {'homePrice': 100000, 'downPayment': 20000, 'rate': 5.0, 'origination': 800, 'appraisal': 300, 'creditReport': 0, 'title': 500, 'transferTax': 0, 'recording': 50, 'inspection': 0, 'prepaidDays': 0, 'taxEscrow': 0, 'insurance': 0},
    'expect': [['Loan amount', '$80,000.00'], ['Prepaid interest', '$0.00'], ['Total closing costs', '$1,650.00'], ['Closing costs as % of home price', '1.65%'], ['Cash to close', '$21,650.00']]},
 ],
})"""
lines[end + 1:end + 1] = NEW_SPEC.split('\n')
open(p, 'w').write('\n'.join(lines))
print('new spec inserted')

# --- 5. CATS Financial entry (after dividend) ---
src = open(p).read()
old_cats = """     {'slug': 'dividend-calculator', 'title': 'Dividend Calculator 2026',
      'blurb': 'Project your dividend income year by year, with or without reinvestment.'},"""
assert src.count(old_cats) == 1
new_cats = old_cats + """
     {'slug': 'closing-cost-calculator', 'title': 'Closing Cost Calculator 2026',
      'blurb': 'Estimate your closing costs item by item and find your cash to close.'},"""
open(p, 'w').write(src.replace(old_cats, new_cats))
print('CATS entry added')

# --- 6. NEXT_STEPS entry (after dividend) ---
src = open(p).read()
old_ns = "    'dividend-calculator': ['dividend-drip-calculator', 'investment-calculator', 'retirement-calculator', 'savings-calculator'],"
assert src.count(old_ns) == 1
new_ns = old_ns + "\n    'closing-cost-calculator': ['mortgage-payment-calculator', 'house-affordability-calculator', 'va-mortgage-calculator', 'amortization-calculator'],"
open(p, 'w').write(src.replace(old_ns, new_ns))
print('NEXT_STEPS entry added')

# --- 7. SLUG_TO_CATKEY entry (after dividend) ---
src = open(p).read()
old_ck = " 'dividend-calculator': 'shopify',"
assert src.count(old_ck) == 1
open(p, 'w').write(src.replace(old_ck, old_ck + "\n 'closing-cost-calculator': 'shopify',"))
print('SLUG_TO_CATKEY entry added')

# --- 8. keyword-data entry ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
assert 'closing-cost-calculator' not in kd
kd['closing-cost-calculator'] = {
  'primary': 'closing cost calculator',
  'variants': ['how much are closing costs', 'closing costs calculator for home buyers', 'seller closing costs', 'cash to close calculator'],
  'meta': 'Free closing cost calculator: estimate your closing costs item by item, see the total as a percentage of the price, and find your cash to close. No sign-up.',
  'intro': 'Use this free closing cost calculator to estimate what you will pay at closing — item by item — and find your total cash to close.',
  'faq': [],
}
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data entry added')
