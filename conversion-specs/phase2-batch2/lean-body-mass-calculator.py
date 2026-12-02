SPEC = {
 'slug': 'lean-body-mass-calculator',
 'title': 'Lean Body Mass Calculator',
 'desc': 'Estimate lean body mass in kilograms with the Boer formula from weight, height, and sex, plus body fat mass and percentage.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Estimate your lean body mass — everything that is not body fat.',
 'fields': [
   {'id': 'weight', 'label': 'Body weight (kg)', 'value': '80'},
   {'id': 'height', 'label': 'Height (cm)', 'value': '180'},
   {'id': 'sex', 'label': 'Sex', 'type': 'select', 'value': 'male', 'options': [['male', 'Male'], ['female', 'Female']]},
 ],
 'js': r'''function calc(inp){
  var lbm = inp.sex === 'female' ? 0.252 * inp.weight + 0.473 * inp.height - 48.3 : 0.407 * inp.weight + 0.267 * inp.height - 19.2;
  var fat = inp.weight - lbm;
  var fatPct = fat / inp.weight * 100;
  return [['Lean body mass', num(lbm, 1) + ' kg'],
          ['Body fat mass', num(fat, 1) + ' kg'],
          ['Body fat percentage', pct(fatPct, 1)]];
}''',
 'how': '''<p>Lean body mass is everything in your body except fat: muscle, bone, water, and organs. This calculator uses the Boer formula. For men, lean mass = 0.407 × weight in kg + 0.267 × height in cm − 19.2. For women, it is 0.252 × weight in kg + 0.473 × height in cm − 48.3.</p>
<p>Body fat mass is simply your total weight minus lean body mass, and body fat percentage is that fat mass divided by total weight. An 80 kg man at 180 cm has about 61.4 kg of lean mass, leaving about 18.6 kg of fat, or 23.2% body fat.</p>
<p>Lean mass is useful for tracking progress: if your weight stays the same but your lean mass rises, you have swapped fat for muscle. Treat the numbers as estimates — the Boer formula is a population estimate, not a body scan, and it works best for adults of average build.</p>
<p>Example: A woman weighing 65 kg at 165 cm tall has an estimated lean body mass of 46.1 kg, leaving 18.9 kg of body fat, or 29.0%.</p>''',
 'test': [
   {'inp': {'weight': 80, 'height': 180, 'sex': 'male'},
    'expect': [['Lean body mass', '61.4 kg'], ['Body fat mass', '18.6 kg'], ['Body fat percentage', '23.2%']]},
   {'inp': {'weight': 65, 'height': 165, 'sex': 'female'},
    'expect': [['Lean body mass', '46.1 kg'], ['Body fat mass', '18.9 kg'], ['Body fat percentage', '29.0%']]},
 ],
}

CATKEY = 'health'
