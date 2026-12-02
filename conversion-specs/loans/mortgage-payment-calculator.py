SPEC = {
 'slug': 'mortgage-payment-calculator', 'title': 'Mortgage Calculator',
 'seo_title': 'Mortgage Payment Calculator (2026)',
 'desc': 'Calculate exact monthly mortgage principal & interest (P&I), property taxes, home insurance, HOA dues, PMI cutoff, and lifetime interest.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Calculate your monthly mortgage payment with taxes, PMI, and amortization.',
 'fields': [{'id': 'price', 'label': 'Home Purchase Price ($)', 'value': '425000'}, {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '20'}, {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.25'}, {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed'], ['10', '10-Year Fixed']]}, {'id': 'taxes', 'label': 'Annual Property Taxes ($)', 'value': '5100'}, {'id': 'insurance', 'label': 'Annual Homeowners Insurance ($)', 'value': '1650'}, {'id': 'hoa', 'label': 'Monthly HOA Dues ($)', 'value': '0'}],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var price = inp.price, downPct = inp.downPct, rate = inp.rate, term = parseFloat(inp.term);
  var taxes = inp.taxes, insurance = inp.insurance, hoa = inp.hoa;
  var down = price * downPct / 100, principal = Math.max(0, price - down);
  var n = Math.max(1, term) * 12;
  var pi = pmt(principal, rate, n);
  var taxM = taxes / 12, insM = insurance / 12;
  var pmi = downPct < 20 ? principal * 0.0065 / 12 : 0;
  var total = pi + taxM + insM + pmi + hoa;
  var interest = Math.max(0, pi * n - principal);
  function pctOf(v){ return total > 0 ? (v / total * 100).toFixed(1) + '%' : '0.0%'; }
  return [['Total Monthly Payment', money(total)],
          ['Loan Principal', money(principal)],
          ['Monthly Taxes, Ins & HOA', money(taxM + insM + hoa + pmi)],
          ['Total Lifetime Interest', money(interest)],
          ['Payment breakdown', {table: {headers: ['Payment Component', 'Monthly Amount', 'Annual Total', '% of Monthly Payment'], rows: [
            ['Principal & Interest (P&I)', money(pi), money(pi * 12), pctOf(pi)],
            ['Property Taxes (Escrow)', money(taxM), money(taxes), pctOf(taxM)],
            ['Homeowners Insurance', money(insM), money(insurance), pctOf(insM)],
            ['Private Mortgage Insurance (PMI)', money(pmi), money(pmi * 12), downPct < 20 ? 'Drops off at 80% LTV' : '0% (Waived)'],
            ['HOA Dues', money(hoa), money(hoa * 12), pctOf(hoa)],
            ['Total Monthly PITI + HOA', money(total), money(total * 12), '100.0%']]}}]];
}
''',
 'how': '''<p>Your monthly mortgage payment is more than just principal and interest. The standard payment formula is M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), where P is the amount borrowed, r is the monthly interest rate, and n is the number of payments. On top of that, most lenders collect property taxes and homeowners insurance every month into escrow, and add HOA dues if the home is in an association.</p>
<p>If your down payment is under 20%, the lender also adds private mortgage insurance (PMI), here estimated at 0.65% of the loan amount per year. PMI drops off once you reach 20% equity, so a smaller down payment costs you twice: a bigger loan and a monthly PMI charge. Putting 20% down avoids PMI entirely.</p>
<p>The total lifetime interest is what the loan really costs: a $340,000 loan at 6.25% over 30 years costs about $413,638 in interest alone. A 15-year term nearly halves that interest, but raises the monthly payment sharply. Extra principal payments are the cheapest way to cut lifetime interest, because every extra dollar reduces the balance that all future interest is charged on.</p><p>The number that matters for your budget is the total monthly payment, not just principal and interest. Taxes, insurance, and PMI are collected with the mortgage payment every month, so a home that looks affordable on the loan payment alone can still stretch a budget once escrow is added. Before locking in a price, compare the total payment against your take-home pay and check whether a slightly larger down payment would remove PMI.</p><p>Worked example: a $300,000 home with a 10% down payment ($30,000) leaves a $270,000 loan. At 6.5% over 30 years, principal and interest come to <b>$1,706.58</b> a month. Add $300.00 a month for property taxes ($3,600 a year), $100.00 for insurance ($1,200 a year), and $146.25 of PMI, and the total payment is <b>$2,252.83</b> a month, with <b>$344,370.12</b> of lifetime interest.</p><p>Learn more in our guide: <a href="./how-to-calculate-a-mortgage-payment.html">How to Calculate a Mortgage Payment</a>.</p><p>Learn more in our guide: <a href="./how-much-house-can-i-afford.html">How Much House Can I Afford?</a>.</p>''',
 'test': [{'inp': {'price': 425000, 'downPct': 20, 'rate': 6.25, 'term': '30', 'taxes': 5100, 'insurance': 1650, 'hoa': 0}, 'expect': [['Total Monthly Payment', '$2,655.94'], ['Loan Principal', '$340,000.00'], ['Monthly Taxes, Ins & HOA', '$562.50'], ['Total Lifetime Interest', '$413,637.85']]}, {'inp': {'price': 320000, 'downPct': 5, 'rate': 6.5, 'term': '30', 'taxes': 3800, 'insurance': 1400, 'hoa': 0}, 'expect': [['Total Monthly Payment', '$2,519.49'], ['Loan Principal', '$304,000.00'], ['Monthly Taxes, Ins & HOA', '$598.00'], ['Total Lifetime Interest', '$387,735.24']]}],
}

CATKEY = 'real-estate'
