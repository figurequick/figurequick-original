SPEC = {
 'slug': 'target-heart-rate-calculator',
 'title': 'Target Heart Rate Calculator',
 'desc': 'Find your maximum heart rate and Karvonen training zones from your age and resting heart rate.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Find your max heart rate and training zones from age and resting heart rate.',
 'fields': [
   {'id': 'age', 'label': 'Age (years)', 'value': '40'},
   {'id': 'resting', 'label': 'Resting heart rate (bpm)', 'value': '60'},
 ],
 'js': r'''function calc(inp){
  var max = 220 - inp.age;
  var hrr = max - inp.resting;
  function zone(p){ return num0(inp.resting + p * hrr) + ' bpm'; }
  return [['Maximum heart rate', num0(max) + ' bpm'],
          ['Zone 1 — 50% (light)', zone(0.50)],
          ['Zone 2 — 60% (moderate)', zone(0.60)],
          ['Zone 3 — 70% (aerobic)', zone(0.70)],
          ['Zone 4 — 80% (hard)', zone(0.80)],
          ['Zone 5 — 85% (very hard)', zone(0.85)]];
}''',
 'how': '''<p>Maximum heart rate is estimated as 220 minus your age, so a 40-year-old has a maximum of about 180 beats per minute. The Karvonen method then uses your heart rate reserve — maximum minus resting heart rate — to set training zones: each zone is resting heart rate plus a percentage of that reserve.</p>
<p>At 40 with a resting rate of 60, the reserve is 120 beats per minute, so the zones run from 120 at 50% up to 162 at 85%. The lower zones suit easy runs and recovery, the middle zones suit steady aerobic training, and the top zones suit short hard intervals.</p>
<p>These zones are this calculator's own method and the results are estimates, not medical guidance. Maximum heart rate varies between people of the same age, so if the zones feel far too easy or far too hard, a heart rate monitor and how you feel are better guides than the formula alone.</p>
<p>Example: At age 30 with a resting heart rate of 70 bpm, the maximum heart rate is 190 bpm and the training zones run from 130 bpm at 50% up to 172 bpm at 85%.</p>''',
 'test': [
   {'inp': {'age': 40, 'resting': 60},
    'expect': [['Maximum heart rate', '180 bpm'], ['Zone 1 — 50% (light)', '120 bpm'], ['Zone 2 — 60% (moderate)', '132 bpm'], ['Zone 3 — 70% (aerobic)', '144 bpm'], ['Zone 4 — 80% (hard)', '156 bpm'], ['Zone 5 — 85% (very hard)', '162 bpm']]},
   {'inp': {'age': 30, 'resting': 70},
    'expect': [['Maximum heart rate', '190 bpm'], ['Zone 1 — 50% (light)', '130 bpm'], ['Zone 2 — 60% (moderate)', '142 bpm'], ['Zone 3 — 70% (aerobic)', '154 bpm'], ['Zone 4 — 80% (hard)', '166 bpm'], ['Zone 5 — 85% (very hard)', '172 bpm']]},
 ],
}

CATKEY = 'health'
