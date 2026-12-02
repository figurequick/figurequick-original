SPEC = {
 'slug': 'calories-burned-calculator',
 'title': 'Calories Burned Calculator',
 'desc': 'Estimate calories burned during exercise from your weight, the activity, and how long you did it, using MET values.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Estimate the calories you burn per workout from activity, weight, and time.',
 'fields': [
   {'id': 'activity', 'label': 'Activity', 'type': 'select', 'value': 'running', 'options': [['walking', 'Walking (3.5 MET)'], ['running', 'Running (9.8 MET)'], ['cycling', 'Cycling (8.0 MET)'], ['swimming', 'Swimming (6.0 MET)'], ['weightlifting', 'Weightlifting (6.0 MET)'], ['yoga', 'Yoga (3.0 MET)']]},
   {'id': 'weight', 'label': 'Body weight (kg)', 'value': '70'},
   {'id': 'minutes', 'label': 'Duration (minutes)', 'value': '60'},
 ],
 'js': r'''function calc(inp){
  var met = {'walking': 3.5, 'running': 9.8, 'cycling': 8.0, 'swimming': 6.0, 'weightlifting': 6.0, 'yoga': 3.0}[inp.activity];
  var hours = inp.minutes / 60;
  var cal = met * inp.weight * hours;
  return [['Calories burned', num0(cal) + ' calories'],
          ['Calories burned per hour', num0(met * inp.weight) + ' calories/hour']];
}''',
 'how': '''<p>Calories burned are estimated with MET values: Calories = MET × body weight in kilograms × hours of activity. A MET is a measure of how hard an activity is compared with sitting still, which is 1 MET. Walking is 3.5 MET, yoga is 3.0, swimming and weightlifting are 6.0, cycling is 8.0, and running is 9.8 in this calculator.</p>
<p>Weight matters as much as effort: a heavier person burns more calories doing the same activity for the same time, because moving a heavier body takes more energy. Doubling the time doubles the calories, and picking a harder activity raises the per-hour burn.</p>
<p>Use the estimate to compare workouts or to plan a weekly total — for example, three 60-minute runs a week at 70 kg burns about 2,058 calories. Treat it as an estimate, not an exact count: fitness, terrain, and intensity all shift the real number.</p>
<p>Example: Walking for 30 minutes at 80 kg burns 3.5 × 80 × 0.5 = 140 calories.</p>''',
 'test': [
   {'inp': {'activity': 'running', 'weight': 70, 'minutes': 60},
    'expect': [['Calories burned', '686 calories'], ['Calories burned per hour', '686 calories/hour']]},
   {'inp': {'activity': 'walking', 'weight': 80, 'minutes': 30},
    'expect': [['Calories burned', '140 calories'], ['Calories burned per hour', '280 calories/hour']]},
 ],
}

CATKEY = 'health'
