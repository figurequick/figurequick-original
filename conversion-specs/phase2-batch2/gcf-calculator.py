SPEC = {
 'slug': 'gcf-calculator',
 'title': 'GCF Calculator',
 'seo_title': 'GCF Calculator — Greatest Common Factor',
 'desc': 'Find the greatest common factor of two numbers using the Euclidean algorithm.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the largest number that divides both numbers evenly.',
 'fields': [
   {'id': 'num1', 'label': 'First Number', 'value': '12'},
   {'id': 'num2', 'label': 'Second Number', 'value': '18'},
 ],
 'js': r'''function calc(inp){
  var a = Math.abs(Math.round(inp.num1)), b = Math.abs(Math.round(inp.num2));
  while(b !== 0){ var t = b; b = a % b; a = t; }
  return [['GCF', num0(a)]];
}''',
 'how': '''<p>The greatest common factor (GCF) is the largest whole number that divides two numbers evenly. This calculator finds it with the Euclidean algorithm: divide the larger number by the smaller, replace the larger number with the remainder, and repeat until the remainder is zero. The last non-zero remainder is the GCF.</p>
<p>For 12 and 18, 18 divided by 12 leaves a remainder of 6, then 12 divided by 6 leaves no remainder, so the GCF is 6. The method works for any pair of whole numbers, however large, because each step shrinks the numbers.</p>
<p>The GCF is what you divide by to simplify a fraction to its lowest terms: 12/18 divided top and bottom by 6 becomes 2/3. It also tells you the largest equal group size when splitting two totals with nothing left over.</p>
<p>Example: The greatest common factor of 48 and 36 is 12.</p>''',
 'test': [
   {'inp': {'num1': 12, 'num2': 18},
    'expect': [['GCF', '6']]},
   {'inp': {'num1': 48, 'num2': 36},
    'expect': [['GCF', '12']]},
   {'inp': {'num1': 17, 'num2': 23},
    'expect': [['GCF', '1']]},
 ],
}

CATKEY = 'ecommerce'
