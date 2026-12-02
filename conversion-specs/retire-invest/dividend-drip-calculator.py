SPEC = {
 'slug': 'dividend-drip-calculator',
 'title': 'Dividend DRIP Calculator',
 'seo_title': 'Dividend Reinvestment (DRIP) Calculator (2026)',
 'desc': 'Project your future monthly dividend income stream, Yield on Cost, and portfolio value with automatic dividend reinvestment.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Project your future monthly dividend income, yield on cost, and portfolio value with dividends reinvested.',
 'fields': [
   {'id': 'start', 'label': 'Starting Dividend Portfolio ($)', 'value': '50000'},
   {'id': 'monthly', 'label': 'Monthly New Contribution ($)', 'value': '800'},
   {'id': 'yield', 'label': 'Current Annual Dividend Yield (%)', 'value': '3.8'},
   {'id': 'growth', 'label': 'Annual Share Price Appreciation (%)', 'value': '6.5'},
   {'id': 'years', 'label': 'Holding Period (Years)', 'value': '20'},
   {'id': 'drip', 'label': 'Dividend Reinvestment Plan (DRIP)', 'type': 'select', 'value': '1',
    'options': [[1, 'Yes — Automatically Reinvest 100% of Dividends'], [0, 'No — Withdraw Dividends as Cash']]},
 ],
 'js': r'''
function calc(inp){
  var a = inp.start, r = inp.monthly, i = inp.yield, n = inp.growth, c = Math.max(1, inp.years), t = inp.drip === 1;
  var s = a, l = 0;
  for (var b = 1; b <= c; b++) {
    s += r*12;
    var p = s*(i/100);
    l += p;
    s = s*(1+n/100) + (t ? p : 0);
  }
  var o = s*(i/100), u = a + r*12*c, d = u>0 ? o/u*100 : 0;
  return [['Ending Dividend Portfolio', money(s)],
          ['Annual Dividend Income (Yr ' + c + ')', money(o) + '/yr'],
          ['Yield on Original Cost', d.toFixed(2) + '%'],
          ['Cumulative Dividends Paid', money(l)],
          ['Dividend breakdown', {table: {headers: ['Dividend Portfolio Metric', 'Amount / Rate', 'Notes'], rows: [
            ['Total Capital Contributed', money(u), money(a) + ' initial + ' + money(r) + '/mo'],
            ['Cumulative Dividends Generated', money(l), t ? 'Reinvested into more shares' : 'Paid out in cash'],
            ['Ending Portfolio Value (Year ' + c + ')', money(s), n + '% price growth + ' + i + '% yield'],
            ['Year ' + c + ' Passive Dividend Stream', money(o) + '/yr', money(o/12) + ' per month']]}}]];
}
''',
 'how': '''<p>A dividend portfolio pays you two ways at once: the shares grow in price and they pay cash dividends. Each year the balance grows by the share-price appreciation, new contributions are added, and the year's dividend — Annual Dividend Income = Portfolio Balance × Dividend Yield % — is either reinvested to buy more shares (DRIP) or paid out as cash.</p>
<p>Yield on Cost is the number that shows the snowball: Yield on Cost = Annual Dividends ÷ Total Capital Contributed. A portfolio bought at a 3.8% yield can be paying 15% a year on the money you actually put in after 20 years of reinvested dividends and price growth, because every reinvested dividend buys shares that pay dividends of their own.</p>
<p>Reinvesting versus withdrawing changes the ending balance a lot, but the income is real either way. On $50,000 plus $800 a month at a 3.8% yield and 6.5% price growth, 20 years of DRIP ends near $983,000 paying about $3,112 a month; taking the cash instead still pays out roughly $388,000 in dividends over the same period on a $400,000 starting portfolio. Higher yield usually means slower price growth, so compare total return — yield plus appreciation — not yield alone.</p>
<p>Example: Starting with $50,000, adding $800 a month, and reinvesting dividends at a 3.8% yield with 6.5% annual price growth over 20 years ends with a $982,733.14 portfolio paying $37,343.86 a year in dividends — a 15.43% yield on the original cost, with $273,280.19 in cumulative dividends.</p>''',
 'test': [
   {'inp': {'start': 50000, 'monthly': 800, 'yield': 3.8, 'growth': 6.5, 'years': 20, 'drip': 1},
    'expect': [['Ending Dividend Portfolio', '$982,733.14'], ['Annual Dividend Income (Yr 20)', '$37,343.86/yr'],
               ['Yield on Original Cost', '15.43%'], ['Cumulative Dividends Paid', '$273,280.19']]},
   {'inp': {'start': 400000, 'monthly': 0, 'yield': 4.5, 'growth': 5, 'years': 15, 'drip': 0},
    'expect': [['Ending Dividend Portfolio', '$831,571.27'], ['Annual Dividend Income (Yr 15)', '$37,420.71/yr'],
               ['Yield on Original Cost', '9.36%'], ['Cumulative Dividends Paid', '$388,414.14']]},
 ],
}

CATKEY = 'investing'
