SPEC = {
 'slug': 'bah-calculator', 'title': 'BAH Calculator',
 'seo_title': 'BAH Calculator - Basic Allowance for Housing (2026)',
 'desc': 'Free BAH calculator: turn your monthly Basic Allowance for Housing rate into annual totals — with and without dependents — for US military members.',
 'catname': 'Other Calculators', 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Turn your monthly BAH rate into annual totals — with and without dependents.',
 'fields': [{'id': 'withDep', 'label': 'Monthly BAH with dependents ($)', 'value': '2000'}, {'id': 'withoutDep', 'label': 'Monthly BAH without dependents ($)', 'value': '1600'}, {'id': 'months', 'label': 'Months', 'value': '12'}],
 'js': r'''
function calc(inp){
  var wd = parseFloat(inp.withDep), wo = parseFloat(inp.withoutDep), m = parseFloat(inp.months);
  return [['Monthly BAH (with dependents)', money(wd)],
          ['Annual BAH (with dependents)', money(wd * m)],
          ['Annual BAH (without dependents)', money(wo * m)],
          ['Extra per year with dependents', money((wd - wo) * m)],
          ['Extra per month with dependents', money(wd - wo)]];
}
''',
 'how': '''<p>Basic Allowance for Housing (BAH) is the monthly, tax-free allowance the US Department of Defense pays service members who do not live in government housing, to cover rent and utilities off base. The rate is set by three things: where you are stationed (your Military Housing Area), your pay grade, and whether you have dependents — and it is different for every combination, which is why there is no single BAH number to look up in a table here.</p>
<p>To use this calculator, look up your official rate first: the Department of Defense publishes the rates each year (they take effect on 1 January) and the official BAH calculator at the Defense Travel Management Office takes your duty station, pay grade, and dependency status and returns your exact monthly rate. Enter that monthly rate with dependents and without dependents here, and the calculator turns them into annual totals and shows the difference the dependents make.</p>
<p>BAH is not taxed, so the full amount reaches your pay. Rates are recalculated every year from local rental costs, so a move to a new duty station usually means a new rate — and if your dependency status changes, your rate changes with it. BAH stops when you move into government quarters, and it is paid alongside your basic pay, not instead of it.</p><p>Worked example: a monthly BAH of $2,000 with dependents and $1,600 without, over 12 months, is <b>$24,000.00</b> a year with dependents and <b>$19,200.00</b> without — dependents are worth an extra <b>$4,800.00</b> a year, or <b>$400.00</b> a month.</p>''',
 'test': [{'inp': {'withDep': 2000, 'withoutDep': 1600, 'months': 12},
           'expect': [['Monthly BAH (with dependents)', '$2,000.00'], ['Annual BAH (with dependents)', '$24,000.00'], ['Annual BAH (without dependents)', '$19,200.00'], ['Extra per year with dependents', '$4,800.00'], ['Extra per month with dependents', '$400.00']]},
          {'inp': {'withDep': 2500, 'withoutDep': 2000, 'months': 6},
           'expect': [['Monthly BAH (with dependents)', '$2,500.00'], ['Annual BAH (with dependents)', '$15,000.00'], ['Annual BAH (without dependents)', '$12,000.00'], ['Extra per year with dependents', '$3,000.00'], ['Extra per month with dependents', '$500.00']]}],
}

CATKEY = 'real-estate'
