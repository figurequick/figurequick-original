"""P1 edit for the Time Calculator REWORK (audit 2026-11-22).
Items: (6) shareable result link — _timeApplyHash + Copy link button +
replaceState in calc, ALLOW entries for the 5 fields; (7) conversion
table in the guide; (8) FAQs 5 -> 9 (delete the near-duplicate keyword
FAQ, update the midnight answer, add 5); (9) pillar-sources.json
methodology override; (10) extra_schema SoftwareApplication +
HowTo (confirmed absent from the spec in the P0 build read).
(11) wl_line override was set in P0 item 3.
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'time-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Time Calculator 2026' in block

# --- (6) replace the whole js block with the share-link version ---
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
function _timeApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  var fields = ['start', 'op', 'hours', 'minutes', 'seconds'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    if (f === 'start') { if (!/^\d{1,2}:\d{2}$/.test(v)) continue; }
    else if (f === 'op') { if (v !== 'add' && v !== 'sub') continue; }
    else { if (!/^\d+(\.\d+)?$/.test(v)) continue; }
    var el = document.getElementById(f);
    if (el) el.value = v;
  }
}
function calc(inp){
  var t = parseHM(inp.start);
  var delta = inp.hours * 3600 + inp.minutes * 60 + inp.seconds;
  var res = inp.op === 'add' ? t + delta : t - delta;
  var day = Math.floor(res / 86400);
  var w = ((res % 86400) + 86400) % 86400;
  var dc = day === 0 ? 'Same day' : day > 0 ? 'Next day (+' + day + ' day' + (day > 1 ? 's' : '') + ')' : 'Previous day (\u2212' + (-day) + ' day' + (-day > 1 ? 's' : '') + ')';
  var rows = [];
  rows.push(['Result', _timeFmt(w)]);
  rows.push(['Day change', dc]);
  rows.push(['Minutes since midnight', num(w / 60, 1) + ' minutes']);
  rows.push(['Total seconds since midnight', num0(w) + ' seconds']);
  rows.push(['Decimal hours', num(w / 3600, 2) + ' hours']);
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#start=' + inp.start + '&op=' + inp.op + '&hours=' + inp.hours + '&minutes=' + inp.minutes + '&seconds=' + inp.seconds;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('timeShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-6: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _timeRes = document.getElementById('results');
  if (_timeRes && _timeRes.parentNode) {
    var _timeSb = document.createElement('button');
    _timeSb.id = 'timeShareBtn';
    _timeSb.type = 'button';
    _timeSb.textContent = 'Copy link to this result';
    _timeSb.style.display = 'none';
    _timeSb.style.marginTop = '12px';
    _timeRes.parentNode.insertBefore(_timeSb, _timeRes.nextSibling);
    _timeSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _timeSb.textContent = 'Link copied!'; setTimeout(function(){ _timeSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _timeApplyHash();
  window.addEventListener('hashchange', function(){ _timeApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- (7) conversion table, inserted before the Worked example paragraph ---
anchor = "<p>Worked example: 9:30 + 2 hours 45 minutes ="
assert block.count(anchor) == 1
TABLE = """<h2>Minutes to decimal hours</h2><p>Payroll and timecards count time in decimal hours — minutes divided by 60:</p>
<table><tr><th>Minutes</th><th>Decimal hours</th><th>Hours and minutes</th></tr><tr><td>15 minutes</td><td>0.25 hours</td><td>0 hours 15 minutes</td></tr><tr><td>30 minutes</td><td>0.50 hours</td><td>0 hours 30 minutes</td></tr><tr><td>45 minutes</td><td>0.75 hours</td><td>0 hours 45 minutes</td></tr><tr><td>60 minutes</td><td>1.00 hour</td><td>1 hour</td></tr><tr><td>465 minutes</td><td>7.75 hours</td><td>7 hours 45 minutes</td></tr></table>
"""
block = block.replace(anchor, TABLE + anchor)

# --- (10) extra_schema, inserted after the test list, before the closing }) ---
test_anchor = "    'expect': [['Result', '11:15:30 (11:15:30 AM)'], ['Day change', 'Same day'], ['Minutes since midnight', '675.5 minutes'], ['Total seconds since midnight', '40,530 seconds'], ['Decimal hours', '11.26 hours']]}]"
assert block.count(test_anchor) == 1
SCHEMA = """,
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Time Calculator', 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/time-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to add and subtract time', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Enter the start time in 24-hour format.'}, {'\\u0040type': 'HowToStep', 'text': 'Choose to add or subtract, then enter the hours, minutes and seconds.'}, {'\\u0040type': 'HowToStep', 'text': 'Read the result in 24-hour and 12-hour formats, and check the Day change row to see whether the result falls on the same day or the next.'}, {'\\u0040type': 'HowToStep', 'text': 'Use the decimal-hours row for payroll and timecards.'}]}]"""
block = block.replace(test_anchor, test_anchor + SCHEMA)
lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written (share link + conversion table + schema)')

