SPEC = {
 'slug': 'day-of-the-week-calculator',
 'title': 'Day of the Week Calculator',
 'desc': 'Find the day of the week for any date — past, present, or future — with this free day of the week calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Find out which weekday any date falls on.',
 'fields': [
   {'id': 'date', 'label': 'Date', 'type': 'date', 'value': '2026-11-16'},
 ],
 'js': r'''function calc(inp){
  var d = parseDate(inp.date);
  if(isNaN(d.getTime())){ return [['Result', 'Enter a valid date.']]; }
  var names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  return [['Day of the week', names[d.getDay()]], ['Date', fmtDate(d)]];
}''',
 'how': '''<p>Every date falls on one of the seven days of the week, and the pattern repeats in a fixed cycle once leap years are accounted for. This calculator reads the date you enter and looks up which weekday it lands on, using the standard Gregorian calendar that is in everyday use.</p>
<p>Enter any date — a birthday, a wedding anniversary, a deadline, or a date years in the past or future — and the calculator returns the weekday name along with the date written out in full, so you can check it at a glance.</p>
<p>A practical use is planning around a date before you commit to it: check whether a holiday falls on a weekend, whether a future appointment lands on a Monday, or what day of the week you were born on.</p>
<p>Example: November 16, 2026 falls on a Monday.</p>''',
 'test': [
   {'inp': {'date': '2026-11-16'},
    'expect': [['Day of the week', 'Monday'], ['Date', 'November 16, 2026']]},
   {'inp': {'date': '2026-01-01'},
    'expect': [['Day of the week', 'Thursday'], ['Date', 'January 1, 2026']]},
   {'inp': {'date': '2000-01-01'},
    'expect': [['Day of the week', 'Saturday'], ['Date', 'January 1, 2000']]},
 ],
}

CATKEY = 'ecommerce'
