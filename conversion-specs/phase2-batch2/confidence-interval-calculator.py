SPEC = {
 'slug': 'confidence-interval-calculator',
 'title': 'Confidence Interval Calculator',
 'desc': 'Build a confidence interval from a sample mean, standard deviation, and sample size at 90%, 95%, or 99% confidence.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Turn a sample mean into a range for the true population mean.',
 'fields': [
   {'id': 'mean', 'label': 'Sample Mean', 'value': '100'},
   {'id': 'stddev', 'label': 'Standard Deviation', 'value': '15'},
   {'id': 'size', 'label': 'Sample Size', 'value': '25'},
   {'id': 'confidence', 'label': 'Confidence Level', 'type': 'select', 'value': '95', 'options': [['90', '90%'], ['95', '95%'], ['99', '99%']]},
 ],
 'js': r'''function calc(inp){
  var z = inp.confidence === '90' ? 1.645 : (inp.confidence === '99' ? 2.576 : 1.96);
  var me = z * inp.stddev / Math.sqrt(inp.size);
  return [['Margin of Error', num(me, 2)],
          ['Lower Bound', num(inp.mean - me, 2)],
          ['Upper Bound', num(inp.mean + me, 2)]];
}''',
 'how': '''<p>A confidence interval estimates where the true population mean lies, based on a sample. The margin of error is ME = z × (standard deviation / square root of sample size), where z depends on the confidence level: 1.645 for 90%, 1.96 for 95%, and 2.576 for 99%. The interval runs from the sample mean minus the margin of error to the sample mean plus it.</p>
<p>For example, a sample mean of 100 with a standard deviation of 15 and a sample size of 25 has a standard error of 15 / 5 = 3. At 95% confidence the margin of error is 1.96 × 3 = 5.88, so the interval is 94.12 to 105.88.</p>
<p>Higher confidence means a wider interval, because a bigger z is needed to be more sure the true mean is inside. Bigger samples narrow the interval, since the margin of error shrinks with the square root of the sample size — quadrupling the sample only halves the margin of error.</p>''',
 'test': [
   {'inp': {'mean': 100, 'stddev': 15, 'size': 25, 'confidence': '95'},
    'expect': [['Margin of Error', '5.88'], ['Lower Bound', '94.12'], ['Upper Bound', '105.88']]},
   {'inp': {'mean': 50, 'stddev': 10, 'size': 100, 'confidence': '99'},
    'expect': [['Margin of Error', '2.58'], ['Lower Bound', '47.42'], ['Upper Bound', '52.58']]},
   {'inp': {'mean': 200, 'stddev': 20, 'size': 16, 'confidence': '90'},
    'expect': [['Margin of Error', '8.23'], ['Lower Bound', '191.78'], ['Upper Bound', '208.23']]},
 ],
}

CATKEY = 'ecommerce'
