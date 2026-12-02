"""P0 edit for the VAT Calculator REWORK (audit 2026-11-22).
Rework of an EXISTING page — no catalog.json, sitemap, or count
changes. Changes: includesVat select REPLACED by a 3-mode select
(Add VAT / Remove VAT / Find the rate) + grossPrice field added;
js rewritten (4 output rows per mode: the typed price, the VAT
amount, the other price, VAT as share of gross); guide rewritten
with H2s; title/desc/meta/intro/variants reworked; wl_line added
(the page has none); NEXT_STEPS added (the page has none); 7 new
test cases replacing the old 4.
NOTE: unlike the date/age/time specs, the VAT spec's js and how
blocks are SINGLE-LINE r-strings — the js closes with }''' and the
how closes with </p>''' on the same line, so the end-finder is the
first ''' after the opening marker (no \n before it).
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'vat-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'VAT Calculator' in block and 'Value Added Tax' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- title / desc / wl_line (seo_title stays "VAT Calculator — Value Added Tax") ---
rep(" 'slug': 'vat-calculator',\n 'title': 'VAT Calculator',\n 'seo_title': 'VAT Calculator — Value Added Tax',\n 'desc': 'Work out the VAT on a price, or pull the VAT out of a price that already includes it, at the rate you enter.',",
    " 'slug': 'vat-calculator',\n 'title': 'VAT Calculator 2026',\n 'seo_title': 'VAT Calculator — Value Added Tax',\n 'desc': 'Work out the VAT on a price, pull the VAT out of a price that already includes it, or find the VAT rate — at the rate you enter, with the net, VAT and gross shown.',\n 'wl_line': 'Accounting blogs, invoicing tools, and e-commerce sites embed this VAT calculator on their own site, under their own brand.',")

# --- fields: replace the includesVat select with a mode select + add grossPrice ---
rep(" 'fields': [\n   {'id': 'price', 'label': 'Price ($)', 'value': '100'},\n   {'id': 'vatRate', 'label': 'VAT Rate (%)', 'value': '20'},\n   {'id': 'includesVat', 'label': 'Price includes VAT?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},\n ],",
    " 'fields': [\n   {'id': 'mode', 'label': 'What do you want to work out?', 'type': 'select', 'value': 'add',\n    'options': [['add', 'Add VAT to a net price'], ['remove', 'Remove VAT from a gross price'], ['find', 'Find the VAT rate']]},\n   {'id': 'price', 'label': 'Price ($)', 'value': '100'},\n   {'id': 'vatRate', 'label': 'VAT Rate (%)', 'value': '20'},\n   {'id': 'grossPrice', 'label': 'Gross price ($)', 'value': '120'},\n ],")

# --- js: replace the whole single-line calc ---
ji = block.find(" 'js': r'''")
assert ji != -1
je = block.find("'''", ji + len(" 'js': r'''"))
assert je != -1
NEW_JS = r""" 'js': r'''
function calc(inp){
  var P = Number(inp.price), R = Number(inp.vatRate), G = Number(inp.grossPrice);
  if (inp.mode === 'find') {
    var vatF = G - P;
    return [['Net Price', money(P)], ['Gross Price', money(G)], ['VAT Amount', money(vatF)], ['VAT Rate', num(vatF / P * 100, 2) + '%']];
  }
  if (inp.mode === 'remove') {
    var net = P / (1 + R / 100);
    var vatIn = P - net;
    return [['Gross Price', money(P)], ['VAT Amount', money(vatIn)], ['Net Price', money(net)], ['VAT as share of gross', num(vatIn / P * 100, 2) + '%']];
  }
  var vat = P * (R / 100);
  var gross = P + vat;
  return [['Net Price', money(P)], ['VAT Amount', money(vat)], ['Gross Price', money(gross)], ['VAT as share of gross', num(vat / gross * 100, 2) + '%']];
}
"""
block = block[:ji] + NEW_JS + block[je:]

# --- guide: replace the whole how with the H2 guide ---
hi = block.find(" 'how': '''")
assert hi != -1
he = block.find("'''", hi + len(" 'how': '''"))
assert he != -1
NEW_HOW = """ 'how': '''<h2>How to calculate VAT</h2><p>To calculate VAT on a price, multiply the net price by the VAT rate and divide by 100, then add the VAT to the net price to get the gross price. A $100 price at a 20% rate carries $20 of VAT, so the gross price is $120. A $250 price at a 20% rate carries $50 of VAT, for a gross price of $300.</p>
<h2>How to take VAT off a price</h2><p>When the price already includes VAT, the calculation runs in reverse: divide the gross price by one plus the rate as a decimal to get the net price, then subtract the net price from the gross price to get the VAT inside it. A $120 price that includes VAT at 20% has a net price of $100 and $20 of VAT. Taking 20% off a VAT-inclusive price gives the wrong answer — £120 minus 20% is £96, £4 short — because the VAT was worked out on the smaller pre-VAT figure. There is a shortcut: at 20% the VAT inside a gross price is 1/6 of it (£120 × 1/6 = £20), and at 5% it is 1/21 (£105 × 1/21 = £5).</p>
<h2>How to find the VAT rate</h2><p>A vat reverse calculator works out the rate from two prices: rate = (gross − net) ÷ net × 100. A $100 net price and a $120 gross price give a 20% rate, and a £850 net price and a £1,020 gross price give a 20% rate. Use the "Find the VAT rate" mode above and enter the net price and the gross price.</p>
<h2>VAT rates in the UK and Europe</h2><p>A vat calculator uk users rely on starts with the UK rates: the standard rate is 20%, which has applied since 4 January 2011 (before that it was 17.5% for nearly two decades); the reduced rate is 5% (home energy, children's car seats, some mobility aids and building work); the zero rate is 0% (most food, children's clothes, books and newspapers, public transport, prescription medicines). A business must register for VAT above £90,000 of taxable turnover and can deregister below £88,000; the Autumn Budget 2026 made no change to the rates or the threshold. Across Europe the standard rates run from Luxembourg 17%, the lowest in the EU, to Hungary 27%, the world's highest — with Germany 19%, France 20%, Ireland 23%, Spain 21%, Italy 22%, and the Netherlands 21%. The EU minimum standard rate is 15% and the EU average in 2026 is 21.9%.</p>
<h2>VAT vs sales tax</h2><p>VAT is charged at every stage of the supply chain, with businesses deducting the VAT they paid on purchases, which is why it is harder to evade but costlier to administer. Sales tax is charged only once, at the final sale to the consumer, and added at the till. Retail sales tax rates are typically 4–10%, against VAT at 14–25%. The US is the only developed country that does not use VAT, and five US states have no state sales tax at all: Alaska, Delaware, Montana, New Hampshire, and Oregon. To work out US sales tax, use the <a href='/sales-tax-calculator'>sales tax calculator</a>; for India's GST, use the <a href='/gst-calculator'>GST calculator</a>.</p>
<h2>Who pays VAT?</h2><p>VAT is an indirect consumption tax imposed on the value added to goods or services at each stage of the supply chain — production, wholesale, distribution, and supply. Businesses charge VAT on sales and deduct (reclaim) the VAT they paid on purchases, which is called input VAT, so only the final consumer bears the full tax. It accounts for about 20% of worldwide tax revenue and is used in more than 160 countries.</p>
<p>Example: A $250 price that excludes VAT at a 20% rate entered carries $50.00 of VAT, for a gross price of $300.00.</p><p>Sources: the VAT arithmetic is the standard add and remove formulas, checked in Python; the UK rates and threshold from GOV.UK (vat-rates) and vattools.com; the EU 2026 rates from eurofiscalis.com; the VAT-versus-sales-tax comparison from calculator.net. The worked-example arithmetic is simple counting, checked in Python.</p>"""
block = block[:hi] + NEW_HOW + block[he:]

