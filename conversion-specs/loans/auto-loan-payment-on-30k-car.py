SPEC = {
 'slug': 'auto-loan-payment-on-30k-car', 'title': 'Monthly Car Payment on a $30,000 Auto Loan',
 'seo_title': 'Car Payment on a $30,000 Auto Loan (2026)',
 'desc': 'Calculate the exact monthly car payment, sales tax, trade-in credit, and total interest on a $30,000 vehicle. Compare 36, 48, 60 & 72 month terms instantly.',
 'blurb': 'Monthly car payment on a $30,000 auto loan over 60 months at 6.49% APR.',
 'fields': [{'id': 'price', 'label': 'Vehicle Negotiated Price ($)', 'value': '30000'}, {'id': 'down', 'label': 'Cash Down Payment ($)', 'value': '3600'}, {'id': 'tradeValue', 'label': 'Trade-In Vehicle Value ($)', 'value': '0'}, {'id': 'tradePayoff', 'label': 'Loan Payoff Owed on Trade-In ($)', 'value': '0'}, {'id': 'apr', 'label': 'Auto Loan APR (%)', 'value': '6.49'}, {'id': 'term', 'label': 'Loan Term (Months)', 'type': 'select', 'value': '60', 'options': [['36', '36 Months (3 Years)'], ['48', '48 Months (4 Years)'], ['60', '60 Months (5 Years)'], ['72', '72 Months (6 Years)'], ['84', '84 Months (7 Years)']]}, {'id': 'taxPct', 'label': 'Sales Tax & Registration Fees (%)', 'value': '7.0'}],
 'test': [{'inp': {'price': 30000, 'down': 3600, 'tradeValue': 0, 'tradePayoff': 0, 'apr': 6.49, 'term': '60', 'taxPct': 7.0}, 'expect': [['Monthly Car Payment', '$557.50/mo'], ['Total Amount Financed', '$28,500.00'], ['Total Loan Interest', '$4,950.10'], ['Net Trade-In + Down Equity', '$3,600.00']]}, {'inp': {'price': 30000, 'down': 3600, 'tradeValue': 0, 'tradePayoff': 0, 'apr': 6.99, 'term': '60', 'taxPct': 7.0}, 'expect': [['Monthly Car Payment', '$564.20/mo'], ['Total Amount Financed', '$28,500.00'], ['Total Loan Interest', '$5,351.98'], ['Net Trade-In + Down Equity', '$3,600.00']]}],
 'base': 'auto-loan-calculator',
}

CATKEY = 'auto'
