SPEC = {
 'slug': 'protein-calculator',
 'title': 'Protein Calculator',
 'desc': 'Work out your daily protein target in grams from body weight and activity level, plus a per-meal split.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Work out your daily protein target in grams from weight and activity.',
 'fields': [
   {'id': 'weight', 'label': 'Body weight (kg)', 'value': '70'},
   {'id': 'activity', 'label': 'Activity level', 'type': 'select', 'value': 'active', 'options': [['sedentary', 'Sedentary (0.8 g/kg)'], ['active', 'Active (1.2 g/kg)'], ['athlete', 'Athlete (1.6 g/kg)'], ['muscle', 'Building muscle (2.0 g/kg)']]},
 ],
 'js': r'''function calc(inp){
  var rate = {'sedentary': 0.8, 'active': 1.2, 'athlete': 1.6, 'muscle': 2.0}[inp.activity];
  var grams = inp.weight * rate;
  return [['Daily protein target', num0(grams) + ' g'],
          ['Protein per meal (3 meals)', num0(grams / 3) + ' g']];
}''',
 'how': '''<p>This calculator multiplies your body weight by a grams-per-kilogram rate for your activity level: 0.8 for sedentary, 1.2 for active, 1.6 for athletes, and 2.0 for building muscle. At 70 kg and active, that is 70 × 1.2, or 84 grams of protein a day.</p>
<p>The per-meal line splits the daily target over three meals, so the same 84 grams is 28 grams per meal. Spreading protein across the day is easier to eat than loading it into one meal, and most people find a palm-sized portion of meat, fish, eggs, or beans at each meal gets them close.</p>
<p>These rates are this calculator's own method and the results are estimates, not medical guidance. Your needs shift with age, training, and health, so use the target as a planning starting point and adjust it to how you feel and recover.</p>
<p>Example: At 90 kg and building muscle, the daily protein target is 90 × 2.0 = 180 g, or 60 g per meal over three meals.</p>''',
 'test': [
   {'inp': {'weight': 70, 'activity': 'active'},
    'expect': [['Daily protein target', '84 g'], ['Protein per meal (3 meals)', '28 g']]},
   {'inp': {'weight': 90, 'activity': 'muscle'},
    'expect': [['Daily protein target', '180 g'], ['Protein per meal (3 meals)', '60 g']]},
 ],
}

CATKEY = 'health'
