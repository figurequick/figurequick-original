SPEC = {
 'slug': 'roi-calculator',
 'title': 'ROI Calculator',
 'seo_title': 'ROI Calculator — Return on Investment',
 'desc': 'Work out the return on investment (ROI), net profit, and annualized ROI from the amount invested, the amount returned, and the years held.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Work out return on investment, net profit, and annualized ROI from the amount invested and the amount returned.',
 'fields': [
   {'id': 'amountInvested', 'label': 'Amount Invested ($)', 'value': '10000'},
   {'id': 'amountReturned', 'label': 'Amount Returned ($)', 'value': '15000'},
   {'id': 'yearsHeld', 'label': 'Years Held (yrs)', 'value': '3'},
 ],
 'js': r'''
function calc(inp){
  var inv = inp.amountInvested, ret = inp.amountReturned, y = inp.yearsHeld;
  var profit = ret - inv;
  var roi = inv>0 ? profit/inv*100 : 0;
  var ann = (inv>0 && y>0) ? (Math.pow(ret/inv, 1/y)-1)*100 : 0;
  return [['Net Profit', money(profit)],
          ['Return on Investment (ROI)', pct(roi)],
          ['Annualized ROI', pct(ann)]];
}
''',
 'how': '''<p>Return on investment is the profit on an investment divided by what it cost: ROI = (Amount Returned − Amount Invested) / Amount Invested × 100. Invest $10,000, get back $15,000, and the profit is $5,000 — a 50% return.</p>
<p>That headline figure ignores time, which is why the calculator also shows an annualized ROI: Annualized ROI = (Amount Returned / Amount Invested)^(1 / Years) − 1. The same 50% gain is 14.47% a year over 3 years, but only 8.45% a year over 5 years, so annualizing is what makes returns over different holding periods comparable.</p>
<p>A negative ROI means the amount returned was less than the amount invested — a loss, not a calculation error. ROI is a clean, simple yardstick for comparing investments, but it leaves out risk, fees, and the timing of cash flows inside the holding period, so treat it as one measure among several rather than the whole story.</p>
<p>Example: Invest $10,000, get back $15,000 after 3 years, and the net profit is $5,000.00 — a 50.00% ROI, or 14.47% a year when annualized.</p>''',
 'test': [
   {'inp': {'amountInvested': 10000, 'amountReturned': 15000, 'yearsHeld': 3},
    'expect': [['Net Profit', '$5,000.00'], ['Return on Investment (ROI)', '50.00%'],
               ['Annualized ROI', '14.47%']]},
   {'inp': {'amountInvested': 5000, 'amountReturned': 7500, 'yearsHeld': 5},
    'expect': [['Net Profit', '$2,500.00'], ['Return on Investment (ROI)', '50.00%'],
               ['Annualized ROI', '8.45%']]},
 ],
}

CATKEY = 'investing'
