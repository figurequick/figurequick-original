SPEC = {
 'slug': 'llc-vs-scorp-tax-on-350k-profit',
 'title': 'LLC vs S-Corp Tax Savings on $350,000 Net Profit',
 'seo_title': 'LLC vs S-Corp Tax on $350,000 Profit (2026)',
 'desc': 'Calculate how much 15.3% self-employment FICA tax you save on $350,000 in annual business profit by electing S-Corp status.',
 'blurb': 'FICA tax saved on $350,000 of annual business profit by electing S-Corp status.',
 'base': 'llc-vs-scorp-tax-calculator',
 'fields': [
   {'id': 'profit', 'label': 'Annual Net Business Profit (Before Salary) ($)', 'value': '350000'},
   {'id': 'salary', 'label': 'Reasonable S-Corp Owner W-2 Salary ($)', 'value': '147000'},
   {'id': 'adminCost', 'label': 'Annual S-Corp Payroll & Tax Return Cost ($)', 'value': '1800'},
   {'id': 'taxRate', 'label': 'Effective Federal + State Income Tax Rate (%)', 'value': '22'},
 ],
 'test': [
   {'inp': {'profit': 350000, 'salary': 147000, 'adminCost': 1800, 'taxRate': 22},
    'expect': [['Net Annual S-Corp Savings', '$5,988.93/yr'], ['Tax-Free FICA Distribution', '$201,200.00'], ['Sole Prop / LLC SE Tax', '$30,279.93'], ['S-Corp Payroll FICA Tax', '$22,491.00']]},
   {'inp': {'profit': 200000, 'salary': 84000, 'adminCost': 1800, 'taxRate': 22},
    'expect': [['Net Annual S-Corp Savings', '$11,610.70/yr'], ['Tax-Free FICA Distribution', '$114,200.00'], ['Sole Prop / LLC SE Tax', '$26,262.70'], ['S-Corp Payroll FICA Tax', '$12,852.00']]},
 ],
}

CATKEY = 'tax'
