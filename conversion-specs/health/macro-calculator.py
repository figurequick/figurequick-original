SPEC = {
 'slug': 'macro-calculator',
 'title': 'Bodybuilding & Fitness Macro Split Calculator (Per Day & Per Meal)',
 'seo_title': 'Fitness Macro Calculator (2026)',
 'desc': 'Calculate exact grams of Protein, Carbohydrates, and Healthy Fats per day and per meal for cutting, recomposition, or lean bulking.',
 'catname': 'Health & Fitness Calculators',
 'catpage': 'health-calculators.html',
 'niche': 'Health & Fitness',
 'blurb': 'Exact grams of protein, carbs, and healthy fats per day and per meal for cutting, recomposition, or lean bulking.',
 'fields': [
   {'id': 'calories', 'label': 'Daily Target Calories (kcal)', 'value': '2100', 'step': 50},
   {'id': 'weight', 'label': 'Body Weight (lbs)', 'value': '180', 'step': 2},
   {'id': 'proteinPerLb', 'label': 'Protein Target (Grams Per lb of Body Weight)', 'type': 'select', 'value': '1',
    'options': [['0.8', '0.8g / lb (Active Recreational)'],
                ['1', '1.0g / lb (Gold Standard Strength/Hypertrophy)'],
                ['1.2', '1.2g / lb (High-Satiety Calorie Deficit Cut)']]},
   {'id': 'fatPct', 'label': 'Dietary Fat Share (% of Total Calories)', 'value': '25', 'step': 5},
   {'id': 'meals', 'label': 'Meals Per Day (For Per-Meal Breakdown)', 'value': '4', 'step': 1},
 ],
 'js': r'''
function calc(inp){
  function h(v){ return num0(Math.round(v)); }
  var cal = parseFloat(inp.calories), w = parseFloat(inp.weight), ppb = parseFloat(inp.proteinPerLb),
      fatPct = parseFloat(inp.fatPct), meals = Math.max(1, parseFloat(inp.meals));
  var prot = Math.round(w * ppb), protCal = prot * 4;
  var fatCal = cal * (fatPct / 100), fat = Math.round(fatCal / 9);
  var carbCal = Math.max(0, cal - protCal - fatCal), carb = Math.round(carbCal / 4);
  return [['Daily Protein Target', prot + 'g / day'],
          ['Daily Carbohydrate Target', carb + 'g / day'],
          ['Daily Dietary Fat Target', fat + 'g / day'],
          ['Per-Meal Calorie Target', h(cal / meals) + ' kcal'],
          ['Macro Breakdown', {table: {headers: ['Macronutrient', 'Grams / Day', 'Grams / Meal (' + meals + 'x)', 'Calories / Day', '% of Calories'], rows: [
            ['Protein (4 kcal/g)', prot + ' g', Math.round(prot / meals) + ' g', h(protCal) + ' kcal', Math.round(protCal / cal * 100) + '%'],
            ['Carbohydrates (4 kcal/g)', carb + ' g', Math.round(carb / meals) + ' g', h(carbCal) + ' kcal', Math.round(carbCal / cal * 100) + '%'],
            ['Dietary Fats (9 kcal/g)', fat + ' g', Math.round(fat / meals) + ' g', h(fatCal) + ' kcal', Math.round(fatCal / cal * 100) + '%'],
            ['Total Daily Macros', (prot + carb + fat) + ' g', '-', h(cal) + ' kcal', '100%']]}}]];
}
''',
 'how': '''<p>A calorie target only becomes a diet once it is split into macros, and the split runs on fixed energy densities: protein and carbohydrates each carry 4 calories per gram, while dietary fat carries 9. Protein is set first, from body weight \u2014 0.8 grams per pound for active recreational training, 1.0 gram as the standard for strength and muscle building, and 1.2 grams when cutting, because extra protein protects muscle and keeps hunger down in a deficit.</p>
<p>Fat is set next, as a share of total calories \u2014 20% to 30% supports hormone health, with 25% as the default \u2014 and carbohydrates get whatever calories are left over. That is why the carb number moves when you change calories, protein, or fat share: carbs are the flexible filler. Divide each daily gram total by your number of meals and you get the per-meal plate: protein, carbs, and fat in every meal, at the same calorie total per meal.</p>
<p>If the carb target comes out very low, the diet will feel hard to sustain \u2014 either raise total calories, drop the fat share toward 20%, or accept a smaller deficit. The one number not to cut is protein: in a calorie deficit it is the difference between losing fat and losing muscle. Recalculate whenever your weight or calorie target changes by more than a few pounds or a hundred calories.</p>
<p>Example: At 2,100 calories a day, 180 lbs body weight, 1.0 g of protein per lb, and 25% of calories from fat across 4 meals, the targets are 180g of protein, 214g of carbs, and 58g of fat a day — 525 kcal per meal.</p>''',
 'test': [
   {'inp': {'calories': 2100, 'weight': 180, 'proteinPerLb': 1, 'fatPct': 25, 'meals': 4},
    'expect': [['Daily Protein Target', '180g / day'], ['Daily Carbohydrate Target', '214g / day'],
               ['Daily Dietary Fat Target', '58g / day'], ['Per-Meal Calorie Target', '525 kcal']]},
   {'inp': {'calories': 2900, 'weight': 175, 'proteinPerLb': 1, 'fatPct': 25, 'meals': 4},
    'expect': [['Daily Protein Target', '175g / day'], ['Daily Carbohydrate Target', '369g / day'],
               ['Daily Dietary Fat Target', '81g / day'], ['Per-Meal Calorie Target', '725 kcal']]},
   {'inp': {'calories': 1800, 'weight': 155, 'proteinPerLb': 1.2, 'fatPct': 35, 'meals': 3},
    'expect': [['Daily Protein Target', '186g / day'], ['Daily Carbohydrate Target', '107g / day'],
               ['Daily Dietary Fat Target', '70g / day'], ['Per-Meal Calorie Target', '600 kcal']]},
 ],
}

CATKEY = 'health'
