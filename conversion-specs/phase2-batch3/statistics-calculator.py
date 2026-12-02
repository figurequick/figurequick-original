SPEC = {
 'slug': 'statistics-calculator',
 'title': 'Statistics Calculator',
 'desc': 'Find the mean, median, mode, range, and standard deviation of a list of numbers.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Summarize a list of numbers: mean, median, mode, range, standard deviation.',
 'fields': [
   {'id': 'numbers', 'label': 'Numbers (comma or space separated)', 'type': 'textarea', 'value': '4, 8, 15, 16, 23, 42'},
 ],
 'js': r'''function calc(inp){
  var vals = String(inp.numbers).split(/[\s,]+/).filter(function(s){ return s !== ''; }).map(Number).filter(function(v){ return isFinite(v); });
  if(vals.length === 0){ return [['Result', 'Enter at least one number']]; }
  var n = vals.length, sum = 0, i;
  for(i = 0; i < n; i++){ sum += vals[i]; }
  var mean = sum / n;
  var srt = vals.slice().sort(function(a, b){ return a - b; });
  var median = n % 2 === 1 ? srt[(n - 1) / 2] : (srt[n / 2 - 1] + srt[n / 2]) / 2;
  var freq = {}, maxf = 0;
  for(i = 0; i < n; i++){ freq[vals[i]] = (freq[vals[i]] || 0) + 1; if(freq[vals[i]] > maxf){ maxf = freq[vals[i]]; } }
  var modes = [];
  if(maxf > 1){ for(var k in freq){ if(freq[k] === maxf){ modes.push(Number(k)); } } modes.sort(function(a, b){ return a - b; }); }
  var modeStr = maxf === 1 ? 'No mode' : modes.map(function(v){ return num(v, 2); }).join(', ');
  var ss = 0;
  for(i = 0; i < n; i++){ ss += (vals[i] - mean) * (vals[i] - mean); }
  var popSD = Math.sqrt(ss / n);
  var sampSD = n > 1 ? Math.sqrt(ss / (n - 1)) : 0;
  return [['Count', num0(n)], ['Mean', num(mean, 2)], ['Median', num(median, 2)], ['Mode', modeStr], ['Minimum', num(srt[0], 2)], ['Maximum', num(srt[n - 1], 2)], ['Range', num(srt[n - 1] - srt[0], 2)], ['Population standard deviation', num(popSD, 2)], ['Sample standard deviation', num(sampSD, 2)]];
}''',
 'how': '''<p>Descriptive statistics turn a list of numbers into a short summary. The mean is the average, the sum divided by the count. The median is the middle value when the list is sorted, or the average of the two middle values for an even count. The mode is the value that appears most often — and when every value appears once, there is no mode. The range is the maximum minus the minimum.</p>
<p>Standard deviation measures spread: how far the numbers typically sit from the mean. The population version divides by the full count n, for data that is the whole group. The sample version divides by n - 1, which corrects the bias when the list is only a sample of a larger group. A small standard deviation means the numbers cluster tightly; a large one means they are spread out.</p>
<p>A practical use is judging consistency. Two machines can both average 100 parts an hour, but the one with the smaller standard deviation is the steadier one — and for anything from test scores to delivery times, the spread matters as much as the average.</p>
<p>Example: For the numbers 4, 8, 15, 16, 23, and 42, the mean is 18.00, the median is 15.50, and the population standard deviation is 12.32.</p>''',
 'test': [
   {'inp': {'numbers': '4, 8, 15, 16, 23, 42'},
    'expect': [['Count', '6'], ['Mean', '18.00'], ['Median', '15.50'], ['Mode', 'No mode'], ['Minimum', '4.00'], ['Maximum', '42.00'], ['Range', '38.00'], ['Population standard deviation', '12.32'], ['Sample standard deviation', '13.49']]},
   {'inp': {'numbers': '1, 2, 2, 3, 4'},
    'expect': [['Count', '5'], ['Mean', '2.40'], ['Median', '2.00'], ['Mode', '2.00'], ['Minimum', '1.00'], ['Maximum', '4.00'], ['Range', '3.00'], ['Population standard deviation', '1.02'], ['Sample standard deviation', '1.14']]},
 ],
}

CATKEY = 'ecommerce'
