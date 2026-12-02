SPEC = {
 'slug': 'time-zone-calculator',
 'title': 'Time Zone Calculator',
 'desc': 'Convert a time from your local time zone to another UTC offset, with this free time zone calculator - it uses your browser time zone.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Convert a time from your time zone to any UTC offset.',
 'fields': [
   {'id': 'time', 'label': 'Your local time (HH:MM)', 'type': 'text', 'value': '12:00'},
   {'id': 'target_offset', 'label': 'Target UTC offset', 'type': 'select', 'value': '5', 'options': [['-12', 'UTC-12'], ['-11', 'UTC-11'], ['-10', 'UTC-10'], ['-9', 'UTC-9'], ['-8', 'UTC-8'], ['-7', 'UTC-7'], ['-6', 'UTC-6'], ['-5', 'UTC-5'], ['-4', 'UTC-4'], ['-3', 'UTC-3'], ['-2', 'UTC-2'], ['-1', 'UTC-1'], ['0', 'UTC+0'], ['1', 'UTC+1'], ['2', 'UTC+2'], ['3', 'UTC+3'], ['4', 'UTC+4'], ['5', 'UTC+5'], ['6', 'UTC+6'], ['7', 'UTC+7'], ['8', 'UTC+8'], ['9', 'UTC+9'], ['10', 'UTC+10'], ['11', 'UTC+11'], ['12', 'UTC+12'], ['13', 'UTC+13'], ['14', 'UTC+14']]},
 ],
 'js': r'''function calc(inp){
  function toMin(s){ var p = String(s).split(':'); return (+p[0]) * 60 + (+p[1] || 0); }
  function fmt(m){ var h = Math.floor(m / 60), mm = m % 60; return ('0' + h).slice(-2) + ':' + ('0' + mm).slice(-2); }
  function offLabel(o){ return 'UTC' + (o >= 0 ? '+' : '') + o; }
  var mins = toMin(inp.time);
  if(isNaN(mins) || mins < 0 || mins >= 24 * 60){ return [['Result', 'Enter a valid time in HH:MM format.']]; }
  var localOff = -new Date().getTimezoneOffset() / 60;
  var targetOff = +inp.target_offset;
  var shifted = mins + (targetOff - localOff) * 60;
  var dayShift = Math.floor(shifted / 1440);
  var targetMins = ((shifted % 1440) + 1440) % 1440;
  var dayText = dayShift > 0 ? 'Next day' : (dayShift < 0 ? 'Previous day' : 'Same day');
  return [['Your local time', fmt(mins) + ' (' + offLabel(localOff) + ')'], ['Time at ' + offLabel(targetOff), fmt(targetMins)], ['Day shift', dayText]];
}''',
 'how': '''<p>Time zones are measured as offsets from Coordinated Universal Time, or UTC. Your browser already knows your own offset, so this calculator reads it straight from your device: it takes the time you enter, works out the difference between your offset and the target offset, and shifts the time by that difference.</p>
<p>Pick the target offset from UTC-12 to UTC+14. If the shift pushes the time past midnight, the calculator tells you the result falls on the next day; if it pushes it before midnight, it falls on the previous day. The converted time and the day shift are shown together, so a meeting time cannot be read as the wrong day by mistake.</p>
<p>Because it uses your browser time zone, there is nothing to set up — the calculator already knows where you are. One thing to keep in mind is that fixed UTC offsets do not track daylight saving time, so check whether the place you are converting to is currently on summer time before relying on the result.</p>
<p>Example: When your local time is 12:00 at UTC+0, the time at UTC+5 is 17:00 on the same day.</p>''',
 'test': [
   {'inp': {'time': '12:00', 'target_offset': '5'},
    'expect': [['Your local time', '12:00 (UTC+0)'], ['Time at UTC+5', '17:00'], ['Day shift', 'Same day']]},
   {'inp': {'time': '22:00', 'target_offset': '5'},
    'expect': [['Your local time', '22:00 (UTC+0)'], ['Time at UTC+5', '03:00'], ['Day shift', 'Next day']]},
   {'inp': {'time': '02:00', 'target_offset': '-5'},
    'expect': [['Your local time', '02:00 (UTC+0)'], ['Time at UTC-5', '21:00'], ['Day shift', 'Previous day']]},
 ],
}

CATKEY = 'ecommerce'
