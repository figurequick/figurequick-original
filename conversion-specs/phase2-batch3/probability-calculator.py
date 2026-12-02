SPEC = {
 'slug': 'probability-calculator',
 'title': 'Probability Calculator',
 'desc': 'Work out the probability of an event from the number of favorable outcomes and the total number of outcomes.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the chance of an event happening, as a decimal and a percent.',
 'fields': [
   {'id': 'favorable', 'label': 'Favorable outcomes', 'value': '3'},
   {'id': 'total', 'label': 'Total outcomes', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var f = Number(inp.favorable), t = Number(inp.total);
  if(isNaN(f) || isNaN(t) || f < 0 || t <= 0){ return [['Result', 'Enter valid numbers: total outcomes must be greater than 0']]; }
  if(f > t){ return [['Result', 'Favorable outcomes cannot exceed total outcomes']]; }
  var p = f / t;
  return [['Probability (decimal)', num(p, 4)], ['Probability (percent)', pct(p * 100, 2)]];
}''',
 'how': '''<p>Probability measures how likely an event is, as a number between 0 and 1. The formula is simple: divide the number of favorable outcomes by the total number of possible outcomes. A probability of 0 means the event cannot happen, 1 means it is certain, and 0.5 means it is a coin flip.</p>
<p>Count the outcomes carefully, making sure every outcome is equally likely and that none are counted twice. Drawing one card from a deck of 52, the chance of an ace is 4 favorable outcomes out of 52 total, which is about 0.0769, or 7.69%. The percent form is the same number multiplied by 100.</p>
<p>A practical use is judging whether a bet or a risk is worth it. If the chance of winning is 1 in 10 but the payout is only double your stake, the math is against you — probability turns a gut feeling about luck into a number you can compare.</p>
<p>Example: With 3 favorable outcomes out of 10 total, the probability is 0.3000, or 30.00%.</p>''',
 'test': [
   {'inp': {'favorable': 3, 'total': 10},
    'expect': [['Probability (decimal)', '0.3000'], ['Probability (percent)', '30.00%']]},
   {'inp': {'favorable': 1, 'total': 4},
    'expect': [['Probability (decimal)', '0.2500'], ['Probability (percent)', '25.00%']]},
   {'inp': {'favorable': 5, 'total': 0},
    'expect': [['Result', 'Enter valid numbers: total outcomes must be greater than 0']]},
 ],
}

CATKEY = 'ecommerce'
