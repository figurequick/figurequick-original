SPEC = {
 'slug': 'rmd-calculator',
 'title': 'Required Minimum Distribution (RMD) Calculator',
 'seo_title': 'Required Minimum Distribution Calculator',
 'desc': 'Work out your required minimum distribution for the year: divide your prior year-end account balance by your life expectancy factor.',
 'catname': 'Personal Finance & Retirement Calculators',
 'catpage': 'retirement-calculators.html',
 'niche': 'Personal Finance & Retirement',
 'blurb': 'Work out your required minimum distribution from your account balance and life expectancy factor.',
 'fields': [
   {'id': 'balance', 'label': 'Account Balance on Dec 31 Last Year ($)', 'value': '500000'},
   {'id': 'age', 'label': 'Your Age This Year (yrs)', 'value': '73'},
   {'id': 'divisor', 'label': 'Life Expectancy Factor (divisor)', 'value': '27.4', 'step': '0.1'},
 ],
 'js': r'''
function calc(inp){
  var b = inp.balance, d = inp.divisor;
  var r = d>0 ? b/d : 0;
  var m = r/12;
  var a = b - r;
  var p = b>0 ? r/b*100 : 0;
  return [['Required Minimum Distribution', money(r)],
          ['Monthly RMD', money(m)],
          ['Balance After RMD', money(a)],
          ['RMD as % of Balance', pct(p, 2)]];
}
''',
 'how': '''<p>A required minimum distribution is the smallest amount you must withdraw from a retirement account each year once distributions begin. The calculator divides your account balance at the end of the previous year by your life expectancy factor: RMD = Prior Year-End Balance ÷ Life Expectancy Factor. With a $500,000 balance and a 27.4 factor, the distribution is $18,248.18 for the year.</p>
<p>The life expectancy factor comes from the IRS Uniform Lifetime Table, which pairs each age with a divisor — the factor gets smaller as you get older, so the required withdrawal grows as a share of the balance each year. Enter the factor that matches your age this year; if your spouse is your sole beneficiary and is more than ten years younger, a different table applies, so check which table fits your situation.</p>
<p>Because the distribution is based on last year's balance, a strong market year raises next year's withdrawal even if the account has since fallen. The monthly figure is simply the yearly distribution divided by twelve, which helps if you prefer to take it in monthly installments instead of one lump sum.</p>
<p>Example: With a $500,000 balance and a 27.4 life expectancy factor, the required minimum distribution is $18,248.18 for the year ($1,520.68 a month, 3.65% of the balance), leaving $481,751.82 in the account.</p>''',
 'test': [
   {'inp': {'balance': 500000, 'age': 73, 'divisor': 27.4},
    'expect': [['Required Minimum Distribution', '$18,248.18'], ['Monthly RMD', '$1,520.68'],
               ['Balance After RMD', '$481,751.82'], ['RMD as % of Balance', '3.65%']]},
   {'inp': {'balance': 850000, 'age': 74, 'divisor': 26.5},
    'expect': [['Required Minimum Distribution', '$32,075.47'], ['Monthly RMD', '$2,672.96'],
               ['Balance After RMD', '$817,924.53'], ['RMD as % of Balance', '3.77%']]},
 ],
}

CATKEY = 'retirement'
