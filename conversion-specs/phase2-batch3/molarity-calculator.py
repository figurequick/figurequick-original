SPEC = {
 'slug': 'molarity-calculator',
 'title': 'Molarity Calculator',
 'desc': 'Work out molarity from moles and volume, or find moles from mass and molar mass, with this free molarity calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Find molarity from moles and litres, and moles from mass.',
 'fields': [
   {'id': 'moles', 'label': 'Moles (mol)', 'value': '2'},
   {'id': 'volume', 'label': 'Volume (L)', 'value': '0.5'},
   {'id': 'mass', 'label': 'Mass (g)', 'value': '58.44'},
   {'id': 'molar_mass', 'label': 'Molar mass (g/mol)', 'value': '58.44'},
 ],
 'js': r'''function calc(inp){
  var n = +inp.moles, v = +inp.volume, m = +inp.mass, mm = +inp.molar_mass;
  if(!(v > 0)){ return [['Result', 'Enter a volume greater than zero.']]; }
  if(!(mm > 0)){ return [['Result', 'Enter a molar mass greater than zero.']]; }
  var molarity = n / v;
  var molesFromMass = m / mm;
  return [['Molarity (mol/L)', num(molarity, 2)], ['Moles from mass (mol)', num(molesFromMass, 2)]];
}''',
 'how': '''<p>Molarity is the concentration of a solution: how many moles of solute are dissolved in each litre of solution. The formula is molarity equals moles divided by volume in litres, and the result is in moles per litre, written mol/L. A 2 mol/L solution is twice as concentrated as a 1 mol/L one.</p>
<p>If you know the mass instead of the moles, divide the mass in grams by the molar mass in grams per mole to get the moles first. That is the second line this calculator shows, so you can go straight from a weighed sample to the moles it contains.</p>
<p>A practical tip is to keep the units straight: volume must be in litres, not millilitres, so divide millilitres by 1,000 before you enter them. Using millilitres by mistake makes the molarity come out a thousand times too large.</p>
<p>Example: Dissolving 2 moles in 0.5 litres gives a molarity of 4.00 mol/L.</p>''',
 'test': [
   {'inp': {'moles': 2, 'volume': 0.5, 'mass': 58.44, 'molar_mass': 58.44},
    'expect': [['Molarity (mol/L)', '4.00'], ['Moles from mass (mol)', '1.00']]},
   {'inp': {'moles': 0.5, 'volume': 2, 'mass': 10, 'molar_mass': 40},
    'expect': [['Molarity (mol/L)', '0.25'], ['Moles from mass (mol)', '0.25']]},
   {'inp': {'moles': 1, 'volume': 4, 'mass': 100, 'molar_mass': 25},
    'expect': [['Molarity (mol/L)', '0.25'], ['Moles from mass (mol)', '4.00']]},
 ],
}

CATKEY = 'ecommerce'
