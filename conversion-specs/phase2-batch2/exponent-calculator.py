SPEC = {
 'slug': 'exponent-calculator',
 'title': 'Exponent Calculator',
 'desc': 'Raise a base to any exponent, including negative exponents, and see the result.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Raise any base to any power, negative exponents included.',
 'fields': [
   {'id': 'base', 'label': 'Base', 'value': '2'},
   {'id': 'exponent', 'label': 'Exponent', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var result = Math.pow(inp.base, inp.exponent);
  return [['Result', num(result, 2)]];
}''',
 'how': '''<p>An exponent says how many times to multiply the base by itself. So 2 raised to the 10th power means 2 multiplied by itself 10 times, which is 1,024. The calculator works out base raised to the exponent directly, for whole-number, decimal, and negative exponents alike.</p>
<p>A negative exponent flips the result into a fraction: a number raised to −2 is 1 divided by that number squared, so 5 to the power of −2 is 1/25, or 0.04. An exponent of 0 always gives 1 for any non-zero base, and an exponent of 1 leaves the base unchanged.</p>
<p>Exponents show up wherever things grow or shrink by a fixed factor — compound interest, population growth, and radioactive decay all use them. When a result gets very large, check whether the answer makes sense in context: each extra step of the exponent multiplies the total again, so powers grow fast.</p>
<p>Example: 3 raised to the 3rd power is 27.00, because 3 × 3 × 3 = 27.</p>''',
 'test': [
   {'inp': {'base': 2, 'exponent': 10},
    'expect': [['Result', '1,024.00']]},
   {'inp': {'base': 5, 'exponent': -2},
    'expect': [['Result', '0.04']]},
   {'inp': {'base': 3, 'exponent': 3},
    'expect': [['Result', '27.00']]},
 ],
}

CATKEY = 'ecommerce'
