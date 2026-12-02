SPEC = {
 'slug': 'personal-loan-calculator',
 'title': 'Personal Loan Calculator',
 'desc': 'Work out the monthly payment, total interest, and total cost of a personal loan from the amount, rate, and term.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Work out a personal loan payment, total interest, and total cost.',
 'fields': [
   {'id': 'loanAmount', 'label': 'Loan Amount ($)', 'value': '15000'},
   {'id': 'apr', 'label': 'Annual Interest Rate (%)', 'value': '9'},
   {'id': 'termYears', 'label': 'Loan Term (years)', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  var r = inp.apr/100/12, n = inp.termYears*12;
  var pay = r>0 ? inp.loanAmount*r/(1-Math.pow(1+r, -n)) : inp.loanAmount/n;
  var total = pay*n;
  return [['Monthly Payment', money(pay)],
          ['Total Interest', money(total-inp.loanAmount)],
          ['Total Paid', money(total)]];
}''',
 'how': '''<p>A personal loan payment is PMT = Loan × r / (1 − (1 + r)^−n), where r is the monthly rate (APR divided by 12) and n is the number of monthly payments. The payment is the same every month: early payments are mostly interest, and later ones are mostly principal, because interest is charged on the shrinking balance.</p>
<p>Total Paid is the payment times the number of months, and Total Interest is that total minus the amount borrowed. A longer term lowers the monthly payment but raises the total interest — a $15,000 loan at 9% costs about $3,700 in interest over 5 years and about $7,900 over 10.</p>
<p>Before signing, compare the monthly payment against your budget and the total interest against a shorter term. If the 3-year payment fits, it saves roughly $1,500 of interest on the example loan versus the 5-year term, and the loan is gone two years sooner.</p>
<p>Example: Borrow $15,000 at 9% APR over 5 years and the monthly payment is $311.38, with $3,682.52 of total interest and $18,682.52 paid overall.</p>''',
 'test': [
   {'inp': {'loanAmount': 15000, 'apr': 9, 'termYears': 5},
    'expect': [['Monthly Payment', '$311.38'], ['Total Interest', '$3,682.52'], ['Total Paid', '$18,682.52']]},
   {'inp': {'loanAmount': 8000, 'apr': 12, 'termYears': 3},
    'expect': [['Monthly Payment', '$265.71'], ['Total Interest', '$1,565.72'], ['Total Paid', '$9,565.72']]},
 ],
}

CATKEY = 'real-estate'
