SPEC = {
 'slug': 'matrix-calculator',
 'title': 'Matrix Calculator',
 'desc': 'Find the determinant and trace of a 2 by 2 matrix from its four entries.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Get the determinant and trace of a 2 by 2 matrix.',
 'fields': [
   {'id': 'a', 'label': 'a (top left)', 'value': '3'},
   {'id': 'b', 'label': 'b (top right)', 'value': '2'},
   {'id': 'c', 'label': 'c (bottom left)', 'value': '1'},
   {'id': 'd', 'label': 'd (bottom right)', 'value': '4'},
 ],
 'js': r'''function calc(inp){
  var det = inp.a * inp.d - inp.b * inp.c;
  var trace = inp.a + inp.d;
  return [['Determinant', num(det, 2)],
          ['Trace', num(trace, 2)]];
}''',
 'how': '''<p>A 2 by 2 matrix is a square of four numbers, with a and b on the top row and c and d on the bottom row. Its determinant is a × d − b × c, and its trace is a + d, the sum of the numbers on the main diagonal from the top left to the bottom right.</p>
<p>For the matrix with rows 3, 2 and 1, 4, the determinant is 3 × 4 − 2 × 1 = 10, and the trace is 3 + 4 = 7. A determinant of zero means the matrix cannot be inverted, while a non-zero determinant means it can.</p>
<p>The determinant also measures how the matrix scales area: a matrix with determinant 10 stretches any shape it transforms to ten times its area, and a negative determinant flips the shape as well as scaling it. The trace shows up in the matrix's eigenvalues, which describe its stretching directions.</p>
<p>Example: For the matrix with rows 1, 2 and 3, 4, the determinant is 1 × 4 − 2 × 3 = -2.00 and the trace is 1 + 4 = 5.00.</p>''',
 'test': [
   {'inp': {'a': 3, 'b': 2, 'c': 1, 'd': 4},
    'expect': [['Determinant', '10.00'], ['Trace', '7.00']]},
   {'inp': {'a': 1, 'b': 2, 'c': 3, 'd': 4},
    'expect': [['Determinant', '-2.00'], ['Trace', '5.00']]},
 ],
}

CATKEY = 'ecommerce'
