SPEC = {
 'slug': 'annuity-payout-calculator',
 'title': 'Annuity Payout Calculator',
 'desc': 'Turn a lump sum into a steady payout: work out the payment each period, the total paid out, and the interest earned.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Turn a lump sum into a steady payout — see each payment and the total.',
 'fields': [
   {'id': 'presentValue', 'label': 'Present Value / Lump Sum ($)', 'value': '250000'},
   {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '5'},
   {'id': 'years', 'label': 'Payout Period (years)', 'value': '20'},
   {'id': 'freq', 'label': 'Payments Per Year', 'type': 'select', 'value': '12', 'options': [['12', 'Monthly'], ['4', 'Quarterly'], ['1', 'Annually']]},
 ],
 'js': r'''function calc(inp){
  var PV = inp.presentValue, f = Number(inp.freq), r = inp.rate/100/f, n = inp.years*f;
  var pay = r>0 ? PV*r/(1-Math.pow(1+r, -n)) : PV/n;
  return [['Payout per Period', money(pay)],
          ['Total Payouts', money(pay*n)],
          ['Total Interest Earned', money(pay*n-PV)]];
}''',
 'how': '''<p>An annuity payout turns a lump sum into a level payment each period. The payment is PMT = PV × r / (1 − (1 + r)^−n), where PV is the lump sum, r is the rate per period, and n is the number of payments. It is the same formula a loan uses, run in reverse: the lump sum is drawn down while the remaining balance keeps earning interest.</p>
<p>Total Payouts is the payment times the number of payments, and Total Interest Earned is that total minus the starting lump sum — the extra money the balance earned while it was being paid out. A higher rate or a longer payout period raises the total interest, while a shorter period raises each individual payment.</p>
<p>Use it to sanity-check a retirement income plan: a $250,000 lump sum at 5% paid monthly over 20 years gives about $1,650 a month. Stretching the same lump sum over 30 years lowers the monthly payout, so match the payout period to how long the money actually needs to last.</p>
<p>Example: A $100,000 lump sum at 4% paid out once a year over 15 years gives $8,994.11 a year, for $134,911.65 in total payouts including $34,911.65 of interest.</p>''',
 'test': [
   {'inp': {'presentValue': 250000, 'rate': 5, 'years': 20, 'freq': '12'},
    'expect': [['Payout per Period', '$1,649.89'], ['Total Payouts', '$395,973.44'], ['Total Interest Earned', '$145,973.44']]},
   {'inp': {'presentValue': 100000, 'rate': 4, 'years': 15, 'freq': '1'},
    'expect': [['Payout per Period', '$8,994.11'], ['Total Payouts', '$134,911.65'], ['Total Interest Earned', '$34,911.65']]},
 ],
}

CATKEY = 'retirement'
