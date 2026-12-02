SPEC = {
 'slug': 'sleep-calculator',
 'title': 'Sleep Calculator',
 'desc': 'Find the best bedtime for your wake-up time using 90-minute sleep cycles, and see your total sleep hours.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Find your bedtime from your wake-up time using 90-minute sleep cycles.',
 'fields': [
   {'id': 'wake', 'label': 'Wake-up time (HH:MM)', 'type': 'text', 'value': '07:00'},
   {'id': 'cycles', 'label': 'Sleep cycles', 'type': 'select', 'value': '5', 'options': [['4', '4 cycles (6 hours)'], ['5', '5 cycles (7.5 hours)'], ['6', '6 cycles (9 hours)']]},
 ],
 'js': r'''function calc(inp){
  var parts = String(inp.wake).split(':');
  var wakeMin = Number(parts[0]) * 60 + Number(parts[1]);
  var bedMin = (wakeMin - inp.cycles * 90 + 1440) % 1440;
  var hh = Math.floor(bedMin / 60), mm = bedMin % 60;
  var bed = (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm;
  return [['Bedtime', bed],
          ['Total sleep', num(inp.cycles * 1.5, 1) + ' hours'],
          ['Sleep cycles', inp.cycles + ' × 90-minute cycles']];
}''',
 'how': '''<p>Sleep runs in cycles of about 90 minutes, and waking at the end of a cycle feels easier than waking in the middle of one. This calculator counts back from your wake-up time in 90-minute steps: bedtime is the wake-up time minus the number of cycles times 90 minutes, and total sleep is cycles times 1.5 hours.</p>
<p>For a 7:00 wake-up with 5 cycles, that is 7.5 hours back to a 23:30 bedtime. With 6 cycles it is 9 hours back to 21:30, and with 4 cycles it is 6 hours back to 1:00. The bedtime shown is the previous evening, so allow a little extra time to fall asleep on top of it.</p>
<p>Most adults do best with 5 or 6 cycles a night. If you keep waking up groggy, try shifting by one whole cycle — 90 minutes earlier or later — rather than by 15 or 30 minutes, so you still land at the end of a cycle.</p>
<p>Example: To wake at 06:30 after 6 sleep cycles, the bedtime is 21:30, giving 9.0 hours of sleep.</p>''',
 'test': [
   {'inp': {'wake': '07:00', 'cycles': '5'},
    'expect': [['Bedtime', '23:30'], ['Total sleep', '7.5 hours'], ['Sleep cycles', '5 × 90-minute cycles']]},
   {'inp': {'wake': '06:30', 'cycles': '6'},
    'expect': [['Bedtime', '21:30'], ['Total sleep', '9.0 hours'], ['Sleep cycles', '6 × 90-minute cycles']]},
 ],
}

CATKEY = 'health'
