SPEC = {
 'slug': 'average-return-calculator',
 'title': 'Average Return Calculator',
 'seo_title': 'Average Return Calculator',
 'desc': 'Work out the total return, simple average annual return, and compound annual growth rate (CAGR) from a starting value, an ending value, and the years held.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Turn a starting value, an ending value, and the years held into a total return, a simple average, and a CAGR.',
 'fields': [
   {'id': 'startValue', 'label': 'Starting Value ($)', 'value': '10000'},
   {'id': 'endValue', 'label': 'Ending Value ($)', 'value': '15000'},
   {'id': 'years', 'label': 'Years Held (yrs)', 'value': '5'},
 ],
 'js': r'''
function calc(inp){
  var s = inp.startValue, e = inp.endValue, y = inp.years;
  var t = e - s;
  var tp = s>0 ? t/s*100 : 0;
  var cagr = (s>0 && y>0) ? (Math.pow(e/s, 1/y)-1)*100 : 0;
  var simp = y>0 ? tp/y : 0;
  return [['Total Return', money(t)],
          ['Total Return (%)', pct(tp)],
          ['Compound Annual Growth Rate (CAGR)', pct(cagr)],
          ['Simple Average Annual Return', pct(simp)]];
}
''',
 'how': '''<p>The total return is simply Ending Value minus Starting Value, and the total return percentage is that gain divided by the starting value. The simple average annual return then divides the total percentage by the number of years held, which spreads the gain evenly across every year.</p>
<p>The compound annual growth rate (CAGR) answers a different question: what steady yearly rate would have grown the starting value into the ending value? It is CAGR = (Ending Value / Starting Value)^(1 / Years) − 1. Because it compounds, CAGR is usually lower than the simple average when returns vary, and it is the fairer figure for comparing investments held for different lengths of time.</p>
<p>A negative result is a loss, not an error: an ending value below the starting value gives a negative total return, a negative CAGR, and a negative simple average. The calculator treats the whole holding period as one stretch, so it does not show year-by-year ups and downs — only the overall outcome and the two ways of expressing it per year.</p>
<p>Example: An investment growing from $10,000 to $15,000 over 5 years earned a $5,000.00 total return (50.00%), a CAGR of 8.45%, and a simple average annual return of 10.00%.</p>''',
 'test': [
   {'inp': {'startValue': 10000, 'endValue': 15000, 'years': 5},
    'expect': [['Total Return', '$5,000.00'], ['Total Return (%)', '50.00%'],
               ['Compound Annual Growth Rate (CAGR)', '8.45%'], ['Simple Average Annual Return', '10.00%']]},
   {'inp': {'startValue': 20000, 'endValue': 18000, 'years': 3},
    'expect': [['Total Return', '$-2,000.00'], ['Total Return (%)', '-10.00%'],
               ['Compound Annual Growth Rate (CAGR)', '-3.45%'], ['Simple Average Annual Return', '-3.33%']]},
 ],
}

CATKEY = 'investing'
