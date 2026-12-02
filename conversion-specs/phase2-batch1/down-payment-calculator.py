SPEC = {
 'slug': 'down-payment-calculator',
 'title': 'Down Payment Calculator',
 'seo_title': 'Down Payment Calculator',
 'desc': 'Work out your down payment, loan amount, loan-to-value ratio, and estimated monthly PMI for any home price and down payment percentage.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'See what your down payment buys you: loan size, LTV, and PMI, at any percentage.',
 'fields': [
   {'id': 'price', 'label': 'Home Purchase Price ($)', 'value': '400000'},
   {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '10'},
 ],
 'js': r'''
function calc(inp){
  var price = inp.price, dp = inp.downPct;
  var down = price * dp / 100, loan = Math.max(0, price - down);
  var ltv = price > 0 ? loan / price * 100 : 0;
  var pmi = dp < 20 ? loan * 0.0065 / 12 : 0;
  var pcts = [5, 10, 15, 20, 25, 30], rows = [];
  for (var i = 0; i < pcts.length; i++){
    var d = price * pcts[i] / 100, l = price - d;
    var m = pcts[i] < 20 ? l * 0.0065 / 12 : 0;
    rows.push([pcts[i] + '%', money(d), money(l), money(m) + '/mo']);
  }
  return [['Down Payment Amount', money(down)],
          ['Loan Amount', money(loan)],
          ['Loan-to-Value (LTV)', pct(ltv)],
          ['Estimated Monthly PMI', money(pmi) + '/mo'],
          ['Down payment options', {table: {headers: ['Down Payment', 'Down Payment Amount', 'Loan Amount', 'Monthly PMI'], rows: rows}}]];
}
''',
 'how': '''<p>The down payment is the part of the home price you pay out of pocket, and everything else is borrowed: Down Payment = Price &times; Down Payment %, and Loan Amount = Price &minus; Down Payment. The loan-to-value ratio (LTV) is the loan divided by the price, so a 10% down payment means a 90% LTV. The bigger the down payment, the smaller the loan and the less interest you pay over the life of the mortgage.</p>
<p>If your down payment is under 20%, most lenders add private mortgage insurance (PMI), estimated here at 0.65% of the loan amount per year, paid monthly. PMI is not building you any equity — it only protects the lender — so it is a real monthly cost of a small down payment. Once you reach 20% equity in the home, PMI normally drops off.</p>
<p>The comparison table shows what each down payment level costs at your home price, so you can weigh the trade-off honestly. A 5% down payment gets you into a home with far less cash upfront, but it means a bigger loan, more lifetime interest, and a monthly PMI charge. A 20% down payment costs more cash on closing day and avoids PMI entirely, which is why it is the usual target for buyers who can reach it.</p>
<p>Example: On a $400,000 home, a 10% down payment is $40,000.00, leaving a $360,000.00 loan at 90.00% LTV and an estimated monthly PMI of $195.00.</p>''',
 'test': [
   {'inp': {'price': 400000, 'downPct': 10},
    'expect': [['Down Payment Amount', '$40,000.00'], ['Loan Amount', '$360,000.00'],
               ['Loan-to-Value (LTV)', '90.00%'], ['Estimated Monthly PMI', '$195.00/mo']]},
   {'inp': {'price': 275000, 'downPct': 25},
    'expect': [['Down Payment Amount', '$68,750.00'], ['Loan Amount', '$206,250.00'],
               ['Loan-to-Value (LTV)', '75.00%'], ['Estimated Monthly PMI', '$0.00/mo']]},
 ],
}

CATKEY = 'real-estate'
