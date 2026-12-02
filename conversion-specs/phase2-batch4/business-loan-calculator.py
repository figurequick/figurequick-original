SPEC = {
 'slug': 'business-loan-calculator',
 'title': 'Business Loan Calculator',
 'desc': 'Work out the monthly payment, total interest, and total paid on a business loan from the loan amount, annual interest rate, and term.',
 'catname': 'Small Business Finance Calculators',
 'catpage': 'small-business-calculators.html',
 'niche': 'Small Business Finance',
 'blurb': 'Find the monthly payment and total cost of a business loan.',
 'fields': [
   {'id': 'amount', 'label': 'Loan Amount ($)', 'value': '50000'},
   {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '7.5'},
   {'id': 'years', 'label': 'Loan Term (Years)', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  var P = Number(inp.amount), A = Number(inp.rate), Y = Number(inp.years);
  if(!(P > 0) || !(A >= 0) || !(Y > 0)){ return [['Result', 'Please enter a positive loan amount and term, and a rate of zero or more.']]; }
  var r = A / 100 / 12, n = Y * 12;
  var pmt = r === 0 ? P / n : P * r / (1 - Math.pow(1 + r, -n));
  var total = pmt * n, interest = total - P;
  return [['Monthly Payment', money(pmt)], ['Total Paid', money(total)], ['Total Interest', money(interest)]];
}''',
 'how': '''<p>A business loan is repaid in equal monthly installments that cover both interest and principal. The monthly payment is M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), where P is the loan amount, r is the monthly interest rate (the annual rate divided by 12), and n is the total number of monthly payments. Each payment first covers the interest charged that month, and the rest reduces the balance, so the interest portion shrinks and the principal portion grows over the life of the loan.</p>
<p>Total Paid is the monthly payment multiplied by the number of months, and Total Interest is Total Paid minus the original loan amount. That interest figure is the true cost of borrowing beyond the money itself, and it grows quickly with a higher rate or a longer term: stretching a loan over more years lowers the monthly payment but raises the total interest paid.</p>
<p>Before taking a loan, compare the monthly payment with the cash the business reliably brings in each month. A payment that leaves little room for slow months, repairs, or other costs can strain the business even when the loan itself is affordable on paper, so check the payment against a cautious month, not the best one.</p>
<p>Example: A $50,000 business loan at 7.5% over 5 years costs $1,001.90 per month, $60,113.85 in total, of which $10,113.85 is interest.</p>''',
 'test': [
   {'inp': {'amount': 50000, 'rate': 7.5, 'years': 5},
    'expect': [['Monthly Payment', '$1,001.90'], ['Total Paid', '$60,113.85'], ['Total Interest', '$10,113.85']]},
   {'inp': {'amount': 120000, 'rate': 6, 'years': 10},
    'expect': [['Monthly Payment', '$1,332.25'], ['Total Paid', '$159,869.52'], ['Total Interest', '$39,869.52']]},
   {'inp': {'amount': 25000, 'rate': 9.9, 'years': 3},
    'expect': [['Monthly Payment', '$805.51'], ['Total Paid', '$28,998.23'], ['Total Interest', '$3,998.23']]},
 ],
}

CATKEY = 'small-business'
