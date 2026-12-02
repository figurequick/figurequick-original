SPEC = {
 'slug': 'carbohydrate-calculator',
 'title': 'Carbohydrate Calculator',
 'desc': 'Work out how many grams of carbs to eat per day from your daily calories and the share of calories from carbs.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Turn a daily calorie target and carb share into grams of carbs per day.',
 'fields': [
   {'id': 'calories', 'label': 'Daily calories', 'value': '2000'},
   {'id': 'carbPct', 'label': 'Carbs (% of calories)', 'value': '50'},
 ],
 'js': r'''function calc(inp){
  var grams = inp.calories * (inp.carbPct / 100) / 4;
  var cal = grams * 4;
  return [['Daily carbohydrates', num(grams, 1) + ' g'],
          ['Calories from carbohydrates', num0(cal) + ' calories']];
}''',
 'how': '''<p>Carbohydrate grams come from your calorie target and the share of calories you want from carbs: Daily carbs in grams = daily calories × carb percentage ÷ 4. The 4 is because each gram of carbohydrate provides 4 calories, so dividing the carb calories by 4 gives the grams.</p>
<p>At 2,000 calories a day with 50% from carbs, that is 1,000 carb calories, or 250 grams of carbs. Raising the carb share to 60% on the same calories gives 300 grams, while dropping it to 40% gives 200 grams — the grams move in direct proportion to the percentage you choose.</p>
<p>A practical way to use the number is to split it across meals: 250 grams a day is about 80 grams at each of three meals. The result is an estimate for planning meals, not a medical recommendation — your ideal carb share depends on your activity, health, and goals.</p>
<p>Example: On a 2,500-calorie day with 45% of calories from carbs, that is 2,500 × 0.45 ÷ 4 = 281.3 g of carbs, or 1,125 carb calories.</p>''',
 'test': [
   {'inp': {'calories': 2000, 'carbPct': 50},
    'expect': [['Daily carbohydrates', '250.0 g'], ['Calories from carbohydrates', '1,000 calories']]},
   {'inp': {'calories': 2500, 'carbPct': 45},
    'expect': [['Daily carbohydrates', '281.3 g'], ['Calories from carbohydrates', '1,125 calories']]},
 ],
}

CATKEY = 'health'
