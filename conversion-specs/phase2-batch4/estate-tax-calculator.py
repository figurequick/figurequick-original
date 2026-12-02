SPEC = {
 'slug': 'estate-tax-calculator',
 'title': 'Estate Tax Calculator',
 'desc': 'Estimate the tax on an estate from its total value, the exemption you enter, and the tax rate you enter.',
 'catname': 'Tax & S-Corp Strategy Calculators',
 'catpage': 'tax-calculators.html',
 'niche': 'Tax & S-Corp Strategy',
 'blurb': 'Estimate the tax on an estate from its value, exemption, and rate.',
 'fields': [
   {'id': 'estateValue', 'label': 'Total Estate Value ($)', 'value': '20000000'},
   {'id': 'exemption', 'label': 'Exemption ($)', 'value': '0'},
   {'id': 'taxRate', 'label': 'Tax Rate (%)', 'value': '40'},
 ],
 'js': r'''function calc(inp){
  var E = Number(inp.estateValue), X = Number(inp.exemption), R = Number(inp.taxRate);
  var taxable = Math.max(0, E - X);
  var tax = taxable * (R / 100);
  return [['Taxable Estate', money(taxable)], ['Estimated Estate Tax', money(tax)]];
}''',
 'how': '''<p>Start with the total value of the estate, then subtract the exemption you enter to get the taxable estate. The estimated estate tax is the taxable estate multiplied by the tax rate you enter, divided by 100. If the exemption is larger than the estate value, the taxable estate is zero and so is the estimated tax.</p>
<p>Both the exemption and the tax rate are inputs you control, because they vary by situation and can change over time. The default rate of 40% is only a starting point for the estimate — enter the rate that applies to your situation instead of treating the default as the correct rate. The same goes for the exemption: enter the amount that applies to you, or leave it at zero to see the tax on the full estate value.</p>
<p>The result is a simple estimate, not a tax filing or a valuation. An estate's real value depends on how each asset is valued, what debts and costs are deducted, and which rules apply at the time — this calculator does none of that work. Use it to get a rough sense of the size of the tax, then take the numbers to a professional for anything that matters.</p>
<p>Example: An estate worth $15,000,000 with a $10,000,000 exemption entered leaves a $5,000,000 taxable estate, and at a 40% rate entered the estimated estate tax is $2,000,000.00.</p>''',
 'test': [
   {'inp': {'estateValue': 20000000, 'exemption': 0, 'taxRate': 40},
    'expect': [['Taxable Estate', '$20,000,000.00'], ['Estimated Estate Tax', '$8,000,000.00']]},
   {'inp': {'estateValue': 15000000, 'exemption': 10000000, 'taxRate': 40},
    'expect': [['Taxable Estate', '$5,000,000.00'], ['Estimated Estate Tax', '$2,000,000.00']]},
   {'inp': {'estateValue': 5000000, 'exemption': 8000000, 'taxRate': 40},
    'expect': [['Taxable Estate', '$0.00'], ['Estimated Estate Tax', '$0.00']]},
   {'inp': {'estateValue': 12000000, 'exemption': 2000000, 'taxRate': 25},
    'expect': [['Taxable Estate', '$10,000,000.00'], ['Estimated Estate Tax', '$2,500,000.00']]},
 ],
}

CATKEY = 'tax'
