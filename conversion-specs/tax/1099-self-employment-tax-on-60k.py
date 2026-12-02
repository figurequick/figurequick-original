SPEC = {
 'slug': '1099-self-employment-tax-on-60k',
 'title': '1099 Self-Employment Tax on $60,000 Income',
 'seo_title': '1099 Self-Employment Tax on $60,000 (2026)',
 'desc': 'See your exact Schedule C net profit, 15.3% SE tax, 20% QBI deduction, and quarterly 1040-ES tax payment on $60,000 of 1099 income.',
 'blurb': 'Schedule C net profit, 15.3% SE tax, 20% QBI deduction, and quarterly 1040-ES payment on $60,000 of 1099 income.',
 'base': 'self-employment-tax-calculator',
 'fields': [
   {'id': 'gross', 'label': 'Annual Gross 1099 / Self-Employed Revenue ($)', 'value': '60000'},
   {'id': 'writeoffs', 'label': 'Schedule C Business Write-Offs ($)', 'value': '7200'},
   {'id': 'stdDed', 'label': 'Filing Status Standard Deduction', 'type': 'select', 'value': '14600',
    'options': [[14600, 'Single ($14,600 Standard Deduction)'], [29200, 'Married Filing Jointly ($29,200)'], [21900, 'Head of Household ($21,900)']]},
   {'id': 'stateRate', 'label': 'State Income Tax Rate (%)', 'value': '4.5'},
   {'id': 'credits', 'label': 'Estimated Tax Credits / Withholding Paid ($)', 'value': '0'},
 ],
 'test': [
   {'inp': {'gross': 60000, 'writeoffs': 7200, 'stdDed': 14600, 'stateRate': 4.5, 'credits': 0},
    'expect': [['Quarterly IRS + State Est.', '$3,098.81/qtr'], ['Net Take-Home Profit', '$40,404.76'], ['Self-Employment FICA (15.3%)', '$7,460.40'], ['20% QBI Tax Deduction', '$9,813.96']]},
   {'inp': {'gross': 120000, 'writeoffs': 20000, 'stdDed': 29200, 'stateRate': 5, 'credits': 1000},
    'expect': [['Quarterly IRS + State Est.', '$5,740.52/qtr'], ['Net Take-Home Profit', '$77,037.91'], ['Self-Employment FICA (15.3%)', '$14,129.55'], ['20% QBI Tax Deduction', '$18,587.05']]},
 ],
}

CATKEY = 'tax'
