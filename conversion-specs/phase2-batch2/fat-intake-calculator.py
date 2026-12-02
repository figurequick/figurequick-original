SPEC = {
 'slug': 'fat-intake-calculator',
 'title': 'Fat Intake Calculator',
 'desc': 'Work out how many grams of fat to eat per day from your daily calories and the share of calories from fat.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Turn a daily calorie target and fat share into grams of fat per day.',
 'fields': [
   {'id': 'calories', 'label': 'Daily calories', 'value': '2000'},
   {'id': 'fatPct', 'label': 'Fat (% of calories)', 'value': '30'},
 ],
 'js': r'''function calc(inp){
  var grams = inp.calories * (inp.fatPct / 100) / 9;
  var cal = grams * 9;
  return [['Daily fat intake', num(grams, 1) + ' g'],
          ['Calories from fat', num0(cal) + ' calories']];
}''',
 'how': '''<p>Daily fat grams come from your calorie target and the share of calories you want from fat: Daily fat in grams = daily calories × fat percentage ÷ 9. The 9 is because each gram of fat provides 9 calories, so dividing the fat calories by 9 gives the grams.</p>
<p>At 2,000 calories a day with 30% from fat, that is 600 fat calories, or about 67 grams of fat. Because fat is more calorie-dense than carbs or protein, a small change in grams moves the calories a lot — 10 extra grams of fat adds 90 calories, while 10 extra grams of carbs adds only 40.</p>
<p>A practical way to use the number is to check it against a day of eating: add up the fat grams on food labels and compare with the target. The result is an estimate for planning meals, not a medical recommendation — your ideal fat share depends on your activity, health, and goals.</p>
<p>Example: On an 1,800-calorie day with 25% of calories from fat, that is 1,800 × 0.25 ÷ 9 = 50.0 g of fat, or 450 fat calories.</p>''',
 'test': [
   {'inp': {'calories': 2000, 'fatPct': 30},
    'expect': [['Daily fat intake', '66.7 g'], ['Calories from fat', '600 calories']]},
   {'inp': {'calories': 1800, 'fatPct': 25},
    'expect': [['Daily fat intake', '50.0 g'], ['Calories from fat', '450 calories']]},
 ],
}

CATKEY = 'health'
