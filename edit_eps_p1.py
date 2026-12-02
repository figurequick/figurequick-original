"""P1 edit for the EPS calculator (audit 2026-11-22).
9. Shareable result link. 10. Buyback table. 11. FAQs 0 -> 9.
12. Methodology override. 13. SoftwareApplication + HowTo
(applicationCategory 'FinanceApplication' — the site's category for
investing tools). (14. wl_line was already set in P0.)
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'eps-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'EPS Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 13. extra_schema after the wl_line ---
rep(""" 'wl_line': 'Investing blogs, brokerages, and finance educators embed this EPS calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'Investing blogs, brokerages, and finance educators embed this EPS calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'EPS Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/eps-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate EPS', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Take net income and subtract preferred dividends.'}, {'\\u0040type': 'HowToStep', 'text': 'Divide by the weighted average common shares outstanding.'}, {'\\u0040type': 'HowToStep', 'text': 'For diluted EPS, add the shares that stock options, warrants, and convertible bonds would create.'}]}],
 'fields': [""")

# --- 9. Replace the whole js with the restructured calc + hash/share ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _epsApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  var fields = ['netIncome', 'prefDiv', 'shares', 'dilShares', 'price', 'priorEps'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    var n = parseFloat(v);
    if (isNaN(n)) continue;
    var el = document.getElementById(f);
    if (el) el.value = v;
  }
}
function calc(inp){
  var ni = inp.netIncome || 0, pref = inp.prefDiv || 0;
  var sh = inp.shares || 0, dsh = inp.dilShares || 0;
  var price = inp.price || 0, prior = inp.priorEps || 0;
  var avail = ni - pref;
  var rows = [];
  rows.push(['Income available to common', money(avail)]);
  var basic = sh > 0 ? avail / sh : 0;
  rows.push(['Basic EPS', money(basic)]);
  var dil = null;
  if (dsh > 0) {
    // Anti-dilution rule: in a loss year diluted EPS equals basic EPS.
    dil = avail < 0 ? basic : avail / dsh;
    rows.push(['Diluted EPS', money(dil)]);
  }
  if (price > 0 && basic > 0) rows.push(['P/E ratio (basic)', num(price / basic, 2) + '×']);
  if (price > 0 && dil !== null && dil > 0) rows.push(['P/E ratio (diluted)', num(price / dil, 2) + '×']);
  if (prior > 0 && sh > 0) rows.push(['EPS growth', num((basic - prior) / prior * 100, 2) + '%']);
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#netIncome=' + inp.netIncome + '&prefDiv=' + inp.prefDiv + '&shares=' + inp.shares + '&dilShares=' + inp.dilShares + '&price=' + inp.price + '&priorEps=' + inp.priorEps;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('epsShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-9: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _epsRes = document.getElementById('results');
  if (_epsRes && _epsRes.parentNode) {
    var _epsSb = document.createElement('button');
    _epsSb.id = 'epsShareBtn';
    _epsSb.type = 'button';
    _epsSb.textContent = 'Copy link to this result';
    _epsSb.style.display = 'none';
    _epsSb.style.marginTop = '12px';
    _epsRes.parentNode.insertBefore(_epsSb, _epsRes.nextSibling);
    _epsSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _epsSb.textContent = 'Link copied!'; setTimeout(function(){ _epsSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _epsApplyHash();
  window.addEventListener('hashchange', function(){ _epsApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 10. Buyback table at the end of the P/E H2 section ---
rep("""<p>EPS is the denominator of the price-to-earnings ratio: P/E = Share Price / EPS. A share trading at $18 with EPS of $0.45 has a P/E of 40 — investors are paying $40 for each $1 of annual earnings. The same $18 share with EPS of $0.90 would have a P/E of 20. The choice of basic or diluted EPS shifts the ratio, not just the per-share figure: at a $60 share price, basic EPS of $3.75 gives a P/E of 16.0, while diluted EPS of $3.64 gives 16.48. Enter a share price above to see both. How to calculate EPS growth: (current EPS − prior EPS) / prior EPS × 100 — at $3.75 against a prior $3.30, growth is 13.6%.</p>""",
    """<p>EPS is the denominator of the price-to-earnings ratio: P/E = Share Price / EPS. A share trading at $18 with EPS of $0.45 has a P/E of 40 — investors are paying $40 for each $1 of annual earnings. The same $18 share with EPS of $0.90 would have a P/E of 20. The choice of basic or diluted EPS shifts the ratio, not just the per-share figure: at a $60 share price, basic EPS of $3.75 gives a P/E of 16.0, while diluted EPS of $3.64 gives 16.48. Enter a share price above to see both. How to calculate EPS growth: (current EPS − prior EPS) / prior EPS × 100 — at $3.75 against a prior $3.30, growth is 13.6%.</p><p>Buybacks move EPS without moving profit — at $4,500,000 of income available to common shareholders and 10,000,000 shares (basic EPS $0.45):</p><table><tr><th>Share-count reduction</th><th>Shares outstanding</th><th>EPS</th></tr><tr><td>0%</td><td>10,000,000</td><td>$0.45</td></tr><tr><td>5%</td><td>9,500,000</td><td>$0.47</td></tr><tr><td>10%</td><td>9,000,000</td><td>$0.50</td></tr><tr><td>25%</td><td>7,500,000</td><td>$0.60</td></tr><tr><td>50%</td><td>5,000,000</td><td>$0.90</td></tr></table>""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 6 EPS fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('percentage-increase-calculator.html', 'new'), ('percentage-increase-calculator.html', 'pct'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('eps-calculator.html', 'netIncome'), ('eps-calculator.html', 'prefDiv'),\n                     ('eps-calculator.html', 'shares'), ('eps-calculator.html', 'dilShares'),\n                     ('eps-calculator.html', 'price'), ('eps-calculator.html', 'priorEps'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 11. FAQs 0 -> 9 ---
kf = 'keyword-data/health-retire-insurance.json'
kd = json.load(open(kf))
faq = kd['eps-calculator']['faq']
assert len(faq) == 0
kd['eps-calculator']['faq'] = [
  {'q': 'What is the difference between basic EPS and diluted EPS?', 'a': 'Basic EPS divides the profit available to common shareholders by the weighted average common shares actually outstanding. Diluted EPS adds the shares that would exist if every stock option, warrant, and convertible bond were exercised or converted, and adjusts the profit for the interest that would no longer be paid on converted bonds. Diluted EPS is always equal to or lower than basic EPS.'},
  {'q': 'How do I calculate EPS?', 'a': 'Subtract preferred dividends from net income, then divide by the weighted average common shares outstanding. At $4,800,000 of net income and $300,000 of preferred dividends, $4,500,000 is available to common shareholders — and with 10,000,000 weighted average shares, basic EPS is $0.45.'},
  {'q': 'What is a good EPS?', 'a': 'There is no universal good EPS, because the number only means something next to the share price. A $0.45 EPS is expensive at $18 a share — a P/E of 40 — and cheap at $4.50 — a P/E of 10. What matters is EPS growth over time, the P/E ratio against similar companies, and whether the profit turned into cash.'},
  {'q': 'Can EPS be negative?', 'a': 'Yes. When a company reports a net loss, EPS is negative — the loss divided by the shares outstanding. A negative EPS means each share\'s claim is on a loss rather than a profit, and the P/E ratio has no meaning for that period. Diluted EPS is not reported separately when EPS is negative.'},
  {'q': 'How is diluted EPS calculated — the treasury stock method?', 'a': 'For options and warrants, the treasury stock method counts only the shares the options would add after the company buys back shares with the exercise money: incremental shares = options × (1 − exercise price / average market price). At 60,000 options with a $20 strike and a $50 market price, the incremental shares are 36,000.'},
  {'q': 'What is the if-converted method?', 'a': 'For convertible bonds, the after-tax interest that would no longer be paid is added back to the numerator and the conversion shares are added to the denominator. At $1,000,000 of 7% convertibles and a 25% tax rate, the add-back is $52,500.'},
  {'q': 'What is the P/E ratio and how does EPS change it?', 'a': 'P/E = share price ÷ EPS. A share trading at $18 with EPS of $0.45 has a P/E of 40. The choice of basic or diluted EPS shifts the ratio: at a $60 share price, basic EPS of $3.75 gives a P/E of 16.0, while diluted EPS of $3.64 gives 16.48.'},
  {'q': 'What is adjusted (non-GAAP) EPS?', 'a': 'Adjusted EPS excludes items management considers non-recurring, and companies must reconcile it to GAAP. Koppers Holdings reported diluted EPS of $0.35 for Q1 2026 against adjusted EPS of $0.57.'},
  {'q': 'Where do I find a company\'s EPS?', 'a': 'In the company\'s earnings report — the quarterly and annual filings — which state net income, preferred dividends, and the weighted average share count, and report basic and diluted EPS directly. The profit and share count behind the figure are in the same report, so the calculation can always be checked rather than taken on trust.'},
]
assert len(kd['eps-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 12. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
pi_line = '    "percentage-increase-calculator": "Methodology: percentage increase = (new value − original value) ÷ original value × 100 (dividing by the absolute value for negative starting values); new value = original value × (1 + percentage ÷ 100); original value = new value ÷ (1 + percentage ÷ 100); multiplier = 1 + percentage ÷ 100. Maintained by Jacob Levy."\n'
assert ptxt.count(pi_line) == 1
eps_line = '    "eps-calculator": "Methodology: basic EPS = (net income − preferred dividends) ÷ weighted-average common shares outstanding; diluted EPS = (net income − preferred dividends) ÷ (weighted-average shares + dilutive securities); treasury stock method: incremental shares = options × (1 − exercise price / average market price); if-converted: add back after-tax interest, add conversion shares; P/E ratio = share price ÷ EPS; EPS growth = (current EPS − prior EPS) ÷ prior EPS × 100; in a loss year diluted EPS equals basic EPS. Maintained by Jacob Levy."\n'
# percentage-increase entry was last (no trailing comma); adding a new entry
# after it means percentage-increase gains a comma and the new last entry
# has none.
open(ps, 'w').write(ptxt.replace(pi_line, pi_line.rstrip('\n') + ',\n' + eps_line))
print('methodology override added')
