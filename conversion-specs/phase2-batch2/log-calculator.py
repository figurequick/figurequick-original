SPEC = {
 'slug': 'log-calculator',
 'title': 'Log Calculator',
 'seo_title': 'Log Calculator — Logarithm Solver',
 'desc': 'Find the logarithm of any number to any base, with base 10 as the default.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the log of any number to any base you choose.',
 'fields': [
   {'id': 'number', 'label': 'Number', 'value': '100'},
   {'id': 'base', 'label': 'Base', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var result = Math.log(inp.number) / Math.log(inp.base);
  return [['Logarithm', num(result, 4)]];
}''',
 'how': '''<p>A logarithm asks what power the base must be raised to in order to get the number. The log of 100 base 10 is 2, because 10 raised to the 2nd power is 100. The log of 8 base 2 is 3, because 2 raised to the 3rd power is 8. The calculator uses the change-of-base rule, log base b of x = ln(x) / ln(b), so any base works.</p>
<p>The most common bases are 10, the common log used in science and engineering scales like pH and decibels; e, about 2.718, the natural log used in growth and decay; and 2, used in computing. Enter 10, 2.718, or 2 as the base to get any of those, or any other base you need.</p>
<p>Logs turn multiplication into addition, which is why they compress huge ranges into small numbers. A pH of 6 is ten times as acidic as a pH of 7, and a sound 10 decibels louder carries ten times the intensity — each step of 1 on a base-10 log scale is a factor of 10.</p>
<p>Example: The log of 1,000 base 10 is 3.0000, because 10 raised to the 3rd power is 1,000.</p>''',
 'test': [
   {'inp': {'number': 100, 'base': 10},
    'expect': [['Logarithm', '2.0000']]},
   {'inp': {'number': 8, 'base': 2},
    'expect': [['Logarithm', '3.0000']]},
   {'inp': {'number': 1000, 'base': 10},
    'expect': [['Logarithm', '3.0000']]},
 ],
}

CATKEY = 'ecommerce'
