SPEC = {
 'slug': 'boat-loan-calculator',
 'title': 'Boat Loan Calculator',
 'seo_title': 'Boat Loan Calculator',
 'desc': 'Work out the monthly payment, total paid, and total interest on a boat loan from the loan amount, annual rate, and term in years.',
 'catname': 'Auto Loan & Lease Calculators',
 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Work out the monthly payment and total cost of a boat loan.',
 'fields': [
   {'id': 'loanAmount', 'label': 'Loan Amount ($)', 'value': '40000'},
   {'id': 'annualRate', 'label': 'Annual Interest Rate (%)', 'value': '8'},
   {'id': 'termYears', 'label': 'Loan Term (years)', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var P = Number(inp.loanAmount), A = Number(inp.annualRate), Y = Number(inp.termYears);
  if(!(P > 0) || !(A >= 0) || !(Y > 0)){ return [['Result', 'Please enter a positive loan amount and term, and an interest rate of zero or more.']]; }
  var r = A / 100 / 12, n = Y * 12;
  var pay = r > 0 ? P * r / (1 - Math.pow(1 + r, -n)) : P / n;
  var total = pay * n;
  return [['Monthly Payment', money(pay) + '/mo'],
          ['Total Paid', money(total)],
          ['Total Interest', money(total - P)]];
}''',
 'how': '''<p>A boat loan is an amortizing loan, so the monthly payment comes from the standard formula: payment = P × r / (1 − (1 + r)^−n), where P is the loan amount, r is the monthly interest rate (annual rate / 12), and n is the number of monthly payments. Each payment covers that month's interest first, and the rest reduces the balance, so the interest share shrinks over the life of the loan.</p>
<p>Total paid is the monthly payment times the number of months, and total interest is total paid minus the amount borrowed. On a $40,000 loan at 8% over 10 years the monthly payment is about $485, and the interest adds up to roughly $18,237 — nearly half the price of the boat again, which is why the rate matters as much as the sticker price.</p>
<p>A longer term lowers the monthly payment but raises the total interest, because the balance stays higher for longer. Before signing, compare the same loan at a shorter term and at a lower rate: a one-point rate cut or a few years off the term can save thousands, and a larger down payment cuts both the payment and the interest at once.</p>
<p>Example: A $40,000 boat loan at 8% over 10 years costs $485.31 per month, $58,237.25 in total, of which $18,237.25 is interest.</p>''',
 'test': [
   {'inp': {'loanAmount': 40000, 'annualRate': 8, 'termYears': 10},
    'expect': [['Monthly Payment', '$485.31/mo'], ['Total Paid', '$58,237.25'], ['Total Interest', '$18,237.25']]},
   {'inp': {'loanAmount': 25000, 'annualRate': 6.5, 'termYears': 7},
    'expect': [['Monthly Payment', '$371.24/mo'], ['Total Paid', '$31,183.82'], ['Total Interest', '$6,183.82']]},
   {'inp': {'loanAmount': 60000, 'annualRate': 9, 'termYears': 15},
    'expect': [['Monthly Payment', '$608.56/mo'], ['Total Paid', '$109,540.79'], ['Total Interest', '$49,540.79']]},
 ],
}

CATKEY = 'auto'
