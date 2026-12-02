SPEC = {
 'slug': 'llc-vs-scorp-tax-on-175k-profit',
 'title': 'LLC vs S-Corp Tax Savings on $175,000 Net Profit',
 'seo_title': 'LLC vs S-Corp Tax on $175,000 Profit (2026)',
 'desc': 'Calculate how much 15.3% self-employment FICA tax you save on $175,000 in annual business profit by electing S-Corp status.',
 'blurb': 'FICA tax saved on $175,000 of annual business profit by electing S-Corp status.',
 'base': 'llc-vs-scorp-tax-calculator',
 'fields': [
   {'id': 'profit', 'label': 'Annual Net Business Profit (Before Salary) ($)', 'value': '175000'},
   {'id': 'salary', 'label': 'Reasonable S-Corp Owner W-2 Salary ($)', 'value': '73500'},
   {'id': 'adminCost', 'label': 'Annual S-Corp Payroll & Tax Return Cost ($)', 'value': '1800'},
   {'id': 'taxRate', 'label': 'Effective Federal + State Income Tax Rate (%)', 'value': '22'},
 ],
 'test': [
   {'inp': {'profit': 175000, 'salary': 73500, 'adminCost': 1800, 'taxRate': 22},
    'expect': [['Net Annual S-Corp Savings', '$11,681.21/yr'], ['Tax-Free FICA Distribution', '$99,700.00'], ['Sole Prop / LLC SE Tax', '$24,726.71'], ['S-Corp Payroll FICA Tax', '$11,245.50']]},
   {'inp': {'profit': 200000, 'salary': 84000, 'adminCost': 1800, 'taxRate': 22},
    'expect': [['Net Annual S-Corp Savings', '$11,610.70/yr'], ['Tax-Free FICA Distribution', '$114,200.00'], ['Sole Prop / LLC SE Tax', '$26,262.70'], ['S-Corp Payroll FICA Tax', '$12,852.00']]},
 ],
}

CATKEY = 'tax'
