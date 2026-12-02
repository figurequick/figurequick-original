SPEC = {
 'slug': 'period-calculator',
 'title': 'Period Calculator',
 'desc': 'Predict your next period dates from the first day of your last period and your usual cycle length.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Predict your next period dates from your last period and cycle length.',
 'fields': [
   {'id': 'lmp', 'label': 'First day of last period', 'type': 'date', 'value': '2026-11-01'},
   {'id': 'cycle', 'label': 'Cycle length (days)', 'value': '28'},
 ],
 'js': r'''function calc(inp){
  var start = parseDate(inp.lmp);
  var next = addDays(start, inp.cycle);
  var following = addDays(start, inp.cycle * 2);
  return [['Next period starts', fmtDate(next)],
          ['Following period starts', fmtDate(following)]];
}''',
 'how': '''<p>Your next period is predicted by adding your usual cycle length to the first day of your last period. With a 28-day cycle starting November 1, the next period starts November 29, and the one after that starts December 27 — each step adds the same cycle length again.</p>
<p>The cycle length is the number of days from the first day of one period to the first day of the next. Your own average is the best number to enter: work it out from the last three or four cycles rather than guessing.</p>
<p>These dates are estimates, not medical guidance. Stress, illness, travel, or a change in routine can shift a period by days, and cycles vary naturally. If your periods are very irregular, or a period is much later than predicted, talk to a doctor.</p>
<p>Example: With a last period starting October 15, 2026 and a 30-day cycle, the next period starts November 14, 2026 and the following one starts December 14, 2026.</p>''',
 'test': [
   {'inp': {'lmp': '2026-11-01', 'cycle': 28},
    'expect': [['Next period starts', 'November 29, 2026'], ['Following period starts', 'December 27, 2026']]},
   {'inp': {'lmp': '2026-10-15', 'cycle': 30},
    'expect': [['Next period starts', 'November 14, 2026'], ['Following period starts', 'December 14, 2026']]},
 ],
}

CATKEY = 'health'
