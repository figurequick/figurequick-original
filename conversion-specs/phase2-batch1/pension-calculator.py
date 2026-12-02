SPEC = {
 'slug': 'pension-calculator',
 'title': 'Pension Calculator',
 'seo_title': 'Pension Calculator',
 'desc': 'Work out your yearly and monthly pension from your years of service, final salary, and benefit multiplier — plus the lifetime payout.',
 'catname': 'Personal Finance & Retirement Calculators',
 'catpage': 'retirement-calculators.html',
 'niche': 'Personal Finance & Retirement',
 'blurb': 'Work out your yearly and monthly pension from your years of service and final salary.',
 'fields': [
   {'id': 'years', 'label': 'Years of Service (yrs)', 'value': '30'},
   {'id': 'salary', 'label': 'Final Average Salary ($)', 'value': '80000'},
   {'id': 'mult', 'label': 'Benefit Multiplier (% per Year)', 'value': '2'},
   {'id': 'retireAge', 'label': 'Retirement Age (yrs)', 'value': '65'},
   {'id': 'lifeExp', 'label': 'Life Expectancy (yrs)', 'value': '85'},
 ],
 'js': r'''
function calc(inp){
  var y = inp.years, s = inp.salary, m = inp.mult, r = inp.retireAge, l = inp.lifeExp;
  var a = y*(m/100)*s;
  var o = a/12;
  var e = s>0 ? a/s*100 : 0;
  var t = a*Math.max(0, l - r);
  return [['Annual Pension', money(a)],
          ['Monthly Pension', money(o)],
          ['Pension Replacement Rate', pct(e, 1)],
          ['Estimated Lifetime Pension Payout', money(t)]];
}
''',
 'how': '''<p>Most traditional pensions use one simple formula: Annual Pension = Years of Service × Benefit Multiplier × Final Average Salary. With 30 years of service, a 2% multiplier, and an $80,000 final salary, that works out to 30 × 2% × $80,000 = $48,000 a year, or $4,000 a month.</p>
<p>The replacement rate tells you how much of your working income the pension replaces — the annual pension divided by your final salary. A 60% replacement rate means the pension covers about three-fifths of your final pay, so most retirees still need savings, Social Security, or part-time income to cover the rest.</p>
<p>The lifetime payout multiplies the annual pension by the years you expect to collect it, from your retirement age to your life expectancy. Every extra year of service raises the pension twice over: it adds another year to the multiplier and it usually raises the final salary the formula is based on. Check your own plan documents for your exact multiplier, since plans differ.</p>
<p>Example: With 30 years of service, a 2% benefit multiplier, and an $80,000 final average salary, the annual pension is $48,000.00 ($4,000.00 a month) — a 60.0% replacement rate, or $960,000.00 over 20 years of retirement from age 65 to 85.</p>''',
 'test': [
   {'inp': {'years': 30, 'salary': 80000, 'mult': 2, 'retireAge': 65, 'lifeExp': 85},
    'expect': [['Annual Pension', '$48,000.00'], ['Monthly Pension', '$4,000.00'],
               ['Pension Replacement Rate', '60.0%'], ['Estimated Lifetime Pension Payout', '$960,000.00']]},
   {'inp': {'years': 25, 'salary': 95000, 'mult': 1.8, 'retireAge': 62, 'lifeExp': 84},
    'expect': [['Annual Pension', '$42,750.00'], ['Monthly Pension', '$3,562.50'],
               ['Pension Replacement Rate', '45.0%'], ['Estimated Lifetime Pension Payout', '$940,500.00']]},
 ],
}

CATKEY = 'retirement'
