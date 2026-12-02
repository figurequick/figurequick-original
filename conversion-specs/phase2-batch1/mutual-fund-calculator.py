SPEC = {
 'slug': 'mutual-fund-calculator',
 'title': 'Mutual Fund Calculator',
 'seo_title': 'Mutual Fund Calculator',
 'desc': 'Project how a mutual fund investment grows from an initial investment and monthly contributions, with the annual return reduced by the expense ratio.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Project how a mutual fund grows from an initial investment and monthly contributions, after the expense ratio.',
 'fields': [
   {'id': 'initialInvestment', 'label': 'Initial Investment ($)', 'value': '5000'},
   {'id': 'monthlyContribution', 'label': 'Monthly Contribution ($)', 'value': '200'},
   {'id': 'annualReturn', 'label': 'Expected Annual Return (%)', 'value': '8'},
   {'id': 'expenseRatio', 'label': 'Expense Ratio (%)', 'value': '0.5'},
   {'id': 'years', 'label': 'Investment Period (yrs)', 'value': '20'},
 ],
 'js': r'''
function calc(inp){
  var init = inp.initialInvestment, mo = inp.monthlyContribution, yrs = inp.years;
  var r = (inp.annualReturn - inp.expenseRatio)/100/12, n = yrs*12;
  var fv = 0;
  if (r>0) { fv = init*Math.pow(1+r, n) + mo*((Math.pow(1+r, n)-1)/r); }
  else { fv = init + mo*n; }
  var contrib = init + mo*n;
  var growth = fv - contrib;
  return [['Final Value', money(fv)],
          ['Total Contributions', money(contrib)],
          ['Investment Growth', money(growth)]];
}
''',
 'how': '''<p>A mutual fund balance grows from two streams at once: the initial investment compounding month by month, and each monthly contribution compounding from the month it goes in. The future value is FV = Initial × (1 + r)^n + Monthly × [((1 + r)^n − 1) / r], where r is the monthly return and n is the number of months.</p>
<p>The return used here is the annual return minus the expense ratio, because the fund takes its fee out of the return every year. A fund returning 8% with a 0.5% expense ratio grows at an effective 7.5% a year — a small-looking fee that still costs thousands over twenty years, which is why the expense ratio deserves its own line in the comparison.</p>
<p>Total contributions add the initial investment to every monthly payment, and investment growth is the final value minus that total — the part of the ending balance that came from compounding rather than from money paid in. The figures are projections from the return you enter, not a promise of what the fund will earn.</p>
<p>Example: Invest $5,000 at the start, add $200 a month, and earn 8% a year with a 0.5% expense ratio for 20 years — the fund grows to $133,050.23 from $53,000.00 of contributions, a gain of $80,050.23.</p>''',
 'test': [
   {'inp': {'initialInvestment': 5000, 'monthlyContribution': 200, 'annualReturn': 8, 'expenseRatio': 0.5, 'years': 20},
    'expect': [['Final Value', '$133,050.23'], ['Total Contributions', '$53,000.00'],
               ['Investment Growth', '$80,050.23']]},
   {'inp': {'initialInvestment': 10000, 'monthlyContribution': 500, 'annualReturn': 7, 'expenseRatio': 1, 'years': 10},
    'expect': [['Final Value', '$100,133.64'], ['Total Contributions', '$70,000.00'],
               ['Investment Growth', '$30,133.64']]},
 ],
}

CATKEY = 'investing'
