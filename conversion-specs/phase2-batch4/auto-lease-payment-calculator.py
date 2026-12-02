SPEC = {
 'slug': 'auto-lease-payment-calculator',
 'title': 'Auto Lease Payment Calculator',
 'seo_title': 'Auto Lease Payment Calculator',
 'desc': 'Work out your monthly auto lease payment from the capitalized cost, residual value, money factor, and term — split into depreciation and finance fees.',
 'catname': 'Auto Loan & Lease Calculators',
 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Work out your monthly lease payment and see the depreciation and finance fees behind it.',
 'fields': [
   {'id': 'capCost', 'label': 'Capitalized Cost ($)', 'value': '30000'},
   {'id': 'residual', 'label': 'Residual Value ($)', 'value': '18000'},
   {'id': 'moneyFactor', 'label': 'Money Factor', 'value': '0.0025', 'step': '0.0001'},
   {'id': 'termMonths', 'label': 'Lease Term (months)', 'value': '36'},
 ],
 'js': r'''function calc(inp){
  var C = Number(inp.capCost), R = Number(inp.residual), M = Number(inp.moneyFactor), T = Number(inp.termMonths);
  if(!(C > 0) || !(R >= 0) || !(M >= 0) || !(T > 0)){ return [['Result', 'Please enter a positive capitalized cost and term, and a residual value and money factor of zero or more.']]; }
  var dep = (C - R) / T;
  var fin = (C + R) * M;
  var monthly = dep + fin;
  return [['Monthly Lease Payment', money(monthly) + '/mo'],
          ['Depreciation Fee', money(dep) + '/mo'],
          ['Finance Fee', money(fin) + '/mo']];
}''',
 'how': '''<p>A lease payment has two parts. The depreciation fee covers the value the car loses while you drive it: (capitalized cost − residual value) / term in months. The finance fee is the cost of borrowing that value: (capitalized cost + residual value) × money factor. Add the two together and you have the monthly lease payment, before any taxes or fees your dealer adds.</p>
<p>The money factor is the lease version of an interest rate, and you enter it yourself — the default of 0.0025 is only a starting point, so replace it with the figure on your lease quote. The capitalized cost is the price you are leasing against after any down payment or trade-in credit, and the residual value is what the leasing company expects the car to be worth when the lease ends.</p>
<p>A higher residual value lowers the depreciation fee, which is why cars that hold their value tend to lease more cheaply. A shorter term raises the monthly payment because the same loss of value is spread over fewer months, while a longer term spreads it thinner but usually comes with a lower residual value. Compare quotes by checking all three inputs, not just the monthly figure.</p>
<p>Example: Leasing a car with a $30,000 capitalized cost and an $18,000 residual value over 36 months at a 0.0025 money factor gives a $333.33 monthly depreciation fee plus a $120.00 finance fee, for a total lease payment of $453.33 per month.</p>''',
 'test': [
   {'inp': {'capCost': 30000, 'residual': 18000, 'moneyFactor': 0.0025, 'termMonths': 36},
    'expect': [['Monthly Lease Payment', '$453.33/mo'], ['Depreciation Fee', '$333.33/mo'], ['Finance Fee', '$120.00/mo']]},
   {'inp': {'capCost': 25000, 'residual': 15000, 'moneyFactor': 0.002, 'termMonths': 24},
    'expect': [['Monthly Lease Payment', '$496.67/mo'], ['Depreciation Fee', '$416.67/mo'], ['Finance Fee', '$80.00/mo']]},
   {'inp': {'capCost': 40000, 'residual': 22000, 'moneyFactor': 0.003, 'termMonths': 48},
    'expect': [['Monthly Lease Payment', '$561.00/mo'], ['Depreciation Fee', '$375.00/mo'], ['Finance Fee', '$186.00/mo']]},
 ],
}

CATKEY = 'auto'
