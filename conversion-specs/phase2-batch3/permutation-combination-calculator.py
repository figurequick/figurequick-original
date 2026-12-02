SPEC = {
 'slug': 'permutation-combination-calculator',
 'title': 'Permutation & Combination Calculator',
 'desc': 'Work out permutations and combinations from n items taken r at a time, with the factorial formulas for each.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Count ordered arrangements and unordered selections from n items.',
 'fields': [
   {'id': 'n', 'label': 'Total items (n)', 'value': '10'},
   {'id': 'r', 'label': 'Items chosen (r)', 'value': '3'},
 ],
 'js': r'''function calc(inp){
  var n = Number(inp.n), r = Number(inp.r);
  if(isNaN(n) || isNaN(r) || n < 0 || r < 0 || Math.floor(n) !== n || Math.floor(r) !== r){ return [['Result', 'Enter whole numbers of 0 or more']]; }
  if(r > n){ return [['Result', 'r cannot be greater than n']]; }
  function fact(k){ var f = 1; for(var i = 2; i <= k; i++){ f *= i; } return f; }
  var p = fact(n) / fact(n - r);
  var c = fact(n) / (fact(n - r) * fact(r));
  return [['Permutations P(n, r)', num0(p)], ['Combinations C(n, r)', num0(c)]];
}''',
 'how': '''<p>Permutations and combinations both count ways to choose r items from n, but they answer different questions. A permutation counts ordered arrangements, so picking A then B is different from picking B then A. A combination counts unordered selections, so A and B together is one choice no matter the order. The formulas are P(n, r) = n! / (n - r)! and C(n, r) = n! / ((n - r)! r!), where n! means n factorial, the product of every whole number from 1 to n.</p>
<p>The number of items chosen, r, can never be larger than the total number of items, n. When r equals n, there is only one combination (take everything) but n! permutations, since every ordering of all the items counts separately. When r is 0, both answers are 1: there is exactly one way to choose nothing.</p>
<p>A practical use is sizing up odds and options. Permutations fit jobs like arranging books on a shelf or assigning distinct prizes, while combinations fit lottery draws, committee picks, and card hands, where only the set of items matters and the order they were drawn in does not.</p>
<p>Example: Choosing 3 items from 10 gives 720 permutations (order matters) and 120 combinations (order does not).</p>''',
 'test': [
   {'inp': {'n': 10, 'r': 3},
    'expect': [['Permutations P(n, r)', '720'], ['Combinations C(n, r)', '120']]},
   {'inp': {'n': 5, 'r': 2},
    'expect': [['Permutations P(n, r)', '20'], ['Combinations C(n, r)', '10']]},
   {'inp': {'n': 3, 'r': 5},
    'expect': [['Result', 'r cannot be greater than n']]},
 ],
}

CATKEY = 'ecommerce'
