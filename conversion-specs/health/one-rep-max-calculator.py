SPEC = {
 'slug': 'one-rep-max-calculator',
 'title': 'One-Rep Max (1RM) Bench, Squat & Deadlift Percentage Calculator',
 'seo_title': 'One-Rep Max (1RM) Calculator (2026)',
 'desc': 'Estimate your true 1-Rep Max and full 70%\u201395% working weight chart using the combined Epley and Brzycki strength equations.',
 'catname': 'Health & Fitness Calculators',
 'catpage': 'health-calculators.html',
 'niche': 'Health & Fitness',
 'blurb': 'Estimate your true one-rep max and your full 70%\u201395% working-weight chart from the Epley and Brzycki equations.',
 'fields': [
   {'id': 'weight', 'label': 'Weight Lifted (lbs/kg)', 'value': '225', 'step': 5},
   {'id': 'reps', 'label': 'Repetitions Completed to Failure (1\u201315)', 'value': '5', 'step': 1},
   {'id': 'rounding', 'label': 'Rounding Increment for Working Sets', 'type': 'select', 'value': '5',
    'options': [['5', 'Round to nearest 5 lbs'],
                ['2.5', 'Round to nearest 2.5 lbs / kg'],
                ['1', 'Exact 1 lb / kg']]},
 ],
 'js': r'''
function calc(inp){
  var w = parseFloat(inp.weight), reps = Math.max(1, Math.min(20, parseFloat(inp.reps))),
      inc = Math.max(1, parseFloat(inp.rounding));
  function rnd(x){ return Math.round(x / inc) * inc; }
  var epley = reps === 1 ? w : w * (1 + reps / 30);
  var brzycki = reps === 1 ? w : w * (36 / (37 - Math.min(30, reps)));
  var orm = (epley + brzycki) / 2;
  return [['Estimated One-Rep Max (1RM)', rnd(orm) + ' lbs'],
          ['Exact Average 1RM', orm.toFixed(1) + ' lbs'],
          ['Heavy Strength Load (90% / 3\u20134 Reps)', rnd(orm * 0.9) + ' lbs'],
          ['Hypertrophy Load (80% / 8 Reps)', rnd(orm * 0.8) + ' lbs'],
          ['Volume / Endurance (70% / 12 Reps)', rnd(orm * 0.7) + ' lbs'],
          ['Working Weight Chart', {table: {headers: ['% of 1RM', 'Working Weight', 'Target Rep Range', 'Training Goal'], rows: [
            ['100% (True 1RM)', rnd(orm) + ' lbs', '1 Rep', 'Max Strength Test'],
            ['95% Intensity', rnd(orm * 0.95) + ' lbs', '2 Reps', 'Heavy Singles / Doubles'],
            ['90% Intensity', rnd(orm * 0.9) + ' lbs', '3\u20134 Reps', 'Strength Peaking'],
            ['85% Intensity', rnd(orm * 0.85) + ' lbs', '5\u20136 Reps', 'Strength + Hypertrophy'],
            ['80% Intensity', rnd(orm * 0.8) + ' lbs', '7\u20138 Reps', 'Primary Hypertrophy'],
            ['75% Intensity', rnd(orm * 0.75) + ' lbs', '10 Reps', 'Volume Hypertrophy'],
            ['70% Intensity', rnd(orm * 0.7) + ' lbs', '12 Reps', 'Muscular Endurance']]}}]];
}
''',
 'how': '''<p>You do not need to test a true one-rep max to know it: two classic strength equations estimate it from any set taken to failure. The Epley equation says 1RM = Weight \u00d7 (1 + Reps / 30), and the Brzycki equation says 1RM = Weight \u00d7 36 / (37 \u2212 Reps). This calculator averages the two, which is more accurate than either alone \u2014 for example, 225 lbs for 5 reps gives an Epley estimate of about 263 lbs and a Brzycki estimate of about 253 lbs, averaging to roughly 258 lbs.</p>
<p>Once the max is known, every training weight is a percentage of it: 90% is heavy strength work for 3\u20134 reps, 80% is the hypertrophy sweet spot for around 8 reps, and 70% is volume and endurance work for 12 reps. The chart rounds each weight to your chosen increment \u2014 nearest 5 lbs by default \u2014 so the numbers match the plates you can actually load on the bar.</p>
<p>The estimates are most accurate between 2 and 10 reps; beyond 10 reps the formulas drift, and a single rep is exact by definition. The set must be a true failure set \u2014 if you stopped with reps left in the tank, the estimate will be low. A tested max is still the gold standard, but for programming your working sets week to week, the Epley-Brzycki average is close enough to train on.</p>
<p>Example: Lifting 225 lbs for 5 reps to failure gives an estimated one-rep max of 260 lbs (257.8 lbs exact), with a heavy strength load of 230 lbs at 90% and a hypertrophy load of 205 lbs at 80%.</p>''',
 'test': [
   {'inp': {'weight': 225, 'reps': 5, 'rounding': 5},
    'expect': [['Estimated One-Rep Max (1RM)', '260 lbs'], ['Exact Average 1RM', '257.8 lbs'],
               ['Heavy Strength Load (90% / 3\u20134 Reps)', '230 lbs'],
               ['Hypertrophy Load (80% / 8 Reps)', '205 lbs'],
               ['Volume / Endurance (70% / 12 Reps)', '180 lbs']]},
   {'inp': {'weight': 315, 'reps': 5, 'rounding': 5},
    'expect': [['Estimated One-Rep Max (1RM)', '360 lbs'], ['Exact Average 1RM', '360.9 lbs'],
               ['Heavy Strength Load (90% / 3\u20134 Reps)', '325 lbs'],
               ['Hypertrophy Load (80% / 8 Reps)', '290 lbs'],
               ['Volume / Endurance (70% / 12 Reps)', '255 lbs']]},
   {'inp': {'weight': 405, 'reps': 3, 'rounding': 2.5},
    'expect': [['Estimated One-Rep Max (1RM)', '437.5 lbs'], ['Exact Average 1RM', '437.2 lbs'],
               ['Heavy Strength Load (90% / 3\u20134 Reps)', '392.5 lbs'],
               ['Hypertrophy Load (80% / 8 Reps)', '350 lbs'],
               ['Volume / Endurance (70% / 12 Reps)', '305 lbs']]},
 ],
}

CATKEY = 'health'
