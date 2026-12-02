SPEC = {
 'slug': 'ascvd-risk-calculator', 'title': 'ASCVD Risk Calculator',
 'seo_title': 'ASCVD Risk Calculator — 10-Year Risk (2026)',
 'desc': 'Free ASCVD risk calculator: estimate your 10-year risk of a first heart attack or stroke with the 2013 ACC/AHA pooled cohort equations.',
 'catname': 'Fitness & Health Calculators', 'catpage': 'fitness-health-calculators.html',
 'niche': 'Health & Fitness',
 'blurb': 'Estimate your 10-year ASCVD risk with the pooled cohort equations.',
 'fields': [{'id': 'age', 'label': 'Age (Years, 40–79)', 'value': '55'}, {'id': 'sex', 'label': 'Sex', 'type': 'select', 'value': 'male', 'options': [['male', 'Male'], ['female', 'Female']]}, {'id': 'race', 'label': 'Race', 'type': 'select', 'value': 'white', 'options': [['white', 'White or other'], ['black', 'Black or African American']]}, {'id': 'tc', 'label': 'Total Cholesterol (mg/dL)', 'value': '213'}, {'id': 'hdl', 'label': 'HDL Cholesterol (mg/dL)', 'value': '50'}, {'id': 'sbp', 'label': 'Systolic Blood Pressure (mmHg)', 'value': '120'}, {'id': 'treated', 'label': 'Taking Blood Pressure Medicine?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]}, {'id': 'smoker', 'label': 'Current Smoker?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]}, {'id': 'diabetic', 'label': 'Diabetic?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]}],
 'js': r'''
// 2013 ACC/AHA pooled cohort equations (Goff et al., Circulation 2014,
// Table A). Four separate models; coefficients, group mean and baseline
// 10-year survival S10 differ per group. Verified against the guideline's
// own worked example: 55yo, TC 213, HDL 50, SBP 120 untreated, non-smoker,
// non-diabetic -> 2.1% (White women), 3.0% (African American women),
// 5.4% (White men), 6.1% (African American men).
var COEF = {
  white_female: {lnAge: -29.799, lnAge2: 4.884, lnTC: 13.540, lnAgeTC: -3.114, lnHDL: -13.578, lnAgeHDL: 3.149, sbpT: 2.019, sbpU: 1.957, smoker: 7.574, lnAgeSmoker: -1.665, diabetes: 0.661, mean: -29.18, s10: 0.9665},
  aa_female: {lnAge: 17.114, lnTC: 0.940, lnHDL: -18.920, lnAgeHDL: 4.475, sbpT: 29.291, sbpU: 27.820, lnAgeSbpT: -6.432, lnAgeSbpU: -6.087, smoker: 0.691, diabetes: 0.874, mean: 86.61, s10: 0.9533},
  white_male: {lnAge: 12.344, lnTC: 11.853, lnAgeTC: -2.664, lnHDL: -7.990, lnAgeHDL: 1.769, sbpT: 1.797, sbpU: 1.764, smoker: 7.837, lnAgeSmoker: -1.795, diabetes: 0.658, mean: 61.18, s10: 0.9144},
  aa_male: {lnAge: 2.469, lnTC: 0.302, lnHDL: -0.307, sbpT: 1.916, sbpU: 1.809, smoker: 0.549, diabetes: 0.645, mean: 19.54, s10: 0.8954}
};
function calc(inp){
  var age = parseFloat(inp.age);
  if (!(age >= 40 && age <= 79)){
    return [['10-Year ASCVD Risk', 'Not calculated — the equations were derived for ages 40 to 79'],
            ['Risk Category', '—']];
  }
  var tc = parseFloat(inp.tc), hdl = parseFloat(inp.hdl), sbp = parseFloat(inp.sbp);
  var key = (inp.sex === 'female' ? (inp.race === 'black' ? 'aa_female' : 'white_female')
                                  : (inp.race === 'black' ? 'aa_male' : 'white_male'));
  var c = COEF[key];
  var la = Math.log(age), ltc = Math.log(tc), lhdl = Math.log(hdl), lsbp = Math.log(sbp);
  var s = c.lnAge * la + (c.lnAge2 || 0) * la * la + c.lnTC * ltc + (c.lnAgeTC || 0) * la * ltc
        + c.lnHDL * lhdl + (c.lnAgeHDL || 0) * la * lhdl
        + (inp.treated === 'yes' ? c.sbpT : c.sbpU) * lsbp
        + (inp.treated === 'yes' ? (c.lnAgeSbpT || 0) : (c.lnAgeSbpU || 0)) * la * lsbp
        + (inp.smoker === 'yes' ? c.smoker + (c.lnAgeSmoker || 0) * la : 0)
        + (inp.diabetic === 'yes' ? c.diabetes : 0);
  var risk = (1 - Math.pow(c.s10, Math.exp(s - c.mean))) * 100;
  var r1 = Math.round(risk * 10) / 10;
  var cat = r1 < 5 ? 'Low risk (under 5%)' : r1 < 7.5 ? 'Borderline risk (5% to 7.4%)' : r1 < 20 ? 'Intermediate risk (7.5% to 19.9%)' : 'High risk (20% or more)';
  return [['10-Year ASCVD Risk', pct(risk, 1)], ['Risk Category', cat]];
}
''',
 'how': '''<p>ASCVD is atherosclerotic cardiovascular disease — the plaque in the arteries that causes heart attacks and strokes. The pooled cohort equations from the 2013 ACC/AHA guideline estimate the chance of a first hard ASCVD event (a non-fatal heart attack, death from coronary heart disease, or a fatal or non-fatal stroke) in the next 10 years, for adults aged 40 to 79 without established heart disease.</p>
<p>The equations are not one formula but four separate models — White women, African American women, White men, and African American men — each with its own coefficients, group mean, and baseline survival. The risk is 1 &minus; S<sub>10</sub><sup>exp(sum &minus; mean)</sup>, where the sum is built from the natural logs of age, total cholesterol, HDL cholesterol, and systolic blood pressure, plus terms for smoking, diabetes, and blood pressure treatment. A treated systolic pressure carries a different coefficient from an untreated one, so the same reading means more risk when it needs medicine to get there.</p>
<p>The 2018 cholesterol guideline reads the result in four bands: under 5% is low risk, 5% to 7.4% is borderline, 7.5% to 19.9% is intermediate, and 20% or more is high. The equations were fitted on US cohorts from the 1960s to the 1990s and tend to overestimate risk in many modern populations, and they leave out family history, kidney function, and other risk-enhancing factors. The newer PREVENT equations (2023) drop the race term entirely. This calculator is for information and education only — it is not medical advice, and it does not replace a clinician.</p><p>Worked example: the guideline's own example profile is a 55-year-old man with total cholesterol 213 mg/dL, HDL 50 mg/dL, and untreated systolic pressure 120 mmHg, who does not smoke and is not diabetic. The pooled cohort equations give him a 10-year risk of <b>5.4%</b>, which is <b>borderline risk (5% to 7.4%)</b>. The same profile gives 2.1% for a White woman, 3.0% for an African American woman, and 6.1% for an African American man.</p>''',
 'test': [{'inp': {'age': 55, 'sex': 'male', 'race': 'white', 'tc': 213, 'hdl': 50, 'sbp': 120, 'treated': 'no', 'smoker': 'no', 'diabetic': 'no'}, 'expect': [['10-Year ASCVD Risk', '5.4%'], ['Risk Category', 'Borderline risk (5% to 7.4%)']]}, {'inp': {'age': 55, 'sex': 'female', 'race': 'white', 'tc': 213, 'hdl': 50, 'sbp': 120, 'treated': 'no', 'smoker': 'no', 'diabetic': 'no'}, 'expect': [['10-Year ASCVD Risk', '2.1%'], ['Risk Category', 'Low risk (under 5%)']]}, {'inp': {'age': 55, 'sex': 'female', 'race': 'black', 'tc': 213, 'hdl': 50, 'sbp': 120, 'treated': 'no', 'smoker': 'no', 'diabetic': 'no'}, 'expect': [['10-Year ASCVD Risk', '3.0%'], ['Risk Category', 'Low risk (under 5%)']]}, {'inp': {'age': 55, 'sex': 'male', 'race': 'black', 'tc': 213, 'hdl': 50, 'sbp': 120, 'treated': 'no', 'smoker': 'no', 'diabetic': 'no'}, 'expect': [['10-Year ASCVD Risk', '6.1%'], ['Risk Category', 'Borderline risk (5% to 7.4%)']]}, {'inp': {'age': 60, 'sex': 'male', 'race': 'white', 'tc': 200, 'hdl': 45, 'sbp': 140, 'treated': 'yes', 'smoker': 'yes', 'diabetic': 'yes'}, 'expect': [['10-Year ASCVD Risk', '34.5%'], ['Risk Category', 'High risk (20% or more)']]}, {'inp': {'age': 35, 'sex': 'male', 'race': 'white', 'tc': 213, 'hdl': 50, 'sbp': 120, 'treated': 'no', 'smoker': 'no', 'diabetic': 'no'}, 'expect': [['10-Year ASCVD Risk', 'Not calculated — the equations were derived for ages 40 to 79'], ['Risk Category', '—']]}],
}

CATKEY = 'health'
