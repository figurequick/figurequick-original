SPEC = {
 'slug': 'discount-calculator',
 'title': 'Discount Calculator',
 'desc': 'Work out a discount amount, the sale price, and the final price with sales tax from any original price and discount percent.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Work out a discount, the sale price, and the final price with tax.',
 'fields': [
   {'id': 'price', 'label': 'Original Price ($)', 'value': '120'},
   {'id': 'discount', 'label': 'Discount (%)', 'value': '25'},
   {'id': 'tax', 'label': 'Sales Tax (%)', 'value': '8'},
 ],
 'js': r'''function calc(inp){
  var save = inp.price*inp.discount/100;
  var sale = inp.price - save;
  var withTax = sale*(1+inp.tax/100);
  return [['You Save', money(save)],
          ['Sale Price', money(sale)],
          ['Price with Tax', money(withTax)]];
}''',
 'how': '''<p>A discount is a straight percentage of the original price: You Save = Price × Discount%. The Sale Price is the original price minus that saving. Sales tax is charged on the sale price, not the original, so Price with Tax is the sale price times one plus the tax rate.</p>
<p>That order matters — tax on the discounted price is less than tax on the original price, which is why a 25% discount on a $120 item with 8% tax costs $97.20 at checkout, not $99.60. The calculator applies the discount first, then the tax, the way a register does.</p>
<p>Use it to check a sale before you buy: a big percentage off a small price is often less saving than a smaller percentage off a big one. Comparing the You Save amounts, not just the percentages, shows which deal actually keeps more money in your pocket.</p>
<p>Example: A $59.99 item at 15% off saves $9.00, for a sale price of $50.99 — and with 6.5% sales tax the final price is $54.31.</p>''',
 'test': [
   {'inp': {'price': 120, 'discount': 25, 'tax': 8},
    'expect': [['You Save', '$30.00'], ['Sale Price', '$90.00'], ['Price with Tax', '$97.20']]},
   {'inp': {'price': 59.99, 'discount': 15, 'tax': 6.5},
    'expect': [['You Save', '$9.00'], ['Sale Price', '$50.99'], ['Price with Tax', '$54.31']]},
 ],
}

CATKEY = 'real-estate'
