"""P0 edit for the calorie-deficit rebuild (audit seo-audit-calorie-deficit-calculator-2026-11-22.md).
De-variants calorie-deficit-calculator into a dedicated tool: own js + own how,
target weight + pace fields, sex-specific floors + guardrails, H1 2026, wl_line.
Count impact: 232 -> 233 calculators (CATS Fitness 27 -> 28). catalog.json FIRST.
"""
import json

# ---------- 1. catalog.json FIRST (sync_counts.py derives N from this) ----------
CAT = 'netlify/functions/catalog.json'
raw = open(CAT).read()
c = json.loads(raw)
cals = c['calculators']
assert len(cals) == 232, len(cals)
idx = next(i for i, x in enumerate(cals) if x['slug'] == 'tdee-calorie-calculator')
cals.insert(idx + 1, {'slug': 'calorie-deficit-calculator', 'title': 'Calorie Deficit Calculator',
                      'category': 'Fitness & Health Calculators', 'categoryPage': 'fitness-health-calculators'})
for cat in c['categories']:
    if cat['name'] == 'Fitness & Health Calculators':
        cat['count'] += 1
        assert cat['count'] == 28, cat['count']
assert len(cals) == 233, len(cals)
assert sum(cat['count'] for cat in c['categories']) == 233
open(CAT, 'w').write(json.dumps(c, indent=2, ensure_ascii=False) + ('\n' if raw.endswith('\n') else ''))
print('catalog.json: 233 calculators, Fitness & Health count 28')

# ---------- 2. build_catalog.py ----------
p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')

