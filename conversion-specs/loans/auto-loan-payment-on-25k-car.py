SPEC = {
 'slug': 'auto-loan-payment-on-25k-car', 'title': 'Monthly Car Payment on a $25,000 Auto Loan',
 'seo_title': 'Car Payment on a $25,000 Auto Loan (2026)',
 'desc': 'Calculate the exact monthly car payment, sales tax, trade-in credit, and total interest on a $25,000 vehicle. Compare 36, 48, 60 & 72 month terms instantly.',
 'blurb': 'Monthly car payment on a $25,000 auto loan over 60 months at 6.49% APR.',
 'fields': [{'id': 'price', 'label': 'Vehicle Negotiated Price ($)', 'value': '25000'}, {'id': 'down', 'label': 'Cash Down Payment ($)', 'value': '3000'}, {'id': 'tradeValue', 'label': 'Trade-In Vehicle Value ($)', 'value': '0'}, {'id': 'tradePayoff', 'label': 'Loan Payoff Owed on Trade-In ($)', 'value': '0'}, {'id': 'apr', 'label': 'Auto Loan APR (%)', 'value': '6.49'}, {'id': 'term', 'label': 'Loan Term (Months)', 'type': 'select', 'value': '60', 'options': [['36', '36 Months (3 Years)'], ['48', '48 Months (4 Years)'], ['60', '60 Months (5 Years)'], ['72', '72 Months (6 Years)'], ['84', '84 Months (7 Years)']]}, {'id': 'taxPct', 'label': 'Sales Tax & Registration Fees (%)', 'value': '7.0'}],
 'test': [{'inp': {'price': 25000, 'down': 3000, 'tradeValue': 0, 'tradePayoff': 0, 'apr': 6.49, 'term': '60', 'taxPct': 7.0}, 'expect': [['Monthly Car Payment', '$464.58/mo'], ['Total Amount Financed', '$23,750.00'], ['Total Loan Interest', '$4,125.09'], ['Net Trade-In + Down Equity', '$3,000.00']]}, {'inp': {'price': 25000, 'down': 3000, 'tradeValue': 0, 'tradePayoff': 0, 'apr': 6.99, 'term': '60', 'taxPct': 7.0}, 'expect': [['Monthly Car Payment', '$470.17/mo'], ['Total Amount Financed', '$23,750.00'], ['Total Loan Interest', '$4,459.99'], ['Net Trade-In + Down Equity', '$3,000.00']]}],
 'base': 'auto-loan-calculator',
}

CATKEY = 'auto'
