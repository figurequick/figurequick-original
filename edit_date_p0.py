"""P0 edit for the Date Calculator REWORK (audit 2026-11-22).
Rework of an EXISTING page — no catalog.json, sitemap, or count
changes. Changes: mode select gains a third option ('busadd'); new
'inclusive' select field; js rewritten (Y/M/D breakdown, weekday,
business days with the 2026-2027 US federal holiday table, busadd
mode); guide rewritten with H2s; title/seo_title/desc/meta/intro/
variants reworked; wl_line added (the page has none); NEXT_STEPS
added (the page has none); 6 new test cases replacing the old 2.
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'date-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Date Calculator' in block and 'Days Between Dates' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- title / seo_title / desc / wl_line ---
rep(" 'slug': 'date-calculator', 'title': 'Date Calculator',\n 'seo_title': 'Date Calculator — Days Between Dates',\n 'desc': 'Add or subtract days from a date, or find the number of days between two dates.',\n 'catname': 'Other Calculators', 'catpage': 'other-calculators.html',",
    " 'slug': 'date-calculator', 'title': 'Date Calculator 2026',\n 'seo_title': 'Date Calculator — Days Between Dates, Add Days & Business Days',\n 'desc': 'Add or subtract days from a date, count the days between two dates, or work out the business days — with the weekday and the years, months and days breakdown.',\n 'catname': 'Other Calculators', 'catpage': 'other-calculators.html',\n 'wl_line': 'Planning blogs, HR teams, and project tools embed this date calculator on their own site, under their own brand.',")

# --- fields: third mode option + new inclusive select ---
rep("""   {'id': 'mode', 'label': 'What to calculate', 'type': 'select', 'value': 'add',
    'options': [['add', 'Add days to a date'], ['diff', 'Days between two dates']]},
   {'id': 'date1', 'label': 'Date', 'type': 'date', 'value': '2026-01-01'},
   {'id': 'days', 'label': 'Days to add', 'value': '100'},
   {'id': 'date2', 'label': 'Second date (for days between)', 'type': 'date', 'value': '2026-04-11'},""",
    """   {'id': 'mode', 'label': 'What to calculate', 'type': 'select', 'value': 'add',
    'options': [['add', 'Add days to a date'], ['diff', 'Days between two dates'], ['busadd', 'Add business days']]},
   {'id': 'date1', 'label': 'Date', 'type': 'date', 'value': '2026-01-01'},
   {'id': 'days', 'label': 'Days to add', 'value': '100'},
   {'id': 'date2', 'label': 'Second date (for days between)', 'type': 'date', 'value': '2026-04-11'},
   {'id': 'inclusive', 'label': 'Count both dates?', 'type': 'select', 'value': 'no',
    'options': [['no', 'Exclusive — end date not counted'], ['yes', 'Inclusive — count both dates']]},""")

# --- js: replace the whole calc ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
var _DC_HOL = {'2026-01-01':1,'2026-01-19':1,'2026-02-16':1,'2026-05-25':1,'2026-06-19':1,'2026-07-04':1,'2026-09-07':1,'2026-10-12':1,'2026-11-11':1,'2026-11-26':1,'2026-12-25':1,'2027-01-01':1,'2027-01-18':1,'2027-02-15':1,'2027-05-31':1,'2027-06-19':1,'2027-07-04':1,'2027-09-06':1,'2027-10-11':1,'2027-11-11':1,'2027-11-25':1,'2027-12-25':1};
function _dcIso(d){ return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
function _dcWd(d){ return d.toLocaleDateString('en-US', {weekday: 'long'}); }
function _dcYmd(a, b){
  var y = b.getFullYear() - a.getFullYear();
  var m = b.getMonth() - a.getMonth();
  var dd = b.getDate() - a.getDate();
  if (dd < 0) { m -= 1; dd += new Date(b.getFullYear(), b.getMonth(), 0).getDate(); }
  if (m < 0) { y -= 1; m += 12; }
  return y + ' years, ' + m + ' months, ' + dd + ' days';
}
function _dcBus(a, b, incl){
  var n = 0;
  var d = new Date(a);
  if (!incl) d.setDate(d.getDate() + 1);
  while (d <= b) {
    var g = d.getDay();
    if (g !== 0 && g !== 6 && !_DC_HOL[_dcIso(d)]) n++;
    d.setDate(d.getDate() + 1);
  }
  return n;
}
function calc(inp){
  var d1 = parseDate(inp.date1);
  var mode = inp.mode || 'add';
  var incl = inp.inclusive === 'yes';
  if (mode === 'add') {
    var r = addDays(d1, inp.days);
    return [['Resulting date', fmtDate(r)], ['Weekday', _dcWd(r)]];
  }
  if (mode === 'busadd') {
    var d = new Date(d1);
    var step = inp.days >= 0 ? 1 : -1;
    var left = Math.abs(inp.days);
    while (left > 0) {
      d.setDate(d.getDate() + step);
      var g = d.getDay();
      if (g !== 0 && g !== 6 && !_DC_HOL[_dcIso(d)]) left--;
    }
    return [['Resulting date', fmtDate(d)], ['Weekday', _dcWd(d)]];
  }
  var d2 = parseDate(inp.date2);
  var lo = d1 <= d2 ? d1 : d2, hi = d1 <= d2 ? d2 : d1;
  var diff = daysBetween(lo, hi);
  var days = incl ? diff + 1 : diff;
  var rows = [];
  rows.push(['Days between', num0(days) + ' days']);
  rows.push(['Weeks', num(days / 7, 1) + ' weeks']);
  rows.push(['Years, months, days', _dcYmd(lo, hi)]);
  rows.push(['Weekday of the second date', _dcWd(d2)]);
  rows.push(['Business days', num0(_dcBus(lo, hi, incl))]);
  return rows;
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- guide: replace the whole how with the H2 guide ---
# NOTE: the how block closes with </p>''' on ONE line (no \n before '''),
# unlike the js block — so find the first ''' after the opening marker.
hi = block.find(" 'how': '''")
assert hi != -1
he = block.find("'''", hi + len(" 'how': '''"))
assert he != -1
NEW_HOW = """ 'how': '''<h2>How to add days to a date</h2><p>To add days to a date, count forward on the calendar, skipping across month and year boundaries as needed. January 1 plus 100 days is April 11, because January has 31 days, February has 28 in a non-leap year, and March has 31 — and April 11, 2026 is a Saturday, which the calculator shows next to the resulting date. To go backwards instead, enter a negative number: January 1, 2026 minus 100 days is September 23, 2025, a Tuesday. A days between dates calculator works the same way in reverse — it counts the days from one date to another.</p>
<h2>How to calculate days between two dates</h2><p>To calculate days between two dates, subtract the earlier date from the later one — the count runs from the first date up to, but not including, the second date. January 1 to December 31, 2026 is 364 days, or 52 weeks, or 0 years, 11 months and 30 days. That is the exclusive count, and it is what every date calculator uses by default. The inclusive count adds one — it counts both dates — so the same span is 365 days. Pick "Inclusive — count both dates" above if you want both endpoints counted. To calculate days between two dates the other way round, swap them: the answer is the same either way.</p>
<h2>Business days vs calendar days</h2><p>Calendar days count every day; business days count Monday to Friday, excluding U.S. federal holidays. January 1 to December 31, 2026 is 364 calendar days, 260 weekdays, and 251 business days — the nine weekday holidays in that span are Martin Luther King Jr. Day, Presidents' Day, Memorial Day, Juneteenth, Labor Day, Columbus Day, Veterans Day, Thanksgiving, and Christmas. July 4, 2026 falls on a Saturday, so it costs no business day. The holiday table on this page covers 2026 and 2027; outside those years the count uses weekdays only. To add business days to a date instead — October 1 plus 15 business days is October 23, 2026, a Friday, with the October 12 holiday excluded — pick "Add business days" above.</p>
<h2>Leap years</h2><p>A year is a leap year if it is divisible by 4, except century years that are not divisible by 400. 2000 was a leap year; 1900 was not; 2024 was; 2026 is not. A date range that includes February 29 has one extra day: February 28, 2024 plus 1 day is February 29, 2024, a Thursday.</p>
<h2>What day of the week is it?</h2><p>Every result on this page shows the weekday next to the date — April 11, 2026 is a Saturday, December 31, 2026 is a Thursday, January 1, 2026 is a Thursday. To find the weekday of any date on its own, see the <a href='/day-of-the-week-calculator'>day of the week calculator</a>. To work out your age from a birth date, see the <a href='/age-calculator'>age calculator</a>; to add hours and minutes to a time of day, see the <a href='/time-calculator'>time calculator</a>.</p>
<h2>The Gregorian calendar</h2><p>The calendar we use is the Gregorian calendar. The Julian calendar it replaced drifted about 11 minutes a year — one day in 128 years — and by 1582 it was 10 days off, so Pope Gregory XIII skipped 10 days: the day after October 4, 1582 was October 15. He also changed the century rule, which is why 1900 was not a leap year and 2000 was. The Gregorian calendar is out by one day in 3,030 years.</p>
<p>Worked example: January 1, 2026 plus 100 days is April 11, 2026, a Saturday. January 1 to December 31, 2026 is 364 days, 52.0 weeks, 0 years, 11 months, 30 days, with 251 business days — and 365 days if both dates are counted.</p><p>Sources: the date arithmetic is standard calendar math, checked in Python; the leap-year rule and the Gregorian history as given by calculator.net and omnicalculator.com; the 2026 and 2027 U.S. federal holidays from calculator.net's holiday tables. The worked-example arithmetic is simple counting, checked in Python.</p>"""
block = block[:hi] + NEW_HOW + block[he:]

# --- test cases: replace the old 2 with the new 6 ---
ti = block.find(" 'test': [")
assert ti != -1
te = block.find("\n ],\n})", ti)
assert te != -1
NEW_TEST = """ 'test': [{'inp': {'mode': 'add', 'date1': '2026-01-01', 'days': 100, 'date2': '2026-04-11', 'inclusive': 'no'},
           'expect': [['Resulting date', 'April 11, 2026'], ['Weekday', 'Saturday']]},
   {'inp': {'mode': 'diff', 'date1': '2026-01-01', 'days': 100, 'date2': '2026-04-11', 'inclusive': 'no'},
    'expect': [['Days between', '100 days'], ['Weeks', '14.3 weeks'], ['Years, months, days', '0 years, 3 months, 10 days'], ['Weekday of the second date', 'Saturday'], ['Business days', '69']]},
   {'inp': {'mode': 'diff', 'date1': '2026-01-01', 'days': 100, 'date2': '2026-12-31', 'inclusive': 'no'},
    'expect': [['Days between', '364 days'], ['Weeks', '52.0 weeks'], ['Years, months, days', '0 years, 11 months, 30 days'], ['Weekday of the second date', 'Thursday'], ['Business days', '251']]},
   {'inp': {'mode': 'diff', 'date1': '2026-01-01', 'days': 100, 'date2': '2026-12-31', 'inclusive': 'yes'},
    'expect': [['Days between', '365 days'], ['Weeks', '52.1 weeks'], ['Years, months, days', '0 years, 11 months, 30 days'], ['Weekday of the second date', 'Thursday'], ['Business days', '251']]},
   {'inp': {'mode': 'add', 'date1': '2024-02-28', 'days': 1, 'date2': '2026-04-11', 'inclusive': 'no'},
    'expect': [['Resulting date', 'February 29, 2024'], ['Weekday', 'Thursday']]},
   {'inp': {'mode': 'busadd', 'date1': '2026-10-01', 'days': 15, 'date2': '2026-04-11', 'inclusive': 'no'},
    'expect': [['Resulting date', 'October 23, 2026'], ['Weekday', 'Friday']]},
 ]"""
block = block[:ti] + NEW_TEST + block[te + len("\n ],"):]
lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P0 build_catalog.py edits written')

# --- NEXT_STEPS entry (the page has none) ---
src = open(p).read()
old_ns = "    'day-counter-calculator': ['date-calculator', 'age-calculator', 'time-calculator', 'time-duration-calculator'],"
if src.count(old_ns) == 1:
    new_ns = old_ns + "\n    'date-calculator': ['age-calculator', 'time-calculator', 'day-counter-calculator', 'day-of-the-week-calculator'],"
    open(p, 'w').write(src.replace(old_ns, new_ns))
    print('NEXT_STEPS entry added (after day-counter)')
else:
    # fall back: insert after the eps-calculator NEXT_STEPS line
    alt = "    'eps-calculator': ['dividend-calculator', 'investment-calculator', 'retirement-calculator', 'dividend-drip-calculator'],"
    assert src.count(alt) == 1
    open(p, 'w').write(src.replace(alt, alt + "\n    'date-calculator': ['age-calculator', 'time-calculator', 'day-counter-calculator', 'day-of-the-week-calculator'],"))
    print('NEXT_STEPS entry added (after eps)')

# --- keyword-data rework (cats-fitness-other.json) ---
kf = 'keyword-data/cats-fitness-other.json'
kd = json.load(open(kf))
e = kd['date-calculator']
e['variants'] = ['days between dates calculator', 'days between two dates', 'add days to a date', 'calculate days between two dates']
e['meta'] = 'Free date calculator: add or subtract days from a date, count the days between two dates, and work out the business days — with the weekday and the years, months and days breakdown. No sign-up.'
e['intro'] = 'Use this free date calculator to add or subtract days from a date, count the days between two dates, and work out the business days — with the weekday and the years, months and days breakdown.'
assert len(e['faq']) == 5
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data reworked (variants/meta/intro; FAQs stay 5 for P1)')
