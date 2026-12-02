SPEC = {
 'slug': 'home-equity-loan-calculator',
 'title': 'Home Equity Loan Calculator',
 'seo_title': 'Home Equity Loan Calculator',
 'desc': 'See how much you can borrow against your home equity, your combined loan-to-value, and your monthly payment and total interest.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'Work out your home equity loan payment, total interest, and combined loan-to-value.',
 'fields': [
   {'id': 'homeValue', 'label': 'Current Home Value ($)', 'value': '450000'},
   {'id': 'mortgageBalance', 'label': 'Current Mortgage Balance ($)', 'value': '250000'},
   {'id': 'loanAmount', 'label': 'Home Equity Loan Amount ($)', 'value': '80000'},
   {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '8.25'},
   {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '15', 'options': [['10', '10-Year Fixed'], ['15', '15-Year Fixed'], ['20', '20-Year Fixed'], ['30', '30-Year Fixed']]},
 ],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var value = inp.homeValue, bal = inp.mortgageBalance, loan = inp.loanAmount;
  var rate = inp.rate, term = parseFloat(inp.term);
  var maxAvail = Math.max(0, value * 0.80 - bal);
  var cltv = value > 0 ? (bal + loan) / value * 100 : 0;
  var mo = pmt(loan, rate, Math.max(1, term) * 12);
  var totalPaid = mo * Math.max(1, term) * 12;
  var totalInt = Math.max(0, totalPaid - loan);
  return [['Maximum Available to Borrow (80% LTV)', money(maxAvail)],
          ['Combined Loan-to-Value', pct(cltv)],
          ['Monthly Payment', money(mo)],
          ['Total Interest Paid', money(totalInt)],
          ['Total Amount Paid', money(totalPaid)]];
}
''',
 'how': '''<p>A home equity loan is a lump-sum second mortgage: you borrow a fixed amount against the equity in your home and pay it back in fixed monthly payments. How much you can borrow is capped by the 80% rule used here: Maximum Available = Home Value &times; 80% &minus; Current Mortgage Balance. On a $450,000 home with a $250,000 mortgage, that leaves $110,000 available.</p>
<p>The combined loan-to-value (CLTV) is the first mortgage plus the new loan, divided by the home value. Lenders watch it because it shows how much of the home is financed in total — here 73.33% on an $80,000 loan. Staying at or under 80% combined is the usual comfort zone, and borrowing beyond it typically means a higher rate or no approval at all.</p>
<p>The monthly payment uses the standard amortization formula M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), and the total interest is simply the monthly payment times the number of payments minus the amount borrowed. A shorter term raises the monthly payment but cuts the total interest sharply: the same $80,000 at 8.25% costs far less over 10 years than over 20, because the balance shrinks faster and less interest accrues.</p>
<p>Example: On a $600,000 home with a $350,000 mortgage, up to $130,000.00 is available to borrow; a $100,000 loan at 7.5% over 20 years gives a combined loan-to-value of 75.00%, a $805.59 monthly payment, and $93,342.37 of total interest.</p>''',
 'test': [
   {'inp': {'homeValue': 450000, 'mortgageBalance': 250000, 'loanAmount': 80000, 'rate': 8.25, 'term': '15'},
    'expect': [['Maximum Available to Borrow (80% LTV)', '$110,000.00'], ['Combined Loan-to-Value', '73.33%'],
               ['Monthly Payment', '$776.11'], ['Total Interest Paid', '$59,700.21'],
               ['Total Amount Paid', '$139,700.21']]},
   {'inp': {'homeValue': 600000, 'mortgageBalance': 350000, 'loanAmount': 100000, 'rate': 7.5, 'term': '20'},
    'expect': [['Maximum Available to Borrow (80% LTV)', '$130,000.00'], ['Combined Loan-to-Value', '75.00%'],
               ['Monthly Payment', '$805.59'], ['Total Interest Paid', '$93,342.37'],
               ['Total Amount Paid', '$193,342.37']]},
 ],
}

CATKEY = 'real-estate'
