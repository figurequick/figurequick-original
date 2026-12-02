SPEC = {
 'slug': 'rental-property-roi-calculator', 'title': 'Rental Property ROI Calculator',
 'seo_title': 'Rental Property ROI Calculator (2026)',
 'desc': 'Analyze investment properties with exact Net Operating Income (NOI), Cap Rate, DSCR, Vacancy & Maintenance reserves, and Cash-on-Cash ROI.',
 'catname': 'Real Estate & Mortgages Calculators', 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': "Work out a rental property's cash flow, cap rate, and cash-on-cash return.",
 'fields': [{'id': 'price', 'label': 'Property Purchase Price ($)', 'value': '320000'}, {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '20'}, {'id': 'rate', 'label': 'Mortgage Interest Rate (30-Yr) (%)', 'value': '6.75'}, {'id': 'rent', 'label': 'Gross Monthly Rent (All Units) ($)', 'value': '2850'}, {'id': 'vacancy', 'label': 'Vacancy Allowance (%)', 'value': '5'}, {'id': 'maintPct', 'label': 'Repairs, CapEx & Property Mgmt (%)', 'value': '15'}, {'id': 'taxIns', 'label': 'Annual Property Tax + Insurance ($)', 'value': '4600'}],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var price = inp.price, downPct = inp.downPct, rate = inp.rate, rent = inp.rent;
  var vac = inp.vacancy, maint = inp.maintPct, taxIns = inp.taxIns;
  var down = price * downPct / 100, closing = price * 0.03, cashIn = down + closing;
  var loan = Math.max(0, price - down);
  var mort = pmt(loan, rate, 360);
  var effRent = rent * (1 - vac / 100);
  var exp = rent * (maint / 100) + taxIns / 12;
  var noiM = effRent - exp, noiY = noiM * 12;
  var cfM = noiM - mort, cfY = cfM * 12;
  var cap = price > 0 ? noiY / price * 100 : 0;
  var coc = cashIn > 0 ? cfY / cashIn * 100 : 0;
  return [['Monthly Net Cash Flow', money(cfM) + '/mo'],
          ['Cash-on-Cash Return', coc.toFixed(2) + '%'],
          ['Cap Rate (Unlevered)', cap.toFixed(2) + '%'],
          ['Monthly Mortgage P&I', money(mort)],
          ['Rental breakdown', {table: {headers: ['Rental Income & Expense Line', 'Monthly', 'Annual', 'Metric / Note'], rows: [
            ['Effective Gross Rent (After ' + vac + '% Vacancy)', money(effRent), money(effRent * 12), 'Gross: ' + money(rent) + '/mo'],
            ['Taxes, Insurance, Repairs & Mgmt', '-' + money(exp), '-' + money(exp * 12), maint + '% Maint + Tax/Ins'],
            ['Net Operating Income (NOI)', money(noiM), money(noiY), 'Cap Rate: ' + cap.toFixed(2) + '%'],
            ['Mortgage Principal & Interest', '-' + money(mort), '-' + money(mort * 12), rate + '% APR (30-Yr)'],
            ['Net Pre-Tax Cash Flow', money(cfM), money(cfY), 'Cash-on-Cash: ' + coc.toFixed(2) + '%']]}}]];
}
''',
 'how': '''<p>A rental property is judged on the cash it produces after every cost. Start with the gross rent, subtract a vacancy allowance (5% is about 18 empty days a year), then subtract operating costs — repairs, capital expenses, property management, taxes, and insurance. What is left is the net operating income (NOI). Divide NOI by the purchase price to get the cap rate, which measures the property's return before any mortgage.</p>
<p>Cash-on-cash return is the stricter test for a leveraged purchase: annual cash flow after the mortgage payment, divided by the cash you actually put in (down payment plus roughly 3% in closing costs). Lenders also watch the debt service coverage ratio — NOI divided by the annual mortgage payment — and usually want it at 1.20 or higher.</p>
<p>A property can have a healthy cap rate and still lose money month to month if the mortgage is too large, so check both numbers. Raising the down payment improves cash flow but lowers cash-on-cash return, because more of your own money is tied up in the deal.</p>
<p>Example: A $320,000 property with 20% down, a 6.75% 30-year mortgage, $2,850 in monthly rent, a 5% vacancy allowance, 15% for repairs and management, and $4,600 a year in tax and insurance nets $236.26 a month in cash flow, a 3.85% cash-on-cash return, and a 7.11% cap rate.</p>''',
 'test': [{'inp': {'price': 320000, 'downPct': 20, 'rate': 6.75, 'rent': 2850, 'vacancy': 5, 'maintPct': 15, 'taxIns': 4600}, 'expect': [['Monthly Net Cash Flow', '$236.26/mo'], ['Cash-on-Cash Return', '3.85%'], ['Cap Rate (Unlevered)', '7.11%'], ['Monthly Mortgage P&I', '$1,660.41']]}, {'inp': {'price': 650000, 'downPct': 25, 'rate': 6.85, 'rent': 6800, 'vacancy': 6, 'maintPct': 18, 'taxIns': 8400}, 'expect': [['Monthly Net Cash Flow', '$1,273.61/mo'], ['Cash-on-Cash Return', '8.40%'], ['Cap Rate (Unlevered)', '8.25%'], ['Monthly Mortgage P&I', '$3,194.39']]}],
}

CATKEY = 'real-estate'
