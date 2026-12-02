SPEC = {
 'slug': 'mean-median-mode-range-calculator',
 'title': 'Mean, Median, Mode & Range Calculator',
 'desc': 'Find the mean, median, mode, and range of any list of numbers, with the count.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Summarize any list with its mean, median, mode, and range.',
 'fields': [
   {'id': 'numbers', 'label': 'Numbers (comma-separated)', 'type': 'text', 'value': '1, 2, 2, 3, 4'},
 ],
 'js': r'''function calc(inp){
  var vals = String(inp.numbers).split(',').map(function(s){ return parseFloat(s); }).filter(function(v){ return !isNaN(v); });
  var sorted = vals.slice().sort(function(a, b){ return a - b; });
  var sum = vals.reduce(function(a, b){ return a + b; }, 0);
  var mean = vals.length > 0 ? sum / vals.length : 0;
  var mid = Math.floor(sorted.length / 2);
  var median = sorted.length % 2 === 1 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
  var counts = {};
  vals.forEach(function(v){ counts[v] = (counts[v] || 0) + 1; });
  var maxCount = 0, modes = [];
  Object.keys(counts).forEach(function(k){ if(counts[k] > maxCount){ maxCount = counts[k]; } });
  if(maxCount > 1){ Object.keys(counts).forEach(function(k){ if(counts[k] === maxCount){ modes.push(k); } }); }
  var mode = modes.length > 0 ? modes.join(', ') : 'No mode';
  var range = vals.length > 0 ? sorted[sorted.length - 1] - sorted[0] : 0;
  return [['Mean', num(mean, 2)],
          ['Median', num(median, 2)],
          ['Mode', mode],
          ['Range', num(range, 2)],
          ['Count', num0(vals.length)]];
}''',
 'how': '''<p>Four numbers summarize a list in different ways. The mean is the sum divided by the count. The median is the middle value once the list is sorted, or the average of the two middle values for an even count. The mode is the value that appears most often — or "No mode" when every value appears only once. The range is the largest value minus the smallest, showing the spread.</p>
<p>For 1, 2, 2, 3, 4, the mean is 12 / 5 = 2.40, the median is the middle value 2, the mode is 2 because it appears twice, and the range is 4 − 1 = 3. Each measure answers a different question: the mean gives the balance point, the median gives the typical middle value, the mode gives the most common value, and the range gives the spread.</p>
<p>When a list has one extreme outlier, the mean moves toward it while the median barely changes, so the median is the safer "typical value" for skewed data like incomes or house prices. Comparing the mean and the median is a quick way to spot skew: if the mean is well above the median, a few large values are pulling it up.</p>
<p>Example: For the numbers 4, 8, 6, and 10, the mean is 7.00, the median is 7.00, there is no mode, the range is 6.00, and the count is 4.</p>''',
 'test': [
   {'inp': {'numbers': '1, 2, 2, 3, 4'},
    'expect': [['Mean', '2.40'], ['Median', '2.00'], ['Mode', '2'], ['Range', '3.00'], ['Count', '5']]},
   {'inp': {'numbers': '10, 20, 30'},
    'expect': [['Mean', '20.00'], ['Median', '20.00'], ['Mode', 'No mode'], ['Range', '20.00'], ['Count', '3']]},
   {'inp': {'numbers': '4, 8, 6, 10'},
    'expect': [['Mean', '7.00'], ['Median', '7.00'], ['Mode', 'No mode'], ['Range', '6.00'], ['Count', '4']]},
 ],
}

CATKEY = 'ecommerce'
