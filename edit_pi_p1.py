"""P1 edit for the percentage increase calculator (audit 2026-11-22).
7. Shareable result link. 8. Multiplier table + common-increases reference
table. 9. FAQs 0 -> 9. 10. Methodology override. 11. SoftwareApplication
+ HowTo (applicationCategory 'UtilitiesApplication' — the site's precedent
for a general tool is the Concrete Calculator; FinanceApplication would be
wrong for a math tool). (12. wl_line was already set in P0.)
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'percentage-increase-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Percentage Increase Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 11. extra_schema after the wl_line ---
rep(""" 'wl_line': 'Math teachers, tutoring sites, and finance blogs embed this percentage increase calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'Math teachers, tutoring sites, and finance blogs embed this percentage increase calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Percentage Increase Calculator', 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/percentage-increase-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate a percentage increase', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Subtract the old value from the new value.'}, {'\\u0040type': 'HowToStep', 'text': 'Divide the result by the old value.'}, {'\\u0040type': 'HowToStep', 'text': 'Multiply by 100 to get the percentage increase.'}]}],
 'fields': [""")

# --- 7. Replace the whole js with the restructured calc + hash/share ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _piApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  if (p.mode === 'change' || p.mode === 'forward' || p.mode === 'inverse'){ var el = document.getElementById('mode'); if (el) el.value = p.mode; }
  var fields = ['old', 'new', 'pct'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    var n = parseFloat(v);
    if (isNaN(n)) continue;
    var el2 = document.getElementById(f);
    if (el2) el2.value = v;
  }
}
function calc(inp){
  var old = inp.old || 0, nw = inp.new || 0, pct = inp.pct || 0;
  var rows = [];
  if (inp.mode === 'forward') {
    var fNew = old * (1 + pct / 100);
    rows.push(['New value', money(fNew)]);
    rows.push(['Amount added', money(fNew - old)]);
    rows.push(['Multiplier', num(1 + pct / 100, 2) + '×']);
  } else if (inp.mode === 'inverse') {
    var orig = nw / (1 + pct / 100);
    rows.push(['Original value', money(orig)]);
    rows.push(['Amount added', money(nw - orig)]);
    rows.push(['Multiplier', num(1 + pct / 100, 2) + '×']);
  } else {
    if (old === 0) rows.push(['Percentage increase', 'Undefined — the original value cannot be zero']);
    else {
      var ch = (nw - old) / Math.abs(old) * 100;
      rows.push(['Percentage increase', num(ch, 2) + '%']);
      rows.push(['Amount added', money(nw - old)]);
      rows.push(['Multiplier', num(nw / old, 2) + '×']);
    }
  }
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#mode=' + inp.mode + '&old=' + inp.old + '&new=' + inp.new + '&pct=' + inp.pct;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('piShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-7: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _piRes = document.getElementById('results');
  if (_piRes && _piRes.parentNode) {
    var _piSb = document.createElement('button');
    _piSb.id = 'piShareBtn';
    _piSb.type = 'button';
    _piSb.textContent = 'Copy link to this result';
    _piSb.style.display = 'none';
    _piSb.style.marginTop = '12px';
    _piRes.parentNode.insertBefore(_piSb, _piRes.nextSibling);
    _piSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _piSb.textContent = 'Link copied!'; setTimeout(function(){ _piSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _piApplyHash();
  window.addEventListener('hashchange', function(){ _piApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 8. Common-increases table at the end of the forward H2 section ---
rep("""<p>Multiply by one plus the percentage as a decimal. To increase 80 by 25%, multiply 80 × 1.25 = 100. The 1.25 is the multiplier: 1 for the original value plus 0.25 for the increase. A 100% increase doubles the value (×2), a 200% increase triples it (×3), and a negative percentage is a decrease — 80 decreased by 20% is 80 × 0.8 = 64. Calculating percentage increase the other way round — finding the new value from the old value and the percentage — is the forward mode of this calculator.</p>""",
    """<p>Multiply by one plus the percentage as a decimal. To increase 80 by 25%, multiply 80 × 1.25 = 100. The 1.25 is the multiplier: 1 for the original value plus 0.25 for the increase. A 100% increase doubles the value (×2), a 200% increase triples it (×3), and a negative percentage is a decrease — 80 decreased by 20% is 80 × 0.8 = 64. Calculating percentage increase the other way round — finding the new value from the old value and the percentage — is the forward mode of this calculator.</p><p>What a raise is worth at common salaries:</p><table><tr><th>Salary</th><th>+5%</th><th>+10%</th><th>+25%</th></tr><tr><td>$40,000</td><td>$42,000</td><td>$44,000</td><td>$50,000</td></tr><tr><td>$50,000</td><td>$52,500</td><td>$55,000</td><td>$62,500</td></tr><tr><td>$60,000</td><td>$63,000</td><td>$66,000</td><td>$75,000</td></tr><tr><td>$75,000</td><td>$78,750</td><td>$82,500</td><td>$93,750</td></tr><tr><td>$100,000</td><td>$105,000</td><td>$110,000</td><td>$125,000</td></tr></table>""")

# --- 8. Multiplier table at the end of the multiplier H2 section ---
rep("""<p>The multiplier is the number you multiply the original value by to get the new value: 1 plus the percentage as a decimal. A 25% increase has a multiplier of 1.25; a 20% decrease has a multiplier of 0.8. The multiplier table below shows the common ones from a starting value of 50. Two special cases: if the original value is zero, the percentage increase is undefined — you can't divide by zero. And if the original value is negative, the increase is measured against its absolute value, so −10 → −5 is a 50% increase. To find a percentage of a number, or what percent one number is of another, see the <a href='/percentage-calculator'>percentage calculator</a>; to work out a sale price, see the <a href='/percent-off-calculator'>percent off calculator</a>; to compare a measured value with the true value, see the <a href='/percent-error-calculator'>percent error calculator</a>.</p>""",
    """<p>The multiplier is the number you multiply the original value by to get the new value: 1 plus the percentage as a decimal. A 25% increase has a multiplier of 1.25; a 20% decrease has a multiplier of 0.8. The multiplier table below shows the common ones from a starting value of 50. Two special cases: if the original value is zero, the percentage increase is undefined — you can't divide by zero. And if the original value is negative, the increase is measured against its absolute value, so −10 → −5 is a 50% increase. To find a percentage of a number, or what percent one number is of another, see the <a href='/percentage-calculator'>percentage calculator</a>; to work out a sale price, see the <a href='/percent-off-calculator'>percent off calculator</a>; to compare a measured value with the true value, see the <a href='/percent-error-calculator'>percent error calculator</a>.</p><table><tr><th>Percentage</th><th>Multiplier</th><th>50 becomes</th></tr><tr><td>5%</td><td>×1.05</td><td>52.5</td></tr><tr><td>10%</td><td>×1.1</td><td>55</td></tr><tr><td>25%</td><td>×1.25</td><td>62.5</td></tr><tr><td>50%</td><td>×1.5</td><td>75</td></tr><tr><td>100%</td><td>×2</td><td>100</td></tr><tr><td>200%</td><td>×3</td><td>150</td></tr><tr><td>−20%</td><td>×0.8</td><td>40</td></tr></table>""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 4 percentage-increase fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('emergency-fund-calculator.html', 'monthly'),\n                     ('emergency-fund-calculator.html', 'apy'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('percentage-increase-calculator.html', 'mode'), ('percentage-increase-calculator.html', 'old'),\n                     ('percentage-increase-calculator.html', 'new'), ('percentage-increase-calculator.html', 'pct'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 9. FAQs 0 -> 9 ---
kf = 'keyword-data/cats-math-loans.json'
kd = json.load(open(kf))
faq = kd['percentage-increase-calculator']['faq']
assert len(faq) == 0
kd['percentage-increase-calculator']['faq'] = [
  {'q': 'How do I calculate a percentage increase?', 'a': 'Subtract the old value from the new value, divide by the old value, and multiply by 100. At 50 → 75, the increase is 25, and 25 ÷ 50 = 0.5, so the increase is 50%.'},
  {'q': 'How do I increase a number by a percentage?', 'a': 'Multiply by one plus the percentage as a decimal. To increase 80 by 25%, multiply 80 × 1.25 = 100. A 100% increase doubles the value, a 200% increase triples it.'},
  {'q': 'How do I find the original value after a percentage increase?', 'a': 'Divide the new value by one plus the percentage as a decimal. A price of $210 after a 40% increase was $210 ÷ 1.40 = $150 before the rise.'},
  {'q': 'What is the difference between a percentage increase and percentage points?', 'a': 'A percentage-point change is the simple difference; a percentage increase is the difference divided by the starting value. A rate rising from 4% to 5% is a rise of 1 percentage point but a percentage increase of 25%.'},
  {'q': 'What happens when I apply two percentage increases in a row?', 'a': 'They multiply, they don\'t add. A 10% increase followed by a 20% increase is 1.1 × 1.2 = 1.32 — a total increase of 32%, not 30%.'},
  {'q': 'How do I undo a percentage increase?', 'a': 'Divide by the multiplier, or apply a smaller decrease. To undo a 20% increase you need a decrease of 20 ÷ 120 × 100% ≈ 16.67% — $1,200 − 16.67% = $1,000.'},
  {'q': 'What if the original value is zero?', 'a': 'The percentage increase is undefined — you can\'t divide by zero. Enter a non-zero original value, or work out the new value directly with the forward mode.'},
  {'q': 'Can a percentage increase be negative?', 'a': 'Yes — a negative result means a decrease. 100 → 80 is a −20% increase, i.e. a 20% decrease. A negative percentage in the forward mode is also a decrease: 80 decreased by 20% is 80 × 0.8 = 64.'},
  {'q': 'What is the multiplier for a percentage increase?', 'a': 'The multiplier is 1 plus the percentage as a decimal: 1.25 for a 25% increase, 2 for a 100% increase, 0.8 for a 20% decrease. Multiply the original value by it to get the new value.'},
]
assert len(kd['percentage-increase-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 10. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
ef_line = '    "emergency-fund-calculator": "Methodology: target = monthly essential expenses × months of coverage; gap = target − current savings; months covered now = current savings ÷ monthly essential expenses; months to goal by monthly compounding at the APY-equivalent rate r = (1 + APY)^(1/12) − 1 with the contribution added at month-end; interest earned = the balance at the goal month − (saved + monthly contribution × months to goal). Maintained by Jacob Levy."\n'
assert ptxt.count(ef_line) == 1
pi_line = '    "percentage-increase-calculator": "Methodology: percentage increase = (new value − original value) ÷ original value × 100 (dividing by the absolute value for negative starting values); new value = original value × (1 + percentage ÷ 100); original value = new value ÷ (1 + percentage ÷ 100); multiplier = 1 + percentage ÷ 100. Maintained by Jacob Levy."\n'
# emergency-fund entry was last (no trailing comma); adding a new entry after it
# means emergency-fund gains a comma and the new last entry has none.
open(ps, 'w').write(ptxt.replace(ef_line, ef_line.rstrip('\n') + ',\n' + pi_line))
print('methodology override added')
