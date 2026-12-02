"""P1 edit for the closing cost calculator (audit 2026-11-22).
7. Shareable result link. 8. State-by-state table (highest + lowest +
national average, LodeStar via Bankrate Sept 2025). 9. FAQs 0 -> 9.
10. Methodology override. 11. SoftwareApplication + HowTo.
(12. wl_line was already set in P0.)
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'closing-cost-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'Closing Cost Calculator 2026' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- 11. extra_schema after the wl_line ---
rep(""" 'wl_line': 'Real estate agents, mortgage brokers, and home-buying blogs embed this closing cost calculator on their own site, under their own brand.',
 'fields': [""",
    """ 'wl_line': 'Real estate agents, mortgage brokers, and home-buying blogs embed this closing cost calculator on their own site, under their own brand.',
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'Closing Cost Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/closing-cost-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to estimate your closing costs', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Enter the home price and your down payment.'}, {'\\u0040type': 'HowToStep', 'text': 'Enter the interest rate and the days to month-end for prepaid interest.'}, {'\\u0040type': 'HowToStep', 'text': 'Adjust each fee line to match your lender\\'s estimate, then read the total and your cash to close.'}]}],
 'fields': [""")

# --- 7. Replace the whole js with the restructured calc + hash/share ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("\n'''", ji)
assert je != -1
NEW_JS = r""" 'js': r'''
function _ccApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  var fields = ['homePrice', 'downPayment', 'rate', 'origination', 'appraisal', 'creditReport', 'title', 'transferTax', 'recording', 'inspection', 'prepaidDays', 'taxEscrow', 'insurance'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    var n = parseFloat(v);
    if (isNaN(n) || n < 0) continue;
    var el = document.getElementById(f);
    if (el) el.value = v;
  }
}
function calc(inp){
  var price = inp.homePrice || 0, down = inp.downPayment || 0;
  var rate = inp.rate || 0;
  var loan = Math.max(0, price - down);
  var prepaid = loan * rate / 100 / 365 * (inp.prepaidDays || 0);
  var total = (inp.origination || 0) + (inp.appraisal || 0) + (inp.creditReport || 0) + (inp.title || 0) + (inp.transferTax || 0) + (inp.recording || 0) + (inp.inspection || 0) + prepaid + (inp.taxEscrow || 0) + (inp.insurance || 0);
  var cash = down + total;
  var pct = price > 0 ? total / price * 100 : 0;
  var rows = [];
  rows.push(['Loan amount', money(loan)]);
  rows.push(['Prepaid interest', money(prepaid)]);
  rows.push(['Total closing costs', money(total)]);
  rows.push(['Closing costs as % of home price', num(pct, 2) + '%']);
  rows.push(['Cash to close', money(cash)]);
  rows.push(['Itemized breakdown', {table: {headers: ['Fee', 'Amount'], rows: [
    ['Origination fee', money(inp.origination || 0)],
    ['Appraisal', money(inp.appraisal || 0)],
    ['Credit report', money(inp.creditReport || 0)],
    ['Title & settlement', money(inp.title || 0)],
    ['Transfer tax', money(inp.transferTax || 0)],
    ['Recording fees', money(inp.recording || 0)],
    ['Home inspection', money(inp.inspection || 0)],
    ['Prepaid interest', money(prepaid)],
    ['Property tax escrow', money(inp.taxEscrow || 0)],
    ['Homeowners insurance (first year)', money(inp.insurance || 0)],
    ['Total closing costs', money(total)],
  ]}, collapseKeep: [0, -1]}]);
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#homePrice=' + inp.homePrice + '&downPayment=' + inp.downPayment + '&rate=' + inp.rate + '&origination=' + inp.origination + '&appraisal=' + inp.appraisal + '&creditReport=' + inp.creditReport + '&title=' + inp.title + '&transferTax=' + inp.transferTax + '&recording=' + inp.recording + '&inspection=' + inp.inspection + '&prepaidDays=' + inp.prepaidDays + '&taxEscrow=' + inp.taxEscrow + '&insurance=' + inp.insurance;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('ccShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-7: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _ccRes = document.getElementById('results');
  if (_ccRes && _ccRes.parentNode) {
    var _ccSb = document.createElement('button');
    _ccSb.id = 'ccShareBtn';
    _ccSb.type = 'button';
    _ccSb.textContent = 'Copy link to this result';
    _ccSb.style.display = 'none';
    _ccSb.style.marginTop = '12px';
    _ccRes.parentNode.insertBefore(_ccSb, _ccRes.nextSibling);
    _ccSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _ccSb.textContent = 'Link copied!'; setTimeout(function(){ _ccSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _ccApplyHash();
  window.addEventListener('hashchange', function(){ _ccApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- 8. State-by-state table at the end of the "How much are closing costs?" H2 section ---
rep("""<p>Closing costs typically run 2–5% of the home price (Bankrate, Zillow) or 2–5% of the loan amount (Freddie Mac). The national average is $4,661 including recording and taxes — about 1.6% of the $438,236 average sales price — or $3,042 without them (LodeStar via Bankrate, September 2025). On a $400,000 home with 20% down, the calculator's default case comes to $10,304.79, or 2.58% of the price. How much are closing costs in your state? The averages range from $1,386 in South Dakota to $13,836 in Washington, D.C. — the state table is below.</p>""",
    """<p>Closing costs typically run 2–5% of the home price (Bankrate, Zillow) or 2–5% of the loan amount (Freddie Mac). The national average is $4,661 including recording and taxes — about 1.6% of the $438,236 average sales price — or $3,042 without them (LodeStar via Bankrate, September 2025). On a $400,000 home with 20% down, the calculator's default case comes to $10,304.79, or 2.58% of the price. How much are closing costs in your state? The averages range from $1,386 in South Dakota to $13,836 in Washington, D.C. — the state table is below.</p><table><tr><th>State</th><th>Average closing costs</th><th>Share of price</th></tr><tr><td>National average</td><td>$4,661</td><td>1.6%</td></tr><tr><td>Washington, D.C.</td><td>$13,836</td><td>2.24%</td></tr><tr><td>Delaware</td><td>$12,707</td><td>3.06%</td></tr><tr><td>New York</td><td>$12,418</td><td>2.32%</td></tr><tr><td>Maryland</td><td>$9,486</td><td>2.02%</td></tr><tr><td>Vermont</td><td>$9,164</td><td>2.34%</td></tr><tr><td>Pennsylvania</td><td>$8,366</td><td>2.33%</td></tr><tr><td>Florida</td><td>$8,128</td><td>1.76%</td></tr><tr><td>Colorado</td><td>$2,737</td><td>0.50%</td></tr><tr><td>North Dakota</td><td>~$2,243</td><td>0.69%</td></tr><tr><td>Indiana</td><td>~$1,810</td><td>0.70%</td></tr><tr><td>Missouri</td><td>$1,748</td><td>0.58%</td></tr><tr><td>Iowa</td><td>$1,541</td><td>0.56%</td></tr><tr><td>South Dakota</td><td>$1,386</td><td>0.39%</td></tr></table><p>Source: LodeStar data via Bankrate, September 2025. Averages include recording and taxes; the national average without them is $3,042. The main driver is transfer taxes — Delaware's state + county transfer tax totals about 4% of the sale price, while 14 states (including Texas, Louisiana, and Missouri) have no transfer tax at all.</p>""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- ALLOW_FIELD_WRITE entries for the 13 closing-cost fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('dividend-calculator.html', 'reinvest'), ('dividend-calculator.html', 'tax'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('closing-cost-calculator.html', 'homePrice'), ('closing-cost-calculator.html', 'downPayment'),\n                     ('closing-cost-calculator.html', 'rate'), ('closing-cost-calculator.html', 'origination'),\n                     ('closing-cost-calculator.html', 'appraisal'), ('closing-cost-calculator.html', 'creditReport'),\n                     ('closing-cost-calculator.html', 'title'), ('closing-cost-calculator.html', 'transferTax'),\n                     ('closing-cost-calculator.html', 'recording'), ('closing-cost-calculator.html', 'inspection'),\n                     ('closing-cost-calculator.html', 'prepaidDays'), ('closing-cost-calculator.html', 'taxEscrow'),\n                     ('closing-cost-calculator.html', 'insurance'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 9. FAQs 0 -> 9 ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
faq = kd['closing-cost-calculator']['faq']
assert len(faq) == 0
kd['closing-cost-calculator']['faq'] = [
  {'q': 'What are closing costs?', 'a': 'The fees and charges you pay when a home purchase closes, on top of the down payment — lender fees, third-party services like the appraisal and title search, government taxes and recording fees, and prepaid items like interest, property tax escrow, and homeowners insurance.'},
  {'q': 'How much are closing costs?', 'a': 'Typically 2–5% of the home price, or 2–5% of the loan amount. The national average is $4,661 including recording and taxes (LodeStar via Bankrate, September 2025). On a $400,000 home with 20% down, the calculator\'s default case comes to $10,304.79, or 2.58% of the price.'},
  {'q': 'Who pays closing costs?', 'a': 'The buyer pays the lender fees, appraisal, inspection, and prepaids; the seller pays the agent commissions and, in some states, the transfer taxes. Seller closing costs run 8–10% of the sale price. Either side can negotiate — seller concessions can cover part of the buyer\'s costs.'},
  {'q': 'What is cash to close?', 'a': 'The total amount you bring to the closing table: down payment + closing costs − seller or lender credits. On the calculator\'s default case it is $90,304.79 — $80,000 down plus $10,304.79 in closing costs.'},
  {'q': 'Can closing costs be negotiated?', 'a': 'Some of them. Origination fees are negotiable, and title and appraisal services can be shopped. Government fees, property taxes, and insurance premiums are not negotiable. Ask the seller for concessions as part of your offer.'},
  {'q': 'What is a Loan Estimate?', 'a': 'A standard form your lender must send within three business days of receiving your mortgage application, listing the estimated interest rate, monthly payment, and closing costs. Compare Loan Estimates from at least three lenders.'},
  {'q': 'What is a Closing Disclosure?', 'a': 'The final statement of your loan terms and closing costs, which the lender must send at least three business days before closing. Check it against your Loan Estimate to make sure the numbers did not move.'},
  {'q': 'Do I pay closing costs on a refinance?', 'a': 'Yes — a refinance has closing costs too, averaging $2,403 with recording and taxes ($1,870 without). The same fees apply, but there is no down payment or home inspection, so the total is lower.'},
  {'q': 'Can closing costs be rolled into the loan?', 'a': 'Yes — a no-closing-cost mortgage has the lender pay the costs in exchange for a higher interest rate or rolling the fees into the loan. You pay less upfront but more per month and more over the life of the loan.'},
]
assert len(kd['closing-cost-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 10. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
div_line = '    "dividend-calculator": "Methodology: dividend income = shares × dividend per share, with the dividend per share growing at the dividend growth rate and the share price growing at the share price growth rate; contributions buy shares at the year\'s price and reinvested dividends buy shares at the year\'s price. Yield = annual dividend per share ÷ share price × 100. Tax: qualified dividends at 0%, 15%, or 20%. Maintained by Jacob Levy."\n'
assert ptxt.count(div_line) == 1
cc_line = '    "closing-cost-calculator": "Methodology: total closing costs = lender fees + third-party services + government taxes + prepaid items (escrow). Cash to close = down payment + closing costs − seller/lender credits. Prepaid interest = loan × rate ÷ 365 × days from closing to month-end. State averages: LodeStar data via Bankrate, September 2025. Maintained by Jacob Levy."\n'
# dividend entry was last (no trailing comma); adding a new entry after it
# means dividend gains a comma and the new last entry has none.
open(ps, 'w').write(ptxt.replace(div_line, div_line.rstrip('\n') + ',\n' + cc_line))
print('methodology override added')
