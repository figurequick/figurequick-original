SPEC = {
 'slug': '1099-self-employment-tax-on-110k',
 'title': '1099 Self-Employment Tax on $110,000 Income',
 'seo_title': '1099 Self-Employment Tax on $110,000 (2026)',
 'desc': 'See your exact Schedule C net profit, 15.3% SE tax, 20% QBI deduction, and quarterly 1040-ES tax payment on $110,000 of 1099 income.',
 'blurb': 'Schedule C net profit, 15.3% SE tax, 20% QBI deduction, and quarterly 1040-ES payment on $110,000 of 1099 income.',
 'base': 'self-employment-tax-calculator',
 'fields': [
   {'id': 'gross', 'label': 'Annual Gross 1099 / Self-Employed Revenue ($)', 'value': '110000'},
   {'id': 'writeoffs', 'label': 'Schedule C Business Write-Offs ($)', 'value': '13200'},
   {'id': 'stdDed', 'label': 'Filing Status Standard Deduction', 'type': 'select', 'value': '14600',
    'options': [[14600, 'Single ($14,600 Standard Deduction)'], [29200, 'Married Filing Jointly ($29,200)'], [21900, 'Head of Household ($21,900)']]},
   {'id': 'stateRate', 'label': 'State Income Tax Rate (%)', 'value': '4.5'},
   {'id': 'credits', 'label': 'Estimated Tax Credits / Withholding Paid ($)', 'value': '0'},
 ],
 'test': [
   {'inp': {'gross': 110000, 'writeoffs': 13200, 'stdDed': 14600, 'stateRate': 4.5, 'credits': 0},
    'expect': [['Quarterly IRS + State Est.', '$6,349.96/qtr'], ['Net Take-Home Profit', '$71,400.15'], ['Self-Employment FICA (15.3%)', '$13,677.40'], ['20% QBI Tax Deduction', '$17,992.26']]},
   {'inp': {'gross': 120000, 'writeoffs': 20000, 'stdDed': 29200, 'stateRate': 5, 'credits': 1000},
    'expect': [['Quarterly IRS + State Est.', '$5,740.52/qtr'], ['Net Take-Home Profit', '$77,037.91'], ['Self-Employment FICA (15.3%)', '$14,129.55'], ['20% QBI Tax Deduction', '$18,587.05']]},
 ],
}

CATKEY = 'tax'
