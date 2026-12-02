SPEC = {
 'slug': 'credit-card-payoff-calculator',
 'title': 'Credit Card Payoff Calculator',
 'desc': 'Pick a payoff date for a credit card balance and find the fixed monthly payment that clears it, plus the interest cost.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Pick a payoff date — find the monthly payment that clears the card.',
 'fields': [
   {'id': 'balance', 'label': 'Card Balance ($)', 'value': '5000'},
   {'id': 'apr', 'label': 'Annual Percentage Rate (%)', 'value': '18'},
   {'id': 'months', 'label': 'Payoff Time (months)', 'value': '36'},
 ],
 'js': r'''function calc(inp){
  var B = inp.balance, r = inp.apr/100/12, n = inp.months;
  var pay = r>0 ? B*r/(1-Math.pow(1+r, -n)) : B/n;
  var total = pay*n;
  return [['Monthly Payment', money(pay)],
          ['Total Interest', money(total-B)],
          ['Total Paid', money(total)]];
}''',
 'how': '''<p>To clear a balance by a chosen date, the monthly payment is PMT = Balance × r / (1 − (1 + r)^−n), where r is the monthly rate (APR divided by 12) and n is the number of months. The payment stays the same every month; early on most of it is interest, and as the balance falls more of it goes to principal.</p>
<p>Total Paid is the payment times the number of months, and Total Interest is that total minus the starting balance. A shorter payoff time means a bigger monthly payment but less total interest, because the balance is charged interest for fewer months.</p>
<p>Try a few payoff times before committing: stretching a $5,000 balance at 18% from 24 months to 36 months drops the payment by about $50 a month but adds roughly $500 of interest. Pick the shortest payoff time whose payment still fits your budget.</p>
<p>Example: To clear a $5,000 balance at 18% APR in 36 months takes a fixed payment of $180.76 a month, costing $1,507.43 in interest for $6,507.43 paid in total.</p>
<p>Learn more in our guide: <a href="./debt-snowball-vs-avalanche.html">Debt Snowball vs Avalanche</a>.</p>''',
 'test': [
   {'inp': {'balance': 5000, 'apr': 18, 'months': 36},
    'expect': [['Monthly Payment', '$180.76'], ['Total Interest', '$1,507.43'], ['Total Paid', '$6,507.43']]},
   {'inp': {'balance': 10000, 'apr': 15, 'months': 24},
    'expect': [['Monthly Payment', '$484.87'], ['Total Interest', '$1,636.80'], ['Total Paid', '$11,636.80']]},
 ],
}

CATKEY = 'real-estate'
