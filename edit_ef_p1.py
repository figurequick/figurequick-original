"""P1 edit for the emergency fund calculator (audit 2026-11-22).
7. Shareable result link. 8. Milestones table + coverage-rules table.
9. FAQs 0 -> 9. 10. Methodology override. 11. SoftwareApplication +
HowTo. (12. wl_line was already set in P0.)
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'emergency-fund-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Emergency Fund Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 11. extra_schema after the wl_line ---
rep(""" 'wl_line': 'Financial advisors, banks, and personal finance blogs embed this emergency fund calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'Financial advisors, banks, and personal finance blogs embed this emergency fund calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Emergency Fund Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/emergency-fund-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to build an emergency fund', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Work out your monthly essential expenses.'}, {'\\u0040type': 'HowToStep', 'text': 'Multiply them by the months of cover you need — 3, 6, 9, or 12.'}, {'\\u0040type': 'HowToStep', 'text': 'Save the gap each month until the fund is full, then keep it in a high-yield savings account.'}]}],
 'fields': [""")

# --- 7. Replace the whole js with the restructured calc + hash/share ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _efApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  if (p.months === '3' || p.months === '6' || p.months === '9' || p.months === '12'){ var el = document.getElementById('months'); if (el) el.value = p.months; }
  var fields = ['expenses', 'saved', 'monthly', 'apy'];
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
  var exp = inp.expenses || 0, months = parseFloat(inp.months) || 6;
  var saved = inp.saved || 0, contrib = inp.monthly || 0;
  var apy = inp.apy || 0;
  var target = exp * months;
  var gap = Math.max(0, target - saved);
  var covered = exp > 0 ? saved / exp : 0;
  var r = apy > 0 ? Math.pow(1 + apy / 100, 1 / 12) - 1 : 0;
  var n = 0, bal = saved;
  if (gap > 0) {
    if (r > 0 || contrib > 0) {
      while (bal < target && n < 600) { bal = bal * (1 + r) + contrib; n++; }
    } else { n = 600; }
  }
  var interest = bal - (saved + contrib * n);
  var rows = [];
  rows.push(['Target emergency fund', money(target)]);
  rows.push(['Still to save', money(gap)]);
  rows.push(['Months covered now', num(covered, 1)]);
  rows.push(['Months to goal', num0(n)]);
  rows.push(['Interest earned', money(interest)]);
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#expenses=' + inp.expenses + '&months=' + inp.months + '&saved=' + inp.saved + '&monthly=' + inp.monthly + '&apy=' + inp.apy;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('efShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-7: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _efRes = document.getElementById('results');
  if (_efRes && _efRes.parentNode) {
    var _efSb = document.createElement('button');
    _efSb.id = 'efShareBtn';
    _efSb.type = 'button';
    _efSb.textContent = 'Copy link to this result';
    _efSb.style.display = 'none';
    _efSb.style.marginTop = '12px';
    _efRes.parentNode.insertBefore(_efSb, _efRes.nextSibling);
    _efSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _efSb.textContent = 'Link copied!'; setTimeout(function(){ _efSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _efApplyHash();
  window.addEventListener('hashchange', function(){ _efApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 8. Coverage-rules table at the end of the "How much" H2 section ---
rep("""<p>How much emergency fund do I need? Three to six months of essential expenses is the standard rule — and how much should I have in an emergency fund depends on how stable your income is. Three months fits a stable salaried job with a dual income and few dependents. Six months is the safe default for most people, and the right floor for a single-income household. Nine to twelve months fits the self-employed, commission or freelance income, a specialized role that takes longer to rehire, or a single earner supporting a family. At $4,000 a month of essential expenses, three months is $12,000 and six months is $24,000. How many months of expenses should I save? Start with the number that fits your situation — the calculator works it out from the months you choose.</p>""",
    """<p>How much emergency fund do I need? Three to six months of essential expenses is the standard rule — and how much should I have in an emergency fund depends on how stable your income is. Three months fits a stable salaried job with a dual income and few dependents. Six months is the safe default for most people, and the right floor for a single-income household. Nine to twelve months fits the self-employed, commission or freelance income, a specialized role that takes longer to rehire, or a single earner supporting a family. At $4,000 a month of essential expenses, three months is $12,000 and six months is $24,000. How many months of expenses should I save? Start with the number that fits your situation — the calculator works it out from the months you choose.</p><table><tr><th>Months of cover</th><th>Who it fits</th></tr><tr><td>3 months</td><td>Stable salaried job, dual income, few dependents, easily replaceable role</td></tr><tr><td>6 months</td><td>The safe default for most people; the right floor for single-income households</td></tr><tr><td>9–12 months</td><td>Self-employed, commission or freelance income, a specialized role that takes longer to rehire, or a single earner supporting a family</td></tr></table>""")

# --- 8. Milestones table at the end of the "How long" H2 section ---
rep("""<p>Divide the gap by your monthly contribution, and let the interest help. At $4,000 a month of expenses and six months of cover, the target is $24,000. With $6,000 saved, the gap is $18,000 — and saving $500 a month at 4% in a high-yield savings account closes it in 33 months, earning $1,577.57 in interest along the way. With no interest at all it takes 36 months. The monthly contribution moves the timeline far more than the interest rate does: at $1,000 a month the same gap closes in 18 months. People search for an emergency fund calculator how many months it will take to build the fund — enter your numbers and read the months to goal.</p>""",
    """<p>Divide the gap by your monthly contribution, and let the interest help. At $4,000 a month of expenses and six months of cover, the target is $24,000. With $6,000 saved, the gap is $18,000 — and saving $500 a month at 4% in a high-yield savings account closes it in 33 months, earning $1,577.57 in interest along the way. With no interest at all it takes 36 months. The monthly contribution moves the timeline far more than the interest rate does: at $1,000 a month the same gap closes in 18 months. People search for an emergency fund calculator how many months it will take to build the fund — enter your numbers and read the months to goal.</p><p>When you reach each milestone — at the default numbers ($4,000 a month, $6,000 saved, $500 a month at 4%):</p><table><tr><th>Milestone</th><th>Target</th><th>Months to reach</th></tr><tr><td>1 month of cover</td><td>$4,000</td><td>Already reached</td></tr><tr><td>3 months of cover</td><td>$12,000</td><td>12 months</td></tr><tr><td>6 months of cover</td><td>$24,000</td><td>33 months</td></tr></table>""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 5 emergency-fund fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('overtime-calculator.html', 'multiplier'), ('overtime-calculator.html', 'weeks'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('emergency-fund-calculator.html', 'expenses'), ('emergency-fund-calculator.html', 'months'),\n                     ('emergency-fund-calculator.html', 'saved'), ('emergency-fund-calculator.html', 'monthly'),\n                     ('emergency-fund-calculator.html', 'apy'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 9. FAQs 0 -> 9 ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
faq = kd['emergency-fund-calculator']['faq']
assert len(faq) == 0
kd['emergency-fund-calculator']['faq'] = [
  {'q': 'How much emergency fund do I need?', 'a': 'Three to six months of essential expenses. Three months fits a stable salaried job with a dual income and few dependents. Six months is the safe default for most people, and the right floor for a single-income household. Nine to twelve months fits the self-employed, commission or freelance income, or a single earner supporting a family.'},
  {'q': 'How many months of expenses should I save?', 'a': 'Start with the number that fits your situation: 3 months for a stable salaried job with a dual income, 6 months as the safe default, 9–12 months if you are self-employed, on commission or freelance income, or a single earner supporting a family.'},
  {'q': 'How long does it take to build an emergency fund?', 'a': 'Divide the gap by your monthly contribution, and let the interest help. At $4,000 a month of expenses and six months of cover, the target is $24,000 — with $6,000 saved and $500 a month at 4%, it takes 33 months. At $1,000 a month the same gap closes in 18 months.'},
  {'q': 'Where should I keep my emergency fund?', 'a': 'In a high-yield savings account: FDIC-insured, same-day access, and around 4–5% a year today, against a national average savings rate of 0.38%. A certificate of deposit can hold a slice via a ladder, never the whole fund. Stocks and index funds are ruled out for the core fund.'},
  {'q': 'What counts as an emergency?', 'a': 'The unexpected, the necessary, and the urgent: job loss, reduced hours, an unexpected medical or dental bill, an urgent car repair you need to get to work, a burst pipe, a failed furnace, an essential appliance failure. Vacations, holiday gifts, sales, and planned purchases do not qualify.'},
  {'q': 'Should I build an emergency fund or pay off debt first?', 'a': 'Build a starter fund first — $500 is the usual first goal — then aggressively pay down high-interest debt, cards above roughly 10%, then finish the full fund. Always keep enough cash to capture any employer 401(k) match.'},
  {'q': 'Should I invest my emergency fund instead of holding cash?', 'a': 'No — not the core fund. Stocks and index funds can be down 20% on the exact day you get laid off, and you are most likely to need the money during a recession. Emergency cash beyond 6–12 months gives up years of compound growth, so once the fund is full, redirect the extra to higher-return goals.'},
  {'q': 'How can I build my emergency fund faster?', 'a': 'Automate a transfer on payday before the money is spendable, send every windfall (tax refunds, bonuses, cash gifts, side-gig income) straight to the fund, pause non-essentials temporarily, and raise the contribution with every raise. The monthly contribution moves the timeline far more than the interest rate does.'},
  {'q': 'What do I do after using my emergency fund?', 'a': 'Refill it first. The fund is meant to be tapped and replenished — when you use it, rebuild it before other goals, and the calculator tells you how long that takes.'},
]
assert len(kd['emergency-fund-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 10. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
ot_line = '    "overtime-calculator": "Methodology: regular pay = regular hours (capped at 40/week) × rate; overtime rate = rate × multiplier; overtime pay = overtime hours × rate × multiplier; total gross = regular + overtime; effective hourly rate = total ÷ total hours. Annual overtime premium (the deductible) = overtime hours × rate × 0.5 × weeks — the FLSA half only; the extra pay in double time above the FLSA-required premium does not qualify. Cap $12,500 per return ($25,000 joint); tax years 2025–2028. Maintained by Jacob Levy."\n'
assert ptxt.count(ot_line) == 1
ef_line = '    "emergency-fund-calculator": "Methodology: target = monthly essential expenses × months of coverage; gap = target − current savings; months covered now = current savings ÷ monthly essential expenses; months to goal by monthly compounding at the APY-equivalent rate r = (1 + APY)^(1/12) − 1 with the contribution added at month-end; interest earned = the balance at the goal month − (saved + monthly contribution × months to goal). Maintained by Jacob Levy."\n'
# overtime entry was last (no trailing comma); adding a new entry after it
# means overtime gains a comma and the new last entry has none.
open(ps, 'w').write(ptxt.replace(ot_line, ot_line.rstrip('\n') + ',\n' + ef_line))
print('methodology override added')
