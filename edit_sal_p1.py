"""P1 edit for the salary calculator rework (audit 2026-11-22).
7. Shareable result link. 8. Conversion table tap-a-row. 9. FAQs 4 -> 9.
10. Methodology override. 11. SoftwareApplication + HowTo schema.
(12. wl_line was already set in P0.)
"""
import json
import re

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'salary-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Salary to Hourly Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 11. extra_schema after the wl_line ---
rep(""" 'wl_line': 'HR software, payroll services, and job boards embed this salary to hourly calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'HR software, payroll services, and job boards embed this salary to hourly calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Salary to Hourly Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/salary-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate hourly rate from salary', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Enter your annual salary, hours per week, and any unpaid weeks per year.'}, {'\\u0040type': 'HowToStep', 'text': 'Read your hourly rate — the calculator divides your salary by your paid hours in the year.'}, {'\\u0040type': 'HowToStep', 'text': 'Switch to "My hourly wage" to convert the other way, and add overtime hours to include time-and-a-half pay.'}]}],
 'fields': [""")

# --- 7+8. Replace the whole js with the restructured calc + hash/share + tap-a-row ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _salApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  if (p.mode === 'salary' || p.mode === 'hourly'){ var el = document.getElementById('mode'); if (el) el.value = p.mode; }
  var fields = ['salary', 'wage', 'hours', 'unpaid', 'overtime'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    var n = parseFloat(v);
    if (isNaN(n) || n < 0) continue;
    var el2 = document.getElementById(f);
    if (el2) el2.value = v;
  }
}
function calc(inp){
  var hours = inp.hours || 0;
  var unpaid = inp.unpaid || 0;
  var paidWeeks = 52 - unpaid;
  if (paidWeeks < 1) paidWeeks = 1;
  var out;
  if (inp.mode === 'salary'){
    var sal = inp.salary || 0;
    var hourly = hours > 0 ? sal / (hours * paidWeeks) : 0;
    var weekly = sal / paidWeeks;
    out = [['Hourly rate', money(hourly)],
           ['Weekly pay', money(weekly)],
           ['Biweekly pay', money(weekly * 2)],
           ['Monthly pay', money(sal / 12)],
           ['Daily pay (8-hour day)', money(hourly * 8)],
           ['Annual salary', money(sal)]];
  } else {
    var weekly = inp.wage * hours;
    var otHrs = inp.overtime || 0;
    var otPay = otHrs * inp.wage * 1.5;
    var weeklyOT = weekly + otPay;
    out = [['Annual salary', money(weekly * 52)],
           ['Monthly pay', money(weekly * 52 / 12)],
           ['Weekly pay', money(weekly)],
           ['Daily pay (8-hour day)', money(inp.wage * 8)]];
    if (otHrs > 0){
      out.push(['Weekly pay with overtime', money(weeklyOT)]);
      out.push(['Overtime pay per week', money(otPay)]);
      out.push(['Annual salary with overtime', money(weeklyOT * 52)]);
    }
  }
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#mode=' + inp.mode + '&salary=' + inp.salary + '&wage=' + inp.wage + '&hours=' + inp.hours + '&unpaid=' + inp.unpaid + '&overtime=' + inp.overtime;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('salShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return out;
}
// P1-7: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _salRes = document.getElementById('results');
  if (_salRes && _salRes.parentNode) {
    var _salSb = document.createElement('button');
    _salSb.id = 'salShareBtn';
    _salSb.type = 'button';
    _salSb.textContent = 'Copy link to this result';
    _salSb.style.display = 'none';
    _salSb.style.marginTop = '12px';
    _salRes.parentNode.insertBefore(_salSb, _salRes.nextSibling);
    _salSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _salSb.textContent = 'Link copied!'; setTimeout(function(){ _salSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _salApplyHash();
  window.addEventListener('hashchange', function(){ _salApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
// P1-8: conversion table — tap a row to load it.
if (typeof document !== 'undefined') {
  var _salCt = document.getElementById('salConvTable');
  if (_salCt) {
    var _salRows = _salCt.querySelectorAll('tr[data-salary]');
    for (var _i = 0; _i < _salRows.length; _i++) {
      _salRows[_i].addEventListener('click', function(){
        var _set = function(id, v){ var el = document.getElementById(id); if (el) el.value = v; };
        _set('mode', 'salary');
        _set('salary', this.getAttribute('data-salary'));
        var _b = document.getElementById('calcBtn'); if (_b) _b.click();
        var _r = document.getElementById('results'); if (_r) _r.scrollIntoView();
      });
    }
  }
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 8. Conversion table: id + data-salary on each row ---
rep("<table><tr><th>Annual salary</th><th>Hourly rate</th></tr>",
    "<table id=\"salConvTable\"><tr><th>Annual salary</th><th>Hourly rate</th></tr>")
def _row(m):
    n = m.group(1).replace(',', '')
    return '<tr data-salary="' + n + '"><td>$' + m.group(1) + '</td>'
block, nsub = re.subn(r'<tr><td>\$([0-9,]+)</td>', _row, block)
assert nsub == 19, nsub

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 6 salary fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('va-disability-calculator.html', 'rating6'), ('va-disability-calculator.html', 'limb6'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('salary-calculator.html', 'mode'), ('salary-calculator.html', 'salary'),\n                     ('salary-calculator.html', 'wage'), ('salary-calculator.html', 'hours'),\n                     ('salary-calculator.html', 'unpaid'), ('salary-calculator.html', 'overtime'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 9. FAQs 4 -> 9 (update 2 existing answers, add 5) ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
faq = kd['salary-calculator']['faq']
assert len(faq) == 4
faq[2]['a'] = 'This is gross pay before taxes and deductions. Overtime is included when you enter overtime hours — the calculator adds time-and-a-half pay for hours over 40 a week. Bonuses are not included. For take-home pay after federal tax and FICA, use the take-home pay calculator.'
faq[3]['a'] = 'Enter your annual salary (or your hourly wage) and hours worked per week, then click Calculate. The calculator shows your hourly rate, weekly, biweekly, and monthly pay. This is gross pay before taxes and deductions — for the after-tax figure, use the take-home pay calculator.'
faq += [
  {'q': 'How do I calculate my hourly rate from salary?', 'a': 'Divide your annual salary by the hours you work in a year: hourly rate = salary ÷ (hours per week × paid weeks). A $60,000 salary at 40 hours a week for 52 weeks is $60,000 ÷ 2,080 = $28.85 an hour.'},
  {'q': 'How many hours are in a work year?', 'a': 'A full-time work year is 40 hours a week × 52 weeks = 2,080 hours. The federal government uses 2,087 hours instead (5 U.S.C. 5504(b)) — on that divisor, $60,000 a year is $28.75 an hour.'},
  {'q': 'What is the 2,087-hour divisor?', 'a': 'It is the federal standard for converting an annual salary to an hourly rate: the U.S. Office of Personnel Management divides annual basic pay by 2,087 hours, the average over a 28-year calendar cycle. Most employers and salary converters use 2,080 hours (40 × 52) instead.'},
  {'q': 'Do salaried employees get overtime?', 'a': 'It depends on whether the job is exempt from the Fair Labor Standards Act. Non-exempt workers are paid time-and-a-half for hours over 40 in a week. Salaried workers who are exempt — generally those paid at least $684 a week ($35,568 a year) in an executive, administrative, or professional role — get no overtime pay.'},
  {'q': 'How much is $60,000 a year per hour?', 'a': '$28.85 an hour at 40 hours a week for 52 weeks. With 2 unpaid weeks a year it is $30.00 an hour, because the same salary is spread over 2,000 paid hours instead of 2,080.'},
]
assert len(faq) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs updated (9)')

# --- 10. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
va_line = '    "va-disability-calculator": "Rates: VA.gov disability compensation rates, effective December 1, 2025 (2.8% cost-of-living increase). Combined ratings: 38 CFR 4.25; bilateral factor: 38 CFR 4.26, including the 4.26(d) favorable exception. Dependent rates: VA.gov compensation rates, veteran with spouse, children, and parents. Maintained by Jacob Levy."\n'
assert ptxt.count(va_line) == 1
sal_line = '    "salary-calculator": "Methodology: hourly rate = annual salary divided by hours worked in the year (40 hours × 52 weeks = 2,080 hours; the federal divisor is 2,087 hours under 5 U.S.C. 5504(b)). Unpaid weeks divide the salary by paid weeks only. Overtime is time-and-a-half over 40 hours a week (Fair Labor Standards Act, 29 CFR 778.113). Maintained by Jacob Levy."\n'
# VA entry was last (no trailing comma); adding a new entry after it means
# VA gains a comma and the new last entry has none.
open(ps, 'w').write(ptxt.replace(va_line, va_line.rstrip('\n') + ',\n' + sal_line))
print('methodology override added')
