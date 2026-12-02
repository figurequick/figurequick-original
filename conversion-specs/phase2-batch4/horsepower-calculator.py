SPEC = {
 'slug': 'horsepower-calculator',
 'title': 'Horsepower Calculator',
 'seo_title': 'Horsepower Calculator',
 'desc': 'Work out engine horsepower from torque in pound-feet and engine speed in RPM using the standard torque-to-horsepower formula.',
 'catname': 'Auto Loan & Lease Calculators',
 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Work out horsepower from torque and RPM.',
 'fields': [
   {'id': 'torque', 'label': 'Torque (lb-ft)', 'value': '300'},
   {'id': 'rpm', 'label': 'Engine Speed (RPM)', 'value': '5000'},
 ],
 'js': r'''function calc(inp){
  var T = Number(inp.torque), R = Number(inp.rpm);
  if(!(T > 0) || !(R > 0)){ return [['Result', 'Please enter positive values for torque and RPM.']]; }
  var hp = T * R / 5252;
  return [['Horsepower', num(hp, 2) + ' hp']];
}''',
 'how': '''<p>Horsepower is torque times speed, converted into horsepower units: HP = torque (lb-ft) × RPM / 5252. The number 5252 is the constant that converts pound-feet per minute into horsepower — it comes from the definition of one horsepower as 33,000 foot-pounds per minute divided by 2π. An engine making 300 lb-ft at 5,000 RPM produces about 285.61 horsepower.</p>
<p>Torque and horsepower describe the same engine in different ways. Torque is the twisting force the engine produces, while horsepower is how fast it can keep producing that force — so horsepower grows with RPM even when torque stays flat. Two engines with the same peak torque can have very different peak horsepower if one revs higher.</p>
<p>Use the torque and RPM from the same point on the engine's curve for a meaningful figure: peak torque at its own RPM gives the horsepower at that RPM, not the engine's peak horsepower. For the peak figure, enter the torque the engine makes at the RPM where horsepower peaks.</p>
<p>Example: An engine making 300 lb-ft of torque at 5,000 RPM produces 285.61 hp.</p>''',
 'test': [
   {'inp': {'torque': 300, 'rpm': 5000},
    'expect': [['Horsepower', '285.61 hp']]},
   {'inp': {'torque': 250, 'rpm': 6000},
    'expect': [['Horsepower', '285.61 hp']]},
   {'inp': {'torque': 400, 'rpm': 4500},
    'expect': [['Horsepower', '342.73 hp']]},
 ],
}

CATKEY = 'auto'
