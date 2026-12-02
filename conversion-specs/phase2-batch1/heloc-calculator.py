SPEC = {
 'slug': 'heloc-calculator',
 'title': 'HELOC Calculator',
 'seo_title': 'HELOC Calculator',
 'desc': 'Figure out your HELOC credit limit, available credit, interest-only payment during the draw period, and repayment payment.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'See how much you can borrow with a HELOC and what each phase of the loan costs.',
 'fields': [
   {'id': 'homeValue', 'label': 'Current Home Value ($)', 'value': '500000'},
   {'id': 'mortgageBalance', 'label': 'Current Mortgage Balance ($)', 'value': '300000'},
   {'id': 'maxLtv', 'label': 'Maximum Combined LTV (%)', 'value': '80'},
   {'id': 'drawAmount', 'label': 'Amount You Plan to Draw ($)', 'value': '50000'},
   {'id': 'rate', 'label': 'HELOC Interest Rate (%)', 'value': '8.5'},
   {'id': 'repayYears', 'label': 'Repayment Period (years)', 'value': '20'},
 ],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var value = inp.homeValue, bal = inp.mortgageBalance, ltv = inp.maxLtv;
  var draw = inp.drawAmount, rate = inp.rate, repay = Math.max(1, inp.repayYears);
  var maxCredit = Math.max(0, value * ltv / 100 - bal);
  var available = Math.max(0, maxCredit - draw);
  var ioPay = draw * rate / 100 / 12;
  var repayPay = pmt(draw, rate, repay * 12);
  return [['Maximum HELOC Credit Line', money(maxCredit)],
          ['Available Credit After Draw', money(available)],
          ['Interest-Only Payment (Draw Period)', money(ioPay) + '/mo'],
          ['Monthly Payment (Repayment Period)', money(repayPay) + '/mo']];
}
''',
 'how': '''<p>A home equity line of credit (HELOC) lets you borrow against the equity in your home, up to a combined loan-to-value limit: Maximum Credit Line = Home Value &times; Max LTV &minus; Current Mortgage Balance. At an 80% limit, a $500,000 home with a $300,000 mortgage leaves a $100,000 line. You only pay interest on what you actually draw, not on the full line.</p>
<p>A HELOC has two phases. During the draw period you can borrow and usually pay interest only — Draw &times; Rate / 12 — which keeps the monthly cost low but does not reduce the balance. Once the repayment period starts, the balance is amortized like a normal loan: M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), and the payment jumps because it now includes principal.</p>
<p>That jump is the part to plan for. An interest-only payment of $354 a month on a $50,000 draw becomes about $434 a month in repayment, and the rate is usually variable, so the payment can move. Only draw what you need, and check that the repayment-period payment fits your budget before you borrow.</p>
<p>Example: On a $350,000 home with a $200,000 mortgage and an 85% limit, the maximum credit line is $97,500.00; drawing $40,000 at 7.5% leaves $57,500.00 available, with an interest-only payment of $250.00 a month rising to $370.80 a month in repayment over 15 years.</p>''',
 'test': [
   {'inp': {'homeValue': 500000, 'mortgageBalance': 300000, 'maxLtv': 80, 'drawAmount': 50000, 'rate': 8.5, 'repayYears': 20},
    'expect': [['Maximum HELOC Credit Line', '$100,000.00'], ['Available Credit After Draw', '$50,000.00'],
               ['Interest-Only Payment (Draw Period)', '$354.17/mo'], ['Monthly Payment (Repayment Period)', '$433.91/mo']]},
   {'inp': {'homeValue': 350000, 'mortgageBalance': 200000, 'maxLtv': 85, 'drawAmount': 40000, 'rate': 7.5, 'repayYears': 15},
    'expect': [['Maximum HELOC Credit Line', '$97,500.00'], ['Available Credit After Draw', '$57,500.00'],
               ['Interest-Only Payment (Draw Period)', '$250.00/mo'], ['Monthly Payment (Repayment Period)', '$370.80/mo']]},
 ],
}

CATKEY = 'real-estate'