# --- test cases: replace the old 4 with the new 7 ---
ti = block.find(" 'test': [")
assert ti != -1
te = block.find("\n ],\n})", ti)
assert te != -1
NEW_TEST = """ 'test': [
   {'inp': {'mode': 'add', 'price': 100, 'vatRate': 20, 'grossPrice': 120},
    'expect': [['Net Price', '$100.00'], ['VAT Amount', '$20.00'], ['Gross Price', '$120.00'], ['VAT as share of gross', '16.67%']]},
   {'inp': {'mode': 'add', 'price': 250, 'vatRate': 20, 'grossPrice': 120},
    'expect': [['Net Price', '$250.00'], ['VAT Amount', '$50.00'], ['Gross Price', '$300.00'], ['VAT as share of gross', '16.67%']]},
   {'inp': {'mode': 'remove', 'price': 120, 'vatRate': 20, 'grossPrice': 120},
    'expect': [['Gross Price', '$120.00'], ['VAT Amount', '$20.00'], ['Net Price', '$100.00'], ['VAT as share of gross', '16.67%']]},
   {'inp': {'mode': 'remove', 'price': 100, 'vatRate': 10, 'grossPrice': 120},
    'expect': [['Gross Price', '$100.00'], ['VAT Amount', '$9.09'], ['Net Price', '$90.91'], ['VAT as share of gross', '9.09%']]},
   {'inp': {'mode': 'find', 'price': 100, 'vatRate': 20, 'grossPrice': 120},
    'expect': [['Net Price', '$100.00'], ['Gross Price', '$120.00'], ['VAT Amount', '$20.00'], ['VAT Rate', '20.00%']]},
   {'inp': {'mode': 'find', 'price': 850, 'vatRate': 20, 'grossPrice': 1020},
    'expect': [['Net Price', '$850.00'], ['Gross Price', '$1,020.00'], ['VAT Amount', '$170.00'], ['VAT Rate', '20.00%']]},
   {'inp': {'mode': 'add', 'price': 100, 'vatRate': 5, 'grossPrice': 120},
    'expect': [['Net Price', '$100.00'], ['VAT Amount', '$5.00'], ['Gross Price', '$105.00'], ['VAT as share of gross', '4.76%']]},
 ]"""
