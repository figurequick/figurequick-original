SPEC = {
 'slug': 'llc-vs-scorp-tax-on-80k-profit',
 'title': 'LLC vs S-Corp Tax Savings on $80,000 Net Profit',
 'seo_title': 'LLC vs S-Corp Tax on $80,000 Profit (2026)',
 'desc': 'Calculate how much 15.3% self-employment FICA tax you save on $80,000 in annual business profit by electing S-Corp status.',
 'blurb': 'FICA tax saved on $80,000 of annual business profit by electing S-Corp status.',
 'base': 'llc-vs-scorp-tax-calculator',
 'fields': [
   {'id': 'profit', 'label': 'Annual Net Business Profit (Before Salary) ($)', 'value': '80000'},
   {'id': 'salary', 'label': 'Reasonable S-Corp Owner W-2 Salary ($)', 'value': '33600'},
   {'id': 'adminCost', 'label': 'Annual S-Corp Payroll & Tax Return Cost ($)', 'value': '1800'},
   {'id': 'taxRate', 'label': 'Effective Federal + State Income Tax Rate (%)', 'value': '22'},
 ],
 'test': [
   {'inp': {'profit': 80000, 'salary': 33600, 'adminCost': 1800, 'taxRate': 22},
    'expect': [['Net Annual S-Corp Savings', '$4,362.84/yr'], ['Tax-Free FICA Distribution', '$44,600.00'], ['Sole Prop / LLC SE Tax', '$11,303.64'], ['S-Corp Payroll FICA Tax', '$5,140.80']]},
   {'inp': {'profit': 200000, 'salary': 84000, 'adminCost': 1800, 'taxRate': 22},
    'expect': [['Net Annual S-Corp Savings', '$11,610.70/yr'], ['Tax-Free FICA Distribution', '$114,200.00'], ['Sole Prop / LLC SE Tax', '$26,262.70'], ['S-Corp Payroll FICA Tax', '$12,852.00']]},
 ],
}

CATKEY = 'tax'
