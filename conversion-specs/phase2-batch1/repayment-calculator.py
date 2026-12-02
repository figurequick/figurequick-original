SPEC = {
 'slug': 'repayment-calculator',
 'title': 'Loan Repayment Calculator',
 'desc': 'See how long a loan takes to repay at a fixed monthly payment, and how much interest the loan costs in total.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'See how long a loan takes to repay at a fixed monthly payment.',
 'fields': [
   {'id': 'loanAmount', 'label': 'Loan Amount ($)', 'value': '10000'},
   {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '8'},
   {'id': 'payment', 'label': 'Monthly Payment ($)', 'value': '250'},
 ],
 'js': r'''function calc(inp){
  var bal = inp.loanAmount, r = inp.rate/100/12, pay = inp.payment, months = 0, interest = 0;
  while(bal > 0 && months < 1200){
    var i = bal*r;
    interest += i;
    var p = Math.min(pay, bal+i);
    bal = bal + i - p;
    months++;
  }
  return [['Months to Repay', num0(months)],
          ['Total Interest', money(interest)],
          ['Total Paid', money(inp.loanAmount + interest)]];
}''',
 'how': '''<p>Repaying a loan works month by month: interest is added at the monthly rate (annual rate divided by 12), then your payment comes off the balance. The calculator repeats that until the balance reaches zero, counting the months and adding up the interest. The final payment is usually smaller than the rest, covering only what is left plus one month of interest.</p>
<p>Total Paid is the loan amount plus all the interest charged along the way. The payment has to be bigger than the first month of interest, or the balance never falls — on a $10,000 loan at 8%, the first month of interest is about $67, so any payment above that starts paying the loan down.</p>
<p>Raising the payment is the fastest way to cut the cost. Paying $300 instead of $250 a month on the example loan clears it about 9 months sooner and saves roughly $400 of interest, because a smaller balance is charged less interest every month after.</p>
<p>Example: A $10,000 loan at 8% repaid at $250 a month takes 47 months to clear, with $1,669.72 of total interest and $11,669.72 paid overall.</p>''',
 'test': [
   {'inp': {'loanAmount': 10000, 'rate': 8, 'payment': 250},
    'expect': [['Months to Repay', '47'], ['Total Interest', '$1,669.72'], ['Total Paid', '$11,669.72']]},
   {'inp': {'loanAmount': 5000, 'rate': 12, 'payment': 150},
    'expect': [['Months to Repay', '41'], ['Total Interest', '$1,112.48'], ['Total Paid', '$6,112.48']]},
 ],
}

CATKEY = 'real-estate'
