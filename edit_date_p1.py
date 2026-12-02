"""P1 edit for the Date Calculator REWORK (audit 2026-11-22).
Items: (6) shareable result link — _dcApplyHash + Copy link button +
replaceState in calc, ALLOW entries for the 5 fields; (7) presets
table in the guide; (8) FAQs 5 -> 9; (9) pillar-sources.json
methodology override; (10) extra_schema SoftwareApplication +
HowTo. (11) wl_line override was set in P0 item 3.
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'date-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Date Calculator 2026' in block

# --- (6) replace the whole js block with the share-link version ---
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
function _dcApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  var fields = ['mode', 'date1', 'days', 'date2', 'inclusive'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    if (f === 'days') { var n = parseFloat(v); if (isNaN(n)) continue; }
    if (f === 'mode' && ['add', 'diff', 'busadd'].indexOf(v) === -1) continue;
    if (f === 'inclusive' && ['yes', 'no'].indexOf(v) === -1) continue;
    if ((f === 'date1' || f === 'date2') && !/^\d{4}-\d{2}-\d{2}$/.test(v)) continue;
    var el = document.getElementById(f);
    if (el) el.value = v;
  }
}
function calc(inp){
  var d1 = parseDate(inp.date1);
  var mode = inp.mode || 'add';
  var incl = inp.inclusive === 'yes';
  var rows = [];
  if (mode === 'add') {
    var r = addDays(d1, inp.days);
    rows.push(['Resulting date', fmtDate(r)], ['Weekday', _dcWd(r)]);
  } else if (mode === 'busadd') {
    var d = new Date(d1);
    var step = inp.days >= 0 ? 1 : -1;
    var left = Math.abs(inp.days);
    while (left > 0) {
      d.setDate(d.getDate() + step);
      var g = d.getDay();
      if (g !== 0 && g !== 6 && !_DC_HOL[_dcIso(d)]) left--;
    }
    rows.push(['Resulting date', fmtDate(d)], ['Weekday', _dcWd(d)]);
  } else {
    var d2 = parseDate(inp.date2);
    var lo = d1 <= d2 ? d1 : d2, hi = d1 <= d2 ? d2 : d1;
    var diff = daysBetween(lo, hi);
    var days = incl ? diff + 1 : diff;
    rows.push(['Days between', num0(days) + ' days']);
    rows.push(['Weeks', num(days / 7, 1) + ' weeks']);
    rows.push(['Years, months, days', _dcYmd(lo, hi)]);
    rows.push(['Weekday of the second date', _dcWd(d2)]);
    rows.push(['Business days', num0(_dcBus(lo, hi, incl))]);
  }
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#mode=' + mode + '&date1=' + inp.date1 + '&days=' + inp.days + '&date2=' + inp.date2 + '&inclusive=' + (inp.inclusive || 'no');
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('dateShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-6: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _dcRes = document.getElementById('results');
  if (_dcRes && _dcRes.parentNode) {
    var _dcSb = document.createElement('button');
    _dcSb.id = 'dateShareBtn';
    _dcSb.type = 'button';
    _dcSb.textContent = 'Copy link to this result';
    _dcSb.style.display = 'none';
    _dcSb.style.marginTop = '12px';
    _dcRes.parentNode.insertBefore(_dcSb, _dcRes.nextSibling);
    _dcSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _dcSb.textContent = 'Link copied!'; setTimeout(function(){ _dcSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _dcApplyHash();
  window.addEventListener('hashchange', function(){ _dcApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- (7) presets table, inserted before the Worked example paragraph ---
anchor = "<p>Worked example: January 1, 2026 plus 100 days is April 11, 2026, a Saturday."
assert block.count(anchor) == 1
PRESETS = """<h2>Common date calculations</h2><p>These are the date calculations people look up most — the same results the calculator gives, from January 1, 2026:</p>
<table><tr><th>Days from Jan 1, 2026</th><th>Resulting date</th><th>Weekday</th></tr><tr><td>30</td><td>January 31, 2026</td><td>Saturday</td></tr><tr><td>60</td><td>March 2, 2026</td><td>Monday</td></tr><tr><td>90</td><td>April 1, 2026</td><td>Wednesday</td></tr><tr><td>180</td><td>June 30, 2026</td><td>Tuesday</td></tr><tr><td>365</td><td>January 1, 2027</td><td>Friday</td></tr></table>
"""
block = block.replace(anchor, PRESETS + anchor)

# --- (10) extra_schema, inserted after the test list, before the closing }) ---
test_anchor = "    'expect': [['Resulting date', 'October 23, 2026'], ['Weekday', 'Friday']]},\n ]"
assert block.count(test_anchor) == 1
SCHEMA = """,
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Date Calculator', 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/date-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate days between two dates', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Pick the days-between mode and enter the start date and the end date.'}, {'\\u0040type': 'HowToStep', 'text': 'Read the days between, the weeks, and the years, months and days breakdown.'}, {'\\u0040type': 'HowToStep', 'text': 'Switch to the inclusive count if you want both dates counted.'}, {'\\u0040type': 'HowToStep', 'text': 'Check the business days row for the working-day count.'}]}]"""
block = block.replace(test_anchor, test_anchor + SCHEMA)
lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written (share link + presets table + schema)')

