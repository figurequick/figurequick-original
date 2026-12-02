SPEC = {
 'slug': 'rent-vs-buy-calculator',
 'title': 'Rent vs Buy Calculator',
 'seo_title': 'Rent vs Buy Calculator',
 'desc': 'Compare renting vs buying over the years you plan to stay: monthly costs, equity built, and the net cost of each choice.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'Compare renting and buying side by side over the years you plan to stay put.',
 'fields': [
   {'id': 'homePrice', 'label': 'Home Purchase Price ($)', 'value': '350000'},
   {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '10'},
   {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.5'},
   {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed']]},
   {'id': 'annualTaxes', 'label': 'Annual Property Taxes ($)', 'value': '4200'},
   {'id': 'annualInsurance', 'label': 'Annual Homeowners Insurance ($)', 'value': '1500'},
   {'id': 'monthlyHoa', 'label': 'Monthly HOA Dues ($)', 'value': '50'},
   {'id': 'monthlyRent', 'label': 'Monthly Rent ($)', 'value': '1800'},
   {'id': 'yearsStay', 'label': 'Years You Plan to Stay', 'value': '7'},
 ],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var price = inp.homePrice, dp = inp.downPct, rate = inp.rate, term = parseFloat(inp.term);
  var rent = inp.monthlyRent, yrs = Math.max(1, inp.yearsStay);
  var down = price * dp / 100, loan = Math.max(0, price - down);
  var pi = pmt(loan, rate, Math.max(1, term) * 12);
  var buyMo = pi + inp.annualTaxes / 12 + inp.annualInsurance / 12 + inp.monthlyHoa;
  var k = yrs * 12, r = rate / 100 / 12;
  var bal = r === 0 ? Math.max(0, loan - pi * k) : loan * Math.pow(1 + r, k) - pi * ((Math.pow(1 + r, k) - 1) / r);
  var equity = Math.max(0, loan - bal);
  var totalRent = rent * k;
  var totalBuyNet = buyMo * k + down - equity;
  return [['Monthly Cost to Buy', money(buyMo)],
          ['Monthly Rent', money(rent)],
          ['Monthly Difference (Buy - Rent)', money(buyMo - rent)],
          ['Home Equity Built in ' + yrs + ' Years', money(equity)],
          ['Extra Cost of Buying Over ' + yrs + ' Years', money(totalBuyNet - totalRent)]];
}
''',
 'how': '''<p>Renting and buying look very different month to month, and the monthly comparison is only half the story. The monthly cost to buy is principal and interest — M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>) — plus property taxes, homeowners insurance, and HOA dues. On a $350,000 home with 10% down at 6.5%, that totals about $2,516 a month against $1,800 in rent, so buying costs $716 more each month.</p>
<p>The other half is equity. Every mortgage payment pays down a little principal, and after 7 years the remaining balance is lower than the original loan by the equity built — about $30,189 here. That equity is wealth you keep, so the net cost of buying subtracts it: total monthly costs plus the down payment, minus the equity built. Rent builds no equity at all, which is why buying can still come out ahead even when its monthly payment is higher.</p>
<p>Time is what decides the answer. Over a short stay, the down payment and the higher monthly cost are not repaid by the small amount of equity built, so renting wins. Over a long stay, the equity grows and the monthly gap matters less. If you expect to move within a few years, rent; if you will stay put for many years, run the numbers for that exact horizon before deciding.</p>
<p>Example: Buying a $350,000 home with 10% down at 6.5% over 30 years costs $2,516.01 a month versus $1,800.00 to rent — $716.01 more — but builds $30,188.83 of equity over 7 years, so buying costs $64,956.37 extra over that period.</p>''',
 'test': [
   {'inp': {'homePrice': 350000, 'downPct': 10, 'rate': 6.5, 'term': '30', 'annualTaxes': 4200, 'annualInsurance': 1500, 'monthlyHoa': 50, 'monthlyRent': 1800, 'yearsStay': 7},
    'expect': [['Monthly Cost to Buy', '$2,516.01'], ['Monthly Rent', '$1,800.00'],
               ['Monthly Difference (Buy - Rent)', '$716.01'], ['Home Equity Built in 7 Years', '$30,188.83'],
               ['Extra Cost of Buying Over 7 Years', '$64,956.37']]},
   {'inp': {'homePrice': 275000, 'downPct': 20, 'rate': 6.0, 'term': '30', 'annualTaxes': 3000, 'annualInsurance': 1200, 'monthlyHoa': 0, 'monthlyRent': 1500, 'yearsStay': 5},
    'expect': [['Monthly Cost to Buy', '$1,669.01'], ['Monthly Rent', '$1,500.00'],
               ['Monthly Difference (Buy - Rent)', '$169.01'], ['Home Equity Built in 5 Years', '$15,280.41'],
               ['Extra Cost of Buying Over 5 Years', '$49,860.25']]},
 ],
}

CATKEY = 'real-estate'
