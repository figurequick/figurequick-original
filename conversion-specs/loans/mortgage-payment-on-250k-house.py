SPEC = {
 'slug': 'mortgage-payment-on-250k-house', 'title': 'Monthly Mortgage Payment on a $250,000 House',
 'seo_title': 'Mortgage Payment on a $250,000 House (2026)',
 'desc': 'See the exact monthly mortgage payment, property taxes, homeowners insurance, and 20% vs 5% down payment breakdown on a $250,000 home.',
 'blurb': 'Monthly mortgage payment on a $250,000 house with 20% down at 6.25% APR.',
 'fields': [{'id': 'price', 'label': 'Home Purchase Price ($)', 'value': '250000'}, {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '20'}, {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.25'}, {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed'], ['10', '10-Year Fixed']]}, {'id': 'taxes', 'label': 'Annual Property Taxes ($)', 'value': '3000'}, {'id': 'insurance', 'label': 'Annual Homeowners Insurance ($)', 'value': '1650'}, {'id': 'hoa', 'label': 'Monthly HOA Dues ($)', 'value': '0'}],
 'test': [{'inp': {'price': 250000, 'downPct': 20, 'rate': 6.25, 'term': '30', 'taxes': 3000, 'insurance': 1650, 'hoa': 0}, 'expect': [['Total Monthly Payment', '$1,618.93'], ['Loan Principal', '$200,000.00'], ['Monthly Taxes, Ins & HOA', '$387.50'], ['Total Lifetime Interest', '$243,316.38']]}, {'inp': {'price': 250000, 'downPct': 20, 'rate': 6.75, 'term': '30', 'taxes': 3000, 'insurance': 1650, 'hoa': 0}, 'expect': [['Total Monthly Payment', '$1,684.70'], ['Loan Principal', '$200,000.00'], ['Monthly Taxes, Ins & HOA', '$387.50'], ['Total Lifetime Interest', '$266,990.63']]}],
 'base': 'mortgage-payment-calculator',
}

CATKEY = 'real-estate'
