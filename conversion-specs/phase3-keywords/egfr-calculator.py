SPEC = {
 'slug': 'egfr-calculator', 'title': 'eGFR Calculator',
 'seo_title': 'eGFR Calculator — Kidney Function (2026)',
 'desc': 'Free eGFR calculator: estimate kidney function with the race-free CKD-EPI 2021 equation from serum creatinine, age, and sex.',
 'catname': 'Fitness & Health Calculators', 'catpage': 'fitness-health-calculators.html',
 'niche': 'Health & Fitness',
 'blurb': 'Estimate kidney function with the CKD-EPI 2021 equation.',
 'fields': [{'id': 'scr', 'label': 'Serum Creatinine (mg/dL)', 'value': '1.0'}, {'id': 'age', 'label': 'Age (Years)', 'value': '60'}, {'id': 'sex', 'label': 'Sex', 'type': 'select', 'value': 'female', 'options': [['male', 'Male'], ['female', 'Female']]}],
 'js': r'''
function calc(inp){
  var scr = parseFloat(inp.scr), age = parseFloat(inp.age);
  var female = inp.sex === 'female';
  var k = female ? 0.7 : 0.9, a = female ? -0.241 : -0.302;
  var egfr = 142 * Math.pow(Math.min(scr / k, 1), a) * Math.pow(Math.max(scr / k, 1), -1.200) * Math.pow(0.9938, age) * (female ? 1.012 : 1);
  var stage;
  if (egfr >= 90) stage = 'G1 — normal or high (90 or above)';
  else if (egfr >= 60) stage = 'G2 — mildly decreased (60–89)';
  else if (egfr >= 45) stage = 'G3a — mildly to moderately decreased (45–59)';
  else if (egfr >= 30) stage = 'G3b — moderately to severely decreased (30–44)';
  else if (egfr >= 15) stage = 'G4 — severely decreased (15–29)';
  else stage = 'G5 — kidney failure (below 15)';
  return [['Estimated GFR', num0(egfr) + ' mL/min/1.73 m²'],
          ['CKD Stage', stage]];
}
''',
 'how': '''<p>eGFR (estimated glomerular filtration rate) is the standard way to judge how well the kidneys are filtering blood, worked out from a routine serum creatinine test plus age and sex. The current standard is the CKD-EPI 2021 creatinine equation, refitted without a race term: eGFR = 142 &times; min(Scr/&kappa;, 1)<sup>&alpha;</sup> &times; max(Scr/&kappa;, 1)<sup>&minus;1.200</sup> &times; 0.9938<sup>age</sup> &times; 1.012 if female, where &kappa; is 0.7 for women and 0.9 for men, and &alpha; is &minus;0.241 for women and &minus;0.302 for men.</p>
<p>The result is read in CKD stages: G1 is 90 or above (normal or high), G2 is 60 to 89 (mildly decreased), G3a is 45 to 59, G3b is 30 to 44, G4 is 15 to 29, and G5 is below 15 (kidney failure). Chronic kidney disease is only diagnosed when eGFR stays below 60 for at least three months, or when there are other signs of kidney damage, so a single low reading needs repeating before it means anything.</p>
<p>The equation assumes stable creatinine, so it is less reliable during acute illness, in pregnancy, and in people with very high or low muscle mass. If your lab reports creatinine in micromoles per litre, divide by 88.4 to get mg/dL first — for example, 88.4 &micro;mol/L is 1.0 mg/dL.</p><p>Worked example: a 60-year-old woman with serum creatinine 1.0 mg/dL has Scr/&kappa; = 1.0 / 0.7 = 1.43, so the eGFR is 142 &times; 1.43<sup>&minus;1.200</sup> &times; 0.9938<sup>60</sup> &times; 1.012 = <b>64 mL/min/1.73 m&sup2;</b>, which is <b>G2 — mildly decreased (60–89)</b>.</p>''',
 'test': [{'inp': {'scr': 1.0, 'age': 60, 'sex': 'female'}, 'expect': [['Estimated GFR', '64 mL/min/1.73 m²'], ['CKD Stage', 'G2 — mildly decreased (60–89)']]}, {'inp': {'scr': 1.0, 'age': 50, 'sex': 'male'}, 'expect': [['Estimated GFR', '92 mL/min/1.73 m²'], ['CKD Stage', 'G1 — normal or high (90 or above)']]}, {'inp': {'scr': 1.3, 'age': 70, 'sex': 'male'}, 'expect': [['Estimated GFR', '59 mL/min/1.73 m²'], ['CKD Stage', 'G3a — mildly to moderately decreased (45–59)']]}, {'inp': {'scr': 0.7, 'age': 35, 'sex': 'female'}, 'expect': [['Estimated GFR', '116 mL/min/1.73 m²'], ['CKD Stage', 'G1 — normal or high (90 or above)']]}],
}

CATKEY = 'health'
