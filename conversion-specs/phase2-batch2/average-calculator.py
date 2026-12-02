SPEC = {
 'slug': 'average-calculator',
 'title': 'Average Calculator',
 'desc': 'Find the average (mean) of any set of numbers, plus the count and the sum, from a comma-separated list.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Average any list of numbers and see the count and sum too.',
 'fields': [
   {'id': 'numbers', 'label': 'Numbers (comma-separated)', 'type': 'text', 'value': '10, 20, 30, 40'},
 ],
 'js': r'''function calc(inp){
  var vals = String(inp.numbers).split(',').map(function(s){ return parseFloat(s); }).filter(function(v){ return !isNaN(v); });
  var sum = vals.reduce(function(a, b){ return a + b; }, 0);
  var avg = vals.length > 0 ? sum / vals.length : 0;
  return [['Average', num(avg, 2)],
          ['Count', num0(vals.length)],
          ['Sum', num(sum, 2)]];
}''',
 'how': '''<p>An average, or mean, is the sum of a set of numbers divided by how many numbers there are. Add up every value, count the values, then divide the total by the count. This calculator does all three steps at once and shows the sum and the count alongside the average so you can check the work.</p>
<p>Type the numbers separated by commas, for example 10, 20, 30, 40. The sum is 100, there are 4 numbers, and 100 divided by 4 gives an average of 25. Blank entries and extra spaces are ignored, so a trailing comma will not change the result.</p>
<p>Averages are handy for test scores, monthly spending, sports stats, or any set of measurements. Remember that one very large or very small value can pull the average away from the typical value — if that matters, the median may be a fairer summary, and the mean, median, mode and range calculator shows both.</p>
<p>Example: The numbers 5, 15, and 25 add up to 45, and with 3 numbers the average is 45 ÷ 3 = 15.00.</p>''',
 'test': [
   {'inp': {'numbers': '10, 20, 30, 40'},
    'expect': [['Average', '25.00'], ['Count', '4'], ['Sum', '100.00']]},
   {'inp': {'numbers': '5, 15, 25'},
    'expect': [['Average', '15.00'], ['Count', '3'], ['Sum', '45.00']]},
   {'inp': {'numbers': '2.5, 7.5'},
    'expect': [['Average', '5.00'], ['Count', '2'], ['Sum', '10.00']]},
 ],
}

CATKEY = 'ecommerce'