# --- (6b) ALLOW_FIELD_WRITE entries for the 5 fields (after age) ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor2 = "                     ('age-calculator.html', 'dob'), ('age-calculator.html', 'today'),\n"
assert gsrc.count(anchor2) == 1
gsrc = gsrc.replace(anchor2, anchor2 +
    "                     ('time-calculator.html', 'start'), ('time-calculator.html', 'op'), ('time-calculator.html', 'hours'), ('time-calculator.html', 'minutes'), ('time-calculator.html', 'seconds'),\n")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added (5 fields)')

# --- (8) FAQs 5 -> 9: keep the 4 distinct ones, update the midnight answer, delete the near-duplicate, add 5 ---
kf = 'keyword-data/cats-fitness-other.json'
kd = json.load(open(kf))
e = kd['time-calculator']
assert len(e['faq']) == 5
keep = e['faq'][:4]
keep[1]['a'] = 'Times wrap around midnight, so subtracting past 00:00 rolls back to the previous evening, and adding past 24:00 rolls into the next morning. The Day change row says which day the result falls on — "Same day", "Next day (+1 day)", or "Previous day (\u22121 day)".'
e['faq'] = keep + [
    {'q': 'How do I convert minutes to decimal hours?',
     'a': 'Divide the minutes by 60: 15 minutes is 0.25 hours, 30 minutes is 0.5 hours, and 45 minutes is 0.75 hours. 7 hours 45 minutes is 7.75 hours. The calculator shows the decimal-hours row for every result.'},
    {'q': 'What is 12 AM in 24-hour time?',
     'a': '12:00 AM is midnight, which is 00:00 in 24-hour time. 12:00 PM is noon, which is 12:00. 2:00 PM is 14:00 and 11:59 PM is 23:59.'},
    {'q': 'What time will it be in 2 hours?',
     'a': 'Enter the current time as the start time, choose Add time, enter 2 hours, and click Calculate. The result shows the new time in 24-hour and 12-hour formats, and the Day change row says whether it falls on the same day or the next.'},
    {'q': 'Can I add seconds?',
     'a': 'Yes — enter the seconds in the Seconds field and the result shows them in HH:MM:SS format. 9:30 plus 1 hour 45 minutes 30 seconds is 11:15:30.'},
    {'q': 'How do I work out the time between two times?',
     'a': 'Use the time duration calculator: enter a start time and an end time and it shows the duration in hours and minutes, decimal hours, and total minutes. This page adds or subtracts a length of time from a single time of day.'},
]
assert len(e['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs 5 -> 9 (near-duplicate deleted, midnight answer updated, 5 added)')

# --- (9) pillar-sources.json methodology override ---
psf = 'pillar-sources.json'
ps = json.load(open(psf))
assert 'time-calculator' not in ps['overrides']
ps['overrides']['time-calculator'] = ("Methodology: time arithmetic in seconds since midnight — convert the start time to seconds "
    "(hours \u00d7 3,600 + minutes \u00d7 60), add or subtract the delta, wrap modulo 86,400 for the time of day and "
    "count whole days crossed for the day change; never do decimal arithmetic on clock times; decimal hours = total "
    "seconds \u00f7 3,600; 1 day = 1,440 minutes = 86,400 seconds. Maintained by Jacob Levy.")
json.dump(ps, open(psf, 'w'), indent=2, ensure_ascii=True)
print('pillar-sources override added')