block = block[:ti] + NEW_TEST + block[te + len("\n ],"):]
lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P0 build_catalog.py edits written')

# --- NEXT_STEPS entry (the page has none) — insert after the time entry ---
src = open(p).read()
old_ns = "    'time-calculator': ['time-duration-calculator', 'time-card-calculator', 'date-calculator', 'age-calculator'],"
assert src.count(old_ns) == 1
open(p, 'w').write(src.replace(old_ns, old_ns + "\n    'vat-calculator': ['sales-tax-calculator', 'gst-calculator', 'margin-calculator', 'income-tax-calculator'],"))
print('NEXT_STEPS entry added (after time)')

# --- keyword-data rework (phase2-batch4.json) ---
kf = 'keyword-data/phase2-batch4.json'
kd = json.load(open(kf))
e = kd['vat-calculator']
e['variants'] = ['vat calculator uk', 'calculate vat', 'how to calculate vat', 'vat reverse calculator']
e['meta'] = 'Free VAT calculator: add VAT to a net price, remove VAT from a gross price, or find the VAT rate from two prices — with the net, VAT and gross shown on every result. No sign-up.'
e['intro'] = 'Use this free VAT calculator to work out the VAT on a price at the rate you enter — add VAT to a net price, pull VAT out of a price that already includes it, or find the VAT rate from a net and a gross price.'
assert len(e['faq']) == 6
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data reworked (variants/meta/intro; FAQs stay 6 for P1)')
