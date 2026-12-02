SPEC = {
 'slug': 'auto-loan-calculator', 'title': 'Auto Loan Calculator',
 'seo_title': 'Auto Loan Payment Calculator (2026)',
 'desc': 'Calculate your exact monthly car payment factoring in cash down, trade-in payoff equity, state sales tax credit, and loan APR.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Calculate your auto loan payment with trade-in equity and sales tax.',
 'fields': [{'id': 'price', 'label': 'Vehicle Negotiated Price ($)', 'value': '38000'}, {'id': 'down', 'label': 'Cash Down Payment ($)', 'value': '4000'}, {'id': 'tradeValue', 'label': 'Trade-In Vehicle Value ($)', 'value': '8000'}, {'id': 'tradePayoff', 'label': 'Loan Payoff Owed on Trade-In ($)', 'value': '6000'}, {'id': 'apr', 'label': 'Auto Loan APR (%)', 'value': '6.49'}, {'id': 'term', 'label': 'Loan Term (Months)', 'type': 'select', 'value': '60', 'options': [['36', '36 Months (3 Years)'], ['48', '48 Months (4 Years)'], ['60', '60 Months (5 Years)'], ['72', '72 Months (6 Years)'], ['84', '84 Months (7 Years)']]}, {'id': 'taxPct', 'label': 'Sales Tax & Registration Fees (%)', 'value': '7'}],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var price = inp.price, down = inp.down, tradeVal = inp.tradeValue, payoff = inp.tradePayoff;
  var apr = inp.apr, term = Math.max(12, parseFloat(inp.term)), taxPct = inp.taxPct;
  var equity = tradeVal - payoff;
  var tax = Math.max(0, price - tradeVal) * (taxPct / 100);
  var fin = Math.max(0, price + tax - down - equity);
  var pmtM = pmt(fin, apr, term);
  var interest = Math.max(0, pmtM * term - fin);
  var totalCost = price + tax + interest;
  return [['Monthly Car Payment', money(pmtM) + '/mo'],
          ['Total Amount Financed', money(fin)],
          ['Total Loan Interest', money(interest)],
          ['Net Trade-In + Down Equity', money(down + equity)],
          ['Purchase breakdown', {table: {headers: ['Auto Purchase Breakdown', 'Amount', 'Impact'], rows: [
            ['Negotiated Vehicle Price', money(price), 'Base price'],
            ['Sales Tax & Registration (' + taxPct + '%)', '+' + money(tax), 'Calculated after trade-in credit'],
            ['Cash Down Payment', '-' + money(down), 'Reduces principal'],
            ['Net Trade-In Equity (' + money(tradeVal) + ' \u2212 ' + money(payoff) + ')', (equity >= 0 ? '-' : '+') + money(Math.abs(equity)), equity >= 0 ? 'Reduces loan' : 'Rolled into loan'],
            ['Net Financed Loan Principal', money(fin), money(pmtM) + '/mo for ' + term + ' mos'],
            ['Total Interest Over Loan Term', money(interest), 'Total Vehicle Cost: ' + money(totalCost)]]}}]];
}
''',
 'how': '''<p>Your car payment is set by the amount actually financed, not the sticker price. The amount financed is the negotiated price plus sales tax — charged on the price after any trade-in credit in most states — minus your cash down payment and any positive equity in the trade-in. If you owe more on the trade-in than it is worth, that negative equity is rolled into the new loan instead.</p>
<p>The monthly payment uses the standard loan formula, M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), with P as the financed amount, r as the monthly APR, and n as the number of months. Total interest is the monthly payment times the number of months, minus the amount financed.</p>
<p>A longer term lowers the monthly payment but raises the total interest sharply, and can leave you owing more than the car is worth for years. A bigger down payment or a trade-in with real equity is the most direct way to cut both the payment and the interest.</p><p>Settle the vehicle price before you talk about monthly payments: a dealer can hit almost any payment target by stretching the term, while the total interest quietly climbs. Negative equity is the other trap to watch, because rolling an old loan balance into a new one means you start out owing more than the car is worth. A pre-approval from your own bank gives you a rate to compare against the dealer's offer.</p><p>Worked example: a $30,000 car with $3,000 down and a trade-in worth $5,000 against a $4,000 payoff leaves $1,000 of trade equity. Sales tax of 6% on the $25,000 after the trade-in credit is $1,500, so the amount financed is <b>$27,500.00</b>. At 7% APR over 60 months the payment is <b>$544.53</b> a month and the total interest is <b>$5,171.98</b>.</p>''',
 'test': [{'inp': {'price': 38000, 'down': 4000, 'tradeValue': 8000, 'tradePayoff': 6000, 'apr': 6.49, 'term': '60', 'taxPct': 7}, 'expect': [['Monthly Car Payment', '$667.05/mo'], ['Total Amount Financed', '$34,100.00'], ['Total Loan Interest', '$5,922.76'], ['Net Trade-In + Down Equity', '$6,000.00']]}, {'inp': {'price': 54000, 'down': 5000, 'tradeValue': 18000, 'tradePayoff': 11000, 'apr': 5.99, 'term': '72', 'taxPct': 7}, 'expect': [['Monthly Car Payment', '$737.61/mo'], ['Total Amount Financed', '$44,520.00'], ['Total Loan Interest', '$8,588.27'], ['Net Trade-In + Down Equity', '$12,000.00']]}],
}

CATKEY = 'auto'