NEW_BLOCK = r"""SPECS.append({
 'slug': 'calorie-deficit-calculator',
 'title': 'Calorie Deficit Calculator 2026',
 'seo_title': 'Calorie Deficit Calculator (2026)',
 'desc': 'Find your daily calorie deficit to lose weight: enter your stats and see your maintenance calories (TDEE), your deficit target, and how fast you will lose weight.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'blurb': 'Your daily calorie deficit to lose weight \u2014 maintenance calories, deficit target, and weekly weight loss.',
 'wl_line': 'Fitness coaches, nutrition sites, and weight-loss blogs embed this calorie deficit calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'sex', 'label': 'Biological Sex (Mifflin-St Jeor Constant)', 'type': 'select', 'value': '5',
    'options': [['5', 'Male (+5 Mifflin-St Jeor Constant)'], ['-161', 'Female (-161 Mifflin-St Jeor Constant)']]},
   {'id': 'weight', 'label': 'Current Body Weight (lbs)', 'value': '180', 'step': 1},
   {'id': 'height', 'label': "Height in Total Inches (e.g. 5'10\" = 70)", 'value': '70', 'step': 1},
   {'id': 'age', 'label': 'Age (Years)', 'value': '32', 'step': 1},
   {'id': 'formula', 'label': 'Resting-Energy Formula', 'type': 'select', 'value': 'mifflin',
    'options': [['mifflin', 'Mifflin-St Jeor (recommended)'],
                ['harris', 'Harris-Benedict (1984 revision)'],
                ['katch', 'Katch-McArdle (needs body fat %)']]},
   {'id': 'bodyfat', 'label': 'Body Fat % (only for Katch-McArdle)', 'value': '', 'step': 0.1},
   {'id': 'activity', 'label': 'Weekly Activity Level', 'type': 'select', 'value': '1.55',
    'options': [['1.2', 'Sedentary (Desk job, little exercise \u2014 1.2x)'],
                ['1.375', 'Lightly Active (1\u20132 workouts/wk \u2014 1.375x)'],
                ['1.55', 'Moderately Active (3\u20134 workouts/wk \u2014 1.55x)'],
                ['1.725', 'Very Active (5\u20136 hard workouts/wk \u2014 1.725x)'],
                ['1.9', 'Athlete / Physical Labor (2x/day \u2014 1.9x)']]},
   {'id': 'targetWeight', 'label': 'Target Weight (lbs)', 'value': '160', 'step': 1},
   {'id': 'pace', 'label': 'Weight-Loss Pace', 'type': 'select', 'value': '1',
    'options': [['0.5', 'Steady \u2014 0.5 lb/week (250 kcal/day deficit)'],
                ['1', 'Standard \u2014 1 lb/week (500 kcal/day deficit)'],
                ['1.5', 'Fast \u2014 1.5 lb/week (750 kcal/day deficit)'],
                ['2', 'Aggressive \u2014 2 lb/week (1,000 kcal/day deficit)']]},
 ],
 'js': r'''
function calc(inp){
  function h(v){ return num0(Math.round(v)); }
  var sex = parseFloat(inp.sex), w = parseFloat(inp.weight), ht = parseFloat(inp.height),
      age = parseFloat(inp.age), act = parseFloat(inp.activity),
      tw = parseFloat(inp.targetWeight), pace = parseFloat(inp.pace);
  var formula = (inp.formula === 'harris' || inp.formula === 'katch') ? inp.formula : 'mifflin';
  var bf = parseFloat(inp.bodyfat);
  if (isNaN(w) || w <= 0 || isNaN(ht) || ht <= 0 || isNaN(age) || age <= 0) {
    return [['Daily Target Calories', 'Enter your weight, height, and age to see your deficit.']];
  }
  if (isNaN(tw) || tw <= 0) {
    return [['Daily Target Calories', 'Enter a target weight below your current weight.']];
  }
  var kg = w * 0.45359237, cm = ht * 2.54;
  var bmr, formulaName;
  if (formula === 'harris') {
    bmr = (sex === 5) ? 88.362 + 13.397 * kg + 4.799 * cm - 5.677 * age
                      : 447.593 + 9.247 * kg + 3.098 * cm - 4.330 * age;
    formulaName = 'Harris-Benedict (1984)';
  } else if (formula === 'katch') {
    if (isNaN(bf) || bf <= 0 || bf >= 60) {
      return [['Resting Metabolic Rate (BMR)', 'Enter your body fat % (1-59%) to use Katch-McArdle.']];
    }
    bmr = 370 + 21.6 * kg * (1 - bf / 100);
    formulaName = 'Katch-McArdle';
  } else {
    bmr = 10 * kg + 6.25 * cm - 5 * age + sex;
    formulaName = 'Mifflin-St Jeor';
  }
  var tdee = bmr * act;
  var floor = (sex === 5) ? 1500 : 1200;
  var toLose = w - tw;
  if (toLose <= 0) {
    return [['Maintenance Calories (TDEE)', h(tdee) + ' kcal'],
            ['Resting Metabolic Rate (BMR)', h(bmr) + ' kcal'],
            ['Daily Target Calories', 'Your target weight is at or above your current weight \u2014 eat at maintenance (' + h(tdee) + ' kcal/day) to hold steady.']];
  }
  if (isNaN(pace) || pace <= 0) pace = 1;
  if (pace > 2) pace = 2;
  var deficit = pace * 500;
  var target = tdee - deficit;
  var warnings = [];
  var bmiGoal = 703 * tw / (ht * ht);
  if (bmiGoal < 18.5) warnings.push(['BMI Warning', 'Your target weight puts your BMI below 18.5 \u2014 talk to a doctor before aiming that low.']);
  if (pace > w * 0.01) warnings.push(['Pace Warning', 'That pace is over 1% of your body weight a week \u2014 faster than the safe range for most people.']);
  if (target < floor) {
    var maxSafe = Math.max(0.5, Math.floor(((tdee - floor) / 500) * 2) / 2);
    warnings.push(['Floor Applied', 'Target set to the ' + h(floor) + '-calorie floor (' + (sex === 5 ? 'men' : 'women') + ') \u2014 a ' + h(deficit) + '-calorie deficit would take you below it. The fastest safe pace at your numbers is about ' + maxSafe.toFixed(1) + ' lb a week.']);
    target = floor;
  }
  if (target < bmr) warnings.push(['Below BMR Warning', 'Your daily target is below your resting metabolic rate \u2014 do not stay below BMR for long without professional guidance.']);
  var weeks = toLose / pace;
  var goalDate = new Date();
  goalDate.setDate(goalDate.getDate() + Math.round(weeks * 7));
  var dateStr = goalDate.toLocaleDateString('en-US', {month: 'long', day: 'numeric', year: 'numeric'});
  var prot = Math.round(w * 1);
  var fat = Math.round(target * 0.26 / 9);
  var carb = Math.max(30, Math.round((target - prot * 4 - fat * 9) / 4));
  var out = [['Maintenance Calories (TDEE)', h(tdee) + ' kcal'],
             ['Resting Metabolic Rate (BMR)', h(bmr) + ' kcal'],
             ['Required Daily Deficit', h(deficit) + ' kcal'],
             ['Daily Target Calories', h(target) + ' kcal'],
             ['Weeks to Goal', weeks.toFixed(1) + ' weeks'],
             ['Goal Date', dateStr],
             ['Recommended Daily Macros', prot + 'g P / ' + carb + 'g C']];
  for (var i = 0; i < warnings.length; i++) out.push(warnings[i]);
  out.push(['Calorie & Macro Breakdown', {table: {headers: ['Calorie & Macro Breakdown', 'Daily Target', 'Calories', 'Role'], rows: [
    ['Basal Metabolic Rate (Coma/Rest)', h(bmr) + ' kcal', 'Base Burn', formulaName + ' Formula'],
    ['Total Daily Energy Expenditure (TDEE)', h(tdee) + ' kcal', act + 'x Activity', 'Weight maintenance calories'],
    ['Target Daily Intake', h(target) + ' kcal', '-' + h(deficit) + ' kcal/day', '-' + pace.toFixed(1) + ' lb/wk'],
    ['Protein Target (1.0g/lb)', prot + ' grams', h(prot * 4) + ' kcal', 'Muscle retention & satiety'],
    ['Carbohydrates & Dietary Fats', carb + 'g Carbs / ' + fat + 'g Fat', h(carb * 4 + fat * 9) + ' kcal', 'Workout energy & hormones']]}}]);
  return out;
}
''',
 'how': '''<p>A calorie deficit is eating fewer calories than your body burns in a day. Use this calorie deficit calculator to lose weight by entering your stats and a target weight: it works out your maintenance calories (TDEE) with the Mifflin-St Jeor equation, then sets your daily target from the pace you pick. A 500-calorie daily deficit burns roughly a pound of fat a week, since a pound of body fat stores about 3,500 calories \u2014 but real loss slows as you get lighter, so treat the timeline as a plan, not a promise. Looking for a calorie deficit calculator free of charge? This one runs entirely in your browser \u2014 no sign-up, no download.</p>

<h2>What is a calorie deficit?</h2>
<p>A calorie deficit means eating fewer calories than your total daily energy expenditure (TDEE) \u2014 the calories your body burns in a day. When you eat below TDEE, your body makes up the difference from stored fat. A deficit of 500 calories a day is about a pound a week; 250 is about half a pound a week. The target never drops below 1,200 calories a day for women or 1,500 for men on this calculator.</p>

<h2>How to calculate your calorie deficit</h2>
<p>Here is how to calculate calorie deficit in three steps. First, work out your resting metabolic rate (BMR) with the <a href='https://doi.org/10.1093/ajcn/51.2.241'>Mifflin-St Jeor equation</a>: BMR = 10 \u00d7 weight in kg + 6.25 \u00d7 height in cm \u2212 5 \u00d7 age + 5 for men, or \u2212161 for women. Second, multiply BMR by your activity factor \u2014 1.2 for a desk job up to 1.9 for athletes \u2014 to get your TDEE, the calories that hold your weight steady. Third, subtract your deficit: 500 calories a day for about a pound a week, 250 for about half a pound. The calculator above does all three steps and adds your timeline.</p>

<h2>How big a deficit do I need?</h2>
<p>For most people, 500 to 1,000 calories a day below maintenance loses 1 to 2 pounds a week \u2014 the gradual pace the CDC recommends because it is more likely to stay off. A 250-calorie deficit loses about half a pound a week and is the gentlest cut. Bigger is not better: very large deficits cost muscle as well as fat, and your body adapts by burning less, which is why crash diets stall. A calorie deficit calculator for weight loss should never push your target below your resting metabolic rate for long \u2014 this one flags it when it does, and it caps the pace at 2 pounds a week.</p>

<h2>How long will it take to lose weight?</h2>
<p>Divide the pounds you want to lose \u2014 the gap between your current weight and your goal weight \u2014 by your weekly pace. Twenty pounds at 1 pound a week is 20 weeks; at half a pound a week it is 40 weeks. The worked example below uses the defaults above: a 32-year-old man, 180 pounds, 70 inches, moderately active, aiming for 160 pounds at 1 pound a week \u2014 maintenance 2,748 calories, a 500-calorie deficit, a daily target of 2,248 calories, and 20 weeks to goal. One honest caveat: the 3,500-calorie rule is planning math, not a promise. As you lose weight your TDEE falls \u2014 roughly 10 calories a day for every pound lost \u2014 so real loss slows over time. The Mayo Clinic puts it plainly: cutting 500 calories a day loses about half a pound to a pound a week, not exactly a pound.</p>

<h2>Is a big deficit safe?</h2>
<p>A deficit is safe when the target stays above the floor: 1,200 calories a day for women, 1,500 for men, unless a health professional supervises you (Harvard Health). Diets under 800 calories a day are only for medical monitoring (AHA/ACC/TOS 2013). This calculator enforces the floors, warns when your target falls below your resting metabolic rate, warns when your pace tops 1% of your body weight a week, and warns when your target weight puts your BMI below 18.5. If any of those trip, the safe move is a slower pace, not a smaller target.</p>

<h2>Worked examples</h2>
<p>Worked example: a 32-year-old man weighing 180 pounds, 70 inches tall, moderately active (1.55x), aiming for 160 pounds at 1 pound a week has a BMR of <b>1,773 kcal</b> and a TDEE of <b>2,748 kcal</b>. With a 500-calorie daily deficit his target is <b>2,248 kcal</b> a day, with macros of 180g protein and 236g carbs, and he reaches 160 pounds in <b>20.0 weeks</b>.</p>
<p>Worked example: a 29-year-old woman weighing 145 pounds, 65 inches tall, lightly active (1.46x), aiming for 135 pounds at half a pound a week has a BMR of <b>1,384 kcal</b> and a TDEE of <b>2,020 kcal</b>. With a 250-calorie daily deficit her target is <b>1,770 kcal</b> a day, with macros of 145g protein and 183g carbs, and she reaches 135 pounds in <b>20.0 weeks</b>. Her target stays well above the 1,200-calorie floor.</p>
<p>Just want your maintenance calories? Use the <a href='/tdee-calorie-calculator'>TDEE calculator</a> \u2014 it gives your TDEE, BMR, and macros without a weight-loss goal. When you are ready to cut, come back here with a target weight and a pace.</p>
''',
 'test': [
   {'inp': {'sex': 5, 'weight': 180, 'height': 70, 'age': 32, 'activity': 1.55, 'targetWeight': 160, 'pace': 1, 'formula': 'mifflin'},
    'expect': [['Maintenance Calories (TDEE)', '2,748 kcal'], ['Resting Metabolic Rate (BMR)', '1,773 kcal'],
               ['Required Daily Deficit', '500 kcal'], ['Daily Target Calories', '2,248 kcal'],
               ['Weeks to Goal', '20.0 weeks'], ['Recommended Daily Macros', '180g P / 236g C']]},
   {'inp': {'sex': -161, 'weight': 145, 'height': 65, 'age': 29, 'activity': 1.46, 'targetWeight': 135, 'pace': 0.5, 'formula': 'mifflin'},
    'expect': [['Maintenance Calories (TDEE)', '2,020 kcal'], ['Resting Metabolic Rate (BMR)', '1,384 kcal'],
               ['Required Daily Deficit', '250 kcal'], ['Daily Target Calories', '1,770 kcal'],
               ['Weeks to Goal', '20.0 weeks'], ['Recommended Daily Macros', '145g P / 183g C']]},
   {'inp': {'sex': -161, 'weight': 110, 'height': 60, 'age': 30, 'activity': 1.2, 'targetWeight': 100, 'pace': 1, 'formula': 'mifflin'},
    'expect': [['Maintenance Calories (TDEE)', '1,369 kcal'], ['Resting Metabolic Rate (BMR)', '1,140 kcal'],
               ['Required Daily Deficit', '500 kcal'], ['Daily Target Calories', '1,200 kcal'],
               ['Weeks to Goal', '10.0 weeks'], ['Recommended Daily Macros', '110g P / 111g C'],
               ['Floor Applied', 'Target set to the 1,200-calorie floor (women) \u2014 a 500-calorie deficit would take you below it. The fastest safe pace at your numbers is about 0.5 lb a week.']]},
   {'inp': {'sex': 5, 'weight': 150, 'height': 66, 'age': 45, 'activity': 1.2, 'targetWeight': 140, 'pace': 1.5, 'formula': 'mifflin'},
    'expect': [['Maintenance Calories (TDEE)', '1,810 kcal'], ['Resting Metabolic Rate (BMR)', '1,508 kcal'],
               ['Required Daily Deficit', '750 kcal'], ['Daily Target Calories', '1,500 kcal'],
               ['Weeks to Goal', '6.7 weeks'], ['Recommended Daily Macros', '150g P / 128g C'],
               ['Floor Applied', 'Target set to the 1,500-calorie floor (men) \u2014 a 750-calorie deficit would take you below it. The fastest safe pace at your numbers is about 0.5 lb a week.'],
               ['Below BMR Warning', 'Your daily target is below your resting metabolic rate \u2014 do not stay below BMR for long without professional guidance.']]},
   {'inp': {'sex': -161, 'weight': 130, 'height': 68, 'age': 28, 'activity': 1.55, 'targetWeight': 105, 'pace': 1, 'formula': 'mifflin'},
    'expect': [['Maintenance Calories (TDEE)', '2,121 kcal'], ['Resting Metabolic Rate (BMR)', '1,368 kcal'],
               ['Required Daily Deficit', '500 kcal'], ['Daily Target Calories', '1,621 kcal'],
               ['Weeks to Goal', '25.0 weeks'], ['Recommended Daily Macros', '130g P / 169g C'],
               ['BMI Warning', 'Your target weight puts your BMI below 18.5 \u2014 talk to a doctor before aiming that low.']]},
   {'inp': {'sex': 5, 'weight': 180, 'height': 70, 'age': 32, 'activity': 1.55, 'targetWeight': 185, 'pace': 1, 'formula': 'mifflin'},
    'expect': [['Maintenance Calories (TDEE)', '2,748 kcal'], ['Resting Metabolic Rate (BMR)', '1,773 kcal'],
               ['Daily Target Calories', 'Your target weight is at or above your current weight \u2014 eat at maintenance (2,748 kcal/day) to hold steady.']]},
 ],
})"""

