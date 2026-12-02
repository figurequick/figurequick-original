SPEC = {
 'slug': 'annuity-calculator',
 'title': 'Annuity Calculator',
 'desc': 'Work out what regular annuity payments grow to over time with compound interest, and how much of the total is interest.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'See what steady annuity payments grow to — and how much is interest.',
 'fields': [
   {'id': 'payment', 'label': 'Payment Amount ($)', 'value': '500'},
   {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '6'},
   {'id': 'years', 'label': 'Years to Grow', 'value': '20'},
   {'id': 'freq', 'label': 'Payments Per Year', 'type': 'select', 'value': '12', 'options': [['12', 'Monthly'], ['4', 'Quarterly'], ['1', 'Annually']]},
 ],
 'js': r'''function calc(inp){
  var P = inp.payment, f = Number(inp.freq), r = inp.rate/100/f, n = inp.years*f;
  var fv = r>0 ? P*((Math.pow(1+r, n)-1)/r) : P*n;
  var contrib = P*n;
  return [['Future Value', money(fv)],
          ['Total Contributions', money(contrib)],
          ['Total Interest Earned', money(fv-contrib)]];
}''',
 'how': '''<p>An annuity grows by compounding each payment you put in. The future value is FV = P × [((1 + r)^n − 1) / r], where P is the payment each period, r is the interest rate per period, and n is the total number of payments. With monthly payments, r is the annual rate divided by 12 and n is years times 12.</p>
<p>Total Contributions is simply the payment times the number of payments, and Total Interest Earned is the future value minus those contributions. The interest share grows fast with time: the same $500 a month at 6% is worth far more after 30 years than after 10, because every payment earns interest on interest for years.</p>
<p>A practical use is checking whether a planned payment reaches a savings target. If the future value falls short, raising the payment a little beats waiting — an extra $100 a month over 20 years at 6% adds roughly $46,000 to the final value.</p>
<p>Example: Paying $500 a month at 6% for 20 years grows to $231,020.45 — $120,000.00 of contributions plus $111,020.45 of interest.</p>''',
 'test': [
   {'inp': {'payment': 500, 'rate': 6, 'years': 20, 'freq': '12'},
    'expect': [['Future Value', '$231,020.45'], ['Total Contributions', '$120,000.00'], ['Total Interest Earned', '$111,020.45']]},
   {'inp': {'payment': 1000, 'rate': 5, 'years': 10, 'freq': '1'},
    'expect': [['Future Value', '$12,577.89'], ['Total Contributions', '$10,000.00'], ['Total Interest Earned', '$2,577.89']]},
 ],
}

CATKEY = 'retirement'
