SPEC = {
 'slug': 'fha-loan-calculator',
 'title': 'FHA Loan Calculator',
 'seo_title': 'FHA Loan Calculator',
 'desc': 'Calculate your FHA loan down payment, upfront mortgage insurance premium, monthly MIP, and total monthly payment.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'Work out your FHA loan payment, including the upfront MIP and monthly MIP.',
 'fields': [
   {'id': 'price', 'label': 'Home Purchase Price ($)', 'value': '350000'},
   {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '3.5'},
   {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.5'},
   {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed']]},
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
  var upfront = base * 0.0175;
  var total = base + upfront;
  var pi = pmt(total, rate, Math.max(1, term) * 12);
  var mip = base * 0.0055 / 12;
  return [['Down Payment', money(down)],
          ['Base Loan Amount', money(base)],
          ['Upfront MIP (1.75%, Financed)', money(upfront)],
          ['Total Loan Amount', money(total)],
          ['Monthly Principal & Interest', money(pi)],
          ['Monthly MIP', money(mip)],
          ['Total Monthly Payment', money(pi + mip)]];
}
''',
 'how': '''<p>An FHA loan lets you buy with a small down payment — as little as 3.5% of the price — but it adds two mortgage insurance charges. The upfront mortgage insurance premium (MIP), estimated here at 1.75% of the base loan, is usually financed into the loan, so you borrow slightly more than the price minus your down payment. The monthly MIP, estimated at 0.55% of the base loan per year, is then added to every payment.</p>
<p>The monthly principal and interest uses the standard amortization formula M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), where P is the total loan including the financed upfront MIP. That is why the FHA payment is a little higher than a conventional loan for the same price and rate: you are paying interest on the upfront MIP as well as on the home itself.</p>
<p>The trade-off is the point of the program. A buyer who cannot save a 20% down payment can still buy, and the monthly MIP is the price of that access. Putting more than 3.5% down shrinks the base loan, the upfront MIP, and the monthly MIP all at once, so every extra point of down payment saves money three ways.</p>
<p>Example: On a $350,000 home with 3.5% down ($12,250.00), the base loan is $337,750.00, the financed upfront MIP is $5,910.63, and the total monthly payment at 6.5% over 30 years is $2,326.97.</p>''',
 'test': [
   {'inp': {'price': 350000, 'downPct': 3.5, 'rate': 6.5, 'term': '30'},
    'expect': [['Down Payment', '$12,250.00'], ['Base Loan Amount', '$337,750.00'],
               ['Upfront MIP (1.75%, Financed)', '$5,910.63'], ['Total Loan Amount', '$343,660.63'],
               ['Monthly Principal & Interest', '$2,172.17'], ['Monthly MIP', '$154.80'],
               ['Total Monthly Payment', '$2,326.97']]},
   {'inp': {'price': 250000, 'downPct': 10, 'rate': 6.0, 'term': '30'},
    'expect': [['Down Payment', '$25,000.00'], ['Base Loan Amount', '$225,000.00'],
               ['Upfront MIP (1.75%, Financed)', '$3,937.50'], ['Total Loan Amount', '$228,937.50'],
               ['Monthly Principal & Interest', '$1,372.60'], ['Monthly MIP', '$103.13'],
               ['Total Monthly Payment', '$1,475.72']]},
 ],
}

CATKEY = 'real-estate'