# (a) replace the variant spec block (SPECS.append through its closing '})')
start = next(i for i, l in enumerate(lines) if "'slug': 'calorie-deficit-calculator'," in l)
assert lines[start - 1].strip() == 'SPECS.append({', lines[start - 1]
assert "'base': 'tdee-calorie-calculator'," in lines[start + 4], lines[start + 4]
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
lines[start - 1:end + 1] = NEW_BLOCK.split('\n')
src = '\n'.join(lines)
print('spec block replaced')

# (b) CATS: add the entry right after TDEE in Fitness & Health
CATS_ANCHOR = "     {'slug': 'tdee-calorie-calculator', 'title': 'TDEE Calculator',\n      'blurb': 'Calculate your TDEE and daily calorie needs for weight loss or gain.'},"
assert src.count(CATS_ANCHOR) == 1, src.count(CATS_ANCHOR)
CATS_INSERT = r"""     {'slug': 'tdee-calorie-calculator', 'title': 'TDEE Calculator',
      'blurb': 'Calculate your TDEE and daily calorie needs for weight loss or gain.'},
     {'slug': 'calorie-deficit-calculator', 'title': 'Calorie Deficit Calculator 2026',
      'blurb': 'Your daily calorie deficit to lose weight \u2014 maintenance calories, deficit target, and weekly weight loss.'},"""
