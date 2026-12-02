SPEC = {
 'slug': 'distance-calculator',
 'title': 'Distance Calculator',
 'desc': 'Find the straight-line distance between two points and their midpoint, with this free distance calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Find the distance between two points and the midpoint between them.',
 'fields': [
   {'id': 'x1', 'label': 'Point 1 — X', 'value': '0'},
   {'id': 'y1', 'label': 'Point 1 — Y', 'value': '0'},
   {'id': 'x2', 'label': 'Point 2 — X', 'value': '3'},
   {'id': 'y2', 'label': 'Point 2 — Y', 'value': '4'},
 ],
 'js': r'''function calc(inp){
  var dx = +inp.x2 - +inp.x1, dy = +inp.y2 - +inp.y1;
  var dist = Math.sqrt(dx * dx + dy * dy);
  return [['Distance', num(dist, 2)], ['Midpoint X', num((+inp.x1 + +inp.x2) / 2, 2)], ['Midpoint Y', num((+inp.y1 + +inp.y2) / 2, 2)]];
}''',
 'how': '''<p>The straight-line distance between two points comes from the Pythagorean theorem: take the difference in the x coordinates and the difference in the y coordinates, square both, add them, and take the square root. That is the shortest path between the two points, as the crow flies.</p>
<p>The midpoint is the point exactly halfway between them, found by averaging the two x values and averaging the two y values. It sits on the line joining the points, at half the total distance from each end.</p>
<p>This is the same maths behind measuring a gap on a map, a drawing, or a floor plan. Enter the coordinates in the same units — metres, feet, or grid squares — and the distance comes out in those units.</p>
<p>Example: The distance between the points (0, 0) and (3, 4) is 5.00, and their midpoint is (1.50, 2.00).</p>''',
 'test': [
   {'inp': {'x1': 0, 'y1': 0, 'x2': 3, 'y2': 4},
    'expect': [['Distance', '5.00'], ['Midpoint X', '1.50'], ['Midpoint Y', '2.00']]},
   {'inp': {'x1': 1, 'y1': 2, 'x2': 4, 'y2': 6},
    'expect': [['Distance', '5.00'], ['Midpoint X', '2.50'], ['Midpoint Y', '4.00']]},
   {'inp': {'x1': -1, 'y1': -1, 'x2': 2, 'y2': 3},
    'expect': [['Distance', '5.00'], ['Midpoint X', '0.50'], ['Midpoint Y', '1.00']]},
 ],
}

CATKEY = 'ecommerce'
