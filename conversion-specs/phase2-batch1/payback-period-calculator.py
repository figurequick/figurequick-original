SPEC = {
 'slug': 'payback-period-calculator',
 'title': 'Payback Period Calculator',
 'seo_title': 'Payback Period Calculator',
 'desc': 'Work out how long it takes an investment to pay for itself from the initial investment and the annual cash flow it produces.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Work out how long an investment takes to pay for itself from the initial cost and its annual cash flow.',
 'fields': [
   {'id': 'initialInvestment', 'label': 'Initial Investment ($)', 'value': '50000'},
   {'id': 'annualCashFlow', 'label': 'Annual Cash Flow ($)', 'value': '12500'},
 ],
 'js': r'''
function calc(inp){
  var init = inp.initialInvestment, cf = inp.annualCashFlow;
  var yrs = cf>0 ? init/cf : 0;
  var mos = yrs*12;
  var ten = cf*10;
  return [['Payback Period', num(yrs) + ' years'],
          ['Payback Period (Months)', num(mos) + ' months'],
          ['Cash Flow Over 10 Years', money(ten)]];
}
''',
 'how': '''<p>The payback period is the time it takes for an investment to earn back what it cost: Payback Period = Initial Investment / Annual Cash Flow. A $50,000 investment producing $12,500 a year pays for itself in exactly 4 years, or 48 months.</p>
<p>Shorter is generally better, because the money is at risk for less time and is free sooner to be put to work elsewhere. But payback alone is a rough screen, not a full verdict: it treats a dollar in year 1 the same as a dollar in year 10, so it ignores the time value of money, and it says nothing about what the investment earns after the payback point.</p>
<p>Use it to compare options side by side and to sanity-check a project — if the payback period is longer than the useful life of the equipment or the holding period you have in mind, the numbers need a second look before you commit.</p>
<p>Example: A $50,000 investment that returns $12,500 a year pays for itself in 4.00 years (48.00 months), and over 10 years it returns $125,000.00 in cash flow.</p>''',
 'test': [
   {'inp': {'initialInvestment': 50000, 'annualCashFlow': 12500},
    'expect': [['Payback Period', '4.00 years'], ['Payback Period (Months)', '48.00 months'],
               ['Cash Flow Over 10 Years', '$125,000.00']]},
   {'inp': {'initialInvestment': 30000, 'annualCashFlow': 8000},
    'expect': [['Payback Period', '3.75 years'], ['Payback Period (Months)', '45.00 months'],
               ['Cash Flow Over 10 Years', '$80,000.00']]},
 ],
}

CATKEY = 'investing'
