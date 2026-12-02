SPEC = {
 'slug': 'auto-refinance-calculator', 'title': 'Auto Refinance Calculator',
 'seo_title': 'Auto Loan Refinance Calculator (2026)',
 'desc': 'See how much your monthly car payment drops and how much total interest you save by refinancing a high-APR dealership loan.',
 'catname': 'Auto Loan & Lease Calculators', 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'See how much refinancing your car loan saves each month and in total interest.',
 'fields': [{'id': 'balance', 'label': 'Current Auto Loan Balance ($)', 'value': '28500'}, {'id': 'curRate', 'label': 'Current Interest Rate (APR) (%)', 'value': '9.9'}, {'id': 'remMonths', 'label': 'Remaining Months on Current Loan', 'value': '54'}, {'id': 'newRate', 'label': 'New Refinance APR (%)', 'value': '6.25'}, {'id': 'newTerm', 'label': 'New Refinance Term (Months)', 'value': '54'}, {'id': 'extra', 'label': 'Optional Extra Monthly Principal Payment ($)', 'value': '0'}],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var bal = inp.balance, cur = inp.curRate, rem = Math.max(6, inp.remMonths);
  var newR = inp.newRate, newTerm = Math.max(6, inp.newTerm);
  // NOTE: the old engine never uses the extra-payment field in its math
  // (it is read into a variable that is never referenced); this port keeps
  // that behavior faithfully — the field is shown but does not change results.
  var curPmt = pmt(bal, cur, rem), newPmt = pmt(bal, newR, newTerm);
  var drop = curPmt - newPmt;
  var curInt = Math.max(0, curPmt * rem - bal), newInt = Math.max(0, newPmt * newTerm - bal);
  var saved = curInt - newInt;
  return [['Monthly Payment Drop', money(drop) + '/mo'],
          ['Total Interest Saved', money(saved)],
          ['APR Rate Reduction', (cur - newR).toFixed(2) + '% Lower'],
          ['Annual Cash Flow Saved', money(drop * 12) + '/yr'],
          ['Refinance comparison', {table: {headers: ['Loan Metric', 'Current Auto Loan', 'Refinanced Auto Loan', 'Your Savings'], rows: [
            ['Interest Rate (APR)', cur.toFixed(2) + '%', newR.toFixed(2) + '%', '-' + (cur - newR).toFixed(2) + '% APR'],
            ['Monthly Payment', money(curPmt), money(newPmt), 'Saves ' + money(drop) + '/mo'],
            ['Total Remaining Interest', money(curInt), money(newInt), 'Saves ' + money(saved)],
            ['Total Remaining Payoff', money(bal + curInt), money(bal + newInt), 'Saves ' + money(saved)]]}}]];
}
''',
 'how': '''<p>Refinancing a car loan means taking out a new loan at a lower APR to pay off the old one. The monthly saving is the old payment minus the new payment, both calculated with the standard amortization formula on the same remaining balance. Total interest saved is the interest left on the old loan minus the interest on the new loan over its term.</p>
<p>Unlike a mortgage refinance, an auto refinance usually has no origination or closing fees, so the savings start in the first month — there is no break-even period to wait out. That makes even a modest rate drop worthwhile, as long as you do not stretch the new loan far longer than the old one, which would add back interest.</p>
<p>Note that the optional extra principal payment field on this page does not change the results: the original calculator's math ignores it, and this conversion keeps that behavior. If you do pay extra each month, your real savings will be larger than shown, because extra payments cut the balance that future interest is charged on.</p>
<p>Example: Refinancing a $28,500 balance with 54 months left from 9.9% to 6.25% over the same 54 months drops the payment by $49.34 per month and saves $2,664.58 in total interest.</p>''',
 'test': [{'inp': {'balance': 28500, 'curRate': 9.9, 'remMonths': 54, 'newRate': 6.25, 'newTerm': 54, 'extra': 0}, 'expect': [['Monthly Payment Drop', '$49.34/mo'], ['Total Interest Saved', '$2,664.58'], ['APR Rate Reduction', '3.65% Lower'], ['Annual Cash Flow Saved', '$592.13/yr']]}, {'inp': {'balance': 24000, 'curRate': 8.75, 'remMonths': 48, 'newRate': 5.99, 'newTerm': 48, 'extra': 100}, 'expect': [['Monthly Payment Drop', '$30.87/mo'], ['Total Interest Saved', '$1,481.54'], ['APR Rate Reduction', '2.76% Lower'], ['Annual Cash Flow Saved', '$370.38/yr']]}],
}

CATKEY = 'auto'
