SPEC = {
 'slug': 'common-factor-calculator',
 'title': 'Common Factor Calculator',
 'desc': 'List every factor shared by two numbers, with the count of common factors.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'List all the factors two numbers share.',
 'fields': [
   {'id': 'num1', 'label': 'First Number', 'value': '12'},
   {'id': 'num2', 'label': 'Second Number', 'value': '18'},
 ],
 'js': r'''function calc(inp){
  function factors(n){
    n = Math.abs(Math.round(n)); var out = [];
    for(var i = 1; i <= n; i++){ if(n % i === 0){ out.push(i); } }
    return out;
  }
  var f1 = factors(inp.num1), f2 = factors(inp.num2);
  var common = f1.filter(function(v){ return f2.indexOf(v) !== -1; });
  return [['Common Factors', common.join(', ')],
          ['Count', num0(common.length)]];
}''',
 'how': '''<p>A factor of a number divides it evenly with no remainder. The common factors of two numbers are the factors they share: list the factors of each number, then keep only the ones that appear in both lists. For 12 and 18, the factors of 12 are 1, 2, 3, 4, 6, and 12, and the factors of 18 are 1, 2, 3, 6, 9, and 18, so the common factors are 1, 2, 3, and 6.</p>
<p>Every pair of whole numbers shares at least the factor 1, so the list is never empty. The largest number in the list is the greatest common factor, which is also what the GCF calculator finds on its own.</p>
<p>Common factors are the working step behind simplifying fractions and splitting things evenly. To reduce 12/18, divide the top and bottom by a common factor such as 6 to get 2/3, and to share items into equal groups with nothing left over, the group size has to be a common factor of the totals.</p>
<p>Example: The numbers 20 and 30 share the common factors 1, 2, 5, and 10 — a count of 4.</p>''',
 'test': [
   {'inp': {'num1': 12, 'num2': 18},
    'expect': [['Common Factors', '1, 2, 3, 6'], ['Count', '4']]},
   {'inp': {'num1': 20, 'num2': 30},
    'expect': [['Common Factors', '1, 2, 5, 10'], ['Count', '4']]},
   {'inp': {'num1': 7, 'num2': 11},
    'expect': [['Common Factors', '1'], ['Count', '1']]},
 ],
}

CATKEY = 'ecommerce'
