SPEC = {
 'slug': 'pythagorean-theorem-calculator',
 'title': 'Pythagorean Theorem Calculator',
 'desc': 'Solve for the missing side of a right triangle with the Pythagorean theorem: a squared plus b squared equals c squared.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the missing side of a right triangle.',
 'fields': [
   {'id': 'solve', 'label': 'Side to solve', 'type': 'select', 'value': 'c', 'options': [['c', 'Hypotenuse (c)'], ['a', 'Side a'], ['b', 'Side b']]},
   {'id': 'a', 'label': 'Side a', 'value': '3'},
   {'id': 'b', 'label': 'Side b', 'value': '4'},
   {'id': 'c', 'label': 'Hypotenuse (c)', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  var a = Number(inp.a), b = Number(inp.b), c = Number(inp.c), x = 0;
  if(inp.solve === 'c'){
    if(a <= 0 || b <= 0){ return [['Result', 'Enter positive lengths for sides a and b']]; }
    x = Math.sqrt(a * a + b * b);
  } else if(inp.solve === 'a'){
    if(c <= b || b <= 0 || c <= 0){ return [['Result', 'The hypotenuse must be longer than side b']]; }
    x = Math.sqrt(c * c - b * b);
  } else {
    if(c <= a || a <= 0 || c <= 0){ return [['Result', 'The hypotenuse must be longer than side a']]; }
    x = Math.sqrt(c * c - a * a);
  }
  return [['Missing side', num(x, 2)]];
}''',
 'how': '''<p>In a right triangle, the square of the hypotenuse equals the sum of the squares of the other two sides: a&sup2; + b&sup2; = c&sup2;. The hypotenuse, c, is the side opposite the right angle and is always the longest side. Pick which side is unknown, enter the two sides you know, and the calculator rearranges the formula to solve for it.</p>
<p>To find the hypotenuse, add the squares of the two legs and take the square root. To find a leg, subtract the square of the known leg from the square of the hypotenuse and take the square root. A classic check is the 3-4-5 triangle: 3&sup2; + 4&sup2; = 9 + 16 = 25, and the square root of 25 is 5.</p>
<p>A practical use is checking whether a corner is square. Builders measure 3 feet along one wall and 4 feet along the other, then check that the diagonal is exactly 5 feet — if it is, the corner is a true right angle.</p>
<p>Example: A right triangle with sides of 3 and 4 has a hypotenuse of 5.00.</p>''',
 'test': [
   {'inp': {'solve': 'c', 'a': 3, 'b': 4, 'c': 5},
    'expect': [['Missing side', '5.00']]},
   {'inp': {'solve': 'a', 'a': 3, 'b': 4, 'c': 5},
    'expect': [['Missing side', '3.00']]},
   {'inp': {'solve': 'b', 'a': 5, 'b': 4, 'c': 13},
    'expect': [['Missing side', '12.00']]},
 ],
}

CATKEY = 'ecommerce'
