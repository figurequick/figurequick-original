SPEC = {
 'slug': 'day-counter-calculator',
 'title': 'Day Counter Calculator',
 'desc': 'Count the exact number of days between two dates, plus the same span in weeks, with a free day counter calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Count the days between any two dates, in days and weeks.',
 'fields': [
   {'id': 'start_date', 'label': 'Start date', 'type': 'date', 'value': '2026-01-01'},
   {'id': 'end_date', 'label': 'End date', 'type': 'date', 'value': '2026-01-31'},
 ],
 'js': r'''function calc(inp){
  var a = parseDate(inp.start_date), b = parseDate(inp.end_date);
  if(isNaN(a.getTime()) || isNaN(b.getTime())){ return [['Result', 'Enter two valid dates.']]; }
  var d = daysBetween(a, b);
  if(d < 0){ return [['Result', 'The end date is before the start date. Swap the dates to count forward.']]; }
  return [['Days between dates', num0(d)], ['Weeks', num(d / 7, 2)]];
}''',
 'how': '''<p>A day counter measures the gap between two calendar dates by counting the full days from the start date up to the end date. The start date itself is not counted, so January 1 to January 31 is 30 days, not 31. The calculator also converts the same span into weeks by dividing the day count by seven.</p>
<p>Enter the earlier date first and the later date second. If the end date falls before the start date, the calculator asks you to swap them, because a negative day count is rarely what anyone means when counting down to something.</p>
<p>This is handy for counting down to a trip, a deadline, or an event, for working out how long ago something happened, or for checking the length of a rental, a subscription, or a project in plain days instead of guessing from the calendar.</p>
<p>Example: From January 1, 2026 to January 31, 2026 there are 30 days, or 4.29 weeks.</p>''',
 'test': [
   {'inp': {'start_date': '2026-01-01', 'end_date': '2026-01-31'},
    'expect': [['Days between dates', '30'], ['Weeks', '4.29']]},
   {'inp': {'start_date': '2026-02-01', 'end_date': '2026-03-01'},
    'expect': [['Days between dates', '28'], ['Weeks', '4.00']]},
   {'inp': {'start_date': '2025-12-25', 'end_date': '2026-01-01'},
    'expect': [['Days between dates', '7'], ['Weeks', '1.00']]},
 ],
}

CATKEY = 'ecommerce'
