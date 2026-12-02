SPEC = {
 'slug': 'cash-back-or-low-interest-calculator',
 'title': 'Cash-Back or Low-Interest Calculator',
 'seo_title': 'Cash-Back or Low-Interest Calculator',
 'desc': 'Compare a cash-back rebate at a higher rate against a low-interest offer on the same vehicle price and see which deal costs less overall.',
 'catname': 'Auto Loan & Lease Calculators',
 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Compare a cash-back rebate against a low-interest offer on the same car.',
 'fields': [
   {'id': 'price', 'label': 'Vehicle Price ($)', 'value': '30000'},
   {'id': 'rebate', 'label': 'Cash-Back Rebate ($)', 'value': '2000'},
   {'id': 'highRate', 'label': 'Higher Rate with Rebate (%)', 'value': '6'},
   {'id': 'lowRate', 'label': 'Low Interest Rate (%)', 'value': '0'},
   {'id': 'termYears', 'label': 'Loan Term (years)', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  var P = Number(inp.price), B = Number(inp.rebate), H = Number(inp.highRate), L = Number(inp.lowRate), Y = Number(inp.termYears);
  if(!(P > 0) || !(B >= 0) || !(H >= 0) || !(L >= 0) || !(Y > 0)){ return [['Result', 'Please enter a positive vehicle price and term, and rates and a rebate of zero or more.']]; }
  function amort(principal, annual, years){
    var r = annual / 100 / 12, n = years * 12;
    return r > 0 ? principal * r / (1 - Math.pow(1 + r, -n)) : principal / n;
  }
  var payA = amort(P - B, H, Y), payB = amort(P, L, Y);
  var totA = payA * Y * 12, totB = payB * Y * 12;
  var rebateBetter = totA <= totB;
  return [['Monthly Payment (with Rebate)', money(payA) + '/mo'],
          ['Monthly Payment (Low Rate)', money(payB) + '/mo'],
          ['Total Paid (with Rebate)', money(totA)],
          ['Total Paid (Low Rate)', money(totB)],
          ['Better Deal', rebateBetter ? 'Cash-back rebate' : 'Low interest rate'],
          ['Savings', money(Math.abs(totA - totB))]];
}''',
 'how': '''<p>Dealers often offer a choice: take a cash-back rebate and finance at the regular rate, or skip the rebate and finance at a low promotional rate. This calculator prices both offers on the same car with the amortizing-loan formula — payment = P × r / (1 − (1 + r)^−n) — so you can compare them on total paid, not just the monthly figure.</p>
<p>With the rebate, you borrow the price minus the rebate at the higher rate. With the low rate, you borrow the full price at the low rate. Whichever total paid is smaller is the better deal, and the savings is the difference between the two totals. On a $30,000 car with a $2,000 rebate at 6% versus 0% over 5 years, the low rate wins by about $2,479 — the interest saved beats the rebate.</p>
<p>The winner flips with the numbers. A bigger rebate, a smaller gap between the two rates, or a shorter term all favour the cash-back offer, because there is less time for the higher rate to eat away the rebate. Enter the exact figures from your two quotes — the rates and the rebate printed on the offer sheets — and let the totals decide.</p>
<p>Example: On a $30,000 car over 5 years, a $2,000 rebate at 6% costs $541.32 per month ($32,479.11 in total), while 0% financing with no rebate costs $500.00 per month ($30,000.00 in total) — so the low rate wins by $2,479.11.</p>''',
 'test': [
   {'inp': {'price': 30000, 'rebate': 2000, 'highRate': 6, 'lowRate': 0, 'termYears': 5},
    'expect': [['Monthly Payment (with Rebate)', '$541.32/mo'], ['Monthly Payment (Low Rate)', '$500.00/mo'],
               ['Total Paid (with Rebate)', '$32,479.11'], ['Total Paid (Low Rate)', '$30,000.00'],
               ['Better Deal', 'Low interest rate'], ['Savings', '$2,479.11']]},
   {'inp': {'price': 30000, 'rebate': 5000, 'highRate': 3, 'lowRate': 0, 'termYears': 5},
    'expect': [['Monthly Payment (with Rebate)', '$449.22/mo'], ['Monthly Payment (Low Rate)', '$500.00/mo'],
               ['Total Paid (with Rebate)', '$26,953.04'], ['Total Paid (Low Rate)', '$30,000.00'],
               ['Better Deal', 'Cash-back rebate'], ['Savings', '$3,046.96']]},
   {'inp': {'price': 20000, 'rebate': 1000, 'highRate': 8, 'lowRate': 2.9, 'termYears': 3},
    'expect': [['Monthly Payment (with Rebate)', '$595.39/mo'], ['Monthly Payment (Low Rate)', '$580.74/mo'],
               ['Total Paid (with Rebate)', '$21,434.07'], ['Total Paid (Low Rate)', '$20,906.76'],
               ['Better Deal', 'Low interest rate'], ['Savings', '$527.32']]},
 ],
}

CATKEY = 'auto'
