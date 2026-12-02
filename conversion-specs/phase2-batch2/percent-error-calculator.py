SPEC = {
 'slug': 'percent-error-calculator',
 'title': 'Percent Error Calculator',
 'desc': 'Find the percent error and absolute error between an experimental value and a theoretical value.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Measure how far a measured value is from the true value.',
 'fields': [
   {'id': 'experimental', 'label': 'Experimental Value', 'value': '10.5'},
   {'id': 'theoretical', 'label': 'Theoretical Value', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var absErr = Math.abs(inp.experimental - inp.theoretical);
  var pctErr = inp.theoretical !== 0 ? absErr / Math.abs(inp.theoretical) * 100 : 0;
  return [['Absolute Error', num(absErr, 2)],
          ['Percent Error', pct(pctErr, 2)]];
}''',
 'how': '''<p>Percent error measures how far an experimental result sits from the accepted or theoretical value. The absolute error is the size of the gap, |experimental − theoretical|, and the percent error is that gap divided by the theoretical value, times 100. For an experimental value of 10.5 against a theoretical value of 10, the absolute error is 0.5 and the percent error is 0.5 / 10 × 100 = 5%.</p>
<p>The absolute value signs matter: percent error is always positive, whether the measurement came in high or low. That way a reading of 9.5 against a true value of 10 also gives 5% error, and the two readings can be compared fairly.</p>
<p>Percent error is the standard way to report accuracy in lab work and quality checks. A small percent error means the measurement is close to the true value, but it does not by itself say whether the error came from the instrument, the method, or random variation — repeating the measurement and comparing the spread answers that.</p>
<p>Example: An experimental value of 98 against a theoretical value of 100 has an absolute error of 2.00 and a percent error of 2.00%.</p>''',
 'test': [
   {'inp': {'experimental': 10.5, 'theoretical': 10},
    'expect': [['Absolute Error', '0.50'], ['Percent Error', '5.00%']]},
   {'inp': {'experimental': 98, 'theoretical': 100},
    'expect': [['Absolute Error', '2.00'], ['Percent Error', '2.00%']]},
   {'inp': {'experimental': 9.5, 'theoretical': 10},
    'expect': [['Absolute Error', '0.50'], ['Percent Error', '5.00%']]},
 ],
}

CATKEY = 'ecommerce'
