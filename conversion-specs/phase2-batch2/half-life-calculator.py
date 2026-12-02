SPEC = {
 'slug': 'half-life-calculator',
 'title': 'Half-Life Calculator',
 'desc': 'Work out how much of a substance remains after a given time, from its starting amount and half-life.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'See how much remains after any number of half-lives.',
 'fields': [
   {'id': 'initial', 'label': 'Initial Amount', 'value': '100'},
   {'id': 'halflife', 'label': 'Half-Life (time units)', 'value': '10'},
   {'id': 'elapsed', 'label': 'Elapsed Time', 'value': '30'},
 ],
 'js': r'''function calc(inp){
  var n = inp.elapsed / inp.halflife;
  var remaining = inp.initial * Math.pow(0.5, n);
  return [['Remaining Amount', num(remaining, 2)],
          ['Half-Lives Elapsed', num(n, 2)]];
}''',
 'how': '''<p>Half-life is the time it takes for half of a substance to decay or disappear. After one half-life, half remains; after two, a quarter; after three, an eighth. The remaining amount is initial amount × 0.5^(elapsed time / half-life), and the number of half-lives elapsed is simply elapsed time divided by the half-life.</p>
<p>For example, starting with 100 units and a half-life of 10 time units, after 30 time units three half-lives have passed, so 100 × 0.5^3 = 12.5 units remain. The formula also works for partial half-lives: after 15 time units, 1.5 half-lives have passed and about 35.36 units remain.</p>
<p>Half-life applies to radioactive materials, medicines clearing from the body, and anything else that falls by a fixed fraction per period. The key point is that the amount never quite reaches zero — it keeps halving — so after many half-lives the remainder is tiny but still positive.</p>''',
 'test': [
   {'inp': {'initial': 100, 'halflife': 10, 'elapsed': 30},
    'expect': [['Remaining Amount', '12.50'], ['Half-Lives Elapsed', '3.00']]},
   {'inp': {'initial': 200, 'halflife': 5, 'elapsed': 15},
    'expect': [['Remaining Amount', '25.00'], ['Half-Lives Elapsed', '3.00']]},
   {'inp': {'initial': 100, 'halflife': 10, 'elapsed': 15},
    'expect': [['Remaining Amount', '35.36'], ['Half-Lives Elapsed', '1.50']]},
 ],
}

CATKEY = 'ecommerce'
