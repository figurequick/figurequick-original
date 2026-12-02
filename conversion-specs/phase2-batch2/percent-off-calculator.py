SPEC = {
 'slug': 'percent-off-calculator',
 'title': 'Percent Off Calculator',
 'desc': 'Work out the discount amount and the sale price from an original price and a percent off.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the discount and the sale price for any percent off.',
 'fields': [
   {'id': 'price', 'label': 'Original Price ($)', 'value': '100'},
   {'id': 'percentOff', 'label': 'Percent Off (%)', 'value': '20'},
 ],
 'js': r'''function calc(inp){
  var discount = inp.price * inp.percentOff / 100;
  var sale = inp.price - discount;
  return [['Discount Amount', money(discount)],
          ['Sale Price', money(sale)]];
}''',
 'how': '''<p>Percent off tells you how much of the original price is taken away. The discount amount is the original price times the percent off divided by 100, and the sale price is the original price minus that discount. For a $100 item at 20% off, the discount is $20 and the sale price is $80.</p>
<p>The same result comes from multiplying the price by what remains: 100% minus the percent off. At 20% off, you pay 80% of the price, so $100 × 0.80 = $80. Both routes agree, and the second is a quick mental check while shopping.</p>
<p>Watch out for stacked discounts, because they do not add up the way they look. A 20% discount followed by another 10% off applies the second discount to the already-reduced price, so the total saving is 28%, not 30% — work each discount out in turn rather than adding the percentages.</p>
<p>Example: A $250 item at 10% off has a discount of $25.00 and a sale price of $225.00.</p>''',
 'test': [
   {'inp': {'price': 100, 'percentOff': 20},
    'expect': [['Discount Amount', '$20.00'], ['Sale Price', '$80.00']]},
   {'inp': {'price': 49.99, 'percentOff': 25},
    'expect': [['Discount Amount', '$12.50'], ['Sale Price', '$37.49']]},
   {'inp': {'price': 250, 'percentOff': 10},
    'expect': [['Discount Amount', '$25.00'], ['Sale Price', '$225.00']]},
 ],
}

CATKEY = 'ecommerce'
