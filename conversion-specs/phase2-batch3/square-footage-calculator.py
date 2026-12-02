SPEC = {
 'slug': 'square-footage-calculator',
 'title': 'Square Footage Calculator',
 'desc': 'Work out the square footage of a room or plot from its length and width, with the same area in square yards and acres for larger spaces.',
 'catname': 'Construction & Home Improvement Calculators',
 'catpage': 'construction-calculators.html',
 'niche': 'Construction & Home Improvement',
 'blurb': 'Find the area of a room or plot in square feet, yards, and acres.',
 'fields': [
   {'id': 'length', 'label': 'Length (ft)', 'value': '20'},
   {'id': 'width', 'label': 'Width (ft)', 'value': '15'},
 ],
 'js': r'''function calc(inp){
  var L = Number(inp.length), W = Number(inp.width);
  if(!(L > 0) || !(W > 0)){ return [['Result', 'Please enter positive values for length and width.']]; }
  var sqFt = L * W;
  return [['Area (square feet)', num(sqFt, 2)], ['Area (square yards)', num(sqFt / 9, 2)], ['Area (acres)', num(sqFt / 43560, 4)]];
}''',
 'how': '''<p>Square footage is the area of a space, found by multiplying its length by its width. Measure both sides in feet and the result is in square feet. The same area is also shown in square yards, which is the square footage divided by 9, and in acres, which is the square footage divided by 43,560 — useful when the space is large enough that square feet become an unwieldy number.</p>
<p>For a simple rectangle, one length and one width measurement is all it takes. For an L-shaped room or an irregular plot, split the space into rectangles, work out the square footage of each piece separately, and add the results together. That keeps the math exact instead of guessing an average length or width.</p>
<p>Measure the longest points and round up slightly when buying materials. Flooring, paint, and turf all come in fixed sizes and leave offcuts, so adding about 10 percent to the measured area covers waste and mistakes without overspending.</p>
<p>Example: A room 20 feet long and 15 feet wide covers 300.00 square feet, or 33.33 square yards.</p>''',
 'test': [
   {'inp': {'length': 20, 'width': 15},
    'expect': [['Area (square feet)', '300.00'], ['Area (square yards)', '33.33'], ['Area (acres)', '0.0069']]},
   {'inp': {'length': 100, 'width': 50},
    'expect': [['Area (square feet)', '5,000.00'], ['Area (square yards)', '555.56'], ['Area (acres)', '0.1148']]},
   {'inp': {'length': 10, 'width': 12},
    'expect': [['Area (square feet)', '120.00'], ['Area (square yards)', '13.33'], ['Area (acres)', '0.0028']]},
 ],
}

CATKEY = 'construction'
