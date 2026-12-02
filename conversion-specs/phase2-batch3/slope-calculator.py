SPEC = {
 'slug': 'slope-calculator',
 'title': 'Slope Calculator',
 'desc': 'Find the slope between two points and the equation of the line through them.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the slope and equation of the line through two points.',
 'fields': [
   {'id': 'x1', 'label': 'x1', 'value': '1'},
   {'id': 'y1', 'label': 'y1', 'value': '2'},
   {'id': 'x2', 'label': 'x2', 'value': '4'},
   {'id': 'y2', 'label': 'y2', 'value': '8'},
 ],
 'js': r'''function calc(inp){
  var x1 = Number(inp.x1), y1 = Number(inp.y1), x2 = Number(inp.x2), y2 = Number(inp.y2);
  if(isNaN(x1) || isNaN(y1) || isNaN(x2) || isNaN(y2)){ return [['Result', 'Enter valid numbers']]; }
  var dx = x2 - x1;
  if(dx === 0){ return [['Result', 'Undefined slope (vertical line)']]; }
  var m = (y2 - y1) / dx;
  var b = y1 - m * x1;
  var eq = 'y = ' + num(m, 2) + 'x' + (b < 0 ? ' - ' : ' + ') + num(Math.abs(b), 2);
  return [['Slope', num(m, 2)], ['Y-intercept', num(b, 2)], ['Equation', eq]];
}''',
 'how': '''<p>The slope of a line measures how steep it is: how much y changes for each step in x. Between two points (x1, y1) and (x2, y2), the slope is m = (y2 - y1) / (x2 - x1), rise over run. A positive slope climbs left to right, a negative slope falls, zero is flat, and a vertical line has no defined slope at all because the run is zero.</p>
<p>Once the slope is known, the full line follows from the slope-intercept form y = mx + b, where b is where the line crosses the y-axis. The intercept comes from either point: b = y1 - m x1. Together, m and b describe every point on the line.</p>
<p>A practical use is reading a rate from a graph. If a chart shows savings over months, the slope between two points is the dollars saved per month — the same rise-over-run idea, applied to real data instead of a textbook diagram.</p>
<p>Example: The line through (1, 2) and (4, 8) has a slope of 2.00 and a y-intercept of 0.00, giving the equation y = 2.00x + 0.00.</p>''',
 'test': [
   {'inp': {'x1': 1, 'y1': 2, 'x2': 4, 'y2': 8},
    'expect': [['Slope', '2.00'], ['Y-intercept', '0.00'], ['Equation', 'y = 2.00x + 0.00']]},
   {'inp': {'x1': 0, 'y1': 1, 'x2': 2, 'y2': 5},
    'expect': [['Slope', '2.00'], ['Y-intercept', '1.00'], ['Equation', 'y = 2.00x + 1.00']]},
   {'inp': {'x1': 2, 'y1': 1, 'x2': 2, 'y2': 5},
    'expect': [['Result', 'Undefined slope (vertical line)']]},
 ],
}

CATKEY = 'ecommerce'
