SPEC = {
 'slug': 'time-duration-calculator',
 'title': 'Time Duration Calculator',
 'desc': 'Find how long something lasts between a start time and an end time, in hours and minutes, with this free time duration calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Find the time between a start time and an end time.',
 'fields': [
   {'id': 'start_time', 'label': 'Start time (HH:MM)', 'type': 'text', 'value': '09:15'},
   {'id': 'end_time', 'label': 'End time (HH:MM)', 'type': 'text', 'value': '17:45'},
 ],
 'js': r'''function calc(inp){
  function toMin(s){ var p = String(s).split(':'); return (+p[0]) * 60 + (+p[1] || 0); }
  var start = toMin(inp.start_time), end = toMin(inp.end_time);
  if(isNaN(start) || isNaN(end)){ return [['Result', 'Enter valid times in HH:MM format.']]; }
  var mins = end - start;
  if(mins < 0){ mins += 24 * 60; }
  var h = Math.floor(mins / 60), m = mins % 60;
  return [['Duration (hours)', num(mins / 60, 2)], ['Duration', h + ' h ' + m + ' min'], ['Total minutes', num0(mins)]];
}''',
 'how': '''<p>A time duration is the gap between a start time and an end time. Subtract the start from the end, and the result is the length of the event, the shift, or the trip. A start of 09:15 and an end of 17:45 is 8 hours and 30 minutes.</p>
<p>Times use the 24-hour clock, so 5:45 in the afternoon is 17:45. If the end time is earlier than the start time, the calculator assumes the event ran overnight and adds 24 hours — a film that starts at 22:30 and ends at 01:15 lasted 2 hours and 45 minutes.</p>
<p>The result comes in three forms: decimal hours, hours and minutes, and total minutes, so you can use whichever fits — decimal hours for a timesheet, hours and minutes for a schedule, and total minutes for adding several durations together.</p>
<p>Example: From 09:15 to 17:45 is 8 hours 30 minutes — 8.50 hours, or 510 minutes in total.</p>''',
 'test': [
   {'inp': {'start_time': '09:15', 'end_time': '17:45'},
    'expect': [['Duration (hours)', '8.50'], ['Duration', '8 h 30 min'], ['Total minutes', '510']]},
   {'inp': {'start_time': '22:30', 'end_time': '01:15'},
    'expect': [['Duration (hours)', '2.75'], ['Duration', '2 h 45 min'], ['Total minutes', '165']]},
   {'inp': {'start_time': '12:00', 'end_time': '12:30'},
    'expect': [['Duration (hours)', '0.50'], ['Duration', '0 h 30 min'], ['Total minutes', '30']]},
 ],
}

CATKEY = 'ecommerce'
