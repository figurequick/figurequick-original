SPEC = {
 'slug': 'credit-card-calculator',
 'title': 'Credit Card Calculator',
 'desc': 'See how long a credit card balance takes to pay off at a fixed monthly payment, and how much interest it costs.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'See how long a card balance takes to clear — and what the interest costs.',
 'fields': [
   {'id': 'balance', 'label': 'Card Balance ($)', 'value': '5000'},
   {'id': 'apr', 'label': 'Annual Percentage Rate (%)', 'value': '18'},
   {'id': 'payment', 'label': 'Monthly Payment ($)', 'value': '200'},
 ],
 'js': r'''function calc(inp){
  var bal = inp.balance, r = inp.apr/100/12, pay = inp.payment, months = 0, interest = 0;
  while(bal > 0 && months < 1200){
    var i = bal*r;
    interest += i;
    var p = Math.min(pay, bal+i);
    bal = bal + i - p;
    months++;
  }
  return [['Months to Pay Off', num0(months)],
          ['Total Interest', money(interest)],
          ['Total Paid', money(inp.balance + interest)]];
}''',
 'how': '''<p>A card balance is paid off month by month: each month interest is added at the monthly rate (APR divided by 12), then your payment comes off. The calculator repeats that until the balance hits zero, counting the months and adding up the interest. The last payment is usually smaller than the rest, because only the remaining balance plus one month of interest is left.</p>
<p>Total Paid is the starting balance plus all the interest charged along the way. The interest share is what makes slow payoff expensive: a $5,000 balance at 18% paid at $200 a month takes about 32 months and costs roughly $1,300 in interest.</p>
<p>Paying more than the planned amount each month cuts both the time and the interest, because a bigger payment shrinks the balance that next month's interest is charged on. Even an extra $50 a month on the example above clears the card about 7 months sooner.</p>
<p>Example: A $2,500 balance at 24% APR paid at $100 a month takes 36 months to clear, costing $1,000.28 in interest for $3,500.28 paid in total.</p>''',
 'test': [
   {'inp': {'balance': 5000, 'apr': 18, 'payment': 200},
    'expect': [['Months to Pay Off', '32'], ['Total Interest', '$1,313.96'], ['Total Paid', '$6,313.96']]},
   {'inp': {'balance': 2500, 'apr': 24, 'payment': 100},
    'expect': [['Months to Pay Off', '36'], ['Total Interest', '$1,000.28'], ['Total Paid', '$3,500.28']]},
 ],
}

CATKEY = 'real-estate'
