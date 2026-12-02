SPEC = {
 'slug': 'take-home-pay-calculator',
 'title': 'Take-Home Pay Calculator',
 'desc': 'Work out your take-home pay: subtract federal and state tax and other deductions from gross salary to see annual and monthly net pay.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Work out take-home pay — gross salary minus taxes and deductions.',
 'fields': [
   {'id': 'salary', 'label': 'Gross Annual Salary ($)', 'value': '60000'},
   {'id': 'federalTax', 'label': 'Federal Tax Rate (%)', 'value': '15'},
   {'id': 'stateTax', 'label': 'State Tax Rate (%)', 'value': '5'},
   {'id': 'otherDeductions', 'label': 'Other Deductions ($ / year)', 'value': '2400'},
 ],
 'js': r'''function calc(inp){
  var taxes = inp.salary*(inp.federalTax+inp.stateTax)/100;
  var net = inp.salary - taxes - inp.otherDeductions;
  return [['Annual Take-Home Pay', money(net)],
          ['Monthly Take-Home Pay', money(net/12)],
          ['Total Annual Taxes', money(taxes)]];
}''',
 'how': '''<p>Take-home pay is gross salary minus everything taken out before it reaches you. Total Annual Taxes is the salary times the federal and state tax rates combined, and Annual Take-Home Pay is the salary minus those taxes and minus other annual deductions. Monthly Take-Home Pay is the annual net divided by 12.</p>
<p>The tax rates here are flat percentages you enter — they are a simple estimate, not a tax calculation, because real tax depends on brackets, filing status, and deductions that vary by person. Enter the effective rates that match your situation for a realistic estimate.</p>
<p>Use the monthly figure for budgeting: it is the amount that actually lands each month to cover housing, food, and everything else. If the monthly take-home pay is lower than expected, the gap is usually the tax rates — a raise that pushes income into a higher bracket does not raise take-home pay by the full raise.</p>
<p>Example: On a $60,000 salary with 15% federal tax, 5% state tax, and $2,400 a year of other deductions, total taxes are $12,000.00 and take-home pay is $45,600.00 a year, or $3,800.00 a month.</p>''',
 'test': [
   {'inp': {'salary': 60000, 'federalTax': 15, 'stateTax': 5, 'otherDeductions': 2400},
    'expect': [['Annual Take-Home Pay', '$45,600.00'], ['Monthly Take-Home Pay', '$3,800.00'], ['Total Annual Taxes', '$12,000.00']]},
   {'inp': {'salary': 45000, 'federalTax': 12, 'stateTax': 4, 'otherDeductions': 1200},
    'expect': [['Annual Take-Home Pay', '$36,600.00'], ['Monthly Take-Home Pay', '$3,050.00'], ['Total Annual Taxes', '$7,200.00']]},
 ],
}

CATKEY = 'real-estate'
