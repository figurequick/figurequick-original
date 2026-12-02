SPEC = {
 'slug': 'time-card-calculator',
 'title': 'Time Card Calculator',
 'desc': 'Work out total hours worked from clock-in and clock-out times, minus an unpaid break, with this free time card calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Turn clock-in and clock-out times into hours worked.',
 'fields': [
   {'id': 'clock_in', 'label': 'Clock-in time (HH:MM)', 'type': 'text', 'value': '09:00'},
   {'id': 'clock_out', 'label': 'Clock-out time (HH:MM)', 'type': 'text', 'value': '17:30'},
   {'id': 'break_minutes', 'label': 'Unpaid break (minutes)', 'value': '30'},
 ],
 'js': r'''function calc(inp){
  function toMin(s){ var p = String(s).split(':'); return (+p[0]) * 60 + (+p[1] || 0); }
  var start = toMin(inp.clock_in), end = toMin(inp.clock_out), brk = +inp.break_minutes;
  if(isNaN(start) || isNaN(end) || !(brk >= 0)){ return [['Result', 'Enter valid times and a break of zero minutes or more.']]; }
  var mins = end - start;
  if(mins < 0){ mins += 24 * 60; }
  mins -= brk;
  if(mins < 0){ return [['Result', 'The break is longer than the shift. Check the times.']]; }
  return [['Hours worked', num(mins / 60, 2)], ['Minutes worked', num0(mins)]];
}''',
 'how': '''<p>A time card turns a shift into hours worked. Take the clock-out time, subtract the clock-in time, and subtract the unpaid break in minutes. A 09:00 start, a 17:30 finish, and a 30-minute break is 8 hours and 30 minutes minus 30 minutes, which is 8 hours worked.</p>
<p>Times use the 24-hour clock, so 5:30 in the afternoon is 17:30. If the clock-out time is earlier than the clock-in time, the calculator treats the shift as running overnight and adds 24 hours, so a 22:00 to 06:00 night shift counts as 8 hours before the break is taken off.</p>
<p>Use it to check a payslip, to add up a week of shifts, or to see what a single shift is worth at your hourly rate. For a full week, work out each day separately and add the hours together.</p>
<p>Example: Clocking in at 09:00 and out at 17:30 with a 30-minute break is 8.00 hours worked, or 480 minutes.</p>''',
 'test': [
   {'inp': {'clock_in': '09:00', 'clock_out': '17:30', 'break_minutes': 30},
    'expect': [['Hours worked', '8.00'], ['Minutes worked', '480']]},
   {'inp': {'clock_in': '08:00', 'clock_out': '16:00', 'break_minutes': 60},
    'expect': [['Hours worked', '7.00'], ['Minutes worked', '420']]},
   {'inp': {'clock_in': '22:00', 'clock_out': '06:00', 'break_minutes': 30},
    'expect': [['Hours worked', '7.50'], ['Minutes worked', '450']]},
 ],
}

CATKEY = 'ecommerce'
