SPEC = {
 'slug': 'va-mortgage-calculator',
 'title': 'VA Mortgage Calculator',
 'seo_title': 'VA Mortgage Calculator',
 'desc': 'Calculate your VA loan funding fee, total loan amount, and monthly payment — with no down payment required and no PMI.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'Work out your VA loan payment, funding fee, and total loan — no PMI, no down payment needed.',
 'fields': [
   {'id': 'price', 'label': 'Home Purchase Price ($)', 'value': '400000'},
   {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '0'},
   {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.0'},
   {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed']]},
   {'id': 'firstUse', 'label': 'First Time Using VA Loan?', 'type': 'select', 'value': 'yes', 'options': [['yes', 'Yes — First Use'], ['no', 'No — Used Before']]},
 ],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var price = inp.price, dp = inp.downPct, rate = inp.rate, term = parseFloat(inp.term);
  var down = price * dp / 100, base = Math.max(0, price - down);
  var feePct = inp.firstUse === 'yes' ? 2.15 : 3.3;
  var fee = base * feePct / 100;
  var total = base + fee;
  var pi = pmt(total, rate, Math.max(1, term) * 12);
  return [['Down Payment', money(down)],
          ['VA Funding Fee (' + feePct.toFixed(2) + '%)', money(fee)],
          ['Total Loan Amount', money(total)],
          ['Monthly Principal & Interest', money(pi)],
          ['Private Mortgage Insurance (PMI)', '$0.00']];
}
''',
 'how': '''<p>A VA loan is the only major mortgage that needs no down payment and charges no private mortgage insurance. Instead of PMI, it charges a one-time VA funding fee, estimated here at 2.15% of the loan for first-time use and 3.3% for later use. The fee is usually financed into the loan, so the total loan is the price minus your down payment plus the funding fee.</p>
<p>The monthly payment uses the standard amortization formula M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), where P is that total loan including the funding fee. On a $400,000 home with no money down at 6% over 30 years, the funding fee is $8,600, the total loan is $408,600, and the monthly principal and interest is about $2,450.</p>
<p>The no-PMI part is worth real money. A conventional loan with less than 20% down adds a monthly PMI charge on top of the payment, and a VA loan never does — that alone can save well over $100 a month on a typical home. Putting some money down still helps, because it shrinks the loan, the funding fee, and the monthly payment all at once.</p>
<p>Example: Buy a $400,000 home with no money down at 6% over 30 years as a first-time VA borrower and the funding fee is $8,600.00 (2.15%), the total loan is $408,600.00, and monthly principal and interest is $2,449.76, with no PMI.</p>''',
 'test': [
   {'inp': {'price': 400000, 'downPct': 0, 'rate': 6.0, 'term': '30', 'firstUse': 'yes'},
    'expect': [['Down Payment', '$0.00'], ['VA Funding Fee (2.15%)', '$8,600.00'],
               ['Total Loan Amount', '$408,600.00'], ['Monthly Principal & Interest', '$2,449.76'],
               ['Private Mortgage Insurance (PMI)', '$0.00']]},
   {'inp': {'price': 300000, 'downPct': 5, 'rate': 6.25, 'term': '30', 'firstUse': 'no'},
    'expect': [['Down Payment', '$15,000.00'], ['VA Funding Fee (3.30%)', '$9,405.00'],
               ['Total Loan Amount', '$294,405.00'], ['Monthly Principal & Interest', '$1,812.70'],
               ['Private Mortgage Insurance (PMI)', '$0.00']]},
 ],
}

CATKEY = 'real-estate'
