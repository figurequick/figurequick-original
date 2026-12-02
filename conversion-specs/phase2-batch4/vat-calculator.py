SPEC = {
 'slug': 'vat-calculator',
 'title': 'VAT Calculator',
 'seo_title': 'VAT Calculator — Value Added Tax',
 'desc': 'Work out the VAT on a price, or pull the VAT out of a price that already includes it, at the rate you enter.',
 'catname': 'Tax & S-Corp Strategy Calculators',
 'catpage': 'tax-calculators.html',
 'niche': 'Tax & S-Corp Strategy',
 'blurb': 'Work out the VAT on a price, or pull it out of a VAT-inclusive price.',
 'fields': [
   {'id': 'price', 'label': 'Price ($)', 'value': '100'},
   {'id': 'vatRate', 'label': 'VAT Rate (%)', 'value': '20'},
   {'id': 'includesVat', 'label': 'Price includes VAT?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
 ],
 'js': r'''function calc(inp){
  var P = Number(inp.price), R = Number(inp.vatRate);
  if (inp.includesVat === 'yes') {
    var net = P / (1 + R / 100);
    var vatIn = P - net;
    return [['VAT Amount', money(vatIn)], ['Net Price', money(net)]];
  }
  var vat = P * (R / 100);
  var gross = P + vat;
  return [['VAT Amount', money(vat)], ['Gross Price', money(gross)]];
}''',
 'how': '''<p>When the price does not include VAT, the VAT amount is the net price multiplied by the VAT rate, divided by 100, and the gross price is the net price plus that VAT. A $100 price at a 20% rate carries $20 of VAT, so the gross price is $120.</p>
<p>When the price already includes VAT, the calculation runs in reverse: divide the gross price by one plus the rate as a decimal to get the net price, then subtract the net price from the gross price to get the VAT inside it. A $120 price that includes VAT at 20% has a net price of $100 and $20 of VAT — the VAT is not 20% of $120, because the $120 already contains the tax.</p>
<p>The VAT rate is an input you enter, because rates differ by place and by what is being sold. The default of 20% is only a starting point — enter the rate that applies to your sale. The result is an estimate for planning and quoting; it does not check whether VAT applies to a particular sale or what rate a particular item carries.</p>
<p>Example: A $250 price that excludes VAT at a 20% rate entered carries $50.00 of VAT, for a gross price of $300.00.</p>''',
 'test': [
   {'inp': {'price': 100, 'vatRate': 20, 'includesVat': 'no'},
    'expect': [['VAT Amount', '$20.00'], ['Gross Price', '$120.00']]},
   {'inp': {'price': 250, 'vatRate': 20, 'includesVat': 'no'},
    'expect': [['VAT Amount', '$50.00'], ['Gross Price', '$300.00']]},
   {'inp': {'price': 120, 'vatRate': 20, 'includesVat': 'yes'},
    'expect': [['VAT Amount', '$20.00'], ['Net Price', '$100.00']]},
   {'inp': {'price': 100, 'vatRate': 10, 'includesVat': 'yes'},
    'expect': [['VAT Amount', '$9.09'], ['Net Price', '$90.91']]},
 ],
}

CATKEY = 'tax'
