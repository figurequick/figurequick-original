"""P0 edit for the Time Calculator REWORK (audit 2026-11-22).
Rework of an EXISTING page — no catalog.json, sitemap, or count
changes. Changes: seconds field added + js rewritten in seconds
since midnight (Result in HH:MM:SS, Day change row, Minutes since
midnight, Total seconds since midnight, Decimal hours); guide
rewritten with H2s; title/desc/meta/intro/variants reworked;
wl_line added (the page has none); NEXT_STEPS added (the page has
none); 5 new test cases replacing the old 1.
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'time-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Time Calculator' in block and 'Add & Subtract Time' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- title / desc / wl_line (seo_title stays "Time Calculator — Add & Subtract Time") ---
rep(" 'slug': 'time-calculator', 'title': 'Time Calculator',\n 'seo_title': 'Time Calculator — Add & Subtract Time',\n 'desc': 'Add or subtract hours and minutes from a time of day.',",
    " 'slug': 'time-calculator', 'title': 'Time Calculator 2026',\n 'seo_title': 'Time Calculator — Add & Subtract Time',\n 'desc': 'Add or subtract hours, minutes and seconds from a time of day — with the day change, decimal hours, and total minutes and seconds.',\n 'wl_line': 'Scheduling apps, payroll tools, and shift-planning sites embed this time calculator on their own site, under their own brand.',")

# --- seconds field (after the minutes field) ---
rep("   {'id': 'minutes', 'label': 'Minutes', 'value': '45'},\n ],",
    "   {'id': 'minutes', 'label': 'Minutes', 'value': '45'},\n   {'id': 'seconds', 'label': 'Seconds', 'value': '0'},\n ],")

# --- js: replace the whole calc ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function parseHM(s){
  var p = String(s).split(':');
  return parseInt(p[0], 10) * 3600 + parseInt(p[1] || '0', 10) * 60;
}
function _timeFmt(total){
  var h = Math.floor(total / 3600), m = Math.floor((total % 3600) / 60), s = total % 60;
  var ap = h >= 12 ? 'PM' : 'AM';
  var h12 = h % 12; if (h12 === 0) h12 = 12;
  return ('0' + h).slice(-2) + ':' + ('0' + m).slice(-2) + ':' + ('0' + s).slice(-2) + ' (' + h12 + ':' + ('0' + m).slice(-2) + ':' + ('0' + s).slice(-2) + ' ' + ap + ')';
}
function calc(inp){
  var t = parseHM(inp.start);
  var delta = inp.hours * 3600 + inp.minutes * 60 + inp.seconds;
  var res = inp.op === 'add' ? t + delta : t - delta;
  var day = Math.floor(res / 86400);
  var w = ((res % 86400) + 86400) % 86400;
  var dc = day === 0 ? 'Same day' : day > 0 ? 'Next day (+' + day + ' day' + (day > 1 ? 's' : '') + ')' : 'Previous day (\u2212' + (-day) + ' day' + (-day > 1 ? 's' : '') + ')';
  return [['Result', _timeFmt(w)],
          ['Day change', dc],
          ['Minutes since midnight', num(w / 60, 1) + ' minutes'],
          ['Total seconds since midnight', num0(w) + ' seconds'],
          ['Decimal hours', num(w / 3600, 2) + ' hours']];
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- guide: replace the whole how with the H2 guide ---
# NOTE: the how block closes with </p>''' on ONE line (no \n before '''),
# as on the date/age pages — find the first ''' after the opening marker.
hi = block.find(" 'how': '''")
assert hi != -1
he = block.find("'''", hi + len(" 'how': '''"))
assert he != -1
NEW_HOW = """ 'how': '''<h2>How to add and subtract time</h2><p>An add time calculator works by converting each time to minutes since midnight, adding or subtracting, then converting back — never by doing decimal arithmetic on clock times. 9:30 is 570 minutes; adding 2 hours 45 minutes (165 minutes) gives 735 minutes, which is 12:15. With seconds, the same method works in seconds since midnight: 1 hour 45 minutes 50 seconds plus 2 hours 30 minutes 25 seconds is 15,375 seconds, which is 4 hours 16 minutes 15 seconds — 4.2708 decimal hours, or 256.25 minutes.</p>
<h2>What happens when the result crosses midnight?</h2><p>Adding past 24:00 rolls into the next morning: 23:30 plus 2 hours is 01:30 the next day. Subtracting past 00:00 rolls back to the previous evening: 00:30 minus 1 hour is 23:30 the previous day. The calculator says which day the result falls on — "Same day", "Next day (+1 day)", or "Previous day (−1 day)" — instead of silently wrapping around midnight.</p>
<h2>Seconds and decimal hours</h2><p>The decimal-hours row is the time in hours as a decimal: divide the minutes by 60. 15 minutes is 0.25 hours, 30 minutes is 0.5 hours, 45 minutes is 0.75 hours, and 7 hours 45 minutes is 7.75 hours. That is the form payroll uses: hours worked times the hourly rate is the pay, so 7.75 hours at $25 an hour is $193.75. The total-minutes and total-seconds rows are the same result counted from midnight, which is the form a duration or a timecard needs.</p>
<h2>12-hour vs 24-hour time</h2><p>12:00 AM is midnight (00:00) and 12:00 PM is noon (12:00) — the two times people mix up most. 2:00 PM is 14:00, 11:59 PM is 23:59, and 12:30 AM is 00:30. The 12-hour clock's midnight/noon ambiguity is the reason the 24-hour clock exists, and the result on this page shows both formats so there is no guessing.</p>
<h2>Why is time measured in 60s?</h2><p>Time is measured base-60, inherited from the Sumerians in the 3rd millennium BC and adopted by the Babylonians. 60 is a superior highly composite number with 12 factors, so one hour divides evenly into 30, 20, 15, 12, 10, 6, 5, 4, 3, 2, and 1 minute. The 24-hour day comes from the Egyptians, who divided daylight into 12 parts by sundial and the night into 12 parts by stars, and from Hipparchus, who proposed 12 hours of daylight and 12 of darkness based on the equinox. Fixed-length hours only became commonplace in the 14th century, with mechanical clocks.</p>
<h2>How many minutes and seconds are in a day?</h2><p>One day is 24 hours, 1,440 minutes, and 86,400 seconds. One hour is 60 minutes and 3,600 seconds, and one minute is 60 seconds. To work out the time between two times, use the <a href='/time-duration-calculator'>time duration calculator</a>, which is this site's time between two times calculator; to work out the hours in a shift, use the <a href='/time-card-calculator'>time card calculator</a> or the <a href='/hours-calculator'>hours calculator</a>; to convert a time to another time zone, use the <a href='/time-zone-calculator'>time zone calculator</a>; to count the days between two dates, use the <a href='/date-calculator'>date calculator</a>.</p>
<p>Worked example: 9:30 + 2 hours 45 minutes = <b>12:15 (12:15 PM)</b>.</p><p>Sources: the time arithmetic is the minutes-since-midnight method, checked in Python; the sexagesimal history and the units of time as given by calculator.net; the worked examples for the four operations as given by calculatorsoup.com; the decimal-hours conversion as given by devicecheckhub.com. The worked-example arithmetic is simple counting, checked in Python.</p>"""
block = block[:hi] + NEW_HOW + block[he:]

# --- test cases: replace the old 1 with the new 5 ---
ti = block.find(" 'test': [")
assert ti != -1
te = block.find("}],\n})", ti)
assert te != -1
NEW_TEST = """ 'test': [{'inp': {'start': '9:30', 'op': 'add', 'hours': 2, 'minutes': 45, 'seconds': 0},
           'expect': [['Result', '12:15:00 (12:15:00 PM)'], ['Day change', 'Same day'], ['Minutes since midnight', '735.0 minutes'], ['Total seconds since midnight', '44,100 seconds'], ['Decimal hours', '12.25 hours']]},
   {'inp': {'start': '23:30', 'op': 'add', 'hours': 2, 'minutes': 0, 'seconds': 0},
    'expect': [['Result', '01:30:00 (1:30:00 AM)'], ['Day change', 'Next day (+1 day)'], ['Minutes since midnight', '90.0 minutes'], ['Total seconds since midnight', '5,400 seconds'], ['Decimal hours', '1.50 hours']]},
   {'inp': {'start': '00:30', 'op': 'sub', 'hours': 1, 'minutes': 0, 'seconds': 0},
    'expect': [['Result', '23:30:00 (11:30:00 PM)'], ['Day change', 'Previous day (\u22121 day)'], ['Minutes since midnight', '1,410.0 minutes'], ['Total seconds since midnight', '84,600 seconds'], ['Decimal hours', '23.50 hours']]},
   {'inp': {'start': '8:00', 'op': 'add', 'hours': 1, 'minutes': 30, 'seconds': 0},
    'expect': [['Result', '09:30:00 (9:30:00 AM)'], ['Day change', 'Same day'], ['Minutes since midnight', '570.0 minutes'], ['Total seconds since midnight', '34,200 seconds'], ['Decimal hours', '9.50 hours']]},
   {'inp': {'start': '9:30', 'op': 'add', 'hours': 1, 'minutes': 45, 'seconds': 30},
    'expect': [['Result', '11:15:30 (11:15:30 AM)'], ['Day change', 'Same day'], ['Minutes since midnight', '675.5 minutes'], ['Total seconds since midnight', '40,530 seconds'], ['Decimal hours', '11.26 hours']]}]"""
block = block[:ti] + NEW_TEST + block[te + len("}],"):]
lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P0 build_catalog.py edits written')

# --- NEXT_STEPS entry (the page has none) — insert after the age entry ---
src = open(p).read()
old_ns = "    'age-calculator': ['date-calculator', 'time-calculator', 'day-of-the-week-calculator', 'retirement-calculator'],"
assert src.count(old_ns) == 1
open(p, 'w').write(src.replace(old_ns, old_ns + "\n    'time-calculator': ['time-duration-calculator', 'time-card-calculator', 'date-calculator', 'age-calculator'],"))
print('NEXT_STEPS entry added (after age)')

# --- keyword-data rework (cats-fitness-other.json) ---
kf = 'keyword-data/cats-fitness-other.json'
kd = json.load(open(kf))
e = kd['time-calculator']
e['variants'] = ['time duration calculator', 'hours calculator', 'add time calculator', 'time between two times calculator']
e['meta'] = 'Free time calculator: add or subtract hours, minutes and seconds from a time of day — with the day change, decimal hours, and total minutes and seconds. No sign-up.'
e['intro'] = 'Use this free time calculator to add or subtract hours, minutes and seconds from any time of day — and see the result in 24-hour and 12-hour formats, whether it falls on the same day or the next, and how many decimal hours it is.'
assert len(e['faq']) == 5
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data reworked (variants/meta/intro; FAQs stay 5 for P1)')
