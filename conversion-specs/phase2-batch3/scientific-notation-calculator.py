SPEC = {
 'slug': 'scientific-notation-calculator',
 'title': 'Scientific Notation Calculator',
 'desc': 'Convert any number to scientific notation: a mantissa times 10 to a power.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Write any number as a mantissa times a power of 10.',
 'fields': [
   {'id': 'number', 'label': 'Number', 'value': '12345'},
 ],
 'js': r'''function calc(inp){
  var x = Number(inp.number);
  if(isNaN(x)){ return [['Result', 'Enter a valid number']]; }
  if(x === 0){ return [['Scientific notation', '0 \u00d7 10^0'], ['Mantissa', '0'], ['Exponent', '0']]; }
  var e = Math.floor(Math.log10(Math.abs(x)));
  var m = x / Math.pow(10, e);
  var ms = num(m, 4).replace(/0+$/, '').replace(/\.$/, '');
  return [['Scientific notation', ms + ' \u00d7 10^' + e], ['Mantissa', ms], ['Exponent', num0(e)]];
}''',
 'how': '''<p>Scientific notation writes a number as a mantissa times 10 raised to a power, like 1.2345 x 10^4 for 12,345. The mantissa is a number between 1 and 10, and the exponent counts how many places the decimal point moved: positive when the number is large, negative when it is small, as in 5 x 10^-3 for 0.005.</p>
<p>To convert by hand, move the decimal point until one non-zero digit is left before it, then count the moves. Moving the point left gives a positive exponent; moving it right gives a negative one. The exponent tells you the size of the number at a glance, which is the whole point of the notation.</p>
<p>A practical use is comparing very large or very small numbers without counting zeros. The distance to the sun, about 1.496 x 10^8 kilometers, and the mass of an electron, about 9.11 x 10^-31 kilograms, are both readable at a glance in scientific notation and hopeless as plain strings of digits.</p>
<p>Example: 12,345 in scientific notation is 1.2345 × 10^4, with a mantissa of 1.2345 and an exponent of 4.</p>''',
 'test': [
   {'inp': {'number': 12345},
    'expect': [['Scientific notation', '1.2345 \u00d7 10^4'], ['Mantissa', '1.2345'], ['Exponent', '4']]},
   {'inp': {'number': 0.005},
    'expect': [['Scientific notation', '5 \u00d7 10^-3'], ['Mantissa', '5'], ['Exponent', '-3']]},
   {'inp': {'number': 250},
    'expect': [['Scientific notation', '2.5 \u00d7 10^2'], ['Mantissa', '2.5'], ['Exponent', '2']]},
 ],
}

CATKEY = 'ecommerce'
