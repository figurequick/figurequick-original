"""P1 edit for the dividend calculator (audit 2026-11-22).
7. Shareable result link. 8. Income-goal table with tap-a-row.
9. FAQs 0 -> 9. 10. Methodology override. 11. SoftwareApplication + HowTo.
(12. wl_line was already set in P0.)
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'dividend-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Dividend Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 11. extra_schema after the wl_line ---
rep(""" 'wl_line': 'Investing blogs, brokerages, and financial advisors embed this dividend calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'Investing blogs, brokerages, and financial advisors embed this dividend calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Dividend Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/dividend-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate dividend yield', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Take the annual dividend per share — the quarterly payment × 4.'}, {'\\u0040type': 'HowToStep', 'text': 'Divide it by the current share price.'}, {'\\u0040type': 'HowToStep', 'text': 'Multiply by 100 to get the yield as a percentage.'}]}],
 'fields': [""")

# --- 7+8. Replace the whole js with the restructured calc + hash/share + tap-a-row ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _divApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  if (p.reinvest === 'yes' || p.reinvest === 'no'){ var el = document.getElementById('reinvest'); if (el) el.value = p.reinvest; }
  if (p.tax === '0' || p.tax === '15' || p.tax === '20'){ var el2 = document.getElementById('tax'); if (el2) el2.value = p.tax; }
  var fields = ['investment', 'monthly', 'yield', 'divGrowth', 'priceGrowth', 'years'];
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
  var inv = inp.investment || 0, mon = inp.monthly || 0;
  var y = inp.yield || 0, dg = inp.divGrowth || 0, pg = inp.priceGrowth || 0;
  var years = Math.max(1, inp.years || 0);
  var reinvest = inp.reinvest === 'yes';
  var tax = parseFloat(inp.tax) || 0;
  var price = 100, dps = price * y / 100, shares = inv / 100;
  var totalDiv = 0, firstDiv = 0, finalDiv = 0, contrib = inv;
  var trows = [];
  for (var yr = 1; yr <= years; yr++) {
    shares += (mon * 12) / price;
    contrib += mon * 12;
    var div = shares * dps;
    if (yr === 1) firstDiv = div;
    finalDiv = div;
    totalDiv += div;
    if (reinvest) shares += div / price;
    price *= (1 + pg / 100); dps *= (1 + dg / 100);
    trows.push([yr, money(div), money(shares * price)]);
  }
  var finalValue = shares * price;
  var yoc = contrib > 0 ? finalDiv / contrib * 100 : 0;
  var rows = [];
  rows.push(['Annual dividend income (year 1)', money(firstDiv)]);
  rows.push(['Annual dividend income (year ' + years + ')', money(finalDiv)]);
  rows.push(['Monthly dividend income (year ' + years + ')', money(finalDiv / 12)]);
  rows.push(['Total dividends over ' + years + ' years', money(totalDiv)]);
  rows.push(['Total dividends after tax', money(totalDiv * (1 - tax / 100))]);
  rows.push(['Portfolio value after ' + years + ' years', money(finalValue)]);
  rows.push(['Yield on cost (year ' + years + ')', num(yoc, 2) + '%']);
  rows.push(['Year by year', {table: {headers: ['Year', 'Dividends', 'Portfolio value'], rows: trows}, collapseKeep: [0, -1]}]);
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#investment=' + inp.investment + '&monthly=' + inp.monthly + '&yield=' + inp.yield + '&divGrowth=' + inp.divGrowth + '&priceGrowth=' + inp.priceGrowth + '&years=' + inp.years + '&reinvest=' + inp.reinvest + '&tax=' + inp.tax;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('divShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-7: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _divRes = document.getElementById('results');
  if (_divRes && _divRes.parentNode) {
    var _divSb = document.createElement('button');
    _divSb.id = 'divShareBtn';
    _divSb.type = 'button';
    _divSb.textContent = 'Copy link to this result';
    _divSb.style.display = 'none';
    _divSb.style.marginTop = '12px';
    _divRes.parentNode.insertBefore(_divSb, _divRes.nextSibling);
    _divSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _divSb.textContent = 'Link copied!'; setTimeout(function(){ _divSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _divApplyHash();
  window.addEventListener('hashchange', function(){ _divApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
// P1-8: income-goal table — tap a row to load it.
if (typeof document !== 'undefined') {
  var _divGt = document.getElementById('divGoalTable');
  if (_divGt) {
    var _divRows = _divGt.querySelectorAll('tr[data-investment]');
    for (var _i = 0; _i < _divRows.length; _i++) {
      _divRows[_i].addEventListener('click', function(){
        var _set = function(id, v){ var el = document.getElementById(id); if (el) el.value = v; };
        _set('investment', this.getAttribute('data-investment'));
        _set('yield', this.getAttribute('data-yield'));
        var _b = document.getElementById('calcBtn'); if (_b) _b.click();
        var _r = document.getElementById('results'); if (_r) _r.scrollIntoView();
      });
    }
  }
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 8. Income-goal table at the end of the $1,000-a-month H2 section ---
rep("""<p>The question behind the table is how much dividend income a portfolio can pay — divide the annual income you want by the yield: capital needed = (monthly goal × 12) ÷ yield. At 4%, $1,000 a month needs $300,000 invested; at 5%, $240,000; at 3%, $400,000; at 6%, $200,000 (before tax).</p>""",
    """<p>The question behind the table is how much dividend income a portfolio can pay — divide the annual income you want by the yield: capital needed = (monthly goal × 12) ÷ yield. At 4%, $1,000 a month needs $300,000 invested; at 5%, $240,000; at 3%, $400,000; at 6%, $200,000 (before tax). Tap a row to load that figure into the calculator.</p><table id="divGoalTable"><tr><th>Dividend yield</th><th>Capital needed for $1,000 a month</th></tr><tr data-investment="400000" data-yield="3"><td>3%</td><td>$400,000</td></tr><tr data-investment="300000" data-yield="4"><td>4%</td><td>$300,000</td></tr><tr data-investment="240000" data-yield="5"><td>5%</td><td>$240,000</td></tr><tr data-investment="200000" data-yield="6"><td>6%</td><td>$200,000</td></tr></table>""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 8 dividend fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('net-worth-calculator.html', 'ageGroup'), ('net-worth-calculator.html', 'cash'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('dividend-calculator.html', 'investment'), ('dividend-calculator.html', 'monthly'),\n                     ('dividend-calculator.html', 'yield'), ('dividend-calculator.html', 'divGrowth'),\n                     ('dividend-calculator.html', 'priceGrowth'), ('dividend-calculator.html', 'years'),\n                     ('dividend-calculator.html', 'reinvest'), ('dividend-calculator.html', 'tax'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 9. FAQs 0 -> 9 ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
faq = kd['dividend-calculator']['faq']
assert len(faq) == 0
kd['dividend-calculator']['faq'] = [
  {'q': 'What is a dividend?', 'a': 'A dividend is a cash payment a company makes to its shareholders, usually quarterly, from its profits. Not every company pays one — growth companies often reinvest their profits instead — but most large, mature companies do.'},
  {'q': 'How do I calculate dividend yield?', 'a': 'Divide the annual dividend per share by the current share price and multiply by 100. A stock paying $2.40 a year per share at a $60 price yields 4.0%. This calculator works it out from the other direction: enter the amount invested and the yield, and it projects the income.'},
  {'q': 'What is DRIP?', 'a': 'DRIP stands for dividend reinvestment plan: each dividend payment automatically buys more shares, so the next payment is bigger. Over 20 years, $10,000 at a 4% yield with 5% dividend growth is worth $58,137 reinvested against $26,533 taken as cash.'},
  {'q': 'Should I reinvest my dividends or take them as cash?', 'a': 'Reinvest if you are building wealth and do not need the income yet — compounding does the heavy lifting. Take the cash if you are retired or living off the income. The calculator runs both ways from the same inputs so you can compare.'},
  {'q': 'What is a good dividend yield?', 'a': 'For established payers, 2–4% is typical. The S&P 500 yields about 1.1% (November 2026, near multi-decade lows). A yield above 6% often signals stress — check the payout ratio before buying for the yield alone.'},
  {'q': 'How are dividends taxed?', 'a': 'Qualified dividends are taxed at 0%, 15%, or 20%, the same rates as long-term capital gains. Non-qualified dividends — from REITs and some foreign stocks — are taxed as ordinary income, up to 37%, plus a 3.8% net investment income tax above certain thresholds.'},
  {'q': 'What are Dividend Aristocrats?', 'a': 'S&P 500 companies that have raised their dividend for 25 or more consecutive years — about 65 qualify, including Coca-Cola, Johnson & Johnson, and Walmart. They yield about 2.5% on average.'},
  {'q': 'Can dividends be cut?', 'a': 'Yes. A company can cut or suspend its dividend at any time, usually when profits fall or debt rises. A payout ratio above 80% (outside REITs) is a warning sign; below 60% is generally sustainable.'},
  {'q': 'How much do I need invested to earn $1,000 a month?', 'a': 'Divide the annual income you want by the yield: at 4% you need $300,000, at 5% $240,000, at 3% $400,000, and at 6% $200,000 — before tax. Tap a row in the income-goal table to load that figure into the calculator.'},
]
assert len(kd['dividend-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 10. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
nw_line = '    "net-worth-calculator": "Methodology: net worth = total assets minus total liabilities. Assets are valued at current market value (home) or resale value (vehicles); liabilities are current payoff balances. Age medians: Federal Reserve 2025 Survey of Consumer Finances, median net worth by age of the family reference person, Table 2, in 2025 dollars. Maintained by Jacob Levy."\n'
assert ptxt.count(nw_line) == 1
div_line = '    "dividend-calculator": "Methodology: dividend income = shares × dividend per share, with the dividend per share growing at the dividend growth rate and the share price growing at the share price growth rate; contributions buy shares at the year\'s price and reinvested dividends buy shares at the year\'s price. Yield = annual dividend per share ÷ share price × 100. Tax: qualified dividends at 0%, 15%, or 20%. Maintained by Jacob Levy."\n'
# net-worth entry was last (no trailing comma); adding a new entry after it
# means net-worth gains a comma and the new last entry has none.
open(ps, 'w').write(ptxt.replace(nw_line, nw_line.rstrip('\n') + ',\n' + div_line))
print('methodology override added')
