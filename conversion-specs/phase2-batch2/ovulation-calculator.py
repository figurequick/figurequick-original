SPEC = {
 'slug': 'ovulation-calculator',
 'title': 'Ovulation Calculator',
 'desc': 'Estimate your ovulation date and fertile window from the first day of your last period and your cycle length.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Estimate your ovulation date and fertile window from your last period.',
 'fields': [
   {'id': 'lmp', 'label': 'First day of last period', 'type': 'date', 'value': '2026-11-01'},
   {'id': 'cycle', 'label': 'Cycle length (days)', 'value': '28'},
 ],
 'js': r'''function calc(inp){
  var start = parseDate(inp.lmp);
  var ov = addDays(start, inp.cycle - 14);
  var fertStart = addDays(ov, -5);
  var fertEnd = addDays(ov, 1);
  var next = addDays(start, inp.cycle);
  return [['Estimated ovulation date', fmtDate(ov)],
          ['Fertile window', fmtDate(fertStart) + ' to ' + fmtDate(fertEnd)],
          ['Next period starts', fmtDate(next)]];
}''',
 'how': '''<p>Ovulation usually happens about 14 days before the next period starts, so this calculator finds it by adding your cycle length minus 14 days to the first day of your last period. With a 28-day cycle, that is 14 days after the period starts; with a 30-day cycle, it is 16 days after.</p>
<p>The fertile window is the six days ending just after ovulation: it opens five days before ovulation, because sperm can survive up to five days, and closes the day after ovulation. The next period is the start date plus the full cycle length.</p>
<p>These dates are estimates, not medical guidance. Ovulation timing varies from cycle to cycle, and stress, illness, or irregular cycles can shift it by several days. Use the dates as a guide only, and talk to a doctor about fertility or cycle concerns.</p>
<p>Example: With a last period starting October 5, 2026 and a 30-day cycle, ovulation is estimated for October 21, 2026, the fertile window runs October 16 to October 22, 2026, and the next period starts November 4, 2026.</p>''',
 'test': [
   {'inp': {'lmp': '2026-11-01', 'cycle': 28},
    'expect': [['Estimated ovulation date', 'November 15, 2026'], ['Fertile window', 'November 10, 2026 to November 16, 2026'], ['Next period starts', 'November 29, 2026']]},
   {'inp': {'lmp': '2026-10-05', 'cycle': 30},
    'expect': [['Estimated ovulation date', 'October 21, 2026'], ['Fertile window', 'October 16, 2026 to October 22, 2026'], ['Next period starts', 'November 4, 2026']]},
 ],
}

CATKEY = 'health'
