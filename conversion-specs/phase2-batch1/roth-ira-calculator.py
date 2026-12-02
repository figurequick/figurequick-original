SPEC = {
 'slug': 'roth-ira-calculator',
 'title': 'Roth IRA Calculator',
 'seo_title': 'Roth IRA Calculator',
 'desc': 'Project your Roth IRA balance at retirement from your current savings, yearly contributions, and expected return — growth comes out tax-free.',
 'catname': 'Personal Finance & Retirement Calculators',
 'catpage': 'retirement-calculators.html',
 'niche': 'Personal Finance & Retirement',
 'blurb': 'Project your Roth IRA balance at retirement — contributions and growth come out tax-free.',
 'fields': [
   {'id': 'age', 'label': 'Current Age (yrs)', 'value': '30'},
   {'id': 'retireAge', 'label': 'Target Retirement Age (yrs)', 'value': '65'},
   {'id': 'balance', 'label': 'Current Roth IRA Balance ($)', 'value': '25000'},
   {'id': 'contrib', 'label': 'Annual Contribution ($)', 'value': '7000'},
   {'id': 'retRate', 'label': 'Expected Annual Return (%)', 'value': '8'},
 ],
 'js': r'''
function calc(inp){
  var a = inp.age, r = Math.max(a+1, inp.retireAge), i = inp.balance, c = inp.contrib, s = inp.retRate;
  var n = r - a, u = s/100;
  var x = i*Math.pow(1+u, n);
  var g = u>0 ? c*((Math.pow(1+u, n)-1)/u) : c*n;
  var k = x + g;
  var p = c*n;
  var e = k - i - p;
  return [['Roth IRA Balance at Age ' + r, money(k)],
          ['Your Total Contributions', money(p)],
          ['Tax-Free Investment Growth', money(e)],
          ['Monthly Contribution', money(c/12) + '/mo']];
}
''',
 'how': '''<p>A Roth IRA grows the same way as any investment account: your current balance compounds and each yearly contribution compounds after it is deposited. The future value is FV = Balance × (1 + r)^n + Contribution × [((1 + r)^n − 1) / r], where r is the annual return and n is the number of years until retirement. Contributions are assumed to be made at the end of each year.</p>
<p>The difference from a traditional IRA is tax timing. Roth contributions are made with after-tax dollars, so the money — contributions and all the growth — comes out tax-free in retirement. That makes the tax-free growth line the most important number on the page: on a $7,000 yearly contribution started at 30, growth is worth over $1.3 million by 65, and none of it is taxed on withdrawal.</p>
<p>Starting early matters more than contributing more later. The same $7,000 a year started at 30 instead of 40 is worth roughly $595,000 more at 65, because the extra decade compounds every contribution several times over. Try lowering the return by one point to see how much of the final balance depends on the return assumption.</p>
<p>Example: Starting at age 30 with a $25,000 balance, contributing $7,000 a year ($583.33 a month) at an 8% return, the Roth IRA reaches $1,575,851.23 by age 65 — $245,000.00 of contributions plus $1,305,851.23 of tax-free growth.</p>''',
 'test': [
   {'inp': {'age': 30, 'retireAge': 65, 'balance': 25000, 'contrib': 7000, 'retRate': 8},
    'expect': [['Roth IRA Balance at Age 65', '$1,575,851.23'], ['Your Total Contributions', '$245,000.00'],
               ['Tax-Free Investment Growth', '$1,305,851.23'], ['Monthly Contribution', '$583.33/mo']]},
   {'inp': {'age': 40, 'retireAge': 67, 'balance': 80000, 'contrib': 6500, 'retRate': 7},
    'expect': [['Roth IRA Balance at Age 67', '$981,254.26'], ['Your Total Contributions', '$175,500.00'],
               ['Tax-Free Investment Growth', '$725,754.26'], ['Monthly Contribution', '$541.67/mo']]},
 ],
}

CATKEY = 'retirement'
