SPEC = {
 'slug': 'cd-calculator',
 'title': 'CD Calculator',
 'seo_title': 'CD Calculator — Certificate of Deposit',
 'desc': 'Work out what a certificate of deposit will be worth at maturity, how much interest it earns, and its effective annual yield.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Work out what a certificate of deposit will be worth at maturity and how much interest it earns.',
 'fields': [
   {'id': 'deposit', 'label': 'Deposit Amount ($)', 'value': '10000'},
   {'id': 'annualRate', 'label': 'Annual Interest Rate (%)', 'value': '4.5'},
   {'id': 'termMonths', 'label': 'Term (months)', 'value': '12'},
 ],
 'js': r'''
function calc(inp){
  var p = inp.deposit, r = inp.annualRate/100/12, m = inp.termMonths;
  var fv = p*Math.pow(1+r, m);
  var intr = fv - p;
  var apy = (Math.pow(1+r, 12)-1)*100;
  return [['Maturity Value', money(fv)],
          ['Interest Earned', money(intr)],
          ['Effective Annual Yield (APY)', pct(apy)]];
}
''',
 'how': '''<p>A certificate of deposit grows by monthly compounding: each month the balance earns one twelfth of the annual rate, and the next month earns interest on the slightly larger balance. The maturity value is FV = Deposit × (1 + r/12)^n, where r is the annual rate and n is the term in months, and the interest earned is the maturity value minus the original deposit.</p>
<p>The effective annual yield (APY) is slightly higher than the stated annual rate because of that compounding. A 4.5% rate compounded monthly works out to about a 4.59% effective annual yield, since interest earned in earlier months goes on to earn interest of its own over the year.</p>
<p>A longer term earns more interest in total, but the money is tied up for the whole term. Compare CDs by their maturity value for the same deposit and term, and by APY when the terms differ, since APY puts every option on the same one-year footing.</p>
<p>Example: A $5,000 deposit at 3% for 24 months grows to $5,308.79, earning $308.79 of interest at an effective annual yield of 3.04%.</p>''',
 'test': [
   {'inp': {'deposit': 10000, 'annualRate': 4.5, 'termMonths': 12},
    'expect': [['Maturity Value', '$10,459.40'], ['Interest Earned', '$459.40'],
               ['Effective Annual Yield (APY)', '4.59%']]},
   {'inp': {'deposit': 5000, 'annualRate': 3, 'termMonths': 24},
    'expect': [['Maturity Value', '$5,308.79'], ['Interest Earned', '$308.79'],
               ['Effective Annual Yield (APY)', '3.04%']]},
 ],
}

CATKEY = 'investing'
