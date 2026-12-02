"""P1 edit for the stock profit calculator (audit 2026-11-22).
9. Shareable result link. 10. Sell-price comparison table +
target-return table. 11. FAQs 0 -> 9. 12. Methodology override.
13. SoftwareApplication + HowTo (applicationCategory
'FinanceApplication' — the site's category for investing tools).
(14. wl_line was already set in P0.)
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'stock-profit-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Stock Profit Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 13. extra_schema after the wl_line ---
rep(""" 'wl_line': 'Stock trading blogs, brokerages, and finance educators embed this stock profit calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'Stock trading blogs, brokerages, and finance educators embed this stock profit calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Stock Profit Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/stock-profit-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate stock profit', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Multiply the price difference by the number of shares.'}, {'\\u0040type': 'HowToStep', 'text': 'Subtract the buy commission and the sell commission.'}, {'\\u0040type': 'HowToStep', 'text': 'Divide the net profit by the total cost for the return.'}]}],
 'fields': [""")

# --- 9. Replace the whole js with the restructured calc + hash/share ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _spApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  var fields = ['shares', 'buyPrice', 'sellPrice', 'buyComm', 'sellComm', 'taxRate', 'mode'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    if (f === 'mode') { if (v !== 'long' && v !== 'short') continue; }
    else if (f === 'taxRate') { if (v !== '0' && v !== '15' && v !== '20') continue; }
    else { var n = parseFloat(v); if (isNaN(n)) continue; }
    var el = document.getElementById(f);
    if (el) el.value = v;
  }
}
function calc(inp){
  var sh = inp.shares || 0, buy = inp.buyPrice || 0, sell = inp.sellPrice || 0;
  var bc = inp.buyComm || 0, sc = inp.sellComm || 0;
  var tax = parseFloat(inp.taxRate) || 0, mode = inp.mode || 'long';
  var cost = buy * sh + bc;
  var proc = sell * sh - sc;
  var gross = (sell - buy) * sh;
  var net = proc - cost;
  var rows = [];
  rows.push(['Total cost', money(cost)]);
  rows.push(['Total proceeds', money(proc)]);
  rows.push(['Gross profit', money(gross)]);
  rows.push(['Net profit', money(net)]);
  rows.push(['Return on investment', num(net / cost * 100, 2) + '%']);
  if (mode === 'short') {
    rows.push(['Break-even buy-back price', money(sell - (bc + sc) / sh)]);
  } else {
    rows.push(['Break-even sell price', money((buy * sh + bc + sc) / sh)]);
  }
  if (net > 0 && tax > 0) {
    var taxAmt = net * tax / 100;
    rows.push(['Capital gains tax', money(taxAmt)]);
    rows.push(['Profit after tax', money(net - taxAmt)]);
  }
  if (net < 0) {
    rows.push(['Wash-sale note', 'If you buy the same stock back within 30 days, this loss may not be deductible.']);
  }
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#shares=' + inp.shares + '&buyPrice=' + inp.buyPrice + '&sellPrice=' + inp.sellPrice + '&buyComm=' + inp.buyComm + '&sellComm=' + inp.sellComm + '&taxRate=' + inp.taxRate + '&mode=' + inp.mode;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('spShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-9: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _spRes = document.getElementById('results');
  if (_spRes && _spRes.parentNode) {
    var _spSb = document.createElement('button');
    _spSb.id = 'spShareBtn';
    _spSb.type = 'button';
    _spSb.textContent = 'Copy link to this result';
    _spSb.style.display = 'none';
    _spSb.style.marginTop = '12px';
    _spRes.parentNode.insertBefore(_spSb, _spRes.nextSibling);
    _spSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _spSb.textContent = 'Link copied!'; setTimeout(function(){ _spSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _spApplyHash();
  window.addEventListener('hashchange', function(){ _spApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 10a. Sell-price comparison table at the end of the break-even H2 section ---
rep("""<p>The break-even price is the sell price at which the trade makes exactly nothing — the commissions are covered and the profit is zero. Break-even sell price = (buy price × shares + buy commission + sell commission) ÷ shares, which is the buy price plus total commissions ÷ shares. At 100 shares bought at $50 with $10 of commission each way, the break-even is ($5,000 + $10 + $10) ÷ 100 = $50.20 — sell at $50.20 and the trade is flat; sell above it and it is a profit. When both commissions are $0, the break-even is exactly the buy price.</p>""",
    """<p>The break-even price is the sell price at which the trade makes exactly nothing — the commissions are covered and the profit is zero. Break-even sell price = (buy price × shares + buy commission + sell commission) ÷ shares, which is the buy price plus total commissions ÷ shares. At 100 shares bought at $50 with $10 of commission each way, the break-even is ($5,000 + $10 + $10) ÷ 100 = $50.20 — sell at $50.20 and the trade is flat; sell above it and it is a profit. When both commissions are $0, the break-even is exactly the buy price.</p><p>The profit at every sell price around the break-even — 100 shares bought at $50, $5 commission each way:</p><table><tr><th>Sell price</th><th>Net profit</th><th>Return</th></tr><tr><td>$40</td><td>−$1,010.00</td><td>−20.18%</td></tr><tr><td>$45</td><td>−$510.00</td><td>−10.19%</td></tr><tr><td>$50</td><td>−$10.00</td><td>−0.20%</td></tr><tr><td>$55</td><td>$490.00</td><td>9.79%</td></tr><tr><td>$60</td><td>$990.00</td><td>19.78%</td></tr><tr><td>$65</td><td>$1,490.00</td><td>29.77%</td></tr><tr><td>$75</td><td>$2,490.00</td><td>49.75%</td></tr><tr><td>$100</td><td>$4,990.00</td><td>99.70%</td></tr></table>""")

# --- 10b. Target-return table at the end of the ROI H2 section ---
rep("""<p>ROI = net profit ÷ total cost × 100, where the total cost is the buy price × shares + the buy commission — the buy commission counts as capital committed, not as a cost subtracted after the fact. At 100 shares bought at $50 with a $10 buy commission, the total cost is $5,010, and a net profit of $1,480 is a return of $1,480 ÷ $5,010 = 29.54%. At $0 commission the same trade is $1,500 ÷ $5,000 = 30.00%. To calculate stock profit as a percentage, always divide by the total cost including the buy commission — dividing by the buy value alone overstates the return whenever a commission was paid. A stock gain calculator and a stock profit calculator answer the same question — the gain is the profit before commissions, the net profit is what is left after them. A stock profit margin calculator is a different tool: it measures a business's margin on sales, not a trade's profit.</p>""",
    """<p>ROI = net profit ÷ total cost × 100, where the total cost is the buy price × shares + the buy commission — the buy commission counts as capital committed, not as a cost subtracted after the fact. At 100 shares bought at $50 with a $10 buy commission, the total cost is $5,010, and a net profit of $1,480 is a return of $1,480 ÷ $5,010 = 29.54%. At $0 commission the same trade is $1,500 ÷ $5,000 = 30.00%. To calculate stock profit as a percentage, always divide by the total cost including the buy commission — dividing by the buy value alone overstates the return whenever a commission was paid. A stock gain calculator and a stock profit calculator answer the same question — the gain is the profit before commissions, the net profit is what is left after them. A stock profit margin calculator is a different tool: it measures a business's margin on sales, not a trade's profit.</p><p>What sell price you need for a target return — 100 shares bought at $50, $0 commission:</p><table><tr><th>Target return</th><th>Sell price</th><th>Profit</th></tr><tr><td>+5%</td><td>$52.50</td><td>$250</td></tr><tr><td>+10%</td><td>$55.00</td><td>$500</td></tr><tr><td>+20%</td><td>$60.00</td><td>$1,000</td></tr><tr><td>+50%</td><td>$75.00</td><td>$2,500</td></tr><tr><td>+100%</td><td>$100.00</td><td>$5,000</td></tr></table>""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 7 stock profit fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('eps-calculator.html', 'price'), ('eps-calculator.html', 'priorEps'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('stock-profit-calculator.html', 'shares'), ('stock-profit-calculator.html', 'buyPrice'),\n                     ('stock-profit-calculator.html', 'sellPrice'), ('stock-profit-calculator.html', 'buyComm'),\n                     ('stock-profit-calculator.html', 'sellComm'), ('stock-profit-calculator.html', 'taxRate'),\n                     ('stock-profit-calculator.html', 'mode'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 11. FAQs 0 -> 9 ---
kf = 'keyword-data/health-retire-insurance.json'
kd = json.load(open(kf))
faq = kd['stock-profit-calculator']['faq']
assert len(faq) == 0
kd['stock-profit-calculator']['faq'] = [
  {'q': 'How do I calculate the profit on a stock?', 'a': 'Multiply the price difference by the number of shares, then subtract the commissions on both sides. At 100 shares bought at $50 and sold at $65, with a $10 commission each way, the gross profit is $1,500 and the net profit is $1,480.'},
  {'q': 'How do I calculate the return on a stock trade?', 'a': 'Divide the net profit by the total cost, where the total cost is the buy price × shares + the buy commission. At a net profit of $1,480 on a total cost of $5,010, the return is 29.54%.'},
  {'q': 'What is the break-even price on a stock trade?', 'a': 'The sell price at which the trade makes exactly nothing: (buy price × shares + buy commission + sell commission) ÷ shares. At 100 shares bought at $50 with $10 of commission each way, the break-even is $50.20.'},
  {'q': 'Do commissions matter when they are $0?', 'a': 'For a plain U.S. stock trade they are usually $0 — Schwab, E*TRADE, Fidelity, and Vanguard all charge $0 commission on online U.S.-listed stock and ETF trades — so the break-even is exactly the buy price. The commission fields still matter for options ($0.65 a contract), futures, OTC equities, and foreign brokers.'},
  {'q': 'How is stock profit taxed — short-term vs long-term?', 'a': 'A gain on stock held for 1 year or less is short-term and taxed as ordinary income, at 10% to 37%. A gain on stock held for more than 1 year is long-term and taxed at 0%, 15%, or 20% by taxable income — for 2026, 0% up to $49,450 single, 15% up to $545,500, and 20% above.'},
  {'q': 'What is the wash-sale rule?', 'a': 'If you sell at a loss and buy substantially identical stock within 30 days before or after the sale, the loss deduction is disallowed and the disallowed loss is added to the cost basis of the replacement shares. If the replacement shares are bought in an IRA, the loss is lost permanently.'},
  {'q': 'Can I calculate a loss on a stock?', 'a': 'Yes — enter a sell price below the buy price and the result is a negative net profit with a negative return. At 100 shares bought at $50 and sold at $40, with $5 of commission each way, the net profit is −$1,010.00, a return of −20.18%.'},
  {'q': 'How does short selling work — profit when the price falls?', 'a': 'In a short sale you sell first and buy back later, so the profit comes when the price falls. Sell 100 shares at $65 and buy them back at $50, with a $5 commission each way: the proceeds are $6,495, the close cost is $5,005, and the net profit is $1,490.'},
  {'q': 'What is the difference between gross profit and net profit?', 'a': 'Gross profit is the price difference × shares, before costs — ($65 − $50) × 100 = $1,500. Net profit is what is left after the commissions — $1,500 − $10 − $10 = $1,480. The return is always calculated on the net profit.'},
]
assert len(kd['stock-profit-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 12. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
eps_line = '    "eps-calculator": "Methodology: basic EPS = (net income − preferred dividends) ÷ weighted-average common shares outstanding; diluted EPS = (net income − preferred dividends) ÷ (weighted-average shares + dilutive securities); treasury stock method: incremental shares = options × (1 − exercise price / average market price); if-converted: add back after-tax interest, add conversion shares; P/E ratio = share price ÷ EPS; EPS growth = (current EPS − prior EPS) ÷ prior EPS × 100; in a loss year diluted EPS equals basic EPS. Maintained by Jacob Levy."\n'
assert ptxt.count(eps_line) == 1
sp_line = '    "stock-profit-calculator": "Methodology: total cost = buy price × shares + buy commission; total proceeds = sell price × shares − sell commission; gross profit = (sell price − buy price) × shares; net profit = proceeds − cost; return on investment = net profit ÷ total cost × 100; break-even sell price = (buy price × shares + buy commission + sell commission) ÷ shares; break-even buy-back price (short) = sell price − (buy commission + sell commission) ÷ shares; capital gains tax = net profit × tax rate on a positive gain only; wash-sale rule from 26 U.S.C. §1091. Maintained by Jacob Levy."\n'
open(ps, 'w').write(ptxt.replace(eps_line, eps_line.rstrip('\n') + ',\n' + sp_line))
print('methodology override added')
