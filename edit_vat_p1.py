"""P1 edit for the VAT Calculator REWORK (audit 2026-11-22).
Items: (6) shareable result link — _vatApplyHash + Copy link button +
replaceState in calc, ALLOW entries for the 4 fields; (7) country
VAT rates table in the guide; (8) FAQs 6 -> 9 (delete the 2
near-duplicates, add 5); (9) pillar-sources.json methodology
override; (10) extra_schema SoftwareApplication + HowTo.
(11) wl_line override was set in P0 item 3.
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'vat-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'VAT Calculator 2026' in block

# --- (6) replace the whole js block with the share-link version ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("'''", ji + len(" 'js': r'''"))
assert je != -1
NEW_JS = r""" 'js': r'''
function _vatApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  var fields = ['mode', 'price', 'vatRate', 'grossPrice'];
  for (var i = 0; i < fields.length; i++){
    var f = fields[i], v = p[f];
    if (v === undefined) continue;
    if (f === 'mode') { if (v !== 'add' && v !== 'remove' && v !== 'find') continue; }
    else { if (!/^\d+(\.\d+)?$/.test(v)) continue; }
    var el = document.getElementById(f);
    if (el) el.value = v;
  }
}
function calc(inp){
  var P = Number(inp.price), R = Number(inp.vatRate), G = Number(inp.grossPrice);
  var rows = [];
  if (inp.mode === 'find') {
    var vatF = G - P;
    rows.push(['Net Price', money(P)]);
    rows.push(['Gross Price', money(G)]);
    rows.push(['VAT Amount', money(vatF)]);
    rows.push(['VAT Rate', num(vatF / P * 100, 2) + '%']);
  } else if (inp.mode === 'remove') {
    var net = P / (1 + R / 100);
    var vatIn = P - net;
    rows.push(['Gross Price', money(P)]);
    rows.push(['VAT Amount', money(vatIn)]);
    rows.push(['Net Price', money(net)]);
    rows.push(['VAT as share of gross', num(vatIn / P * 100, 2) + '%']);
  } else {
    var vat = P * (R / 100);
    var gross = P + vat;
    rows.push(['Net Price', money(P)]);
    rows.push(['VAT Amount', money(vat)]);
    rows.push(['Gross Price', money(gross)]);
    rows.push(['VAT as share of gross', num(vat / gross * 100, 2) + '%']);
  }
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#mode=' + inp.mode + '&price=' + inp.price + '&vatRate=' + inp.vatRate + '&grossPrice=' + inp.grossPrice;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('vatShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return rows;
}
// P1-6: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _vatRes = document.getElementById('results');
  if (_vatRes && _vatRes.parentNode) {
    var _vatSb = document.createElement('button');
    _vatSb.id = 'vatShareBtn';
    _vatSb.type = 'button';
    _vatSb.textContent = 'Copy link to this result';
    _vatSb.style.display = 'none';
    _vatSb.style.marginTop = '12px';
    _vatRes.parentNode.insertBefore(_vatSb, _vatRes.nextSibling);
    _vatSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _vatSb.textContent = 'Link copied!'; setTimeout(function(){ _vatSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _vatApplyHash();
  window.addEventListener('hashchange', function(){ _vatApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- (7) country rates table, inserted before the Example paragraph ---
anchor = "<p>Example: A $250 price that excludes VAT"
assert block.count(anchor) == 1
TABLE = """<h2>VAT rates by country</h2><p>Standard and reduced VAT rates in 2026, checked against eurofiscalis.com and the European Commission's TEDB in November 2026. Two 2026 changes: Germany cut restaurant meals from 19% to 7% from 1 January 2026 (drinks stay at 19%), and the Netherlands raised tourist accommodation from 9% to 21% from 1 January 2026 (campsites stay at 9%).</p>
<table><tr><th>Country</th><th>Standard rate</th><th>Reduced rates</th></tr><tr><td>United Kingdom</td><td>20%</td><td>5%, 0%</td></tr><tr><td>Germany</td><td>19%</td><td>7%</td></tr><tr><td>France</td><td>20%</td><td>10%, 5.5%, 2.1%</td></tr><tr><td>Ireland</td><td>23%</td><td>13.5%, 9%, 4.8%</td></tr><tr><td>Spain</td><td>21%</td><td>10%, 4%</td></tr><tr><td>Italy</td><td>22%</td><td>10%, 5%, 4%</td></tr><tr><td>Netherlands</td><td>21%</td><td>9%</td></tr><tr><td>Hungary</td><td>27%</td><td>18%, 5%</td></tr><tr><td>Finland</td><td>25.5%</td><td>14%, 10%</td></tr><tr><td>Denmark</td><td>25%</td><td>—</td></tr><tr><td>Sweden</td><td>25%</td><td>12%, 6%</td></tr><tr><td>Luxembourg</td><td>17%</td><td>14%, 8%, 3%</td></tr></table><p>The EU average standard rate in 2026 is 21.9%, and the EU minimum standard rate is 15%.</p>
"""
block = block.replace(anchor, TABLE + anchor)

# --- (10) extra_schema, inserted after the test list, before the closing }) ---
test_anchor = "    'expect': [['Net Price', '$100.00'], ['VAT Amount', '$5.00'], ['Gross Price', '$105.00'], ['VAT as share of gross', '4.76%']]},"
assert block.count(test_anchor) == 1
SCHEMA = """,
 'extra_schema': [{'\\u0040type': 'SoftwareApplication', 'name': 'VAT Calculator', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/vat-calculator.html', 'offers': {'\\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\\u0040type': 'HowTo', 'name': 'How to calculate VAT', 'step': [{'\\u0040type': 'HowToStep', 'text': 'Enter the net price and the VAT rate.'}, {'\\u0040type': 'HowToStep', 'text': 'Read the VAT amount and the gross price.'}, {'\\u0040type': 'HowToStep', 'text': 'To pull VAT out of a price that already includes it, switch to "Remove VAT from a gross price".'}, {'\\u0040type': 'HowToStep', 'text': 'To find the rate from two prices, switch to "Find the VAT rate" and enter the net and gross prices.'}]}]"""
block = block.replace(test_anchor, test_anchor + SCHEMA)
lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written (share link + rates table + schema)')

# --- (6b) ALLOW_FIELD_WRITE entries for the 4 fields (after time) ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor2 = "                     ('time-calculator.html', 'start'), ('time-calculator.html', 'op'), ('time-calculator.html', 'hours'), ('time-calculator.html', 'minutes'), ('time-calculator.html', 'seconds'),\n"
assert gsrc.count(anchor2) == 1
gsrc = gsrc.replace(anchor2, anchor2 +
    "                     ('vat-calculator.html', 'mode'), ('vat-calculator.html', 'price'), ('vat-calculator.html', 'vatRate'), ('vat-calculator.html', 'grossPrice'),\n")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added (4 fields)')

# --- (8) FAQs 6 -> 9: keep the 4 distinct ones, delete the 2 near-duplicates, add 5 ---
kf = 'keyword-data/phase2-batch4.json'
kd = json.load(open(kf))
e = kd['vat-calculator']
assert len(e['faq']) == 6
keep = e['faq'][:4]
e['faq'] = keep + [
    {'q': 'What is the VAT fraction?',
     'a': 'The VAT fraction is the share of a VAT-inclusive price that is VAT. At 20% it is 1/6 — a £120 price that includes 20% VAT holds £20 of VAT. At 5% it is 1/21 — a £105 price holds £5 of VAT.'},
    {'q': 'How do I find the VAT rate from two prices?',
     'a': 'Subtract the net price from the gross price, divide by the net price, and multiply by 100. A $100 net price and a $120 gross price give a 20% rate. Use the "Find the VAT rate" mode above and enter both prices.'},
    {'q': 'What is the VAT rate in Germany?',
     'a': 'Germany\u2019s standard VAT rate is 19%, with a reduced rate of 7% that applies to food, books, and — from 1 January 2026 — restaurant meals. Drinks in restaurants stay at 19%.'},
    {'q': 'Does the US have VAT?',
     'a': 'No — the US is the only developed country that does not use VAT. It has sales tax instead, charged once at the final sale. Five US states have no state sales tax at all: Alaska, Delaware, Montana, New Hampshire, and Oregon.'},
    {'q': 'What is the UK VAT registration threshold?',
     'a': 'A business must register for VAT above £90,000 of taxable turnover and can deregister below £88,000. The Autumn Budget 2026 made no change to the rates or the threshold.'},
]
assert len(e['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs 6 -> 9 (2 near-duplicates deleted, 5 added)')

# --- (9) pillar-sources.json methodology override ---
psf = 'pillar-sources.json'
ps = json.load(open(psf))
assert 'vat-calculator' not in ps['overrides']
ps['overrides']['vat-calculator'] = ("Methodology: add VAT — VAT = net \u00d7 rate, gross = net \u00d7 (1 + rate); "
    "remove VAT — net = gross \u00f7 (1 + rate), VAT = gross \u2212 net; find the rate — rate = (gross \u2212 net) \u00f7 net "
    "\u00d7 100; the VAT inside a gross price is 1/6 of it at 20% and 1/21 at 5%; rates checked against GOV.UK and "
    "eurofiscalis.com, Nov 2026; no rate is assumed — enter the rate that applies to your sale. "
    "Maintained by Jacob Levy.")
json.dump(ps, open(psf, 'w'), indent=2, ensure_ascii=True)
print('pillar-sources override added')
