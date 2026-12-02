SPEC = {
 'slug': 'gfr-calculator', 'title': 'GFR Calculator',
 'seo_title': 'GFR Calculator - CKD-EPI & MDRD (2026)',
 'desc': 'Free GFR calculator: compare kidney function with the CKD-EPI 2021 and MDRD equations side by side, from serum creatinine, age, and sex, with CKD stage.',
 'catname': 'Fitness & Health Calculators', 'catpage': 'fitness-health-calculators.html',
 'niche': 'Health & Fitness',
 'blurb': 'Compare CKD-EPI 2021 and MDRD kidney function estimates side by side.',
 'fields': [{'id': 'scr', 'label': 'Serum Creatinine (mg/dL)', 'value': '1.0'}, {'id': 'age', 'label': 'Age (Years)', 'value': '60'}, {'id': 'sex', 'label': 'Sex', 'type': 'select', 'value': 'female', 'options': [['male', 'Male'], ['female', 'Female']]}, {'id': 'race', 'label': 'Race (MDRD only)', 'type': 'select', 'value': 'other', 'options': [['other', 'Other'], ['black', 'Black']]}],
 'js': r'''
function calc(inp){
  var scr = parseFloat(inp.scr), age = parseFloat(inp.age);
  var female = inp.sex === 'female';
  var k = female ? 0.7 : 0.9, al = female ? -0.241 : -0.302;
  var epi = 142 * Math.pow(Math.min(scr / k, 1), al) * Math.pow(Math.max(scr / k, 1), -1.200) * Math.pow(0.9938, age) * (female ? 1.012 : 1);
  var mdrd = 175 * Math.pow(scr, -1.154) * Math.pow(age, -0.203) * (female ? 0.742 : 1) * (inp.race === 'black' ? 1.212 : 1);
  var stage;
  if (epi >= 90) stage = 'G1 — normal or high (90 or above)';
  else if (epi >= 60) stage = 'G2 — mildly decreased (60–89)';
  else if (epi >= 45) stage = 'G3a — mildly to moderately decreased (45–59)';
  else if (epi >= 30) stage = 'G3b — moderately to severely decreased (30–44)';
  else if (epi >= 15) stage = 'G4 — severely decreased (15–29)';
  else stage = 'G5 — kidney failure (below 15)';
  return [['GFR (CKD-EPI 2021)', num0(epi) + ' mL/min/1.73 m²'],
          ['GFR (MDRD)', num(mdrd, 1) + ' mL/min/1.73 m²'],
          ['CKD Stage', stage]];
}
''',
 'how': '''<p>GFR (glomerular filtration rate) is the standard measure of how well the kidneys filter blood, estimated from a routine serum creatinine test plus age and sex. Two equations are in common use, and this calculator shows both side by side so you can see how they differ. The current standard is the CKD-EPI 2021 creatinine equation, refitted without a race term: GFR = 142 &times; min(Scr/&kappa;, 1)<sup>&alpha;</sup> &times; max(Scr/&kappa;, 1)<sup>&minus;1.200</sup> &times; 0.9938<sup>age</sup> &times; 1.012 if female, where &kappa; is 0.7 for women and 0.9 for men, and &alpha; is &minus;0.241 for women and &minus;0.302 for men.</p>
<p>The older MDRD equation (2006) is GFR = 175 &times; Scr<sup>&minus;1.154</sup> &times; age<sup>&minus;0.203</sup> &times; 0.742 if female &times; 1.212 if Black. It is still quoted in older guidance and in many labs, but it is less accurate than CKD-EPI 2021, especially above 60, and it is the only one of the two that uses a race term — the race choice on this page affects the MDRD result only. The CKD stage shown comes from the CKD-EPI 2021 figure, which is the one current guidelines use.</p>
<p>The result is read in CKD stages: G1 is 90 or above (normal or high), G2 is 60 to 89 (mildly decreased), G3a is 45 to 59, G3b is 30 to 44, G4 is 15 to 29, and G5 is below 15 (kidney failure). Chronic kidney disease is only diagnosed when GFR stays below 60 for at least three months, or when there are other signs of kidney damage, so a single low reading needs repeating before it means anything.</p>
<p>Both equations assume stable creatinine, so they are less reliable during acute illness, in pregnancy, and in people with very high or low muscle mass. If your lab reports creatinine in micromoles per litre, divide by 88.4 to get mg/dL first — for example, 88.4 &micro;mol/L is 1.0 mg/dL.</p><p>Worked example: a 60-year-old woman with serum creatinine 1.0 mg/dL has a CKD-EPI 2021 GFR of <b>64 mL/min/1.73 m&sup2;</b> and an MDRD GFR of <b>56.6 mL/min/1.73 m&sup2;</b>, which is <b>G2 — mildly decreased (60–89)</b>.</p>''',
 'test': [{'inp': {'scr': 1.0, 'age': 60, 'sex': 'female', 'race': 'other'},
           'expect': [['GFR (CKD-EPI 2021)', '64 mL/min/1.73 m²'], ['GFR (MDRD)', '56.6 mL/min/1.73 m²'], ['CKD Stage', 'G2 — mildly decreased (60–89)']]},
          {'inp': {'scr': 1.0, 'age': 50, 'sex': 'male', 'race': 'other'},
           'expect': [['GFR (CKD-EPI 2021)', '92 mL/min/1.73 m²'], ['GFR (MDRD)', '79.1 mL/min/1.73 m²'], ['CKD Stage', 'G1 — normal or high (90 or above)']]},
          {'inp': {'scr': 1.3, 'age': 70, 'sex': 'male', 'race': 'other'},
           'expect': [['GFR (CKD-EPI 2021)', '59 mL/min/1.73 m²'], ['GFR (MDRD)', '54.6 mL/min/1.73 m²'], ['CKD Stage', 'G3a — mildly to moderately decreased (45–59)']]},
          {'inp': {'scr': 1.0, 'age': 60, 'sex': 'female', 'race': 'black'},
           'expect': [['GFR (CKD-EPI 2021)', '64 mL/min/1.73 m²'], ['GFR (MDRD)', '68.5 mL/min/1.73 m²'], ['CKD Stage', 'G2 — mildly decreased (60–89)']]}],
}

CATKEY = 'health'
