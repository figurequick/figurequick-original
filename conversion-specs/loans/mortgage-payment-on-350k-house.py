SPEC = {
 'slug': 'mortgage-payment-on-350k-house', 'title': 'Monthly Mortgage Payment on a $350,000 House',
 'seo_title': 'Mortgage Payment on a $350,000 House (2026)',
 'desc': 'See the exact monthly mortgage payment, property taxes, homeowners insurance, and 20% vs 5% down payment breakdown on a $350,000 home.',
 'blurb': 'Monthly mortgage payment on a $350,000 house with 20% down at 6.25% APR.',
 'fields': [{'id': 'price', 'label': 'Home Purchase Price ($)', 'value': '350000'}, {'id': 'downPct', 'label': 'Down Payment (%)', 'value': '20'}, {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.25'}, {'id': 'term', 'label': 'Loan Term (years)', 'type': 'select', 'value': '30', 'options': [['30', '30-Year Fixed'], ['20', '20-Year Fixed'], ['15', '15-Year Fixed'], ['10', '10-Year Fixed']]}, {'id': 'taxes', 'label': 'Annual Property Taxes ($)', 'value': '4200'}, {'id': 'insurance', 'label': 'Annual Homeowners Insurance ($)', 'value': '1650'}, {'id': 'hoa', 'label': 'Monthly HOA Dues ($)', 'value': '0'}],
 'test': [{'inp': {'price': 350000, 'downPct': 20, 'rate': 6.25, 'term': '30', 'taxes': 4200, 'insurance': 1650, 'hoa': 0}, 'expect': [['Total Monthly Payment', '$2,211.51'], ['Loan Principal', '$280,000.00'], ['Monthly Taxes, Ins & HOA', '$487.50'], ['Total Lifetime Interest', '$340,642.94']]}, {'inp': {'price': 350000, 'downPct': 20, 'rate': 6.75, 'term': '30', 'taxes': 4200, 'insurance': 1650, 'hoa': 0}, 'expect': [['Total Monthly Payment', '$2,303.57'], ['Loan Principal', '$280,000.00'], ['Monthly Taxes, Ins & HOA', '$487.50'], ['Total Lifetime Interest', '$373,786.88']]}],
 'base': 'mortgage-payment-calculator',
}

CATKEY = 'real-estate'
