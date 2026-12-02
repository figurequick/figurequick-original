"""P1 edit for the net worth calculator (audit 2026-11-22).
7. Shareable result link. 8. Age-median comparison in the tool.
9. FAQs 0 -> 9. 10. Methodology override. 11. SoftwareApplication + HowTo.
(12. wl_line was already set in P0.)
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'net-worth-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Net Worth Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 11. extra_schema after the wl_line ---
rep(""" 'wl_line': 'Financial advisors, wealth blogs, and banks embed this net worth calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'Financial advisors, wealth blogs, and banks embed this net worth calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Net Worth Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/net-worth-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate net worth', 'step': [{'\\u0040type': 'HowToStep', 'text': 'List everything you own at its current value: cash, investments, retirement accounts, your home, and vehicles.'}, {'\\u0040type': 'HowToStep', 'text': 'List everything you owe: mortgage, auto loans, student loans, and credit card balances.'}, {'\\u0040type': 'HowToStep', 'text': 'Subtract total liabilities from total assets — the result is your net worth.'}]}],
 'fields': [""")

# --- 8. age-group field (last, after otherDebt) ---
rep("""   {'id': 'otherDebt', 'label': 'Other debts ($)', 'value': '0'},
 ],""",
    """   {'id': 'otherDebt', 'label': 'Other debts ($)', 'value': '0'},
   {'id': 'ageGroup', 'label': 'Your age group', 'type': 'select', 'value': '35-44',
    'options': [['under35', 'Under 35'], ['35-44', '35–44'], ['45-54', '45–54'], ['55-64', '55–64'], ['65-74', '65–74'], ['75plus', '75 and over']]},
 ],""")

# --- 7+8. Replace the whole js with the restructured calc + median + hash/share ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
var NW_MEDIAN = {'under35': 33000, '35-44': 155600, '45-54': 253700, '55-64': 411900, '65-74': 431300, '75plus': 504900};
function _nwApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  if (p.ageGroup && NW_MEDIAN[p.ageGroup] !== undefined){ var el = document.getElementById('ageGroup'); if (el) el.value = p.ageGroup; }
  var fields = ['cash', 'investments', 'retirement', 'realEstate', 'vehicles', 'otherAssets', 'mortgage', 'autoLoan', 'studentLoan', 'creditCard', 'otherDebt'];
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
  var cash = inp.cash || 0, inv = inp.investments || 0, ret = inp.retirement || 0;
  var re = inp.realEstate || 0, veh = inp.vehicles || 0, oa = inp.otherAssets || 0;
  var mort = inp.mortgage || 0, auto = inp.autoLoan || 0, stu = inp.studentLoan || 0;
  var cc = inp.creditCard || 0, od = inp.otherDebt || 0;
  var assets = cash + inv + ret + re + veh + oa;
  var liab = mort + auto + stu + cc + od;
  var nw = assets - liab;
  var ratio = assets > 0 ? liab / assets * 100 : 0;
  var equity = re - mort;
  var med = NW_MEDIAN[inp.ageGroup] || 155600;
  var diff = nw - med;
  var cmp = diff === 0 ? 'Exactly at the median' : (diff > 0 ? '$' + num0(diff) + ' above the median' : '$' + num0(-diff) + ' below the median');
  var rows = [];
  rows.push(['Total assets', money(assets)]);
  rows.push(['Total liabilities', money(liab)]);
  rows.push(['Net worth', money(nw)]);
  rows.push(['Debt-to-assets ratio', pct(ratio, 1)]);
  rows.push(['Home equity', money(equity)]);
  rows.push(['Net worth excluding home', money(nw - equity)]);
  rows.push(['Median net worth for your age', money(med)]);
  rows.push(['Compared with the median', cmp]);
  rows.push(['Assets and debts', {table: {headers: ['Item', 'Amount'], rows: [
    ['Cash & savings', money(cash)],
    ['Investments', money(inv)],
    ['Retirement accounts', money(ret)],
    ['Real estate', money(re)],
    ['Vehicles', money(veh)],
    ['Other assets', money(oa)],
    ['Mortgage balance', money(mort)],
    ['Auto loans', money(auto)],
    ['Student loans', money(stu)],
    ['Credit card balances', money(cc)],
    ['Other debts', money(od)]]}}]);
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#ageGroup=' + inp.ageGroup + '&cash=' + inp.cash + '&investments=' + inp.investments + '&retirement=' + inp.retirement + '&realEstate=' + inp.realEstate + '&vehicles=' + inp.vehicles + '&otherAssets=' + inp.otherAssets + '&mortgage=' + inp.mortgage + '&autoLoan=' + inp.autoLoan + '&studentLoan=' + inp.studentLoan + '&creditCard=' + inp.creditCard + '&otherDebt=' + inp.otherDebt;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('nwShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-7: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _nwRes = document.getElementById('results');
  if (_nwRes && _nwRes.parentNode) {
    var _nwSb = document.createElement('button');
    _nwSb.id = 'nwShareBtn';
    _nwSb.type = 'button';
    _nwSb.textContent = 'Copy link to this result';
    _nwSb.style.display = 'none';
    _nwSb.style.marginTop = '12px';
    _nwRes.parentNode.insertBefore(_nwSb, _nwRes.nextSibling);
    _nwSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _nwSb.textContent = 'Link copied!'; setTimeout(function(){ _nwSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _nwApplyHash();
  window.addEventListener('hashchange', function(){ _nwApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 8. Test list: 5 cases (4 existing + 1 under-35 "above" case), all with ageGroup
# and the 2 new median outputs. Replace the whole 'test' list.
ti = block.find(" 'test': [")
assert ti != -1
te = block.rfind("],\n})")
assert te != -1
NEW_TEST = """ 'test': [{'inp': {'cash': 8000, 'investments': 25000, 'retirement': 40000, 'realEstate': 180000, 'vehicles': 15000, 'otherAssets': 5000, 'mortgage': 120000, 'autoLoan': 9000, 'studentLoan': 12000, 'creditCard': 2000, 'otherDebt': 0, 'ageGroup': '35-44'},
           'expect': [['Total assets', '$273,000.00'], ['Total liabilities', '$143,000.00'], ['Net worth', '$130,000.00'], ['Debt-to-assets ratio', '52.4%'], ['Home equity', '$60,000.00'], ['Net worth excluding home', '$70,000.00'], ['Median net worth for your age', '$155,600.00'], ['Compared with the median', '$25,600 below the median']]},
   {'inp': {'cash': 8000, 'investments': 25000, 'retirement': 0, 'realEstate': 180000, 'vehicles': 0, 'otherAssets': 5000, 'mortgage': 120000, 'autoLoan': 9000, 'studentLoan': 0, 'creditCard': 2000, 'otherDebt': 0, 'ageGroup': '35-44'},
    'expect': [['Total assets', '$218,000.00'], ['Total liabilities', '$131,000.00'], ['Net worth', '$87,000.00'], ['Debt-to-assets ratio', '60.1%'], ['Home equity', '$60,000.00'], ['Net worth excluding home', '$27,000.00'], ['Median net worth for your age', '$155,600.00'], ['Compared with the median', '$68,600 below the median']]},
   {'inp': {'cash': 12000, 'investments': 0, 'retirement': 0, 'realEstate': 300000, 'vehicles': 8000, 'otherAssets': 0, 'mortgage': 240000, 'autoLoan': 0, 'studentLoan': 0, 'creditCard': 5000, 'otherDebt': 0, 'ageGroup': '35-44'},
    'expect': [['Total assets', '$320,000.00'], ['Total liabilities', '$245,000.00'], ['Net worth', '$75,000.00'], ['Debt-to-assets ratio', '76.6%'], ['Home equity', '$60,000.00'], ['Net worth excluding home', '$15,000.00'], ['Median net worth for your age', '$155,600.00'], ['Compared with the median', '$80,600 below the median']]},
   {'inp': {'cash': 45000, 'investments': 0, 'retirement': 0, 'realEstate': 0, 'vehicles': 0, 'otherAssets': 0, 'mortgage': 0, 'autoLoan': 0, 'studentLoan': 80000, 'creditCard': 0, 'otherDebt': 0, 'ageGroup': '35-44'},
    'expect': [['Total assets', '$45,000.00'], ['Total liabilities', '$80,000.00'], ['Net worth', '$-35,000.00'], ['Debt-to-assets ratio', '177.8%'], ['Home equity', '$0.00'], ['Net worth excluding home', '$-35,000.00'], ['Median net worth for your age', '$155,600.00'], ['Compared with the median', '$190,600 below the median']]},
   {'inp': {'cash': 8000, 'investments': 25000, 'retirement': 40000, 'realEstate': 180000, 'vehicles': 15000, 'otherAssets': 5000, 'mortgage': 120000, 'autoLoan': 9000, 'studentLoan': 12000, 'creditCard': 2000, 'otherDebt': 0, 'ageGroup': 'under35'},
    'expect': [['Total assets', '$273,000.00'], ['Total liabilities', '$143,000.00'], ['Net worth', '$130,000.00'], ['Debt-to-assets ratio', '52.4%'], ['Home equity', '$60,000.00'], ['Net worth excluding home', '$70,000.00'], ['Median net worth for your age', '$33,000.00'], ['Compared with the median', '$97,000 above the median']]},
"""
block = block[:ti] + NEW_TEST + block[te:]

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 12 net-worth fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('salary-calculator.html', 'mode'), ('salary-calculator.html', 'salary'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('net-worth-calculator.html', 'ageGroup'), ('net-worth-calculator.html', 'cash'),\n                     ('net-worth-calculator.html', 'investments'), ('net-worth-calculator.html', 'retirement'),\n                     ('net-worth-calculator.html', 'realEstate'), ('net-worth-calculator.html', 'vehicles'),\n                     ('net-worth-calculator.html', 'otherAssets'), ('net-worth-calculator.html', 'mortgage'),\n                     ('net-worth-calculator.html', 'autoLoan'), ('net-worth-calculator.html', 'studentLoan'),\n                     ('net-worth-calculator.html', 'creditCard'), ('net-worth-calculator.html', 'otherDebt'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 9. FAQs 0 -> 9 ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
faq = kd['net-worth-calculator']['faq']
assert len(faq) == 0
kd['net-worth-calculator']['faq'] = [
  {'q': 'What is net worth?', 'a': 'Net worth is what you own minus what you owe: total assets − total liabilities. It is a snapshot of your finances at one moment — a high earner with big debts can have a lower net worth than a modest earner who saves steadily.'},
  {'q': 'How do I calculate my net worth?', 'a': 'Add up the current value of everything you own — cash, investments, retirement accounts, your home at market value, vehicles at resale value — then subtract everything you owe — mortgage, auto loans, student loans, credit cards. The result is your net worth. This calculator does the same math: enter the figures and it totals both sides.'},
  {'q': 'What counts as an asset?', 'a': 'Cash and savings, investments, retirement accounts, real estate at market value, vehicles at resale value, and other valuables such as a business, jewelry, or collectibles. Income is not an asset, and furniture and clothing are usually left out — they rarely resell for much.'},
  {'q': 'Does my house count in my net worth?', 'a': 'Yes — at its full current market value, as an asset, with the full mortgage balance as a liability. A $300,000 home with a $240,000 mortgage adds $60,000 to your net worth. Never enter only the equity and then subtract the mortgage again, or you count the debt twice.'},
  {'q': 'Can net worth be negative?', 'a': 'Yes, and it is normal early on — student loans and a new mortgage often outweigh savings in your twenties and thirties. What matters is the trend: recalculate twice a year and watch the number climb.'},
  {'q': 'How often should I check my net worth?', 'a': 'Twice a year is enough for most people — January and July is a good rhythm. Checking more often adds noise; the number moves slowly, and the trend over years is what counts.'},
  {'q': 'What is a good net worth for my age?', 'a': "The Federal Reserve's 2025 Survey of Consumer Finances puts the median at $33,000 for families headed by someone under 35, $155,600 at 35–44, $253,700 at 45–54, $411,900 at 55–64, $431,300 at 65–74, and $504,900 at 75 and over. The median — the family in the middle — is the fairest comparison; the mean is pulled up by a small number of very wealthy families."},
  {'q': 'Does my salary count toward my net worth?', 'a': 'No. Net worth measures what you own and owe at a moment, not what you earn. Your salary matters because it funds the saving and debt repayment that build net worth — but the paycheck itself is not an asset.'},
  {'q': 'How do I grow my net worth?', 'a': 'Two ways: own more, or owe less. Pay down high-interest debt first — every dollar of credit card debt you clear raises your net worth by a dollar — then save and invest the difference. Recalculate twice a year and watch the trend.'},
]
assert len(kd['net-worth-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 10. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
sal_line = '    "salary-calculator": "Methodology: hourly rate = annual salary divided by hours worked in the year (40 hours × 52 weeks = 2,080 hours; the federal divisor is 2,087 hours under 5 U.S.C. 5504(b)). Unpaid weeks divide the salary by paid weeks only. Overtime is time-and-a-half over 40 hours a week (Fair Labor Standards Act, 29 CFR 778.113). Maintained by Jacob Levy."\n'
assert ptxt.count(sal_line) == 1
nw_line = '    "net-worth-calculator": "Methodology: net worth = total assets minus total liabilities. Assets are valued at current market value (home) or resale value (vehicles); liabilities are current payoff balances. Age medians: Federal Reserve 2025 Survey of Consumer Finances, median net worth by age of the family reference person, Table 2, in 2025 dollars. Maintained by Jacob Levy."\n'
# (FIXED after the first run: this line must NOT end with a comma — it is the
# last entry in the overrides dict. The first run wrote it with a trailing
# comma and pillar-sources.json was repaired by direct edit.)
# salary entry was last (no trailing comma); adding a new entry after it means
# salary gains a comma and the new last entry has none.
open(ps, 'w').write(ptxt.replace(sal_line, sal_line.rstrip('\n') + ',\n' + nw_line))
print('methodology override added')
