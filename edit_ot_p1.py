"""P1 edit for the overtime calculator (audit 2026-11-22).
7. Shareable result link. 8. State rules table (federal + California +
Alaska + Nevada + Colorado). 9. FAQs 0 -> 9. 10. Methodology override.
11. SoftwareApplication + HowTo. (12. wl_line was already set in P0.)
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'overtime-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Overtime Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 11. extra_schema after the wl_line ---
rep(""" 'wl_line': 'Payroll software, HR blogs, and staffing agencies embed this overtime calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'Payroll software, HR blogs, and staffing agencies embed this overtime calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Overtime Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/overtime-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate overtime pay', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Take the hours over 40 in the workweek.'}, {'\\u0040type': 'HowToStep', 'text': 'Multiply them by the hourly rate times the multiplier — 1.5 for time and a half.'}, {'\\u0040type': 'HowToStep', 'text': 'Add the result to the regular pay for the first 40 hours.'}]}],
 'fields': [""")

# --- 7. Replace the whole js with the restructured calc + hash/share ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _otApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  if (p.multiplier === '1.5' || p.multiplier === '2'){ var el = document.getElementById('multiplier'); if (el) el.value = p.multiplier; }
  if (p.taxRate === '12' || p.taxRate === '22' || p.taxRate === '24'){ var el2 = document.getElementById('taxRate'); if (el2) el2.value = p.taxRate; }
  var fields = ['rate', 'hours', 'weeks'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    var n = parseFloat(v);
    if (isNaN(n) || n < 0) continue;
    var el3 = document.getElementById(f);
    if (el3) el3.value = v;
  }
}
function calc(inp){
  var rate = inp.rate || 0, hours = inp.hours || 0;
  var mult = parseFloat(inp.multiplier) || 1.5;
  var weeks = inp.weeks || 0;
  var tax = parseFloat(inp.taxRate) || 0;
  var regH = Math.min(hours, 40), otH = Math.max(0, hours - 40);
  var regPay = regH * rate;
  var otRate = rate * mult;
  var otPay = otH * otRate;
  var total = regPay + otPay;
  var eff = hours > 0 ? total / hours : 0;
  var annGross = total * weeks;
  var annOt = otPay * weeks;
  var premium = otH * rate * 0.5 * weeks;
  var saving = premium * tax / 100;
  var rows = [];
  rows.push(['Regular pay', money(regPay)]);
  rows.push(['Overtime rate', money(otRate) + '/hr']);
  rows.push(['Overtime pay', money(otPay)]);
  rows.push(['Total gross pay (per week)', money(total)]);
  rows.push(['Effective hourly rate', money(eff) + '/hr']);
  rows.push(['Annual gross pay', money(annGross)]);
  rows.push(['Annual overtime pay', money(annOt)]);
  rows.push(['Annual overtime premium (tax-deductible)', money(premium)]);
  rows.push(['Estimated annual tax saving', money(saving)]);
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#rate=' + inp.rate + '&hours=' + inp.hours + '&multiplier=' + inp.multiplier + '&weeks=' + inp.weeks + '&taxRate=' + inp.taxRate;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('otShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-7: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _otRes = document.getElementById('results');
  if (_otRes && _otRes.parentNode) {
    var _otSb = document.createElement('button');
    _otSb.id = 'otShareBtn';
    _otSb.type = 'button';
    _otSb.textContent = 'Copy link to this result';
    _otSb.style.display = 'none';
    _otSb.style.marginTop = '12px';
    _otRes.parentNode.insertBefore(_otSb, _otRes.nextSibling);
    _otSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _otSb.textContent = 'Link copied!'; setTimeout(function(){ _otSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _otApplyHash();
  window.addEventListener('hashchange', function(){ _otApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 8. State rules table at the end of the double-time H2 section ---
rep("""<p>No. Double time is not federal law — it comes from state law (California), union agreements, employer policy, or holiday agreements. California is the only state with a general double-time rule: 2× after 12 hours in a day, and after 8 hours on the seventh consecutive workday. The calculator's 2× multiplier covers those cases. Note the tax point: the extra pay in double time above the FLSA-required premium does not qualify for the overtime deduction — at $20 an hour, the deductible premium is still $10 an hour, not $20.</p>""",
    """<p>No. Double time is not federal law — it comes from state law (California), union agreements, employer policy, or holiday agreements. California is the only state with a general double-time rule: 2× after 12 hours in a day, and after 8 hours on the seventh consecutive workday. The calculator's 2× multiplier covers those cases. Note the tax point: the extra pay in double time above the FLSA-required premium does not qualify for the overtime deduction — at $20 an hour, the deductible premium is still $10 an hour, not $20.</p><p>Overtime rules by state — the federal rule plus the four states with daily overtime:</p><table><tr><th>Jurisdiction</th><th>Overtime rule</th><th>Double time</th></tr><tr><td>Federal (FLSA)</td><td>1.5× after 40 hours in a workweek; no daily overtime</td><td>No — not federal law</td></tr><tr><td>California</td><td>1.5× after 8 hours in a day; 2× after 12 hours in a day; seventh consecutive day: 1.5× first 8 hrs, 2× after</td><td>Yes — after 12 hours in a day, and after 8 hours on the seventh consecutive day</td></tr><tr><td>Alaska</td><td>1.5× after 8 hours in a day and after 40 in a week</td><td>No general rule</td></tr><tr><td>Nevada</td><td>1.5× after 8 hours in a day for workers earning under 1.5× the state minimum wage; 40-hour weekly rule for everyone</td><td>No general rule</td></tr><tr><td>Colorado</td><td>1.5× after 12 hours in a workday (or 12 consecutive hours) and after 40 in a week</td><td>No general rule</td></tr></table><p>When daily and weekly rules overlap, the daily overtime hours are paid first and never counted twice — only the remaining straight-time hours are tested against the 40-hour weekly threshold.</p>""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 5 overtime fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('closing-cost-calculator.html', 'prepaidDays'), ('closing-cost-calculator.html', 'taxEscrow'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('overtime-calculator.html', 'rate'), ('overtime-calculator.html', 'hours'),\n                     ('overtime-calculator.html', 'multiplier'), ('overtime-calculator.html', 'weeks'),\n                     ('overtime-calculator.html', 'taxRate'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 9. FAQs 0 -> 9 ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
faq = kd['overtime-calculator']['faq']
assert len(faq) == 0
kd['overtime-calculator']['faq'] = [
  {'q': 'What is overtime pay?', 'a': 'Pay at a higher rate — usually time and a half — for hours worked over 40 in a workweek, for non-exempt employees. At $20 an hour for 45 hours, the overtime pay is 5 × $30 = $150 on top of $800 in regular pay.'},
  {'q': 'How do you calculate overtime pay?', 'a': 'Take the hours over 40 in the workweek, multiply them by the hourly rate times the multiplier — 1.5 for time and a half, 2 for double time — and add the result to the regular pay for the first 40 hours. At $20 an hour for 45 hours, the total is $950.'},
  {'q': 'What is time and a half?', 'a': '1.5 times the regular hourly rate — the rate federal law requires for overtime. At $20 an hour, time and a half is $30 an hour. The \'half\' is the premium: the extra $10 an hour over the regular rate.'},
  {'q': 'Is overtime taxed differently?', 'a': 'Yes, for 2025–2028: the One Big Beautiful Bill Act created a federal income tax deduction for qualified overtime pay. It is a deduction, not tax-free overtime — the pay is still included in gross income and still subject to withholding, Social Security, Medicare, and FUTA.'},
  {'q': 'How much overtime pay is tax-deductible?', 'a': 'Only the premium portion — the \'half\' in time and a half — up to $12,500 per return ($25,000 for married filing jointly). At $20 an hour with a $30 overtime rate, only the $10 an hour premium is deductible. The deduction phases out above $150,000 of modified adjusted gross income ($300,000 joint).'},
  {'q': 'Who is exempt from overtime?', 'a': 'Salaried executive, administrative, and professional employees earning at least $684 a week ($35,568 a year) who meet the duties test — the level in force since the Department of Labor rescinded its 2024 rule on May 14, 2026. Highly compensated employees are exempt at $107,432 a year.'},
  {'q': 'Does double time exist under federal law?', 'a': 'No. Double time is not federal law — it comes from state law (California), union agreements, employer policy, or holiday agreements. California is the only state with a general double-time rule.'},
  {'q': 'How does overtime work in California?', 'a': '1.5× after 8 hours in a day, 2× after 12 hours in a day, and on the seventh consecutive workday in a workweek, 1.5× for the first 8 hours and 2× after that. A 13-hour day at $30 an hour pays $480.'},
  {'q': 'Is overtime calculated per week or per pay period?', 'a': 'Per week. Federal law tests each workweek separately against 40 hours — averaging across two weeks is not allowed. A biweekly example: $20 an hour, 45 hours in week one and 42 in week two, pays $950 + $860 = $1,810.'},
]
assert len(kd['overtime-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 10. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
cc_line = '    "closing-cost-calculator": "Methodology: total closing costs = lender fees + third-party services + government taxes + prepaid items (escrow). Cash to close = down payment + closing costs − seller/lender credits. Prepaid interest = loan × rate ÷ 365 × days from closing to month-end. State averages: LodeStar data via Bankrate, September 2025. Maintained by Jacob Levy."\n'
assert ptxt.count(cc_line) == 1
ot_line = '    "overtime-calculator": "Methodology: regular pay = regular hours (capped at 40/week) × rate; overtime rate = rate × multiplier; overtime pay = overtime hours × rate × multiplier; total gross = regular + overtime; effective hourly rate = total ÷ total hours. Annual overtime premium (the deductible) = overtime hours × rate × 0.5 × weeks — the FLSA half only; the extra pay in double time above the FLSA-required premium does not qualify. Cap $12,500 per return ($25,000 joint); tax years 2025–2028. Maintained by Jacob Levy."\n'
# closing-cost entry was last (no trailing comma); adding a new entry after it
# means closing-cost gains a comma and the new last entry has none.
open(ps, 'w').write(ptxt.replace(cc_line, cc_line.rstrip('\n') + ',\n' + ot_line))
print('methodology override added')
