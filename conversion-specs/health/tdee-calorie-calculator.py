SPEC = {
 'slug': 'tdee-calorie-calculator',
 'title': 'Calorie Calculator',
 'seo_title': 'TDEE Calorie Calculator (2026)',
 'desc': 'Calculate your exact Total Daily Energy Expenditure (TDEE), Resting BMR, daily macro targets, and 12-week projected weight change.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'blurb': 'Your maintenance calories, resting BMR, daily macro targets, and 12-week weight projection from the Mifflin-St Jeor equation.',
 'fields': [
   {'id': 'sex', 'label': 'Biological Sex (Mifflin-St Jeor Constant)', 'type': 'select', 'value': '5',
    'options': [['5', 'Male (+5 Mifflin-St Jeor Constant)'], ['-161', 'Female (-161 Mifflin-St Jeor Constant)']]},
   {'id': 'weight', 'label': 'Current Body Weight (lbs)', 'value': '180', 'step': 1},
   {'id': 'height', 'label': "Height in Total Inches (e.g. 5'10\" = 70)", 'value': '70', 'step': 1},
   {'id': 'age', 'label': 'Age (Years)', 'value': '32', 'step': 1},
   {'id': 'activity', 'label': 'Weekly Activity Level', 'type': 'select', 'value': '1.55',
    'options': [['1.2', 'Sedentary (Desk job, little exercise \u2014 1.2x)'],
                ['1.375', 'Lightly Active (1\u20132 workouts/wk \u2014 1.375x)'],
                ['1.55', 'Moderately Active (3\u20134 workouts/wk \u2014 1.55x)'],
                ['1.725', 'Very Active (5\u20136 hard workouts/wk \u2014 1.725x)'],
                ['1.9', 'Athlete / Physical Labor (2x/day \u2014 1.9x)']]},
   {'id': 'goal', 'label': 'Calorie Goal (Deficit or Surplus)', 'type': 'select', 'value': '-500',
    'options': [['-750', 'Aggressive Fat Loss (-750 kcal/day \u2192 -1.5 lb/wk)'],
                ['-500', 'Standard Cut (-500 kcal/day \u2192 -1.0 lb/wk)'],
                ['-250', 'Mild Recomp Cut (-250 kcal/day \u2192 -0.5 lb/wk)'],
                ['0', 'Maintenance (0 kcal delta)'],
                ['300', 'Lean Muscle Bulk (+300 kcal/day \u2192 +0.6 lb/wk)']]},
 ],
 'js': r'''
function calc(inp){
  function h(v){ return num0(Math.round(v)); }
  var sex = parseFloat(inp.sex), w = parseFloat(inp.weight), ht = parseFloat(inp.height),
      age = parseFloat(inp.age), act = parseFloat(inp.activity), goal = parseFloat(inp.goal);
  var kg = w * 0.45359237, cm = ht * 2.54;
  var bmr = 10 * kg + 6.25 * cm - 5 * age + sex;
  var tdee = bmr * act;
  var target = Math.max(1200, tdee + goal);
  var prot = Math.round(w * 1);
  var fat = Math.round(target * 0.26 / 9);
  var carb = Math.max(30, Math.round((target - prot * 4 - fat * 9) / 4));
  var perWk = goal * 7 / 3500;
  var wk12 = w + perWk * 12;
  return [['Daily Target Calories', h(target) + ' kcal'],
          ['Resting Metabolic Rate (BMR)', h(bmr) + ' kcal'],
          ['Recommended Daily Macros', prot + 'g P / ' + carb + 'g C'],
          ['12-Week Projected Weight', wk12.toFixed(1) + ' lbs'],
          ['Calorie & Macro Breakdown', {table: {headers: ['Calorie & Macro Breakdown', 'Daily Target', 'Calories', 'Role'], rows: [
            ['Basal Metabolic Rate (Coma/Rest)', h(bmr) + ' kcal', 'Base Burn', 'Mifflin-St Jeor Formula'],
            ['Total Daily Energy Expenditure (TDEE)', h(tdee) + ' kcal', act + 'x Activity', 'Weight maintenance calories'],
            ['Target Daily Intake', h(target) + ' kcal', (goal >= 0 ? '+' : '') + goal + ' kcal/day', (perWk >= 0 ? '+' : '') + perWk.toFixed(2) + ' lbs/wk'],
            ['Protein Target (1.0g/lb)', prot + ' grams', h(prot * 4) + ' kcal', 'Muscle retention & satiety'],
            ['Carbohydrates & Dietary Fats', carb + 'g Carbs / ' + fat + 'g Fat', h(carb * 4 + fat * 9) + ' kcal', 'Workout energy & hormones']]}}]];
}
''',
 'how': '''<p>Your Basal Metabolic Rate (BMR) is the calories your body burns at complete rest, estimated by the Mifflin-St Jeor equation: BMR = 10 × weight in kg + 6.25 × height in cm − 5 × age + 5 for men, or −161 for women. Your Total Daily Energy Expenditure (TDEE) is BMR multiplied by an activity factor — 1.2 for a desk-bound lifestyle up to 1.9 for athletes and heavy physical labor. Eat at TDEE and your weight holds steady.</p>
<p>Your daily target is TDEE plus your goal: a 500-calorie daily deficit burns roughly a pound of fat a week, since a pound of body fat stores about 3,500 calories, and the target never drops below 1,200 calories a day. The macro split then divides that target into protein at 1 gram per pound of body weight, fats at 26% of calories (9 calories per gram), and the remaining calories as carbohydrates (4 calories per gram). Protein is set first because it protects muscle and keeps you full while cutting.</p>
<p>The 12-week projection assumes the same daily deficit every week, which is a simplification — as you lose weight your BMR falls, so real fat loss slows down over time. Re-run the numbers every few weeks with your new weight, and treat the projection as a direction of travel, not a promise. If the target ever feels unsustainable, a smaller deficit you can hold for 12 weeks beats an aggressive one you quit in two.</p><p>The activity factor is the easiest input to get wrong, and most people pick a level higher than their real life: a desk job with three workouts a week is lightly active, not very active. If your weight does not move after two or three weeks at the target, adjust by 100 to 200 calories rather than overhauling everything, since small, steady corrections work better than big swings. Re-run the numbers whenever your weight changes by more than a few pounds, because your BMR changes with it.</p><p>Worked example: a 35-year-old man weighing 200 pounds, 72 inches tall, lightly active (1.375x), aiming to lose weight has a BMR of <b>1,880 kcal</b> and a TDEE of <b>2,585 kcal</b>. With a 500-calorie daily deficit his target is <b>2,085 kcal</b> a day, with macros of 200g protein, 186g carbs, and 60g fat, and a 12-week projected weight of <b>188.0 lbs</b>.</p>''',
 'test': [
   {'inp': {'sex': 5, 'weight': 180, 'height': 70, 'age': 32, 'activity': 1.55, 'goal': -500},
    'expect': [['Daily Target Calories', '2,248 kcal'], ['Resting Metabolic Rate (BMR)', '1,773 kcal'],
               ['Recommended Daily Macros', '180g P / 236g C'], ['12-Week Projected Weight', '168.0 lbs']]},
   {'inp': {'sex': -161, 'weight': 145, 'height': 65, 'age': 29, 'activity': 1.46, 'goal': -400},
    'expect': [['Daily Target Calories', '1,620 kcal'], ['Resting Metabolic Rate (BMR)', '1,384 kcal'],
               ['Recommended Daily Macros', '145g P / 154g C'], ['12-Week Projected Weight', '135.4 lbs']]},
   {'inp': {'sex': 5, 'weight': 175, 'height': 71, 'age': 26, 'activity': 1.725, 'goal': 300},
    'expect': [['Daily Target Calories', '3,398 kcal'], ['Resting Metabolic Rate (BMR)', '1,796 kcal'],
               ['Recommended Daily Macros', '175g P / 454g C'], ['12-Week Projected Weight', '182.2 lbs']]},
 ],
}

CATKEY = 'health'
