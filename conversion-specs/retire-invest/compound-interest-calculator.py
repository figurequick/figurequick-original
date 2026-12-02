SPEC = {
 'slug': 'compound-interest-calculator',
 'title': 'Compound Interest Calculator',
 'seo_title': 'Compound Interest Calculator (2026)',
 'desc': 'Calculate future portfolio value with monthly contributions, daily/monthly compounding, and inflation-adjusted real purchasing power.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'blurb': 'See what your money grows to with regular monthly contributions, compounding, and inflation taken into account.',
 'fields': [
   {'id': 'principal', 'label': 'Initial Investment Principal ($)', 'value': '25000'},
   {'id': 'monthly', 'label': 'Monthly Contribution ($)', 'value': '1000'},
   {'id': 'rate', 'label': 'Expected Annual Return (%)', 'value': '9'},
   {'id': 'years', 'label': 'Investment Horizon (Years)', 'value': '20'},
   {'id': 'compFreq', 'label': 'Compounding Frequency', 'type': 'select', 'value': '12',
    'options': [[12, 'Monthly (12x/yr)'], [365, 'Daily (365x/yr)'], [1, 'Annually (1x/yr)']]},
   {'id': 'inflation', 'label': 'Expected Annual Inflation (%)', 'value': '2.5'},
 ],
 'js': r'''
function calc(inp){
  var a = inp.principal, r = inp.monthly, i = inp.rate, n = Math.max(1, inp.years), c = Math.max(1, inp.compFreq), t = inp.inflation;
  var s = i/100/12, l = n*12;
  var o = a*Math.pow(1+i/100/c, c*n) + (s>0 ? r*((Math.pow(1+s, l)-1)/s) : r*l);
  var u = a + r*l, d = o - u, b = o/Math.pow(1+t/100, n);
  function balAt(yr){
    var m = yr*12;
    return a*Math.pow(1+s, m) + (s>0 ? r*((Math.pow(1+s, m)-1)/s) : r*m);
  }
  function mile(yr){
    var bal = balAt(yr), contrib = a + r*12*yr;
    return ['Year ' + yr, money(contrib), money(bal - contrib), money(bal)];
  }
  var y1 = Math.max(1, Math.round(n*.25)), y2 = Math.max(2, Math.round(n*.5));
  return [['Future Portfolio Value', money(o)],
          ['Total Compound Interest Earned', money(d)],
          ['Total Principal Contributed', money(u)],
          ['Inflation-Adjusted Value', money(b)],
          ['Growth milestones', {table: {headers: ['Horizon Milestone', 'Total Contributed', 'Compound Growth', 'Total Balance'], rows: [
            mile(y1), mile(y2), ['Year ' + n + ' (Final)', money(u), money(d), money(o)]]}}]];
}
''',
 'how': '''<p>Compound interest means your returns earn returns of their own. The future value is FV = P(1 + r/n)^(nt) + PMT × [((1 + r/12)^(12t) − 1) / (r/12)], where P is the starting principal, r the annual return, n the compounding frequency, PMT the monthly contribution, and t the years. Monthly contributions are compounded monthly at the monthly rate, while the starting principal compounds at the frequency you pick.</p>
<p>The nominal balance is only half the story. The inflation-adjusted value is Real Value = FV / (1 + Inflation)^t — at 2.5% inflation, $818,116 in 20 years buys what about $499,272 buys today. That is why the return you enter should be judged against inflation: a 9% return with 2.5% inflation is roughly a 6.5% real return.</p>
<p>Time does more work than the contribution size. On $25,000 plus $1,000 a month at 9%, the first 10 years build about $255,000, but the second 10 years add roughly $563,000 — most of the growth lands late, when the balance is large. Starting five years earlier is usually worth more than doubling the monthly contribution later.</p><p>The return rate you enter is an average, and small changes to it move the final balance a lot, so try the calculation at one point lower and one point higher to see the range of outcomes. Monthly contributions also smooth out market swings, because you automatically buy more when prices are low and less when they are high. The inflation-adjusted figure is the one to plan around, since it shows what the money will actually buy.</p><p>Worked example: start with $10,000, add $200 a month, and earn 8% compounded monthly for 10 years. The future value is <b>$58,785.61</b> on <b>$34,000.00</b> of total contributions, so <b>$24,785.61</b> is compound interest. At 3% inflation, that balance is worth <b>$43,742.01</b> in today's dollars.</p><p>Learn more in our guide: <a href="./how-to-calculate-compound-interest.html">How to Calculate Compound Interest</a>.</p>''',
 'test': [
   {'inp': {'principal': 25000, 'monthly': 1000, 'rate': 9, 'years': 20, 'compFreq': 12, 'inflation': 2.5},
    'expect': [['Future Portfolio Value', '$818,115.66'], ['Total Compound Interest Earned', '$553,115.66'],
               ['Total Principal Contributed', '$265,000.00'], ['Inflation-Adjusted Value', '$499,272.21']]},
   {'inp': {'principal': 50000, 'monthly': 1500, 'rate': 8.5, 'years': 15, 'compFreq': 365, 'inflation': 2.5},
    'expect': [['Future Portfolio Value', '$721,588.04'], ['Total Compound Interest Earned', '$401,588.04'],
               ['Total Principal Contributed', '$320,000.00'], ['Inflation-Adjusted Value', '$498,231.69']]},
 ],
}

CATKEY = 'investing'
