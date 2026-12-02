SPEC = {
 'slug': 'quadratic-formula-calculator',
 'title': 'Quadratic Formula Calculator',
 'desc': 'Solve a quadratic equation ax squared plus bx plus c equals zero with the quadratic formula, including the discriminant.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the roots of a quadratic equation.',
 'fields': [
   {'id': 'a', 'label': 'Coefficient a', 'value': '1'},
   {'id': 'b', 'label': 'Coefficient b', 'value': '-3'},
   {'id': 'c', 'label': 'Coefficient c', 'value': '2'},
 ],
 'js': r'''function calc(inp){
  var a = Number(inp.a), b = Number(inp.b), c = Number(inp.c);
  if(isNaN(a) || isNaN(b) || isNaN(c)){ return [['Result', 'Enter valid numbers']]; }
  if(a === 0){ return [['Result', 'Coefficient a cannot be 0']]; }
  var d = b * b - 4 * a * c;
  if(d < 0){ return [['Result', 'No real roots (discriminant is negative)']]; }
  var r1 = (-b + Math.sqrt(d)) / (2 * a);
  var r2 = (-b - Math.sqrt(d)) / (2 * a);
  return [['Discriminant', num(d, 2)], ['Root 1', num(r1, 2)], ['Root 2', num(r2, 2)]];
}''',
 'how': '''<p>A quadratic equation has the form ax&sup2; + bx + c = 0, and its roots are the values of x that make it true. The quadratic formula finds them directly: x = (-b &plusmn; &radic;(b&sup2; - 4ac)) / 2a. The part under the square root, b&sup2; - 4ac, is called the discriminant, and it tells you what kind of roots to expect before you even finish the calculation.</p>
<p>If the discriminant is positive, there are two different real roots. If it is zero, there is exactly one repeated root. If it is negative, there are no real roots, because you cannot take the square root of a negative number in ordinary arithmetic — the parabola never crosses the x-axis.</p>
<p>A practical use is finding where a thrown ball hits the ground. Height over time follows a quadratic curve, so solving for the root gives the moment the height reaches zero — the time of impact.</p>
<p>Example: For the equation x² − 3x + 2 = 0, the discriminant is 1.00 and the roots are 2.00 and 1.00.</p>''',
 'test': [
   {'inp': {'a': 1, 'b': -3, 'c': 2},
    'expect': [['Discriminant', '1.00'], ['Root 1', '2.00'], ['Root 2', '1.00']]},
   {'inp': {'a': 1, 'b': 2, 'c': 1},
    'expect': [['Discriminant', '0.00'], ['Root 1', '-1.00'], ['Root 2', '-1.00']]},
   {'inp': {'a': 1, 'b': 0, 'c': 1},
    'expect': [['Result', 'No real roots (discriminant is negative)']]},
 ],
}

CATKEY = 'ecommerce'
