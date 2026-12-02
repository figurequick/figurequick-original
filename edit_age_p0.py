"""P0 edit for the Age Calculator REWORK (audit 2026-11-22).
Rework of an EXISTING page — no catalog.json, sitemap, or count
changes. Changes: js rewritten (total-units breakdown, birth
weekday, next birthday in full, Feb 29 -> Feb 28 fix); guide
rewritten with H2s; title/desc/meta/intro/variants reworked;
wl_line added (the page has none); NEXT_STEPS added (the page has
none); 4 new test cases replacing the old 1.
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'age-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Age Calculator' in block and 'How Old Am I' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- title / desc / wl_line (seo_title stays "Age Calculator — How Old Am I? (2026)") ---
rep(" 'slug': 'age-calculator', 'title': 'Age Calculator',\n 'seo_title': 'Age Calculator — How Old Am I? (2026)',\n 'desc': 'Calculate your exact age in years, months, and days from your date of birth, plus total days lived and days until your next birthday.',\n 'catname': 'Other Calculators', 'catpage': 'other-calculators.html',",
    " 'slug': 'age-calculator', 'title': 'Age Calculator 2026',\n 'seo_title': 'Age Calculator — How Old Am I? (2026)',\n 'desc': 'Calculate your exact age in years, months, and days from your date of birth — plus total days, weeks, hours and seconds lived, the weekday you were born, and days until your next birthday.',\n 'catname': 'Other Calculators', 'catpage': 'other-calculators.html',\n 'wl_line': 'Parenting blogs, HR teams, and birthday sites embed this age calculator on their own site, under their own brand.',")

# --- js: replace the whole calc ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _ageIsLeap(y){ return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0; }
function _ageBday(dob, y){
  if (dob.getMonth() === 1 && dob.getDate() === 29 && !_ageIsLeap(y)) return new Date(y, 1, 28);
  return new Date(y, dob.getMonth(), dob.getDate());
}
function _ageWd(d){ return d.toLocaleDateString('en-US', {weekday: 'long'}); }
function calc(inp){
  var dob = parseDate(inp.dob), today = inp.today ? parseDate(inp.today) : new Date();
  var y = today.getFullYear() - dob.getFullYear();
  var m = today.getMonth() - dob.getMonth();
  var d = today.getDate() - dob.getDate();
  if (d < 0) { m -= 1; var prev = new Date(today.getFullYear(), today.getMonth(), 0); d += prev.getDate(); }
  if (m < 0) { y -= 1; m += 12; }
  var totalDays = daysBetween(dob, today);
  var nextB = _ageBday(dob, today.getFullYear());
  if (nextB < today) nextB = _ageBday(dob, today.getFullYear() + 1);
  return [['Your age', y + ' years, ' + m + ' months, ' + d + ' days'],
          ['Total days lived', num0(totalDays) + ' days'],
          ['Total weeks lived', num(totalDays / 7, 1) + ' weeks'],
          ['Total months lived', num0(y * 12 + m) + ' months'],
          ['Total hours lived', num0(totalDays * 24) + ' hours'],
          ['Total minutes lived', num0(totalDays * 1440) + ' minutes'],
          ['Total seconds lived', num0(totalDays * 86400) + ' seconds'],
          ['Born on a', _ageWd(dob)],
          ['Next birthday', fmtDate(nextB)],
          ['Weekday of next birthday', _ageWd(nextB)],
          ['Age at next birthday', num0(nextB.getFullYear() - dob.getFullYear())],
          ['Days until next birthday', num0(daysBetween(today, nextB)) + ' days']];
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- guide: replace the whole how with the H2 guide ---
# NOTE: the how block closes with </p>''' on ONE line (no \n before '''),
# as on the date page — find the first ''' after the opening marker.
hi = block.find(" 'how': '''")
assert hi != -1
he = block.find("'''", hi + len(" 'how': '''"))
assert he != -1
NEW_HOW = """ 'how': '''<h2>How old am I?</h2><p>How old am I? Your age is the time between your date of birth and today, counted in calendar years, months, and days — that is what a chronological age calculator does. A year counts when your birthday passes, and months count from the day of the month you were born on — so someone born on May 15 is exactly 36 years and 6 months old on November 15. The count is calendar subtraction, never total days divided by 365: count completed years first, then completed months from the last birthday, then the leftover days, borrowing from the previous month when the day goes negative.</p>
<h2>Your age in days, weeks, hours and seconds</h2><p>The total days lived is the exact day count, which is why it is not simply years times 365: leap years add extra days. The same span in other units — 1,403.1 weeks, 235,728 hours, 848,620,800 seconds for someone born January 1, 2000 on November 22, 2026 — is the same count, just divided: weeks are days ÷ 7, hours are days × 24, minutes × 1,440, seconds × 86,400. Enter your date of birth in the how old am i calculator above and it shows all of them at once. The average Gregorian year is 365.2425 days and the average month is 30.436875 days, which is why dividing by 365 gives the wrong answer.</p>
<h2>Your next birthday</h2><p>Your next birthday is the next occurrence of your birth month and day, and the calculator shows the date, the weekday, the age you will turn, and how many days away it is. Someone born January 1, 2000 has their next birthday on January 1, 2027, a Friday, 40 days from November 22, 2026 — and they will turn 27. If your birthday is today, the count is 0 days.</p>
<h2>Born on February 29</h2><p>If you were born on February 29, your birthday falls on February 28 in non-leap years — that is the rule this calculator uses, and the one most jurisdictions use for age-of-majority purposes (Australia and the UK use February 28; the US varies by state). A year is a leap year if it is divisible by 4, except century years that are not divisible by 400: 1900 was not a leap year, 2000 was, and 2100 will not be. About 1 in 1,461 people is born on February 29 — a 4-year cycle is 4 × 365 + 1 = 1,461 days. Someone born February 29, 2000 is 26 years, 8 months, 24 days old on November 22, 2026, was born on a Tuesday, and has their next birthday on February 28, 2027, a Sunday, 98 days away.</p>
<h2>How to calculate age on a future date</h2><p>To calculate age on a future date, put that date in the "Age at this date" field: the calculator works out your exact age on that day. It is handy for checking your age on a specific day in the past or future, such as a license renewal date, a school enrollment cutoff, or a retirement eligibility date. The exact years, months, and days matter for those cutoffs, where being a single day short can change the answer. To find the weekday of any date on its own, see the <a href='/day-of-the-week-calculator'>day of the week calculator</a>; to count the days between two dates, see the <a href='/date-calculator'>date calculator</a>; to add hours and minutes to a time of day, see the <a href='/time-calculator'>time calculator</a>; to plan the retirement the years fund, see the <a href='/retirement-calculator'>retirement calculator</a>.</p>
<h2>Legal ages in the US</h2><p>In the US, 18 is the voting age and the age of majority in most states (Alabama and Nebraska set it at 19, Mississippi at 21); 21 is the alcohol purchase age nationwide; 62 is the earliest Social Security age; 67 is the full retirement age for anyone born in 1960 or later (66 for births in 1943–1954); 65 is Medicare eligibility; and delayed retirement credits run up to age 70.</p>
<p>Worked example: someone born on January 1, 2000 is <b>26 years, 10 months, 15 days</b> old on November 16, 2026, has lived <b>9,816 days</b>, and has <b>46 days</b> until their next birthday.</p><p>Sources: the age arithmetic is standard calendar subtraction, checked in Python; the leap-year rule and the Gregorian averages as given by calculator.net, calculatorsoup.com, and age-calculators.com; the US legal ages from calculators.im. The worked-example arithmetic is simple counting, checked in Python.</p>"""
block = block[:hi] + NEW_HOW + block[he:]

# --- test cases: replace the old 1 with the new 4 ---
ti = block.find(" 'test': [")
assert ti != -1
te = block.find("}],\n})", ti)
assert te != -1
NEW_TEST = """ 'test': [{'inp': {'dob': '1990-05-15', 'today': '2026-11-15'},
           'expect': [['Your age', '36 years, 6 months, 0 days'], ['Total days lived', '13,333 days'], ['Total weeks lived', '1,904.7 weeks'], ['Total months lived', '438 months'], ['Total hours lived', '319,992 hours'], ['Total minutes lived', '19,199,520 minutes'], ['Total seconds lived', '1,151,971,200 seconds'], ['Born on a', 'Tuesday'], ['Next birthday', 'May 15, 2027'], ['Weekday of next birthday', 'Saturday'], ['Age at next birthday', '37'], ['Days until next birthday', '181 days']]},
   {'inp': {'dob': '2000-01-01', 'today': '2026-11-22'},
    'expect': [['Your age', '26 years, 10 months, 21 days'], ['Total days lived', '9,822 days'], ['Total weeks lived', '1,403.1 weeks'], ['Total months lived', '322 months'], ['Total hours lived', '235,728 hours'], ['Total minutes lived', '14,143,680 minutes'], ['Total seconds lived', '848,620,800 seconds'], ['Born on a', 'Saturday'], ['Next birthday', 'January 1, 2027'], ['Weekday of next birthday', 'Friday'], ['Age at next birthday', '27'], ['Days until next birthday', '40 days']]},
   {'inp': {'dob': '2000-02-29', 'today': '2026-11-22'},
    'expect': [['Your age', '26 years, 8 months, 24 days'], ['Total days lived', '9,763 days'], ['Total weeks lived', '1,394.7 weeks'], ['Total months lived', '320 months'], ['Total hours lived', '234,312 hours'], ['Total minutes lived', '14,058,720 minutes'], ['Total seconds lived', '843,523,200 seconds'], ['Born on a', 'Tuesday'], ['Next birthday', 'February 28, 2027'], ['Weekday of next birthday', 'Sunday'], ['Age at next birthday', '27'], ['Days until next birthday', '98 days']]},
   {'inp': {'dob': '2000-01-01', 'today': '2026-11-16'},
    'expect': [['Your age', '26 years, 10 months, 15 days'], ['Total days lived', '9,816 days'], ['Total weeks lived', '1,402.3 weeks'], ['Total months lived', '322 months'], ['Total hours lived', '235,584 hours'], ['Total minutes lived', '14,135,040 minutes'], ['Total seconds lived', '848,102,400 seconds'], ['Born on a', 'Saturday'], ['Next birthday', 'January 1, 2027'], ['Weekday of next birthday', 'Friday'], ['Age at next birthday', '27'], ['Days until next birthday', '46 days']]}]"""
block = block[:ti] + NEW_TEST + block[te + len("}],"):]
lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P0 build_catalog.py edits written')

# --- NEXT_STEPS entry (the page has none) — insert after the date entry ---
src = open(p).read()
old_ns = "    'date-calculator': ['age-calculator', 'time-calculator', 'day-counter-calculator', 'day-of-the-week-calculator'],"
assert src.count(old_ns) == 1
open(p, 'w').write(src.replace(old_ns, old_ns + "\n    'age-calculator': ['date-calculator', 'time-calculator', 'day-of-the-week-calculator', 'retirement-calculator'],"))
print('NEXT_STEPS entry added (after date)')

# --- keyword-data rework (cats-fitness-other.json) ---
kf = 'keyword-data/cats-fitness-other.json'
kd = json.load(open(kf))
e = kd['age-calculator']
e['variants'] = ['how old am i', 'calculate age', 'chronological age calculator', 'how old am i calculator']
e['meta'] = 'Free age calculator: your exact age in years, months and days, total days lived, and days until your next birthday — plus the weekday you were born. No sign-up.'
e['intro'] = 'Use this free age calculator to work out your exact age in years, months and days, total days lived, and days until your next birthday — plus the weekday you were born.'
assert len(e['faq']) == 6
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data reworked (variants/meta/intro; FAQs stay 6 for P1)')
