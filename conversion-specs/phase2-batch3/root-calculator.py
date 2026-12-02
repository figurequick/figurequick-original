SPEC = {
 'slug': 'root-calculator',
 'title': 'Root Calculator',
 'seo_title': 'Root Calculator — Square & Cube Roots',
 'desc': 'Find the nth root of any number: square root, cube root, fourth root, and beyond.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the square root, cube root, or any nth root.',
 'fields': [
   {'id': 'number', 'label': 'Number', 'value': '27'},
   {'id': 'degree', 'label': 'Root degree (n)', 'value': '3'},
 ],
 'js': r'''function calc(inp){
  var x = Number(inp.number), n = Number(inp.degree);
  if(isNaN(x) || isNaN(n) || n < 2 || Math.floor(n) !== n){ return [['Result', 'Enter a valid number and a whole root degree of 2 or more']]; }
  if(x < 0 && n % 2 === 0){ return [['Result', 'An even root of a negative number is not a real number']]; }
  var r = x < 0 ? -Math.pow(-x, 1 / n) : Math.pow(x, 1 / n);
  return [['Root', num(r, 4)]];
}''',
 'how': '''<p>The nth root of a number is the value that, multiplied by itself n times, gives back the original number. The square root is the 2nd root, the cube root is the 3rd root, and the pattern continues for any degree. The calculation is a fractional power: the nth root of x is x raised to 1/n.</p>
<p>Roots of perfect powers come out exact — the cube root of 27 is 3, because 3 x 3 x 3 = 27. Most roots are not exact, so the calculator shows four decimal places; the square root of 2, for example, is about 1.4142. A negative number has an odd root (the cube root of -8 is -2) but no real even root, since no real number squared gives a negative result.</p>
<p>A practical use is sizing square and cubic things from their area or volume. If a square room covers 144 square feet, its side is the square root of 144, or 12 feet — no measuring tape needed if you already know the area.</p>
<p>Example: The cube root of 27 is 3.0000.</p>''',
 'test': [
   {'inp': {'number': 27, 'degree': 3},
    'expect': [['Root', '3.0000']]},
   {'inp': {'number': 16, 'degree': 4},
    'expect': [['Root', '2.0000']]},
   {'inp': {'number': 2, 'degree': 2},
    'expect': [['Root', '1.4142']]},
 ],
}

CATKEY = 'ecommerce'
