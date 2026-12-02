SPEC = {
 'slug': 'mortgage-payment-on-450k-house', 'title': 'Monthly Mortgage Payment on a $450,000 House',
 'seo_title': 'Mortgage Payment on a $450,000 House (2026)',
 'desc': 'See the exact monthly mortgage payment, property taxes, homeowners insurance, and 20% vs 5% down payment breakdown on a $450,000 home.',
 'blurb': 'Monthly mortgage payment on a $450,000 house with 20% down at 6.25% APR.',
 'fields': [{'id': 'price', 'label': 'Home Purchase Price ($)', 'value': '450000'}, {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '20'}, {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.25'}, {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed'], ['10', '10-Year Fixed']]}, {'id': 'taxes', 'label': 'Annual Property Taxes ($)', 'value': '5400'}, {'id': 'insurance', 'label': 'Annual Homeowners Insurance ($)', 'value': '1650'}, {'id': 'hoa', 'label': 'Monthly HOA Dues ($)', 'value': '0'}],
 'test': [{'inp': {'price': 450000, 'downPct': 20, 'rate': 6.25, 'term': '30', 'taxes': 5400, 'insurance': 1650, 'hoa': 0}, 'expect': [['Total Monthly Payment', '$2,804.08'], ['Loan Principal', '$360,000.00'], ['Monthly Taxes, Ins & HOA', '$587.50'], ['Total Lifetime Interest', '$437,969.49']]}, {'inp': {'price': 450000, 'downPct': 20, 'rate': 6.75, 'term': '30', 'taxes': 5400, 'insurance': 1650, 'hoa': 0}, 'expect': [['Total Monthly Payment', '$2,922.45'], ['Loan Principal', '$360,000.00'], ['Monthly Taxes, Ins & HOA', '$587.50'], ['Total Lifetime Interest', '$480,583.13']]}],
 'base': 'mortgage-payment-calculator',
}

CATKEY = 'real-estate'
