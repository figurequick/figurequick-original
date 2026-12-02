SPEC = {
 'slug': 'house-affordability-calculator',
 'title': 'House Affordability Calculator',
 'seo_title': 'House Affordability Calculator',
 'desc': 'Find out how much house you can afford from your income, debts, down payment, rate, taxes, and insurance using the 28/36 rules.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'See the most house your income can carry, using the 28/36 affordability rules.',
 'fields': [
   {'id': 'annualIncome', 'label': 'Annual Gross Income ($)', 'value': '120000'},
   {'id': 'monthlyDebts', 'label': 'Other Monthly Debt Payments ($)', 'value': '400'},
   {'id': 'downPayment', 'label': 'Down Payment Saved ($)', 'value': '60000'},
   {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.5'},
   {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed']]},
   {'id': 'annualTaxes', 'label': 'Annual Property Taxes ($)', 'value': '4800'},
   {'id': 'annualInsurance', 'label': 'Annual Homeowners Insurance ($)', 'value': '1800'},
   {'id': 'monthlyHoa', 'label': 'Monthly HOA Dues ($)', 'value': '0'},
 ],
 'js': r'''
function calc(inp){
  var income = inp.annualIncome, debts = inp.monthlyDebts, down = inp.downPayment;
  var rate = inp.rate, term = parseFloat(inp.term);
  var escrow = inp.annualTaxes / 12 + inp.annualInsurance / 12 + inp.monthlyHoa;
  var grossMo = income / 12;
  var maxHousing = grossMo * 0.28;
  var maxTotalDebt = grossMo * 0.36;
  var allowed = Math.min(maxHousing, Math.max(0, maxTotalDebt - debts));
  var piAvail = Math.max(0, allowed - escrow);
  var r = rate / 100 / 12, n = Math.max(1, term) * 12;
  var maxLoan = r === 0 ? piAvail * n : piAvail * (1 - Math.pow(1 + r, -n)) / r;
  var maxPrice = maxLoan + down;
  return [['Max Monthly Housing Payment (28% Rule)', money(allowed)],
          ['Max Home Price', money(maxPrice)],
          ['Max Loan Amount', money(maxLoan)],
          ['Max Total Monthly Debt (36% Rule)', money(maxTotalDebt)]];
}
''',
 'how': '''<p>The 28/36 rules are the classic affordability screen lenders use. The 28% rule says housing costs — principal, interest, taxes, insurance, and HOA — should stay under 28% of your gross monthly income. The 36% rule says all debts together, housing plus car loans, student loans, and cards, should stay under 36%. This calculator takes the smaller of the two limits, so a heavy debt load lowers the house you can afford.</p>
<p>Taxes, insurance, and HOA come out of the housing budget first, because they are fixed monthly costs on top of the loan. What is left is the principal-and-interest payment you can carry, and the maximum loan is that payment run backwards through the amortization formula: Loan = Payment &times; (1 &minus; (1 + r)<sup>&minus;n</sup>) / r. Add your down payment and you get the maximum home price.</p>
<p>These are ceilings, not targets. A $120,000 income supports about a $416,000 home at 6.5% with $60,000 down, but buying at the ceiling leaves no slack for repairs, rate changes, or a smaller paycheck. Most buyers are more comfortable a step below the maximum, especially if the home needs work or the income is variable.</p>
<p>Example: On $85,000 of annual income with $650 of other monthly debts, $40,000 saved for a down payment, a 7% rate over 30 years, $3,600 of annual taxes, $1,500 of insurance, and $100 of monthly HOA dues, the maximum monthly housing payment is $1,900.00 and the maximum home price is $246,672.91.</p>
<p>Learn more in our guide: <a href="./how-much-house-can-i-afford.html">How Much House Can I Afford?</a>.</p>''',
 'test': [
   {'inp': {'annualIncome': 120000, 'monthlyDebts': 400, 'downPayment': 60000, 'rate': 6.5, 'term': '30', 'annualTaxes': 4800, 'annualInsurance': 1800, 'monthlyHoa': 0},
    'expect': [['Max Monthly Housing Payment (28% Rule)', '$2,800.00'], ['Max Home Price', '$415,974.34'],
               ['Max Loan Amount', '$355,974.34'], ['Max Total Monthly Debt (36% Rule)', '$3,600.00']]},
   {'inp': {'annualIncome': 85000, 'monthlyDebts': 650, 'downPayment': 40000, 'rate': 7.0, 'term': '30', 'annualTaxes': 3600, 'annualInsurance': 1500, 'monthlyHoa': 100},
    'expect': [['Max Monthly Housing Payment (28% Rule)', '$1,900.00'], ['Max Home Price', '$246,672.91'],
               ['Max Loan Amount', '$206,672.91'], ['Max Total Monthly Debt (36% Rule)', '$2,550.00']]},
 ],
}

CATKEY = 'real-estate'