# --- (6b) ALLOW_FIELD_WRITE entries for the 5 fields (after stock-profit) ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor2 = "                     ('stock-profit-calculator.html', 'mode'),\n"
assert gsrc.count(anchor2) == 1
gsrc = gsrc.replace(anchor2, anchor2 +
    "                     ('date-calculator.html', 'mode'), ('date-calculator.html', 'date1'),\n"
    "                     ('date-calculator.html', 'days'), ('date-calculator.html', 'date2'),\n"
    "                     ('date-calculator.html', 'inclusive'),\n")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added (5 fields)')

# --- (8) FAQs 5 -> 9 ---
kf = 'keyword-data/cats-fitness-other.json'
kd = json.load(open(kf))
e = kd['date-calculator']
assert len(e['faq']) == 5
e['faq'] += [
    {'q': 'How many business days are in 2026?',
     'a': '2026 has 251 business days — 261 weekdays minus the 10 U.S. federal holidays that fall on weekdays. July 4, 2026 falls on a Saturday, so it costs no business day. January 1 to December 31, 2026 is 364 calendar days, 260 weekdays, and 251 business days.'},
    {'q': 'What is the difference between calendar days and business days?',
     'a': 'Calendar days count every day; business days count Monday to Friday, excluding U.S. federal holidays. A 100-day span is about 71 weekdays and 69 business days — January 1 to April 11, 2026 is 100 calendar days, 71 weekdays, and 69 business days.'},
    {'q': 'How do I count the days between two dates inclusively?',
     'a': 'Pick "Inclusive — count both dates" and the calculator adds one day to the exclusive count, so January 1 to December 31, 2026 is 365 days instead of 364. The exclusive count — the default — runs from the first date up to, but not including, the second date.'},
    {'q': 'Can I add business days to a date?',
     'a': 'Yes — pick "Add business days", enter a date and the number of business days, and the calculator skips weekends and U.S. federal holidays. October 1 plus 15 business days is October 23, 2026, a Friday, with the October 12 holiday excluded.'},
]
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs 5 -> 9')

# --- (9) pillar-sources.json methodology override ---
psf = 'pillar-sources.json'
ps = json.load(open(psf))
assert 'date-calculator' not in ps['overrides']
ps['overrides']['date-calculator'] = ("Methodology: days between two dates = end date \u2212 start date "
    "(exclusive \u2014 the start date is not counted, the end date is); inclusive count = exclusive + 1; "
    "years, months and days = the calendar span with month- and year-borrowing; weeks = days \u00f7 7; "
    "business days = Monday to Friday minus the U.S. federal holidays in the 2026\u20132027 table "
    "(10 weekday holidays in 2026; July 4, 2026 falls on a Saturday); add business days skips weekends "
    "and holidays in the table; leap year = divisible by 4, except century years not divisible by 400. "
    "Maintained by Jacob Levy.")
json.dump(ps, open(psf, 'w'), indent=2, ensure_ascii=True)
print('pillar-sources override added')
