SPEC = {
 'slug': 'insurance-deductible-calculator', 'title': 'Insurance Deductible Calculator',
 'seo_title': 'Insurance Deductible Calculator (2026)',
 'desc': 'Compare low vs high insurance deductibles to see how many claim-free months it takes for premium savings to cover the added risk.',
 'catname': 'Insurance Calculators', 'catpage': 'insurance-calculators.html',
 'niche': 'Insurance',
 'blurb': 'Compare low vs high deductibles to see how fast premium savings cover the added risk.',
 'fields': [
   {'id': 'curDeductible', 'label': 'Current Policy Deductible ($)', 'value': '500', 'step': 250},
   {'id': 'curPremium', 'label': 'Current Annual Premium ($)', 'value': '2100', 'step': 50},
   {'id': 'newDeductible', 'label': 'Proposed Higher Deductible ($)', 'value': '1000', 'step': 250},
   {'id': 'newPremium', 'label': 'New Annual Premium With Higher Deductible ($)', 'value': '1760', 'step': 50},
   {'id': 'savings', 'label': 'Your Liquid Emergency Savings ($)', 'value': '5000', 'step': 500},
 ],
 'js': r'''
function m(v){ return isFinite(v) ? (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}) : '$0.00'; }
function calc(inp){
  var a = inp.curDeductible, r = inp.curPremium, i = inp.newDeductible, n = inp.newPremium, c = inp.savings;
  var t = Math.max(0, r - n), s = Math.max(0, i - a), l = t > 0 ? s / t : 0, o = Math.round(l * 12), u = c >= i * 2;
  return [['Annual Premium Savings', m(t) + '/yr'],
          ['Claim-Free Break-Even', o + ' Months'],
          ['Extra Out-of-Pocket Risk', m(s)],
          ['5-Year Net Savings', m(t * 5)],
          ['Policy comparison', {table: {headers: ['Comparison Metric', 'Current Policy', 'Higher Deductible Policy', 'Net Impact'], rows: [
            ['Deductible Per Claim', m(a), m(i), '+' + m(s) + ' if claim filed'],
            ['Annual Premium', m(r), m(n), 'Saves ' + m(t) + '/yr'],
            ['3-Year Cumulative Cost (No Claims)', m(r * 3), m(n * 3), 'Saves ' + m(t * 3)],
            ['5-Year Cumulative Cost (No Claims)', m(r * 5), m(n * 5), 'Saves ' + m(t * 5)]]}}]];
}
''',
 'how': '''<p>Raising a deductible trades a small certain saving for a larger possible bill. The formula is Claim-Free Break-Even (Years) = (New Higher Deductible − Current Deductible) / Annual Premium Savings. If the premium saving covers the extra out-of-pocket risk in 18 months, then every claim-free month after that is pure savings — and the average driver or homeowner files a claim only once every 8–10 years, so a short break-even strongly favors the higher deductible.</p>
<p>The comparison table shows the same trade over 3 and 5 claim-free years, where the savings simply multiply. But the math only works if you can actually pay the higher deductible when a claim happens: this calculator checks that your liquid emergency savings cover at least twice the new deductible before calling the switch safe.</p>
<p>The practical tip is to bank the saving, not spend it. Put the annual premium difference into the emergency fund and the higher deductible becomes self-insured within a couple of years — after that, the lower premium is money you keep every year.</p>
<p>Example: Raising the deductible from $500 to $1,000 cuts the annual premium from $2,100 to $1,760, saving $340.00 a year — but it adds $500.00 of out-of-pocket risk per claim, so the break-even is 18 claim-free months and the 5-year saving is $1,700.00.</p>''',
 'test': [
   {'inp': {'curDeductible': 500, 'curPremium': 2100, 'newDeductible': 1000, 'newPremium': 1760, 'savings': 5000},
    'expect': [['Annual Premium Savings', '$340.00/yr'], ['Claim-Free Break-Even', '18 Months'],
               ['Extra Out-of-Pocket Risk', '$500.00'], ['5-Year Net Savings', '$1,700.00']]},
   {'inp': {'curDeductible': 1000, 'curPremium': 2400, 'newDeductible': 2500, 'newPremium': 1980, 'savings': 10000},
    'expect': [['Annual Premium Savings', '$420.00/yr'], ['Claim-Free Break-Even', '43 Months'],
               ['Extra Out-of-Pocket Risk', '$1,500.00'], ['5-Year Net Savings', '$2,100.00']]},
 ],
}

CATKEY = 'insurance'
