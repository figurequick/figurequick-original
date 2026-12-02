"""P1 edit for the Age Calculator REWORK (audit 2026-11-22).
Items: (6) shareable result link — _ageApplyHash + Copy link button +
replaceState in calc, ALLOW entries for the 2 fields; (7) milestones
table in the guide; (8) FAQs 6 -> 9 (delete the 3 near-duplicates,
update the Feb 29 answer, add 6 distinct ones); (9) pillar-sources.json
methodology override; (10) extra_schema SoftwareApplication +
HowTo. (11) wl_line override was set in P0 item 3.
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'age-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Age Calculator 2026' in block

# --- (6) replace the whole js block with the share-link version ---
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
function _ageApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  var fields = ['dob', 'today'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(v)) continue;
    var el = document.getElementById(f);
    if (el) el.value = v;
  }
}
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
  var rows = [];
  rows.push(['Your age', y + ' years, ' + m + ' months, ' + d + ' days']);
  rows.push(['Total days lived', num0(totalDays) + ' days']);
  rows.push(['Total weeks lived', num(totalDays / 7, 1) + ' weeks']);
  rows.push(['Total months lived', num0(y * 12 + m) + ' months']);
  rows.push(['Total hours lived', num0(totalDays * 24) + ' hours']);
  rows.push(['Total minutes lived', num0(totalDays * 1440) + ' minutes']);
  rows.push(['Total seconds lived', num0(totalDays * 86400) + ' seconds']);
  rows.push(['Born on a', _ageWd(dob)]);
  rows.push(['Next birthday', fmtDate(nextB)]);
  rows.push(['Weekday of next birthday', _ageWd(nextB)]);
  rows.push(['Age at next birthday', num0(nextB.getFullYear() - dob.getFullYear())]);
  rows.push(['Days until next birthday', num0(daysBetween(today, nextB)) + ' days']);
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#dob=' + inp.dob + '&today=' + inp.today;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('ageShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-6: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _ageRes = document.getElementById('results');
  if (_ageRes && _ageRes.parentNode) {
    var _ageSb = document.createElement('button');
    _ageSb.id = 'ageShareBtn';
    _ageSb.type = 'button';
    _ageSb.textContent = 'Copy link to this result';
    _ageSb.style.display = 'none';
    _ageSb.style.marginTop = '12px';
    _ageRes.parentNode.insertBefore(_ageSb, _ageRes.nextSibling);
    _ageSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _ageSb.textContent = 'Link copied!'; setTimeout(function(){ _ageSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _ageApplyHash();
  window.addEventListener('hashchange', function(){ _ageApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- (7) milestones table, inserted before the Worked example paragraph ---
anchor = "<p>Worked example: someone born on January 1, 2000 is"
assert block.count(anchor) == 1
MILESTONES = """<h2>Age milestones</h2><p>Some day counts are milestones in their own right — the day you have lived 10,000 days, or the second you have been alive a billion seconds:</p>
<table><tr><th>Milestone</th><th>Days</th><th>About how old</th></tr><tr><td>1,000 days</td><td>1,000</td><td>2 years 9 months</td></tr><tr><td>5,000 days</td><td>5,000</td><td>13 years 8 months</td></tr><tr><td>10,000 days</td><td>10,000</td><td>27 years 5 months</td></tr><tr><td>1 billion seconds</td><td>11,574</td><td>31 years 8 months</td></tr><tr><td>20,000 days</td><td>20,000</td><td>54 years 9 months</td></tr></table>
"""
block = block.replace(anchor, MILESTONES + anchor)

# --- (10) extra_schema, inserted after the test list, before the closing }) ---
test_anchor = "    'expect': [['Your age', '26 years, 10 months, 15 days'], ['Total days lived', '9,816 days'], ['Total weeks lived', '1,402.3 weeks'], ['Total months lived', '322 months'], ['Total hours lived', '235,584 hours'], ['Total minutes lived', '14,135,040 minutes'], ['Total seconds lived', '848,102,400 seconds'], ['Born on a', 'Saturday'], ['Next birthday', 'January 1, 2027'], ['Weekday of next birthday', 'Friday'], ['Age at next birthday', '27'], ['Days until next birthday', '46 days']]}]"
assert block.count(test_anchor) == 1
SCHEMA = """,
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Age Calculator', 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/age-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate your exact age', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Enter your date of birth.'}, {'\\u0040type': 'HowToStep', 'text': 'Read your exact age in years, months and days.'}, {'\\u0040type': 'HowToStep', 'text': 'Check the total days lived and the days until your next birthday.'}, {'\\u0040type': 'HowToStep', 'text': 'Use the "Age at this date" field to work out your age on a past or future date.'}]}]"""
block = block.replace(test_anchor, test_anchor + SCHEMA)
lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written (share link + milestones table + schema)')

