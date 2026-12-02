SPEC = {
 'slug': 'ratio-calculator',
 'title': 'Ratio Calculator',
 'desc': 'Simplify a ratio to lowest terms and scale it up or down by any factor.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Simplify a ratio and scale it to any size.',
 'fields': [
   {'id': 'first', 'label': 'First number', 'value': '12'},
   {'id': 'second', 'label': 'Second number', 'value': '18'},
   {'id': 'scale', 'label': 'Scale factor', 'value': '1'},
 ],
 'js': r'''function calc(inp){
  var a = Number(inp.first), b = Number(inp.second), s = Number(inp.scale);
  if(isNaN(a) || isNaN(b) || isNaN(s) || a <= 0 || b <= 0 || s <= 0){ return [['Result', 'Enter positive numbers']]; }
  function gcd(x, y){ while(y !== 0){ var t = y; y = x % y; x = t; } return x; }
  var g = gcd(a, b);
  var simp = num0(a / g) + ' : ' + num0(b / g);
  var scaled = num0(a * s) + ' : ' + num0(b * s);
  return [['Simplified ratio', simp], ['Scaled ratio', scaled]];
}''',
 'how': '''<p>A ratio compares two quantities, written as a : b. To simplify it, divide both numbers by their greatest common divisor, the largest whole number that divides both evenly. For 12 : 18, the greatest common divisor is 6, so dividing both sides by 6 gives 2 : 3 — the same comparison in its simplest form.</p>
<p>Scaling a ratio means multiplying both sides by the same factor, which keeps the comparison unchanged while changing the amounts. A 2 : 3 mix scaled by 5 becomes 10 : 15. This is how recipes, paint mixes, and concrete batches are sized up or down without changing the proportions.</p>
<p>A practical use is mixing by ratio instead of by fixed amounts. If a fertilizer calls for a 1 : 4 ratio of concentrate to water, any amount works as long as the water is four times the concentrate — one cup to four cups, or one gallon to four gallons.</p>
<p>Example: The ratio 12 : 18 simplifies to 2 : 3.</p>''',
 'test': [
   {'inp': {'first': 12, 'second': 18, 'scale': 1},
    'expect': [['Simplified ratio', '2 : 3'], ['Scaled ratio', '12 : 18']]},
   {'inp': {'first': 8, 'second': 12, 'scale': 3},
    'expect': [['Simplified ratio', '2 : 3'], ['Scaled ratio', '24 : 36']]},
   {'inp': {'first': 5, 'second': 7, 'scale': 2},
    'expect': [['Simplified ratio', '5 : 7'], ['Scaled ratio', '10 : 14']]},
 ],
}

CATKEY = 'ecommerce'
