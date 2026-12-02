SPEC = {
 'slug': 'density-calculator',
 'title': 'Density Calculator',
 'desc': 'Work out density from mass and volume, or rearrange the formula to find the mass or volume, with this free density calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Find density from mass and volume, with the formula rearranged both ways.',
 'fields': [
   {'id': 'mass', 'label': 'Mass (g)', 'value': '100'},
   {'id': 'volume', 'label': 'Volume (cm³)', 'value': '25'},
 ],
 'js': r'''function calc(inp){
  var m = +inp.mass, v = +inp.volume;
  if(!(v > 0)){ return [['Result', 'Enter a volume greater than zero.']]; }
  if(!(m >= 0)){ return [['Result', 'Enter a mass of zero or more.']]; }
  var d = m / v;
  return [['Density (g/cm³)', num(d, 2)], ['Mass of a 100 cm³ sample (g)', num(d * 100, 2)], ['Volume of a 100 g sample (cm³)', num(100 / d, 2)]];
}''',
 'how': '''<p>Density is how much mass is packed into a given volume, and the formula is density equals mass divided by volume. With mass in grams and volume in cubic centimetres, the result is in grams per cubic centimetre. A higher number means the same-sized piece weighs more.</p>
<p>The same formula rearranges two ways. Multiply the density by a volume to get the mass of that much material, or divide a mass by the density to get the volume it would fill. The calculator shows both rearrangements for a 100-unit sample, so you can scale the result to any size by multiplying.</p>
<p>Density is what decides whether something floats or sinks in water, which has a density of about 1 g/cm³: anything denser sinks, anything less dense floats. It is also the quickest way to check whether a metal sample is what it claims to be, since each pure material has its own density.</p>
<p>Example: A sample with a mass of 100 grams and a volume of 25 cm³ has a density of 4.00 g/cm³.</p>''',
 'test': [
   {'inp': {'mass': 100, 'volume': 25},
    'expect': [['Density (g/cm³)', '4.00'], ['Mass of a 100 cm³ sample (g)', '400.00'], ['Volume of a 100 g sample (cm³)', '25.00']]},
   {'inp': {'mass': 50, 'volume': 200},
    'expect': [['Density (g/cm³)', '0.25'], ['Mass of a 100 cm³ sample (g)', '25.00'], ['Volume of a 100 g sample (cm³)', '400.00']]},
   {'inp': {'mass': 270, 'volume': 100},
    'expect': [['Density (g/cm³)', '2.70'], ['Mass of a 100 cm³ sample (g)', '270.00'], ['Volume of a 100 g sample (cm³)', '37.04']]},
 ],
}

CATKEY = 'ecommerce'