src = src.replace(CATS_ANCHOR, CATS_INSERT)
print('CATS entry added')

# (c) count bumps 232 -> 233 (asserts + numberOfItems only; template copy is sync_counts territory)
bumps = [
    ("assert sections_html.count('<li>') == 232, sections_html.count('<li>')  # 134 main + 98 niche, no duplicates",
     "assert sections_html.count('<li>') == 233, sections_html.count('<li>')  # 135 main + 98 niche, no duplicates"),
    ("assert _pos == 232, _pos",
     "assert _pos == 233, _pos"),
    ("'name': 'All Calculators', 'numberOfItems': 232,",
     "'name': 'All Calculators', 'numberOfItems': 233,"),
    ("assert len(merged) == 232, len(merged)",
     "assert len(merged) == 233, len(merged)"),
    ("assert len({e['u'] for e in merged}) == 232",
     "assert len({e['u'] for e in merged}) == 233"),
]
for old, new in bumps:
    assert src.count(old) == 1, (old, src.count(old))
    src = src.replace(old, new)
print('count asserts bumped to 233')

open(p, 'w').write(src)
print('build_catalog.py written')

# ---------- 3. tests/test-automation.js ----------
t = 'tests/test-automation.js'
tsrc = open(t).read()
assert tsrc.count('assert.equal(lib.catalog.calculators.length, 232);') == 1
tsrc = tsrc.replace('assert.equal(lib.catalog.calculators.length, 232);',
                    'assert.equal(lib.catalog.calculators.length, 233);')
assert tsrc.count('/all 232/') == 5, tsrc.count('/all 232/')
tsrc = tsrc.replace('/all 232/', '/all 233/')
open(t, 'w').write(tsrc)
print('test-automation.js bumped to 233')
