SPEC = {
 'slug': 'apr-calculator',
 'title': 'APR Calculator',
 'seo_title': 'APR Calculator — Annual Percentage Rate',
 'desc': 'Find the true annual percentage rate of a loan from the amount borrowed, the monthly payment, and the term.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Find the true APR of a loan from the amount, payment, and term.',
 'fields': [
   {'id': 'loanAmount', 'label': 'Loan Amount ($)', 'value': '20000'},
   {'id': 'monthlyPayment', 'label': 'Monthly Payment ($)', 'value': '400'},
   {'id': 'termMonths', 'label': 'Loan Term (months)', 'value': '60'},
 ],
 'js': r'''function calc(inp){
  var P = inp.loanAmount, M = inp.monthlyPayment, n = inp.termMonths;
  function pay(r){ return r>0 ? P*r/(1-Math.pow(1+r, -n)) : P/n; }
  var lo = 0, hi = 0.5, mid = 0;
  for(var i=0;i<200;i++){ mid = (lo+hi)/2; if(pay(mid) < M) lo = mid; else hi = mid; }
  var total = M*n;
  return [['Annual Percentage Rate (APR)', pct(mid*12*100)],
          ['Total Paid', money(total)],
          ['Total Interest', money(total-P)]];
}''',
 'how': '''<p>APR is the single yearly rate that explains a loan: it is the monthly rate r that makes the level payment formula PMT = P × r / (1 − (1 + r)^−n) equal your actual monthly payment, multiplied by 12. Because the rate cannot be rearranged out of that formula, the calculator finds it by narrowing in on it — trying rates until the payment matches.</p>
<p>Total Paid is the monthly payment times the number of months, and Total Interest is that total minus the amount borrowed. Two loans with the same monthly payment can have very different APRs if their terms differ, which is why APR is the fair way to compare them.</p>
<p>A practical tip: compare APR, not just the advertised rate, when shopping for a loan. Fees rolled into the loan raise the payment without raising the amount you actually receive, and the APR captures that — a loan with a low rate but heavy fees can cost more than a loan with a slightly higher rate and no fees.</p>
<p>Example: Borrowing $20,000 and paying $400 a month for 60 months works out to a 7.42% APR, with $24,000.00 paid in total and $4,000.00 of interest.</p>''',
 'test': [
   {'inp': {'loanAmount': 20000, 'monthlyPayment': 400, 'termMonths': 60},
    'expect': [['Annual Percentage Rate (APR)', '7.42%'], ['Total Paid', '$24,000.00'], ['Total Interest', '$4,000.00']]},
   {'inp': {'loanAmount': 10000, 'monthlyPayment': 300, 'termMonths': 36},
    'expect': [['Annual Percentage Rate (APR)', '5.06%'], ['Total Paid', '$10,800.00'], ['Total Interest', '$800.00']]},
 ],
}

CATKEY = 'real-estate'
