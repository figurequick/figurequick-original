SPEC = {
 'slug': 'sba-business-loan-calculator', 'title': 'SBA Business Loan Calculator',
 'seo_title': 'SBA Business Loan Calculator (2026)',
 'desc': 'Calculate monthly commercial loan payments, SBA origination fees, net disbursed capital, and interest saved with extra principal payments.',
 'catname': 'Small Business Finance Calculators', 'catpage': 'small-business-calculators.html',
 'niche': 'Small Business Finance',
 'blurb': 'Calculate monthly payments on an SBA or small business loan, including fees and extra payments.',
 'fields': [{'id': 'amount', 'label': 'Business Loan Amount ($)', 'value': '150000'}, {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '9.25'}, {'id': 'years', 'label': 'Loan Term (Years)', 'value': '10'}, {'id': 'feePct', 'label': 'Origination / SBA Guarantee Fee (%)', 'value': '2.5'}, {'id': 'extra', 'label': 'Extra Monthly Principal Payment ($)', 'value': '0'}],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var amount = inp.amount, rate = inp.rate, years = Math.max(1, inp.years);
  var feePct = inp.feePct, extra = inp.extra;
  var months = years * 12;
  var base = pmt(amount, rate, months);
  var fee = amount * (feePct / 100), net = amount - fee;
  var stdInt = base * months - amount;
  var bal = amount, intPaid = 0, mos = 0, mr = rate / 100 / 12;
  while (bal > 0.01 && mos < months){
    var intr = bal * mr; intPaid += intr;
    var prin = Math.min(bal, base - intr + extra);
    bal -= prin; mos++;
  }
  var saved = Math.max(0, stdInt - intPaid);
  return [['Monthly Loan Payment', money(base + extra)],
          ['Net Funding Disbursed', money(net)],
          ['Total Interest Cost', money(intPaid)],
          ['Actual Payoff Time', (mos / 12).toFixed(1) + ' Years'],
          ['SBA loan comparison', {table: {headers: ['SBA Loan Metric', 'Standard Schedule', 'With Extra Payment', 'Impact'], rows: [
            ['Gross Loan Principal', money(amount), money(amount), 'Upfront Fee: ' + money(fee)],
            ['Monthly Payment', money(base), money(base + extra), '+' + money(extra) + '/mo extra'],
            ['Payoff Duration', months + ' months (' + years + ' yrs)', mos + ' months (' + (mos / 12).toFixed(1) + ' yrs)', (months - mos) + ' mos faster'],
            ['Total Interest Paid', money(stdInt), money(intPaid), 'Saves ' + money(saved)],
            ['Total Repayment (Principal + Interest)', money(amount + stdInt), money(amount + intPaid), 'APR: ' + rate + '%']]}}]];
}
''',
 'how': '''<p>An SBA or small business loan payment is calculated with the standard amortization formula: M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), where P is the loan amount, r is the monthly rate, and n is the number of monthly payments. The origination or SBA guarantee fee is taken out of the loan upfront, so the cash you actually receive is the loan amount minus that fee.</p>
<p>Extra principal payments go straight to the balance, which cuts the interest charged in every following month and shortens the loan. This calculator runs the payment month by month with your extra payment included, so the payoff time and total interest shown are the real figures for that payment plan, not an estimate.</p>
<p>Lenders also look at debt service coverage: your annual loan payments should be covered at least 1.25 times by the business's net operating income. If the payment shown here is more than 80% of your annual operating income, the loan is likely to strain the business.</p>
<p>Example: A $150,000 loan at 9.25% over 10 years with a 2.5% fee costs $1,920.49 per month, disburses $146,250.00 after the fee, and costs $80,458.90 in total interest over the full 10.0 years.</p>''',
 'test': [{'inp': {'amount': 150000, 'rate': 9.25, 'years': 10, 'feePct': 2.5, 'extra': 0}, 'expect': [['Monthly Loan Payment', '$1,920.49'], ['Net Funding Disbursed', '$146,250.00'], ['Total Interest Cost', '$80,458.90'], ['Actual Payoff Time', '10.0 Years']]}, {'inp': {'amount': 75000, 'rate': 8, 'years': 5, 'feePct': 1.5, 'extra': 200}, 'expect': [['Monthly Loan Payment', '$1,720.73'], ['Net Funding Disbursed', '$73,875.00'], ['Total Interest Cost', '$13,905.19'], ['Actual Payoff Time', '4.3 Years']]}],
}

CATKEY = 'small-business'
