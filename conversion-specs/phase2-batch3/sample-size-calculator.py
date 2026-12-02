SPEC = {
 'slug': 'sample-size-calculator',
 'title': 'Sample Size Calculator',
 'desc': 'Work out how many people to survey for a chosen confidence level and margin of error.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the survey sample size for your confidence level and margin of error.',
 'fields': [
   {'id': 'confidence', 'label': 'Confidence level', 'type': 'select', 'value': '95', 'options': [['90', '90%'], ['95', '95%'], ['99', '99%']]},
   {'id': 'margin', 'label': 'Margin of error (%)', 'value': '5'},
   {'id': 'proportion', 'label': 'Population proportion (%)', 'value': '50'},
 ],
 'js': r'''function calc(inp){
  var zmap = {'90': 1.645, '95': 1.96, '99': 2.576};
  var z = zmap[inp.confidence];
  var e = Number(inp.margin) / 100, p = Number(inp.proportion) / 100;
  if(!z || isNaN(e) || isNaN(p) || e <= 0 || e >= 1 || p <= 0 || p >= 1){ return [['Result', 'Enter a margin of error and proportion between 0 and 100']]; }
  var n = z * z * p * (1 - p) / (e * e);
  return [['Required sample size', num0(Math.ceil(n))]];
}''',
 'how': '''<p>Sample size answers a simple question: how many people do you need to survey before you can trust the result? The formula is n = Z&sup2; x p(1 - p) / E&sup2;, where Z is the score for your confidence level (1.645 for 90%, 1.96 for 95%, 2.576 for 99%), p is the expected proportion, and E is the margin of error as a decimal.</p>
<p>Two things drive the size up. A smaller margin of error needs far more people — halving the margin quadruples the sample, because E is squared in the formula. A higher confidence level also needs more people, since a wider safety net costs extra responses. The default proportion of 50% gives the largest, safest sample size, because it assumes the most uncertain split.</p>
<p>A practical use is planning a poll. If you want 95% confidence with a 5-point margin of error, you need about 385 responses — and knowing that number before you start keeps you from running a survey of 50 people and treating the result as settled fact.</p>
<p>Example: For 90% confidence with a 5% margin of error and a 50% proportion, you need a sample of 271 people.</p>''',
 'test': [
   {'inp': {'confidence': '95', 'margin': 5, 'proportion': 50},
    'expect': [['Required sample size', '385']]},
   {'inp': {'confidence': '90', 'margin': 5, 'proportion': 50},
    'expect': [['Required sample size', '271']]},
   {'inp': {'confidence': '99', 'margin': 3, 'proportion': 50},
    'expect': [['Required sample size', '1,844']]},
 ],
}

CATKEY = 'ecommerce'
