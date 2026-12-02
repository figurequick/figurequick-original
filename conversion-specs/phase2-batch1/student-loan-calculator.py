SPEC = {
 'slug': 'student-loan-calculator',
 'title': 'Student Loan Calculator',
 'desc': 'Work out the monthly payment, total interest, and total cost of a student loan from the amount borrowed, rate, and term.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Work out a student loan payment, total interest, and total cost.',
 'fields': [
   {'id': 'loanAmount', 'label': 'Loan Amount ($)', 'value': '30000'},
   {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '6.5'},
   {'id': 'termYears', 'label': 'Loan Term (years)', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var r = inp.rate/100/12, n = inp.termYears*12;
  var pay = r>0 ? inp.loanAmount*r/(1-Math.pow(1+r, -n)) : inp.loanAmount/n;
  var total = pay*n;
  return [['Monthly Payment', money(pay)],
          ['Total Interest', money(total-inp.loanAmount)],
          ['Total Paid', money(total)]];
}''',
 'how': '''<p>A student loan payment is PMT = Loan × r / (1 − (1 + r)^−n), where r is the monthly rate (annual rate divided by 12) and n is the number of monthly payments. The payment is the same every month: early payments are mostly interest, and as the balance falls, more of each payment goes to principal.</p>
<p>Total Paid is the payment times the number of months, and Total Interest is that total minus the amount borrowed. A $30,000 loan at 6.5% over 10 years costs about $10,800 in interest — more than a third of the amount borrowed on top.</p>
<p>The term is the biggest lever on total cost. The same loan over 20 years instead of 10 drops the payment by about $120 a month but adds roughly $12,000 of interest, so a shorter term is worth it whenever the payment fits your budget after graduation.</p>
<p>Example: Borrow $30,000 at 6.5% over 10 years and the monthly payment is $340.64, with $10,877.27 of total interest and $40,877.27 paid overall.</p>''',
 'test': [
   {'inp': {'loanAmount': 30000, 'rate': 6.5, 'termYears': 10},
    'expect': [['Monthly Payment', '$340.64'], ['Total Interest', '$10,877.27'], ['Total Paid', '$40,877.27']]},
   {'inp': {'loanAmount': 15000, 'rate': 5, 'termYears': 7},
    'expect': [['Monthly Payment', '$212.01'], ['Total Interest', '$2,808.73'], ['Total Paid', '$17,808.73']]},
 ],
}

CATKEY = 'real-estate'
