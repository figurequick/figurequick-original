SPEC = {
 'slug': 'cagr-investment-calculator',
 'title': 'Investment CAGR Calculator',
 'seo_title': 'Investment CAGR Calculator (2026)',
 'desc': 'Calculate Compound Annual Growth Rate (CAGR), total return multiple, doubling time, and cost-basis reduction from buying dips.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Measure the true annualized return of an investment — and how buying dips lowers your cost basis.',
 'fields': [
   {'id': 'startVal', 'label': 'Beginning Investment Value ($)', 'value': '25000'},
   {'id': 'endVal', 'label': 'Ending / Target Portfolio Value ($)', 'value': '65000'},
   {'id': 'years', 'label': 'Number of Years Held (yrs)', 'value': '10'},
   {'id': 'dcaAmount', 'label': 'DCA Buy-the-Dip Amount (Optional) ($)', 'value': '5000'},
   {'id': 'dipPct', 'label': 'Asset Drawdown % for DCA Buy (%)', 'value': '20'},
 ],
 'js': r'''
function calc(inp){
  var a = Math.max(1, inp.startVal), r = inp.endVal, i = Math.max(1, inp.years), n = inp.dcaAmount, c = inp.dipPct;
  var t = (Math.pow(r/a, 1/i)-1)*100, s = (r-a)/a*100, l = r/a;
  var o = 1 - n/(a+n)*(c/100);
  return [['Compound Annual Growth (CAGR)', t.toFixed(2) + '% / yr'],
          ['Total Return Multiple', l.toFixed(2) + 'x'],
          ['Net Capital Gain', money(r-a)],
          ['DCA Cost Basis Reduction', '-' + ((1-o)*100).toFixed(1) + '% Basis'],
          ['Return breakdown', {table: {headers: ['Investment Return Metric', 'Value', 'Formula / Benchmark'], rows: [
            ['Beginning Value → Ending Value', money(a) + ' → ' + money(r), i + ' year holding period'],
            ['Compound Annual Growth Rate (CAGR)', t.toFixed(2) + '% per year', '(End / Start)^(1/' + i + ') − 1'],
            ['Rule of 72 Doubling Time', (t>0?(72/t).toFixed(1):'N/A') + ' years', '72 ÷ ' + t.toFixed(2) + '% CAGR']]}}]];
}
''',
 'how': '''<p>CAGR is the smoothed annual growth rate that turns a starting value into an ending value: CAGR = (Ending Value / Beginning Value)^(1 / Years) − 1. Unlike a simple average return it accounts for compounding, so $25,000 growing to $65,000 in 10 years is a 10.03% CAGR — the steady yearly rate that produces the same result.</p>
<p>The total return multiple is just Ending ÷ Beginning (2.60x here), and the Rule of 72 estimates doubling time as 72 ÷ CAGR — about 7.2 years at 10.03%. CAGR hides volatility by design: an investment can swing wildly year to year and still show the same CAGR, so it is a comparison tool, not a promise of steady gains.</p>
<p>Buying a dip lowers your average cost. If you add $5,000 while the asset is down 20%, the new money buys at a discount and your blended cost basis drops — about 3.3% on a $25,000 position in the example. The bigger the dip buy relative to your existing position, and the deeper the drawdown, the larger the reduction — but only if the asset recovers.</p>
<p>Example: An investment growing from $25,000 to $65,000 over 10 years has a compound annual growth rate of 10.03% per year, a 2.60x total return, and a $40,000.00 net capital gain.</p>''',
 'test': [
   {'inp': {'startVal': 25000, 'endVal': 65000, 'years': 10, 'dcaAmount': 5000, 'dipPct': 20},
    'expect': [['Compound Annual Growth (CAGR)', '10.03% / yr'], ['Total Return Multiple', '2.60x'],
               ['Net Capital Gain', '$40,000.00'], ['DCA Cost Basis Reduction', '-3.3% Basis']]},
   {'inp': {'startVal': 10000, 'endVal': 48000, 'years': 6, 'dcaAmount': 3000, 'dipPct': 25},
    'expect': [['Compound Annual Growth (CAGR)', '29.88% / yr'], ['Total Return Multiple', '4.80x'],
               ['Net Capital Gain', '$38,000.00'], ['DCA Cost Basis Reduction', '-5.8% Basis']]},
 ],
}

CATKEY = 'investing'
