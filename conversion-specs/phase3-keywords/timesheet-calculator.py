SPEC = {
 'slug': 'timesheet-calculator', 'title': 'Timesheet Calculator',
 'seo_title': 'Timesheet Calculator — Hours & Pay (2026)',
 'desc': 'Free timesheet calculator: add up a week of hours, apply time-and-a-half overtime over 40 hours, and work out gross pay.',
 'catname': 'Freelance & Gig Work Calculators', 'catpage': 'freelance-calculators.html',
 'niche': 'Freelance & Gig Work',
 'blurb': 'Add up weekly hours and work out gross pay with overtime.',
 'fields': [{'id': 'mon', 'label': 'Monday Hours', 'value': '8'}, {'id': 'tue', 'label': 'Tuesday Hours', 'value': '8'}, {'id': 'wed', 'label': 'Wednesday Hours', 'value': '8'}, {'id': 'thu', 'label': 'Thursday Hours', 'value': '8'}, {'id': 'fri', 'label': 'Friday Hours', 'value': '8'}, {'id': 'sat', 'label': 'Saturday Hours', 'value': '4'}, {'id': 'sun', 'label': 'Sunday Hours', 'value': '0'}, {'id': 'rate', 'label': 'Hourly Rate ($)', 'value': '25'}, {'id': 'overtime', 'label': 'Overtime at Time-and-a-Half Over 40 Hours?', 'type': 'select', 'value': 'yes', 'options': [['yes', 'Yes — pay 1.5× over 40 hours'], ['no', 'No — flat rate for all hours']]}],
 'js': r'''
function calc(inp){
  var days = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'];
  var total = 0;
  for (var i = 0; i < days.length; i++){ total += parseFloat(inp[days[i]]) || 0; }
  var rate = parseFloat(inp.rate);
  var reg = total, over = 0;
  if (inp.overtime === 'yes' && total > 40){ reg = 40; over = total - 40; }
  var regPay = reg * rate, otPay = over * rate * 1.5;
  return [['Total Hours', num0(total) + ' hours'],
          ['Regular Pay', money(regPay)],
          ['Overtime Pay', money(otPay)],
          ['Gross Pay', money(regPay + otPay)]];
}
''',
 'how': '''<p>A timesheet adds up the hours worked each day of the week, then turns them into pay. The first 40 hours are regular time at the hourly rate; any hours over 40 are overtime at time-and-a-half — 1.5 times the hourly rate — under the standard US weekly overtime rule. Gross pay is regular pay plus overtime pay.</p>
<p>The 40-hour threshold is weekly, not daily: someone who works 10 hours on Monday and 6 on Tuesday has still only worked 16 hours toward the threshold, and overtime only starts once the week passes 40. Some states and contracts pay daily overtime too, but this calculator follows the federal weekly rule.</p>
<p>Enter zero for days not worked, and use decimals for part hours — 7.5 for seven and a half hours. If your job pays a flat rate with no overtime, switch the overtime option off and every hour is paid at the same rate.</p><p>Worked example: 8 hours Monday to Friday plus 4 on Saturday is 44 hours at $25 an hour. With overtime on, regular pay is 40 &times; $25 = $1,000.00 and overtime is 4 &times; $37.50 = $150.00, for a gross pay of <b>$1,150.00</b>.</p>''',
 'test': [{'inp': {'mon': 8, 'tue': 8, 'wed': 8, 'thu': 8, 'fri': 8, 'sat': 4, 'sun': 0, 'rate': 25, 'overtime': 'yes'}, 'expect': [['Total Hours', '44 hours'], ['Regular Pay', '$1,000.00'], ['Overtime Pay', '$150.00'], ['Gross Pay', '$1,150.00']]}, {'inp': {'mon': 8, 'tue': 8, 'wed': 8, 'thu': 8, 'fri': 8, 'sat': 4, 'sun': 0, 'rate': 25, 'overtime': 'no'}, 'expect': [['Total Hours', '44 hours'], ['Regular Pay', '$1,100.00'], ['Overtime Pay', '$0.00'], ['Gross Pay', '$1,100.00']]}, {'inp': {'mon': 7, 'tue': 7, 'wed': 7, 'thu': 7, 'fri': 7, 'sat': 0, 'sun': 0, 'rate': 20, 'overtime': 'yes'}, 'expect': [['Total Hours', '35 hours'], ['Regular Pay', '$700.00'], ['Overtime Pay', '$0.00'], ['Gross Pay', '$700.00']]}],
}

CATKEY = 'freelance'
