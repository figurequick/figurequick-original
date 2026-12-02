SPEC = {
 'slug': 'llc-vs-scorp-tax-calculator',
 'title': 'LLC vs S-Corp Tax Calculator',
 'seo_title': 'LLC vs S-Corp Tax Calculator (2026)',
 'desc': 'See how much 15.3% FICA tax you save each year by splitting business profit into a reasonable W-2 S-Corp salary and K-1 distributions.',
 'catname': 'Tax & S-Corp Strategy Calculators',
 'catpage': 'tax-calculators.html',
 'niche': 'Tax & S-Corp Strategy',
 'blurb': 'See how much 15.3% FICA tax you save by splitting profit into a reasonable S-Corp salary and K-1 distributions.',
 'fields': [
   {'id': 'profit', 'label': 'Annual Net Business Profit (Before Salary) ($)', 'value': '140000'},
   {'id': 'salary', 'label': 'Reasonable S-Corp Owner W-2 Salary ($)', 'value': '60000'},
   {'id': 'adminCost', 'label': 'Annual S-Corp Payroll & Tax Return Cost ($)', 'value': '1800'},
   {'id': 'taxRate', 'label': 'Effective Federal + State Income Tax Rate (%)', 'value': '22'},
 ],
 'js': r'''
function calc(inp){
  function m(v){ return (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}); }
  var r = Math.min(inp.profit, inp.salary);
  var c = Math.max(0, inp.profit - r - inp.adminCost);
  var t = inp.profit * 0.9235;
  var s = Math.min(t, 168600) * 0.124 + t * 0.029;
  var l = Math.min(r, 168600) * 0.124 + r * 0.029;
  var o = Math.max(0, s - l);
  var u = o - inp.adminCost;
  var d = inp.profit * 0.8 * (inp.taxRate / 100);
  return [['Net Annual S-Corp Savings', m(u) + '/yr'],
          ['Tax-Free FICA Distribution', m(c)],
          ['Sole Prop / LLC SE Tax', m(s)],
          ['S-Corp Payroll FICA Tax', m(l)],
          ['LLC vs S-Corp comparison', {table: {headers: ['Tax Category', 'Single-Member LLC / Sole Prop', 'S-Corp Election (1120-S)', 'S-Corp Advantage'], rows: [
            ['W-2 Owner Salary', '$0 (All Owner Draw)', m(r), 'Subject to FICA'],
            ['K-1 Owner Distribution', m(inp.profit), m(c), 'Exempt from 15.3% FICA'],
            ['Self-Employment / Payroll FICA Tax', m(s), m(l), 'Saves ' + m(o)],
            ['Payroll Software & 1120-S CPA Cost', '$0', m(inp.adminCost), '-' + m(inp.adminCost)],
            ['Est. Income Tax (After 20% QBI)', m(d), m(d), 'Pass-through taxed'],
            ['Net Annual S-Corp Tax Savings', '-', '-', m(u) + '/yr']]}}]];
}
''',
 'how': '''<p>As a sole proprietor or single-member LLC, you pay 15.3% self-employment tax on 92.35% of your entire net profit: 12.4% Social Security on the first $168,600 plus 2.9% Medicare on all of it. An S-Corp election changes only what the tax applies to. You pay yourself a reasonable W-2 salary — the IRS requires market-rate pay for the work you do, usually around 40–50% of net profit — and FICA applies to that salary alone. The rest of the profit comes out as a K-1 distribution, which is exempt from self-employment tax entirely.</p>
<p>The saving is the FICA tax on the distribution minus the cost of running the S-Corp: payroll software and the 1120-S tax return, typically around $1,800 a year. Income tax itself is the same either way, because an S-Corp is still a pass-through — the calculator estimates it at your effective rate on 80% of profit, reflecting the 20% QBI deduction. On $140,000 of profit with a $60,000 salary, the FICA saving is about $10,601, leaving about $8,801 a year after costs.</p>
<p>S-Corps usually only pay off once net profit is above roughly $65,000 a year; below that, the payroll and filing costs eat the saving. And the salary has to be defensible — paying yourself an unreasonably low salary to dodge FICA is the fastest way to attract an IRS audit, so keep it in line with what someone else would be paid for the same job.</p>
<p>Example: With $140,000 in annual profit, a $60,000 owner salary, and $1,800 in annual payroll and tax-return costs, the S-Corp election saves $8,801.37 a year net — $19,781.37 in sole-prop/LLC self-employment tax versus $9,180.00 in S-Corp payroll FICA tax — leaving a $78,200.00 tax-free FICA distribution.</p>
<p>Learn more in our guide: <a href="./llc-vs-s-corp.html">LLC vs S-Corp</a>.</p>''',
 'test': [
   {'inp': {'profit': 140000, 'salary': 60000, 'adminCost': 1800, 'taxRate': 22},
    'expect': [['Net Annual S-Corp Savings', '$8,801.37/yr'], ['Tax-Free FICA Distribution', '$78,200.00'],
               ['Sole Prop / LLC SE Tax', '$19,781.37'], ['S-Corp Payroll FICA Tax', '$9,180.00']]},
   {'inp': {'profit': 200000, 'salary': 84000, 'adminCost': 1800, 'taxRate': 22},
    'expect': [['Net Annual S-Corp Savings', '$11,610.70/yr'], ['Tax-Free FICA Distribution', '$114,200.00'],
               ['Sole Prop / LLC SE Tax', '$26,262.70'], ['S-Corp Payroll FICA Tax', '$12,852.00']]},
   {'inp': {'profit': 80000, 'salary': 40000, 'adminCost': 1500, 'taxRate': 24},
    'expect': [['Net Annual S-Corp Savings', '$3,683.64/yr'], ['Tax-Free FICA Distribution', '$38,500.00'],
               ['Sole Prop / LLC SE Tax', '$11,303.64'], ['S-Corp Payroll FICA Tax', '$6,120.00']]},
 ],
}

CATKEY = 'tax'
