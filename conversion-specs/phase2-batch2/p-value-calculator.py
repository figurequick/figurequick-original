SPEC = {
 'slug': 'p-value-calculator',
 'title': 'P-Value Calculator',
 'desc': 'Find the two-tailed and one-tailed p-value for a z-score from the standard normal distribution.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Turn a z-score into its one-tailed and two-tailed p-value.',
 'fields': [
   {'id': 'zscore', 'label': 'Z-Score', 'value': '1.96'},
 ],
 'js': r'''function calc(inp){
  function erf(x){
    var a1 = 0.254829592, a2 = -0.284496736, a3 = 1.421413741, a4 = -1.453152027, a5 = 1.061405429, p = 0.3275911;
    var sign = x < 0 ? -1 : 1, ax = Math.abs(x);
    var t = 1 / (1 + p * ax);
    var y = 1 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * Math.exp(-ax * ax);
    return sign * y;
  }
  var z = Math.abs(inp.zscore);
  var cdf = 0.5 * (1 + erf(z / Math.sqrt(2)));
  var oneTailed = 1 - cdf;
  var twoTailed = 2 * oneTailed;
  return [['Two-Tailed P-Value', num(twoTailed, 4)],
          ['One-Tailed P-Value', num(oneTailed, 4)]];
}''',
 'how': '''<p>A p-value is the probability of seeing a result at least as extreme as the one observed, if there were really no effect. For a z-score, it comes from the standard normal distribution: the one-tailed p-value is the area in the tail beyond the z-score, and the two-tailed p-value is twice that, covering both tails. A z-score of 1.96 gives a two-tailed p-value of about 0.05, which is why 1.96 is the familiar cutoff for 95% confidence.</p>
<p>The calculator finds the tail area with the Abramowitz-Stegun approximation to the error function, which matches the exact normal curve to within about one hundred-thousandth. The p-value is then 2 × (1 − CDF(|z|)) for two tails and 1 − CDF(|z|) for one tail, where CDF is the area under the normal curve up to the z-score.</p>
<p>A small p-value means the result would be unusual if there were no effect, while a large one means it is ordinary. The usual rule of thumb is to call a result statistically significant when the two-tailed p-value is below 0.05, but the p-value alone does not say how big or important the effect is.</p>
<p>Example: A z-score of 2.58 gives a two-tailed p-value of 0.0099 and a one-tailed p-value of 0.0049.</p>''',
 'test': [
   {'inp': {'zscore': 1.96},
    'expect': [['Two-Tailed P-Value', '0.0500'], ['One-Tailed P-Value', '0.0250']]},
   {'inp': {'zscore': 0},
    'expect': [['Two-Tailed P-Value', '1.0000'], ['One-Tailed P-Value', '0.5000']]},
   {'inp': {'zscore': 2.58},
    'expect': [['Two-Tailed P-Value', '0.0099'], ['One-Tailed P-Value', '0.0049']]},
 ],
}

CATKEY = 'ecommerce'
