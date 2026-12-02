SPEC = {
 'slug': 'pregnancy-weight-gain-calculator',
 'title': 'Pregnancy Weight Gain Calculator',
 'desc': 'Estimate a reference pregnancy weight-gain range from pre-pregnancy BMI, and see how much weight you have gained so far by week.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'See a reference weight-gain range for your pre-pregnancy BMI and your gain so far.',
 'fields': [
   {'id': 'weight', 'label': 'Pre-pregnancy weight (kg)', 'value': '60'},
   {'id': 'height', 'label': 'Height (cm)', 'value': '165'},
   {'id': 'week', 'label': 'Current week of pregnancy', 'value': '20'},
   {'id': 'current', 'label': 'Current weight (kg)', 'value': '65'},
 ],
 'js': r'''function calc(inp){
  var m = inp.height / 100;
  var bmi = inp.weight / (m * m);
  var range = bmi < 18.5 ? '28 – 40 lb' : bmi < 25 ? '25 – 35 lb' : bmi < 30 ? '15 – 25 lb' : '11 – 20 lb';
  var gain = inp.current - inp.weight;
  return [['Pre-pregnancy BMI', num(bmi, 2)],
          ['Reference total weight-gain range', range],
          ['Weight gained so far', num(gain, 1) + ' kg (' + num(gain * 2.20462, 1) + ' lb)']];
}''',
 'how': '''<p>This calculator starts from your pre-pregnancy BMI, which is weight in kilograms divided by height in metres squared. It then shows this calculator's own reference total weight-gain range for that BMI band: underweight (BMI under 18.5) 28 to 40 lb, normal weight (18.5 to 24.9) 25 to 35 lb, overweight (25 to 29.9) 15 to 25 lb, and obese (30 and over) 11 to 20 lb.</p>
<p>Weight gained so far is simply your current weight minus your pre-pregnancy weight, shown in kilograms and pounds. At 60 kg before pregnancy and 65 kg at week 20, that is 5.0 kg, or 11.0 lb, against a 25 to 35 lb reference range.</p>
<p>These ranges are this calculator's reference method and the results are estimates, not medical guidance. Weight gain varies a lot between pregnancies, and your doctor's advice for your situation is what counts — especially if you are carrying more than one baby or have a health condition.</p>
<p>Example: At 80 kg before pregnancy and 165 cm tall, the pre-pregnancy BMI is 29.38, giving a reference total gain range of 15 – 25 lb, and at 88 kg in week 30 the weight gained so far is 8.0 kg (17.6 lb).</p>''',
 'test': [
   {'inp': {'weight': 60, 'height': 165, 'week': 20, 'current': 65},
    'expect': [['Pre-pregnancy BMI', '22.04'], ['Reference total weight-gain range', '25 – 35 lb'], ['Weight gained so far', '5.0 kg (11.0 lb)']]},
   {'inp': {'weight': 80, 'height': 165, 'week': 30, 'current': 88},
    'expect': [['Pre-pregnancy BMI', '29.38'], ['Reference total weight-gain range', '15 – 25 lb'], ['Weight gained so far', '8.0 kg (17.6 lb)']]},
 ],
}

CATKEY = 'health'
