SPEC = {
 'slug': 'ira-calculator',
 'title': 'IRA Calculator',
 'seo_title': 'IRA Calculator — Retirement Savings Growth',
 'desc': 'Project your IRA balance at retirement from your current savings, yearly contributions, and expected return — and see the after-tax value.',
 'catname': 'Personal Finance & Retirement Calculators',
 'catpage': 'retirement-calculators.html',
 'niche': 'Personal Finance & Retirement',
 'blurb': 'Project your IRA balance at retirement and see what it is worth after tax.',
 'fields': [
   {'id': 'age', 'label': 'Current Age (yrs)', 'value': '35'},
   {'id': 'retireAge', 'label': 'Target Retirement Age (yrs)', 'value': '65'},
   {'id': 'balance', 'label': 'Current IRA Balance ($)', 'value': '50000'},
   {'id': 'contrib', 'label': 'Annual Contribution ($)', 'value': '7000'},
   {'id': 'retRate', 'label': 'Expected Annual Return (%)', 'value': '7'},
   {'id': 'taxRate', 'label': 'Tax Rate at Withdrawal (%)', 'value': '22'},
 ],
 'js': r'''
function calc(inp){
  var a = inp.age, r = Math.max(a+1, inp.retireAge), i = inp.balance, c = inp.contrib, s = inp.retRate, t = inp.taxRate;
  var n = r - a, u = s/100;
  var x = i*Math.pow(1+u, n);
  var g = u>0 ? c*((Math.pow(1+u, n)-1)/u) : c*n;
  var k = x + g;
  var p = c*n;
  var e = k - i - p;
  var q = k*t/100;
  return [['IRA Balance at Age ' + r, money(k)],
          ['Your Total Contributions', money(p)],
          ['Investment Growth', money(e)],
          ['Estimated Tax at Withdrawal', money(q)],
          ['After-Tax Value', money(k - q)]];
}
''',
 'how': '''<p>An IRA grows from two sources at once: your current balance compounding and your yearly contributions compounding after each deposit. The future value is FV = Balance × (1 + r)^n + Contribution × [((1 + r)^n − 1) / r], where r is the annual return and n is the number of years until retirement. Contributions are assumed to be made at the end of each year.</p>
<p>Because a traditional IRA is funded with pre-tax dollars, the whole balance is taxed when you take it out. The calculator applies the tax rate you enter to the final balance to show the after-tax value — the number that actually matters for retirement spending. A lower withdrawal tax rate, or years of tax-free growth in a Roth IRA, can change that final figure by tens of thousands of dollars.</p>
<p>The result is very sensitive to the return assumption and to starting early. The same $7,000 a year started at 35 instead of 45 is worth roughly $360,000 more at 65, because the extra decade compounds every contribution several times over. Try raising the contribution by $1,000 a year and watch how much of the extra final balance comes from growth rather than the extra deposits themselves.</p>
<p>Example: Starting at 35 with a $50,000 balance and $7,000 a year at a 7% return, the IRA reaches $1,041,838.26 at 65 — $210,000.00 of contributions plus $781,838.26 of growth — worth $812,633.84 after 22% tax at withdrawal.</p>''',
 'test': [
   {'inp': {'age': 35, 'retireAge': 65, 'balance': 50000, 'contrib': 7000, 'retRate': 7, 'taxRate': 22},
    'expect': [['IRA Balance at Age 65', '$1,041,838.26'], ['Your Total Contributions', '$210,000.00'],
               ['Investment Growth', '$781,838.26'], ['Estimated Tax at Withdrawal', '$229,204.42'],
               ['After-Tax Value', '$812,633.84']]},
   {'inp': {'age': 45, 'retireAge': 65, 'balance': 120000, 'contrib': 8000, 'retRate': 6, 'taxRate': 24},
    'expect': [['IRA Balance at Age 65', '$679,140.99'], ['Your Total Contributions', '$160,000.00'],
               ['Investment Growth', '$399,140.99'], ['Estimated Tax at Withdrawal', '$162,993.84'],
               ['After-Tax Value', '$516,147.15']]},
 ],
}

CATKEY = 'retirement'
