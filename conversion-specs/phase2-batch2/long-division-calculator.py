SPEC = {
 'slug': 'long-division-calculator',
 'title': 'Long Division Calculator',
 'desc': 'Divide two numbers and see the whole-number quotient, the remainder, and the decimal result.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Divide and see the quotient, remainder, and decimal answer.',
 'fields': [
   {'id': 'dividend', 'label': 'Dividend', 'value': '100'},
   {'id': 'divisor', 'label': 'Divisor', 'value': '7'},
 ],
 'js': r'''function calc(inp){
  var q = Math.floor(inp.dividend / inp.divisor);
  var r = inp.dividend % inp.divisor;
  return [['Quotient', num0(q)],
          ['Remainder', num0(r)],
          ['Decimal Result', num(inp.dividend / inp.divisor, 2)]];
}''',
 'how': '''<p>Long division splits a dividend by a divisor into a whole-number quotient and a remainder. The quotient is how many whole times the divisor fits, and the remainder is what is left over. For 100 divided by 7, the quotient is 14 and the remainder is 2, because 14 × 7 = 98 and 100 − 98 = 2.</p>
<p>The decimal result is the quotient plus the remainder divided by the divisor: 14 + 2/7, which is about 14.29. That is the exact value of the division, while the quotient and remainder show the whole-number split.</p>
<p>Quotients and remainders are what you need when splitting things into whole groups — 100 items packed 7 to a box fills 14 boxes with 2 left over. The decimal result is what you need for money or measurements, where a fractional share is fine.</p>
<p>Example: Dividing 50 by 8 gives a quotient of 6 with a remainder of 2, and a decimal result of 6.25.</p>''',
 'test': [
   {'inp': {'dividend': 100, 'divisor': 7},
    'expect': [['Quotient', '14'], ['Remainder', '2'], ['Decimal Result', '14.29']]},
   {'inp': {'dividend': 50, 'divisor': 8},
    'expect': [['Quotient', '6'], ['Remainder', '2'], ['Decimal Result', '6.25']]},
   {'inp': {'dividend': 144, 'divisor': 12},
    'expect': [['Quotient', '12'], ['Remainder', '0'], ['Decimal Result', '12.00']]},
 ],
}

CATKEY = 'ecommerce'
