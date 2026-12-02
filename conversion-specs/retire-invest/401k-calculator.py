SPEC = {
 'slug': '401k-calculator',
 'title': '401(k) Calculator',
 'seo_title': '401(k) Retirement Calculator (2026)',
 'desc': "Project your 401(k) nest egg at retirement and see how much free wealth your employer's matching contribution compounds into.",
 'catname': 'Personal Finance & Retirement Calculators',
 'catpage': 'retirement-calculators.html',
 'niche': 'Personal Finance & Retirement',
 'blurb': 'Project your 401(k) nest egg at retirement and see how much free wealth your employer match compounds into.',
 'fields': [
   {'id': 'age', 'label': 'Current Age (yrs)', 'value': '32'},
   {'id': 'retireAge', 'label': 'Target Retirement Age (yrs)', 'value': '65'},
   {'id': 'balance', 'label': 'Current 401(k) Balance ($)', 'value': '65000'},
   {'id': 'salary', 'label': 'Current Annual Salary ($)', 'value': '95000'},
   {'id': 'contribPct', 'label': 'Your Contribution (% of Salary)', 'value': '10'},
   {'id': 'matchPct', 'label': 'Employer Match (% of Salary)', 'value': '4'},
   {'id': 'retRate', 'label': 'Expected Annual Return (%)', 'value': '8.5'},
 ],
 'js': r'''
function calc(inp){
  var a = inp.age, r = Math.max(a+1, inp.retireAge), i = inp.balance, n = inp.salary, c = inp.contribPct, t = inp.matchPct, s = inp.retRate;
  var l = r - a, o = l*12, u = s/100/12;
  var d = n*(c/100)/12, b = n*(t/100)/12, p = d + b;
  var x = i*Math.pow(1+u, o);
  var g = u>0 ? d*((Math.pow(1+u, o)-1)/u) : d*o;
  var v = u>0 ? b*((Math.pow(1+u, o)-1)/u) : b*o;
  var k = x + g + v;
  return [['401(k) Balance at Age ' + r, money(k)],
          ['Value of Free Employer Match', money(v)],
          ['Safe 4% Retirement Paycheck', money(k*.04/12) + '/mo'],
          ['Total Monthly Contribution', money(p) + '/mo'],
          ['401(k) wealth sources', {table: {headers: ['401(k) Wealth Source', 'Total Dollars Contributed', 'Final Value at Age ' + r, '% of Final Nest Egg'], rows: [
            ['Starting Balance (' + money(i) + ')', money(i), money(x), (k>0?(x/k*100).toFixed(1):0) + '%'],
            ['Your Contributions (' + c + '%)', money(d*o), money(g), (k>0?(g/k*100).toFixed(1):0) + '%'],
            ['Free Employer Match (' + t + '%)', money(b*o), money(v), (k>0?(v/k*100).toFixed(1):0) + '%'],
            ['Total Retirement Nest Egg', money(i+p*o), money(k), '100.0%']]}}]];
}
''',
 'how': '''<p>A 401(k) grows from three sources at once: your current balance compounding, your own contributions, and your employer's match. The future value is FV = Balance × (1 + r)^n + (Your Monthly + Employer Match) × [((1 + r)^n − 1) / r], where r is the monthly return and n is the number of months until retirement. Both contributions are monthly amounts taken as a percentage of your salary.</p>
<p>The employer match is the highest-return money in the whole plan — a 4% match on a $95,000 salary is $3,800 a year of free money, and over 33 years at 8.5% it compounds into roughly $687,000. That is why the standard advice is to contribute at least enough to capture the full match before saving anywhere else.</p>
<p>The 4% retirement paycheck divides the final balance by 25 and spreads it monthly: a $3.47 million nest egg supports about $11,559 a month before taxes. The result is sensitive to the return assumption and to starting early — the same contributions started at 28 instead of 32 are worth roughly $640,000 more at 65, because the extra years compound every dollar several times over.</p><p>Your contribution is a percentage of salary, so it grows automatically as your pay rises, which quietly raises your savings every year. One detail to check is vesting: some employers only let you keep the full match after you have worked there a set number of years, so a job change can cost you part of it. Contributions also come out before tax, which lowers your taxable income in the year you make them.</p><p>Worked example: at age 30 with a $20,000 balance, an $80,000 salary, an 8% contribution and a 3% employer match at a 7% return, you put in $533.33 a month and your employer adds $200.00, for $733.33 a month total. By age 65 the balance is <b>$1,550,896.41</b>, the match alone has grown to <b>$360,210.92</b>, and the 4% paycheck is <b>$5,169.65</b> a month.</p><p>Learn more in our guide: <a href="./401k-contribution-limits-2026.html">401(k) Contribution Limits 2026</a>.</p>''',
 'test': [
   {'inp': {'age': 32, 'retireAge': 65, 'balance': 65000, 'salary': 95000, 'contribPct': 10, 'matchPct': 4, 'retRate': 8.5},
    'expect': [['401(k) Balance at Age 65', '$3,467,777.37'], ['Value of Free Employer Match', '$686,882.02'],
               ['Safe 4% Retirement Paycheck', '$11,559.26/mo'], ['Total Monthly Contribution', '$1,108.33/mo']]},
   {'inp': {'age': 45, 'retireAge': 62, 'balance': 300000, 'salary': 140000, 'contribPct': 15, 'matchPct': 6, 'retRate': 7},
    'expect': [['401(k) Balance at Age 62', '$1,938,529.99'], ['Value of Free Employer Match', '$273,088.33'],
               ['Safe 4% Retirement Paycheck', '$6,461.77/mo'], ['Total Monthly Contribution', '$2,450.00/mo']]},
 ],
}

CATKEY = 'retirement'
