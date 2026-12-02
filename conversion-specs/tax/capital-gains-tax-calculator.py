SPEC = {
 'slug': 'capital-gains-tax-calculator',
 'title': 'Capital Gains Tax Calculator',
 'seo_title': 'Capital Gains Tax Calculator (2026)',
 'desc': 'Calculate federal (0%, 15%, 20% + 3.8% NIIT) and state capital gains taxes on stocks, crypto, or real estate—and see savings from holding >1 year.',
 'catname': 'Tax & S-Corp Strategy Calculators',
 'catpage': 'tax-calculators.html',
 'niche': 'Tax & S-Corp Strategy',
 'blurb': 'Compare short-term vs long-term capital gains tax on a sale — and see what holding over a year saves you.',
 'fields': [
   {'id': 'basis', 'label': 'Original Purchase Price + Cost Basis ($)', 'value': '25000'},
   {'id': 'proceeds', 'label': 'Gross Sale Proceeds ($)', 'value': '75000'},
   {'id': 'holding', 'label': 'Holding Period', 'type': 'select', 'value': '1',
    'options': [[1, 'Long-Term (Held More Than 1 Year)'], [0, 'Short-Term (Held 1 Year or Less)']]},
   {'id': 'otherIncome', 'label': 'Other Annual Taxable Income ($)', 'value': '115000'},
   {'id': 'stateRate', 'label': 'State Capital Gains Tax Rate (%)', 'value': '5'},
 ],
 'js': r'''
function calc(inp){
  function m(v){ return (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}); }
  function h(v){ return Math.round(v).toLocaleString('en-US'); }
  var lt = inp.holding === 1;
  var t = Math.max(0, inp.proceeds - inp.basis);
  var s = inp.otherIncome + t;
  var l = 0.15;
  if (lt) l = s <= 47025 ? 0 : s <= 518900 ? 0.15 : 0.2;
  else l = s <= 47150 ? 0.12 : s <= 100525 ? 0.22 : s <= 191950 ? 0.24 : 0.32;
  var o = s > 200000 ? 0.038 : 0;
  var u = t * (l + o);
  var d = t * (inp.stateRate / 100);
  var b = u + d;
  var p = inp.proceeds - b;
  var g = Math.abs(t * ((lt ? 0.24 : 0.15) - l));
  return [['Total Capital Gains Tax', m(b)],
          ['Net Cash Proceeds After Tax', m(p)],
          ['Total Taxable Capital Gain', m(t)],
          ['Long-Term Holding Savings', m(g)],
          ['Capital gains breakdown', {table: {headers: ['Capital Gains Breakdown', 'Amount', 'Rate Applied', 'Notes'], rows: [
            ['Gross Sale Price', m(inp.proceeds), '-', 'Cost Basis: ' + m(inp.basis)],
            ['Net Realized Capital Gain', m(t), lt ? 'Long-Term (>1 Yr)' : 'Short-Term (≤1 Yr)', 'Added to $' + h(inp.otherIncome) + ' income'],
            ['Federal Capital Gains + NIIT Tax', m(u), ((l + o) * 100).toFixed(1) + '%', o > 0 ? 'Includes 3.8% NIIT' : 'No NIIT surcharge'],
            ['State Capital Gains Tax', m(d), inp.stateRate.toFixed(1) + '%', 'State tax rate'],
            ['Net After-Tax Proceeds', m(p), '-', 'Net Profit: ' + m(t - b)]]}}]];
}
''',
 'how': '''<p>Your taxable gain is the sale price minus your cost basis — what you originally paid, plus improvements and selling costs that count toward basis. How long you held the asset decides the federal rate. Held more than a year, it is a long-term gain taxed at 0%, 15%, or 20% depending on your total income (other income plus the gain): 0% up to $47,025, 15% up to $518,900, and 20% above that. Held a year or less, it is a short-term gain taxed at ordinary income rates — 12%, 22%, 24%, or 32% on the same total-income scale.</p>
<p>On top of the federal rate, a 3.8% net investment income tax (NIIT) applies when total income passes $200,000, and your state taxes the gain at the rate you enter — states do not give a long-term discount. So a $50,000 long-term gain at 15% federal plus 5% state costs $10,000 in tax, while the same gain held short-term at a 24% rate would cost $14,500, including state.</p>
<p>The practical lesson is timing: if you are a few weeks from the one-year mark, waiting can cut the federal rate nearly in half. But never let the tax tail wag the dog — if the investment has peaked or you need the cash, selling is still the right call. Tax-loss harvesting, selling losers to offset gains, is the other lever worth using before year-end.</p>
<p>Example: Selling an asset bought for $25,000 for $75,000 after holding it more than a year, with $115,000 of other income and a 5% state rate entered, gives a $50,000.00 taxable gain, $10,000.00 in total tax, and $65,000.00 in net proceeds after tax.</p>''',
 'test': [
   {'inp': {'basis': 25000, 'proceeds': 75000, 'holding': 1, 'otherIncome': 115000, 'stateRate': 5},
    'expect': [['Total Capital Gains Tax', '$10,000.00'], ['Net Cash Proceeds After Tax', '$65,000.00'],
               ['Total Taxable Capital Gain', '$50,000.00'], ['Long-Term Holding Savings', '$4,500.00']]},
   {'inp': {'basis': 30000, 'proceeds': 70000, 'holding': 0, 'otherIncome': 135000, 'stateRate': 5},
    'expect': [['Total Capital Gains Tax', '$11,600.00'], ['Net Cash Proceeds After Tax', '$58,400.00'],
               ['Total Taxable Capital Gain', '$40,000.00'], ['Long-Term Holding Savings', '$3,600.00']]},
   {'inp': {'basis': 100000, 'proceeds': 450000, 'holding': 1, 'otherIncome': 280000, 'stateRate': 6},
    'expect': [['Total Capital Gains Tax', '$104,300.00'], ['Net Cash Proceeds After Tax', '$345,700.00'],
               ['Total Taxable Capital Gain', '$350,000.00'], ['Long-Term Holding Savings', '$14,000.00']]},
 ],
}

CATKEY = 'tax'
