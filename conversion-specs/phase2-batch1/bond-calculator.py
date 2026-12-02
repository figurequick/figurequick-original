SPEC = {
 'slug': 'bond-calculator',
 'title': 'Bond Calculator',
 'seo_title': 'Bond Calculator — Price, Yield & Coupon',
 'desc': 'Price a bond from its face value, coupon rate, years to maturity, and yield to maturity, and see the annual coupon payment and current yield.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Price a bond from its face value, coupon rate, years to maturity, and yield to maturity.',
 'fields': [
   {'id': 'faceValue', 'label': 'Face Value ($)', 'value': '1000'},
   {'id': 'couponRate', 'label': 'Coupon Rate (%)', 'value': '5'},
   {'id': 'years', 'label': 'Years to Maturity (yrs)', 'value': '10'},
   {'id': 'yieldRate', 'label': 'Yield to Maturity (%)', 'value': '6'},
 ],
 'js': r'''
function calc(inp){
  var f = inp.faceValue, c = inp.couponRate/100, n = inp.years, y = inp.yieldRate/100;
  var coupon = f*c;
  var price = 0;
  if (y>0) { price = coupon*((1-Math.pow(1+y, -n))/y) + f*Math.pow(1+y, -n); }
  else { price = coupon*n + f; }
  var cy = price>0 ? coupon/price*100 : 0;
  return [['Bond Price', money(price)],
          ['Annual Coupon Payment', money(coupon)],
          ['Current Yield', pct(cy)],
          ['Total Coupon Payments', money(coupon*n)]];
}
''',
 'how': '''<p>A bond is worth the present value of everything it will still pay you: the coupon payments each year plus the face value returned at maturity. The price is Price = Coupon × [(1 − (1 + y)^−n) / y] + Face Value × (1 + y)^−n, where y is the yield to maturity and n is the years left. Each future payment is discounted at the yield, so payments far in the future count for less than near ones.</p>
<p>When the yield is higher than the coupon rate, the bond sells below face value — a discount — because buyers demand a better return than the coupon alone provides. When the yield is lower than the coupon rate, the bond sells above face value, at a premium. When the two rates match, the price equals the face value.</p>
<p>The current yield is the annual coupon divided by the price you actually pay, so it moves in the opposite direction from the price: a cheaper bond pays a higher current yield on the same coupon. The total coupon payments line adds up every coupon over the remaining life of the bond, before discounting.</p>
<p>Example: A $1,000 bond paying a 5% coupon ($50.00 a year) with 10 years left is worth $926.40 when the yield to maturity is 6%, giving a current yield of 5.40%.</p>''',
 'test': [
   {'inp': {'faceValue': 1000, 'couponRate': 5, 'years': 10, 'yieldRate': 6},
    'expect': [['Bond Price', '$926.40'], ['Annual Coupon Payment', '$50.00'],
               ['Current Yield', '5.40%'], ['Total Coupon Payments', '$500.00']]},
   {'inp': {'faceValue': 1000, 'couponRate': 4, 'years': 5, 'yieldRate': 3},
    'expect': [['Bond Price', '$1,045.80'], ['Annual Coupon Payment', '$40.00'],
               ['Current Yield', '3.82%'], ['Total Coupon Payments', '$200.00']]},
 ],
}

CATKEY = 'investing'
