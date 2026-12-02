SPEC = {
 'slug': 'number-sequence-calculator',
 'title': 'Number Sequence Calculator',
 'desc': 'Find the nth term and the sum of the first n terms of an arithmetic or geometric sequence.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find any term and the running total of arithmetic or geometric sequences.',
 'fields': [
   {'id': 'type', 'label': 'Sequence Type', 'type': 'select', 'value': 'arithmetic', 'options': [['arithmetic', 'Arithmetic'], ['geometric', 'Geometric']]},
   {'id': 'firstTerm', 'label': 'First Term', 'value': '2'},
   {'id': 'diffRatio', 'label': 'Difference / Ratio', 'value': '3'},
   {'id': 'termNumber', 'label': 'Term Number (n)', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  var a = inp.firstTerm, d = inp.diffRatio, n = inp.termNumber, nth, sum;
  if(inp.type === 'geometric'){
    nth = a * Math.pow(d, n - 1);
    sum = d === 1 ? a * n : a * (Math.pow(d, n) - 1) / (d - 1);
  } else {
    nth = a + (n - 1) * d;
    sum = (n / 2) * (2 * a + (n - 1) * d);
  }
  return [['Nth Term', num(nth, 2)],
          ['Sum of First n Terms', num(sum, 2)]];
}''',
 'how': '''<p>An arithmetic sequence adds the same difference each step, and a geometric sequence multiplies by the same ratio each step. For an arithmetic sequence, the nth term is a + (n − 1) × d, where a is the first term and d is the difference, and the sum of the first n terms is (n / 2) × (2a + (n − 1)d). For a geometric sequence, the nth term is a × r^(n − 1) and the sum is a × (r^n − 1) / (r − 1).</p>
<p>For example, the arithmetic sequence starting at 2 with a difference of 3 runs 2, 5, 8, 11, 14, so the 5th term is 14 and the sum of the first 5 terms is 40. The geometric sequence starting at 3 with a ratio of 2 runs 3, 6, 12, 24, so the 4th term is 24 and the sum of the first 4 terms is 45.</p>
<p>Arithmetic sequences model steady change, like saving the same amount every month, while geometric sequences model growth by a percentage, like money compounding or a population doubling. If the terms grow by a fixed amount, pick arithmetic; if each term is a fixed multiple of the last, pick geometric.</p>''',
 'test': [
   {'inp': {'type': 'arithmetic', 'firstTerm': 2, 'diffRatio': 3, 'termNumber': 5},
    'expect': [['Nth Term', '14.00'], ['Sum of First n Terms', '40.00']]},
   {'inp': {'type': 'geometric', 'firstTerm': 3, 'diffRatio': 2, 'termNumber': 4},
    'expect': [['Nth Term', '24.00'], ['Sum of First n Terms', '45.00']]},
   {'inp': {'type': 'arithmetic', 'firstTerm': 10, 'diffRatio': -2, 'termNumber': 6},
    'expect': [['Nth Term', '0.00'], ['Sum of First n Terms', '30.00']]},
 ],
}

CATKEY = 'ecommerce'
