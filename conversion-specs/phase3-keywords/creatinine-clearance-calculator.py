SPEC = {
 'slug': 'creatinine-clearance-calculator', 'title': 'Creatinine Clearance Calculator',
 'seo_title': 'Creatinine Clearance Calculator (2026)',
 'desc': 'Free creatinine clearance calculator: estimate kidney function with the Cockcroft-Gault equation from age, weight, sex, and serum creatinine.',
 'catname': 'Fitness & Health Calculators', 'catpage': 'fitness-health-calculators.html',
 'niche': 'Health & Fitness',
 'blurb': 'Estimate creatinine clearance with the Cockcroft-Gault equation.',
 'fields': [{'id': 'age', 'label': 'Age (Years)', 'value': '65'}, {'id': 'weight', 'label': 'Body Weight (kg)', 'value': '70'}, {'id': 'scr', 'label': 'Serum Creatinine (mg/dL)', 'value': '1.2'}, {'id': 'sex', 'label': 'Sex', 'type': 'select', 'value': 'male', 'options': [['male', 'Male'], ['female', 'Female']]}],
 'js': r'''
function calc(inp){
  var age = parseFloat(inp.age), wt = parseFloat(inp.weight), scr = parseFloat(inp.scr);
  var crcl = (140 - age) * wt / (72 * scr);
  if (inp.sex === 'female') crcl *= 0.85;
  var band;
  if (crcl >= 90) band = 'Normal (90–120)';
  else if (crcl >= 60) band = 'Mildly reduced (60–89)';
  else if (crcl >= 30) band = 'Moderately reduced (30–59)';
  else if (crcl >= 15) band = 'Severely reduced (15–29)';
  else band = 'Kidney failure (below 15)';
  return [['Creatinine Clearance', num(crcl, 1) + ' mL/min'],
          ['Interpretation', band]];
}
''',
 'how': '''<p>Creatinine clearance is an estimate of how much blood the kidneys filter each minute, worked out from the creatinine in a blood test. The Cockcroft-Gault equation is CrCl = (140 &minus; age) &times; weight in kg / (72 &times; serum creatinine in mg/dL), multiplied by 0.85 for women, because women on average have less muscle mass and so produce less creatinine.</p>
<p>The result is read against the usual bands: 90 to 120 mL/min is normal, 60 to 89 is mildly reduced, 30 to 59 is moderately reduced, 15 to 29 is severely reduced, and below 15 is kidney failure. A single low value is not a diagnosis — kidney disease is only diagnosed when the value stays below 60 for at least three months, or when there are other signs of kidney damage.</p>
<p>Creatinine clearance assumes stable kidney function and a steady creatinine level, so it is less reliable during acute illness, in pregnancy, and in people with very high or low muscle mass. To convert pounds to kilograms, divide by 2.2; to convert creatinine from micromoles per litre, divide by 88.4.</p><p>Worked example: a 65-year-old man weighing 70 kg with a serum creatinine of 1.2 mg/dL has a creatinine clearance of (140 &minus; 65) &times; 70 / (72 &times; 1.2) = <b>60.8 mL/min</b>, which is <b>mildly reduced (60–89)</b>.</p>''',
 'test': [{'inp': {'age': 65, 'weight': 70, 'scr': 1.2, 'sex': 'male'}, 'expect': [['Creatinine Clearance', '60.8 mL/min'], ['Interpretation', 'Mildly reduced (60–89)']]}, {'inp': {'age': 50, 'weight': 80, 'scr': 1.0, 'sex': 'male'}, 'expect': [['Creatinine Clearance', '100.0 mL/min'], ['Interpretation', 'Normal (90–120)']]}, {'inp': {'age': 80, 'weight': 60, 'scr': 1.5, 'sex': 'female'}, 'expect': [['Creatinine Clearance', '28.3 mL/min'], ['Interpretation', 'Severely reduced (15–29)']]}],
}

CATKEY = 'health'
