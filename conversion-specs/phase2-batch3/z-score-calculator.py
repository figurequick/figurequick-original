SPEC = {
 'slug': 'z-score-calculator',
 'title': 'Z-Score Calculator',
 'desc': 'Work out the z-score of a value: how many standard deviations it sits from the mean.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find how many standard deviations a value is from the mean.',
 'fields': [
   {'id': 'value', 'label': 'Value (x)', 'value': '85'},
   {'id': 'mean', 'label': 'Mean (\u03bc)', 'value': '70'},
   {'id': 'sd', 'label': 'Standard deviation (\u03c3)', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var x = Number(inp.value), mu = Number(inp.mean), sd = Number(inp.sd);
  if(isNaN(x) || isNaN(mu) || isNaN(sd)){ return [['Result', 'Enter valid numbers']]; }
  if(sd <= 0){ return [['Result', 'Standard deviation must be greater than 0']]; }
  var z = (x - mu) / sd;
  var interp = z > 0 ? 'Above the mean' : (z < 0 ? 'Below the mean' : 'Equal to the mean');
  return [['Z-score', num(z, 2)], ['Interpretation', interp]];
}''',
 'how': '''<p>A z-score says how far a value sits from the mean, measured in standard deviations. The formula is z = (x - &mu;) / &sigma;, where x is the value, &mu; is the mean, and &sigma; is the standard deviation. A z-score of 1.5 means the value is one and a half standard deviations above the mean; -1 means one standard deviation below it.</p>
<p>The sign tells the direction and the size tells the distance. A z-score of 0 means the value equals the mean exactly. Because the score is in standard-deviation units, it works the same no matter what the numbers measure — points, pounds, or dollars all become comparable.</p>
<p>A practical use is comparing scores from different tests. A 85 on a test with a mean of 70 and a standard deviation of 10 is a z-score of 1.5, while a 90 on a harder test with a mean of 80 and a standard deviation of 5 is a z-score of 2 — the second result is the stronger one, even though the raw numbers say otherwise.</p>
<p>Example: A score of 60 on a test with a mean of 70 and a standard deviation of 10 gives a z-score of -1.00, meaning it sits below the mean.</p>''',
 'test': [
   {'inp': {'value': 85, 'mean': 70, 'sd': 10},
    'expect': [['Z-score', '1.50'], ['Interpretation', 'Above the mean']]},
   {'inp': {'value': 60, 'mean': 70, 'sd': 10},
    'expect': [['Z-score', '-1.00'], ['Interpretation', 'Below the mean']]},
   {'inp': {'value': 70, 'mean': 70, 'sd': 10},
    'expect': [['Z-score', '0.00'], ['Interpretation', 'Equal to the mean']]},
 ],
}

CATKEY = 'ecommerce'
