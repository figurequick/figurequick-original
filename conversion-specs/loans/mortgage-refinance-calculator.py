SPEC = {
 'slug': 'mortgage-refinance-calculator', 'title': 'Mortgage Refinance Calculator',
 'seo_title': 'Mortgage Refinance Calculator (2026)',
 'desc': 'See your exact monthly payment drop, closing cost break-even month, and net lifetime interest savings from refinancing your mortgage.',
 'catname': 'Real Estate & Mortgages Calculators', 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'See how much refinancing saves each month and when the closing costs pay for themselves.',
 'fields': [{'id': 'balance', 'label': 'Current Remaining Loan Balance ($)', 'value': '350000'}, {'id': 'curRate', 'label': 'Current Interest Rate (%)', 'value': '7.25'}, {'id': 'yearsLeft', 'label': 'Years Left on Current Mortgage', 'value': '27'}, {'id': 'newRate', 'label': 'New Refinance Interest Rate (%)', 'value': '5.99'}, {'id': 'newTerm', 'label': 'New Refinance Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed']]}, {'id': 'closingCosts', 'label': 'Total Refinance Closing Costs ($)', 'value': '4200'}],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var bal = inp.balance, cur = inp.curRate, yrsLeft = Math.max(1, inp.yearsLeft);
  var newR = inp.newRate, newTerm = Math.max(1, parseFloat(inp.newTerm)), close = inp.closingCosts;
  var curPmt = pmt(bal, cur, yrsLeft * 12), newPmt = pmt(bal, newR, newTerm * 12);
  var save = curPmt - newPmt;
  var be = save > 0 ? Math.ceil(close / save) : 0;
  var curInt = curPmt * yrsLeft * 12 - bal, newInt = newPmt * newTerm * 12 - bal;
  var net = curInt - newInt - close;
  return [['Monthly Payment Savings', money(save) + '/mo'],
          ['Break-Even Timeline', save > 0 ? be + ' Months' : 'No Monthly Drop'],
          ['Net Lifetime Interest Saved', money(net)],
          ['Rate Reduction', (cur - newR).toFixed(2) + '% Drop'],
          ['Refinance comparison', {table: {headers: ['Loan Comparison', 'Current Loan', 'New Refinance Loan', 'Difference'], rows: [
            ['Interest Rate (APR)', cur.toFixed(2) + '%', newR.toFixed(2) + '%', (newR - cur).toFixed(2) + '%'],
            ['Monthly Principal & Interest', money(curPmt), money(newPmt), (save >= 0 ? '-' : '+') + money(Math.abs(save)) + '/mo'],
            ['Remaining Term', yrsLeft + ' Years (' + (yrsLeft * 12) + ' mos)', newTerm + ' Years (' + (newTerm * 12) + ' mos)', (newTerm - yrsLeft) + ' yrs'],
            ['Total Remaining Interest', money(curInt), money(newInt), money(curInt - newInt)],
            ['Net Savings After Closing Costs', '-', money(close) + ' upfront', money(net)]]}}]];
}
''',
 'how': '''<p>Refinancing replaces your current mortgage with a new loan at a new rate and term. The monthly saving is simply the old principal-and-interest payment minus the new one, using the same amortization formula for both: M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>). The break-even point is the closing costs divided by that monthly saving, rounded up to whole months.</p>
<p>A lower rate does not always mean a lower payment. Switching to a 15-year term at a lower rate can raise your monthly payment while still saving a large amount of lifetime interest, because you are paying the loan off much faster. This calculator shows both numbers so you can judge the trade-off.</p>
<p>The net lifetime saving is the interest saved over the remaining life of both loans, minus the closing costs you pay upfront. If you plan to move before the break-even month, refinancing loses money even at a much lower rate — so compare the break-even timeline against how long you expect to stay in the home.</p><p>Closing costs can be rolled into the new loan instead of paid upfront, but then you pay interest on them for years, so compare the two options rather than assuming upfront is worse. Also watch the reset: refinancing back to a 30-year term restarts the clock, and a lower payment can still cost more total interest if it stretches the loan out far enough. A rate lock matters too, since the quoted rate can move between application and closing.</p><p>Worked example: a $300,000 balance at 7% with 25 years left costs <b>$2,120.34</b> a month. Refinancing to 5.5% over 30 years drops it to <b>$1,703.37</b> a month, saving <b>$416.97</b> a month. With $5,000 of closing costs the break-even point is <b>12 months</b>, and the net lifetime interest saved is <b>$17,889.16</b>.</p>''',
 'test': [{'inp': {'balance': 350000, 'curRate': 7.25, 'yearsLeft': 27, 'newRate': 5.99, 'newTerm': '30', 'closingCosts': 4200}, 'expect': [['Monthly Payment Savings', '$368.50/mo'], ['Break-Even Timeline', '12 Months'], ['Net Lifetime Interest Saved', '$39,732.22'], ['Rate Reduction', '1.26% Drop']]}, {'inp': {'balance': 290000, 'curRate': 6.75, 'yearsLeft': 24, 'newRate': 5.35, 'newTerm': '15', 'closingCosts': 3500}, 'expect': [['Monthly Payment Savings', '$-310.52/mo'], ['Break-Even Timeline', 'No Monthly Drop'], ['Net Lifetime Interest Saved', '$160,495.82'], ['Rate Reduction', '1.40% Drop']]}],
}

CATKEY = 'real-estate'
