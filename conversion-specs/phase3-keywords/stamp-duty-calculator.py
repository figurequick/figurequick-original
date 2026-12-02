SPEC = {
 'slug': 'stamp-duty-calculator', 'title': 'Stamp Duty Calculator',
 'seo_title': 'Stamp Duty Calculator (SDLT) (2026)',
 'desc': 'Free stamp duty calculator (SDLT): work out the Stamp Duty Land Tax on a home in England or Northern Ireland, with first-time buyer relief and the additional property surcharge.',
 'catname': 'Real Estate & Mortgages Calculators', 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'Work out SDLT on a home purchase, with reliefs and surcharges.',
 'fields': [{'id': 'price', 'label': 'Property Price (£)', 'value': '300000'}, {'id': 'buyer', 'label': 'Buyer Type', 'type': 'select', 'value': 'standard', 'options': [['standard', 'Standard purchase (moving home)'], ['first-time', 'First-time buyer'], ['additional', 'Additional property / buy-to-let']]}],
 'js': r'''
function gbp(v){ return '£' + Number(v).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}); }
function lbl(v){ return gbp(v).replace('.00', ''); }
function calc(inp){
  var price = parseFloat(inp.price);
  var bands;
  if (inp.buyer === 'first-time' && price <= 500000){
    bands = [[300000, 0.0], [500000, 0.05]];
  } else {
    bands = [[125000, 0.0], [250000, 0.02], [925000, 0.05], [1500000, 0.10], [Infinity, 0.12]];
  }
  var surcharge = inp.buyer === 'additional' ? 0.05 : 0;
  var tax = 0, prev = 0, rows = [];
  for (var i = 0; i < bands.length; i++){
    var top = bands[i][0], rate = bands[i][1] + surcharge;
    if (price <= prev) break;
    var portion = Math.min(price, top) - prev;
    var t = portion * rate;
    tax += t;
    var label = (top === Infinity) ? 'Over £1,500,000' : (prev === 0 ? 'Up to ' + lbl(top) : lbl(prev + 1) + ' to ' + lbl(top));
    rows.push([label, pct(rate * 100, 0), gbp(portion), gbp(t)]);
    prev = top;
  }
  var eff = price > 0 ? tax / price * 100 : 0;
  return [['Stamp Duty (SDLT)', gbp(tax)],
          ['Effective Rate', pct(eff, 2)],
          ['Band Breakdown', {table: {headers: ['Price Band', 'Rate', 'Amount in Band', 'Tax'], rows: rows}}]];
}
''',
 'how': '''<p>Stamp Duty Land Tax (SDLT) is the tax paid when buying land or a home in England or Northern Ireland. It is charged in bands, like income tax: each rate applies only to the part of the price inside that band, not to the whole price. The standard residential rates in force from 1 April 2025 are 0% up to &pound;125,000, 2% from &pound;125,001 to &pound;250,000, 5% to &pound;925,000, 10% to &pound;1.5 million, and 12% above that.</p>
<p>First-time buyers pay no SDLT on the first &pound;300,000 and 5% on the part from &pound;300,001 to &pound;500,000, but only if the whole price is &pound;500,000 or less — above that, the relief disappears entirely and the standard rates apply to the whole price. Buying an additional residential property, such as a second home or a buy-to-let, adds 5 percentage points to every standard band. SDLT does not apply in Scotland or Wales, which have their own land transaction taxes.</p>
<p>The effective rate — the tax as a share of the whole price — is always lower than the top band rate, because the lower bands are taxed at lower rates. That is why a &pound;300,000 standard purchase costs &pound;5,000 in SDLT, an effective rate of only 1.67%.</p><p>Worked example: a &pound;300,000 standard purchase falls in three bands — &pound;125,000 at 0% (&pound;0), &pound;125,000 at 2% (&pound;2,500), and &pound;50,000 at 5% (&pound;2,500) — for a total SDLT bill of <b>&pound;5,000.00</b>, an effective rate of <b>1.67%</b>.</p>''',
 'test': [{'inp': {'price': 300000, 'buyer': 'standard'}, 'expect': [['Stamp Duty (SDLT)', '£5,000.00'], ['Effective Rate', '1.67%']]}, {'inp': {'price': 450000, 'buyer': 'first-time'}, 'expect': [['Stamp Duty (SDLT)', '£7,500.00'], ['Effective Rate', '1.67%']]}, {'inp': {'price': 300000, 'buyer': 'additional'}, 'expect': [['Stamp Duty (SDLT)', '£20,000.00'], ['Effective Rate', '6.67%']]}, {'inp': {'price': 1000000, 'buyer': 'standard'}, 'expect': [['Stamp Duty (SDLT)', '£43,750.00'], ['Effective Rate', '4.38%']]}, {'inp': {'price': 300000, 'buyer': 'first-time'}, 'expect': [['Stamp Duty (SDLT)', '£0.00'], ['Effective Rate', '0.00%']]}],
}

CATKEY = 'real-estate'
