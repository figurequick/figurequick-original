SPEC = {
 'slug': 'lcm-calculator',
 'title': 'LCM Calculator',
 'seo_title': 'LCM Calculator — Least Common Multiple',
 'desc': 'Find the least common multiple of two numbers, the smallest number both divide into evenly.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the smallest number both numbers divide into evenly.',
 'fields': [
   {'id': 'num1', 'label': 'First Number', 'value': '12'},
   {'id': 'num2', 'label': 'Second Number', 'value': '18'},
 ],
 'js': r'''function calc(inp){
  function gcf(a, b){ a = Math.abs(Math.round(a)); b = Math.abs(Math.round(b)); while(b !== 0){ var t = b; b = a % b; a = t; } return a; }
  var a = Math.abs(Math.round(inp.num1)), b = Math.abs(Math.round(inp.num2));
  var lcm = gcf(a, b) === 0 ? 0 : (a * b) / gcf(a, b);
  return [['LCM', num0(lcm)]];
}''',
 'how': '''<p>The least common multiple (LCM) is the smallest number that both of two numbers divide into evenly. One way to find it is to list the multiples of each number until a match appears, but a faster way uses the greatest common factor: LCM = (first number × second number) / GCF. For 12 and 18, the GCF is 6, so the LCM is (12 × 18) / 6 = 36.</p>
<p>If the two numbers share no factor other than 1, the LCM is simply their product: the LCM of 7 and 5 is 35. And if one number divides the other evenly, the LCM is the larger number itself, as with 4 and 8, whose LCM is 8.</p>
<p>The LCM is the number you need when adding fractions with different denominators — the common denominator is the LCM of the two denominators. It also answers scheduling questions, like when two repeating events that happen every 12 and 18 days will next fall on the same day: after 36 days.</p>
<p>Example: The least common multiple of 7 and 5 is 35, since they share no factor other than 1 and 7 × 5 = 35.</p>''',
 'test': [
   {'inp': {'num1': 12, 'num2': 18},
    'expect': [['LCM', '36']]},
   {'inp': {'num1': 7, 'num2': 5},
    'expect': [['LCM', '35']]},
   {'inp': {'num1': 4, 'num2': 8},
    'expect': [['LCM', '8']]},
 ],
}

CATKEY = 'ecommerce'
