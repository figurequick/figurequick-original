SPEC = {
 'slug': 'fire-retirement-calculator',
 'title': 'FIRE Retirement Calculator',
 'seo_title': 'FIRE Retirement Calculator (2026)',
 'desc': 'Calculate your exact Financial Independence (FIRE) portfolio target, years until work is optional, and safe monthly withdrawal income.',
 'catname': 'Personal Finance & Retirement Calculators',
 'catpage': 'retirement-calculators.html',
 'niche': 'Personal Finance & Retirement',
 'blurb': 'Work out the exact portfolio that makes work optional — and how many years of saving it takes to get there.',
 'fields': [
   {'id': 'spending', 'label': 'Target Annual Retirement Spending ($)', 'value': '72000'},
   {'id': 'portfolio', 'label': 'Current Invested Portfolio Balance ($)', 'value': '145000'},
   {'id': 'monthly', 'label': 'Monthly Investment Savings ($)', 'value': '2500'},
   {'id': 'retRate', 'label': 'Expected Real Annual Return (After Inflation) (%)', 'value': '7.5'},
   {'id': 'swr', 'label': 'Safe Withdrawal Rate (SWR) (%)', 'value': '4'},
 ],
 'js': r'''
function calc(inp){
  var a = inp.spending, r = inp.portfolio, i = inp.monthly, n = inp.retRate, c = Math.max(1, inp.swr);
  var t = a / (c/100);
  var s = n/100/12, l = r, o = 0;
  while (l < t && o < 720) { l = l*(1+s) + i; o++; }
  var u = o/12, d = t/Math.pow(1+n/100, 20);
  return [['Your Exact FIRE Number', money(t)],
          ['Time to Financial Freedom', u.toFixed(1) + ' Years'],
          ['Safe Monthly Retirement Income', money(a/12) + '/mo'],
          ['20-Yr Coast FIRE Target', money(d)],
          ['FIRE milestones', {table: {headers: ['FIRE Milestone', 'Target Portfolio', 'Safe Annual Spend', 'Safe Monthly Spend'], rows: [
            ['Lean FIRE (75% of Goal)', money(t*.75), money(a*.75), money(a*.75/12)],
            ['Target Full FIRE (100% Goal)', money(t), money(a), money(a/12)],
            ['Chubby / Fat FIRE (150% Goal)', money(t*1.5), money(a*1.5), money(a*1.5/12)]]}}]];
}
''',
 'how': '''<p>Your FIRE number is the portfolio size that can fund your spending forever: FIRE Number = Annual Retirement Spending ÷ Safe Withdrawal Rate. At the classic 4% withdrawal rate that is 25 times your annual spending — spend $72,000 a year and you need $1,800,000. A more cautious 3.5% rate means 28.6 times spending, while a 5% rate needs only 20 times.</p>
<p>The time to reach that number is a month-by-month simulation: your current portfolio grows at the expected real return (after inflation) and each month's savings are added on top, until the balance reaches the target. The Coast FIRE target is the amount that would grow to your full FIRE number on its own in 20 years with no further contributions — if your portfolio is already above it, you could stop saving today and still retire on schedule.</p>
<p>The two levers that move your date most are how much you save each month and how much you plan to spend in retirement. Cutting planned spending by $500 a month lowers the target by $150,000 at a 4% withdrawal rate, which can shave years off the wait. The return assumption matters too: use a real (after-inflation) rate of 7–8% for a stock-heavy portfolio, and remember the 4% rule assumes a diversified portfolio held for a 30-year retirement.</p><p>The spending figure is the input that matters most, so track your real spending for a few months before trusting the target: most people underestimate it. Early retirees also need a plan for health coverage before Medicare age, which is a cost that catches many people by surprise. And the 4% rule assumes a diversified portfolio held for about 30 years, so a longer retirement or a heavy cash holding calls for a more cautious withdrawal rate.</p><p>Worked example: planning to spend $60,000 a year at a 4% withdrawal rate gives a FIRE number of <b>$1,500,000</b> and safe monthly income of <b>$5,000</b>. Starting from a $100,000 portfolio and saving $2,000 a month at a 7% real return, that target is reached in <b>20.5 years</b>. The Coast FIRE target, the amount that would grow to $1,500,000 on its own in 20 years, is <b>$387,628.50</b>.</p>''',
 'test': [
   {'inp': {'spending': 72000, 'portfolio': 145000, 'monthly': 2500, 'retRate': 7.5, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$1,800,000.00'], ['Time to Financial Freedom', '18.7 Years'],
               ['Safe Monthly Retirement Income', '$6,000.00/mo'], ['20-Yr Coast FIRE Target', '$423,743.67']]},
   {'inp': {'spending': 140000, 'portfolio': 420000, 'monthly': 5500, 'retRate': 8.5, 'swr': 3.75},
    'expect': [['Your Exact FIRE Number', '$3,733,333.33'], ['Time to Financial Freedom', '15.7 Years'],
               ['Safe Monthly Retirement Income', '$11,666.67/mo'], ['20-Yr Coast FIRE Target', '$730,301.18']]},
 ],
}

CATKEY = 'retirement'
