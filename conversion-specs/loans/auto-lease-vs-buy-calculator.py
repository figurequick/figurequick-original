SPEC = {
 'slug': 'auto-lease-vs-buy-calculator', 'title': 'Car Lease vs Buy Calculator',
 'seo_title': 'Car Lease vs Buy Calculator (2026)',
 'desc': 'Compare the true 36-month net cost of leasing (with $0 ending equity) against buying and building resale equity. Free, instant, and private.',
 'catname': 'Auto Loan & Lease Calculators', 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Compare the true 3-year cost of leasing a car against buying it.',
 'fields': [{'id': 'price', 'label': 'Vehicle Purchase Price / MSRP ($)', 'value': '42000'}, {'id': 'down', 'label': 'Upfront Cash Due at Signing / Down ($)', 'value': '3500'}, {'id': 'apr', 'label': 'Purchase Loan APR (%)', 'value': '6.49'}, {'id': 'buyTerm', 'label': 'Purchase Loan Term (Months)', 'value': '60'}, {'id': 'leasePmt', 'label': 'Monthly Lease Payment Offer ($)', 'value': '489'}, {'id': 'leaseTerm', 'label': 'Lease Term (Months)', 'value': '36'}, {'id': 'resalePct', 'label': 'Expected Resale Value After 3 Yrs (% of Price)', 'value': '55'}],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var price = inp.price, down = inp.down, apr = inp.apr, buyTerm = Math.max(12, inp.buyTerm);
  var leasePmt = inp.leasePmt, leaseTerm = Math.max(12, inp.leaseTerm), resalePct = inp.resalePct;
  // Old engine bakes in 7% sales tax on the financed amount and a $495 lease-end fee.
  var fin = Math.max(0, price * 1.07 - down);
  var buyPmt = pmt(fin, apr, buyTerm);
  var r = apr / 100 / 12, bal = fin;
  for (var k = 0; k < leaseTerm; k++){ var intr = bal * r; bal = Math.max(0, bal - (buyPmt - intr)); }
  var resale = price * (resalePct / 100);
  var equity = resale - bal;
  var netBuy = down + buyPmt * leaseTerm - equity;
  var netLease = down + leasePmt * leaseTerm + 495;
  var diff = netLease - netBuy;
  return [[leaseTerm + '-Mo Net Cost of Buying', money(netBuy)],
          [leaseTerm + '-Mo Net Cost of Leasing', money(netLease)],
          ['Financial Winner', (diff >= 0 ? 'Buying Saves ' : 'Leasing Saves ') + money(Math.abs(diff))],
          ['Monthly Payment Diff', money(buyPmt) + ' vs ' + money(leasePmt)],
          ['Lease vs buy comparison', {table: {headers: ['3-Year Comparison Metric', 'Buy / Finance', 'Lease Vehicle'], rows: [
            ['Monthly Payment', money(buyPmt) + '/mo', money(leasePmt) + '/mo'],
            ['Total Cash Outlay (' + leaseTerm + ' Mos + Down)', money(down + buyPmt * leaseTerm), money(netLease)],
            ['Vehicle Value / Equity at Month ' + leaseTerm, '+' + money(equity) + ' Net Equity', '$0 (Turned In)'],
            ['True Net Cost Over ' + leaseTerm + ' Months', money(netBuy), money(netLease)]]}}]];
}
''',
 'how': '''<p>Leasing and buying look very different once you count what you own at the end. Buying costs the down payment plus every monthly loan payment over the comparison period, minus the equity left in the car — its resale value less the loan balance still owed. Leasing costs the upfront cash plus every lease payment plus a $495 lease-end fee, and leaves you with nothing to sell.</p>
<p>The monthly loan payment uses the standard amortization formula on the amount financed, which here includes 7% sales tax on the purchase price less the down payment. The remaining loan balance after the lease term is found by running that payment month by month against the interest charged, which is why the equity figure is exact rather than an estimate.</p>
<p>Leasing usually wins on monthly cash flow and loses on total cost if you would have kept the car, because the buyer ends up owning an asset worth thousands. It can still be the right choice if you drive few miles, want a new car every three years, and value the lower payment — just compare the true net cost, not the monthly payment alone.</p>
<p>Example: On a $42,000 car with $3,500 down, a 6.49% APR 60-month loan, a $489 monthly lease offer over 36 months, and a 55% expected resale value, buying costs $27,781.85 net over 36 months while leasing costs $21,599.00 — so leasing saves $6,182.85.</p>''',
 'test': [{'inp': {'price': 42000, 'down': 3500, 'apr': 6.49, 'buyTerm': 60, 'leasePmt': 489, 'leaseTerm': 36, 'resalePct': 55}, 'expect': [['36-Mo Net Cost of Buying', '$27,781.85'], ['36-Mo Net Cost of Leasing', '$21,599.00'], ['Financial Winner', 'Leasing Saves $6,182.85'], ['Monthly Payment Diff', '$810.63 vs $489.00']]}, {'inp': {'price': 58000, 'down': 4000, 'apr': 5.99, 'buyTerm': 60, 'leasePmt': 599, 'leaseTerm': 36, 'resalePct': 48}, 'expect': [['36-Mo Net Cost of Buying', '$41,881.38'], ['36-Mo Net Cost of Leasing', '$26,059.00'], ['Financial Winner', 'Leasing Saves $15,822.38'], ['Monthly Payment Diff', '$1,122.19 vs $599.00']]}],
}

CATKEY = 'auto'
