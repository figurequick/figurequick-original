SPEC = {
 'slug': 'body-surface-area-calculator',
 'title': 'Body Surface Area Calculator',
 'desc': 'Calculate body surface area (BSA) in square metres with the Mosteller formula from height and weight.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Work out your body surface area in square metres from height and weight.',
 'fields': [
   {'id': 'height', 'label': 'Height (cm)', 'value': '175'},
   {'id': 'weight', 'label': 'Weight (kg)', 'value': '70'},
 ],
 'js': r'''function calc(inp){
  var bsa = Math.sqrt(inp.height * inp.weight / 3600);
  return [['Body surface area', num(bsa, 2) + ' m²'],
          ['Body surface area (square feet)', num(bsa * 10.7639, 2) + ' sq ft']];
}''',
 'how': '''<p>Body surface area (BSA) is the total area of the outside of your body. This calculator uses the Mosteller formula: BSA = square root of (height in centimetres times weight in kilograms divided by 3600). The result is in square metres, and the second line converts it to square feet.</p>
<p>BSA matters because many things scale with surface area rather than weight alone — for example, how much heat the body loses and how some medicines are dosed. A typical adult has a BSA of about 1.7 to 1.9 square metres; taller or heavier people have a larger area.</p>
<p>Measure height without shoes and weight on a reliable scale, in the morning if you want a consistent reading. Small errors in height or weight barely move the result, because the square root smooths them out — a 1 kg error changes the BSA by less than 1%.</p>
<p>Example: A person 175 cm tall weighing 70 kg has a body surface area of 1.84 m², or 19.86 sq ft.</p>''',
 'test': [
   {'inp': {'height': 175, 'weight': 70},
    'expect': [['Body surface area', '1.84 m²'], ['Body surface area (square feet)', '19.86 sq ft']]},
   {'inp': {'height': 160, 'weight': 55},
    'expect': [['Body surface area', '1.56 m²'], ['Body surface area (square feet)', '16.83 sq ft']]},
 ],
}

CATKEY = 'health'