# --- (6b) ALLOW_FIELD_WRITE entries for the 2 fields (after date) ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor2 = "                     ('date-calculator.html', 'inclusive'),\n"
assert gsrc.count(anchor2) == 1
gsrc = gsrc.replace(anchor2, anchor2 +
    "                     ('age-calculator.html', 'dob'), ('age-calculator.html', 'today'),\n")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added (2 fields)')

# --- (8) FAQs 6 -> 9: keep the 3 distinct ones, update the Feb 29 answer, delete the 3 duplicates, add 6 ---
kf = 'keyword-data/cats-fitness-other.json'
kd = json.load(open(kf))
e = kd['age-calculator']
assert len(e['faq']) == 6
keep = e['faq'][:3]
keep[2]['a'] = 'Your next birthday is the next occurrence of your birth month and day. If you were born on February 29, your birthday falls on February 28 in non-leap years — that is the rule this calculator uses, and the one most jurisdictions use for age-of-majority purposes.'
e['faq'] = keep + [
    {'q': 'How do I work out the day of the week I was born?',
     'a': 'Enter your date of birth and the calculator shows the weekday next to "Born on a". Someone born January 1, 2000 was born on a Saturday; someone born February 29, 2000 was born on a Tuesday.'},
    {'q': 'When do I turn 18, 21, or 65?',
     'a': 'Put the date you want to check in the "Age at this date" field and the calculator works out your exact age on that day. 18 is the voting age and the age of majority in most states, 21 is the alcohol purchase age nationwide, and 65 is Medicare eligibility.'},
    {'q': 'How do I calculate my age on a future date?',
     'a': 'Put that date in the "Age at this date" field: the calculator works out your exact age on that day. It is handy for a license renewal date, a school enrollment cutoff, or a retirement eligibility date, where being a single day short can change the answer.'},
    {'q': 'How many days old am I?',
     'a': 'The "Total days lived" row is your age in days — the exact day count from your date of birth to today. Someone born January 1, 2000 has lived 9,822 days by November 22, 2026.'},
    {'q': 'What is a chronological age calculator?',
     'a': 'A chronological age calculator works out your age from your date of birth — your exact age in years, months and days, as opposed to a biological age, which is an estimate of how old your body is. This page is a chronological age calculator.'},
    {'q': 'How many seconds have I been alive?',
     'a': 'The "Total seconds lived" row is your age in seconds — your total days lived times 86,400. Someone born January 1, 2000 has been alive 848,620,800 seconds by November 22, 2026. A billion seconds is 11,574 days, or about 31 years 8 months.'},
]
assert len(e['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs 6 -> 9 (3 duplicates deleted, Feb 29 answer updated, 6 added)')

# --- (9) pillar-sources.json methodology override ---
psf = 'pillar-sources.json'
ps = json.load(open(psf))
assert 'age-calculator' not in ps['overrides']
ps['overrides']['age-calculator'] = ("Methodology: exact age = calendar subtraction — count completed years first "
    "(subtract 1 if this year\u2019s birthday has not happened yet), then completed months from the last birthday, "
    "then leftover days, borrowing from the previous month when the day goes negative; never divide total days by 365; "
    "total weeks = total days \u00f7 7; total months = completed years \u00d7 12 + completed months; total hours = total days "
    "\u00d7 24; total minutes = total days \u00d7 1,440; total seconds = total days \u00d7 86,400; a February 29 birthday "
    "falls on February 28 in non-leap years; leap year = divisible by 4, except century years not divisible by 400; "
    "average Gregorian year 365.2425 days, average month 30.436875 days. Maintained by Jacob Levy.")
json.dump(ps, open(psf, 'w'), indent=2, ensure_ascii=True)
print('pillar-sources override added')
