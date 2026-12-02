SPEC = {
 'slug': 'factor-calculator',
 'title': 'Factor Calculator',
 'desc': 'List every factor of a number, with the count of factors.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'List every number that divides your number evenly.',
 'fields': [
   {'id': 'number', 'label': 'Number', 'value': '12'},
 ],
 'js': r'''function calc(inp){
  var n = Math.abs(Math.round(inp.number)), out = [];
  for(var i = 1; i <= n; i++){ if(n % i === 0){ out.push(i); } }
  return [['Factors', out.join(', ')],
          ['Count', num0(out.length)]];
}''',
 'how': '''<p>A factor is a whole number that divides another number evenly, leaving no remainder. To find all the factors of 12, test each number from 1 up to 12: 1, 2, 3, 4, 6, and 12 divide it evenly, so those six are its factors. Every number has at least two factors, 1 and itself, and prime numbers have only those two.</p>
<p>Factors always come in pairs that multiply to the number. For 12, the pairs are 1 × 12, 2 × 6, and 3 × 4, so once you pass the square root of the number you have already found the rest in pairs. That pairing is why the list reads the same forwards and backwards in pairs.</p>
<p>Listing factors is the first step in simplifying fractions, finding common factors, and spotting prime numbers. If a number has a long factor list, it is composite and shares divisors with many other numbers; if it has only two factors, it is prime.</p>
<p>Example: The number 28 has the factors 1, 2, 4, 7, 14, and 28 — a count of 6.</p>''',
 'test': [
   {'inp': {'number': 12},
    'expect': [['Factors', '1, 2, 3, 4, 6, 12'], ['Count', '6']]},
   {'inp': {'number': 28},
    'expect': [['Factors', '1, 2, 4, 7, 14, 28'], ['Count', '6']]},
   {'inp': {'number': 17},
    'expect': [['Factors', '1, 17'], ['Count', '2']]},
 ],
}

CATKEY = 'ecommerce'
