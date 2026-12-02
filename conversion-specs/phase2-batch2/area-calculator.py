SPEC = {
 'slug': 'area-calculator',
 'title': 'Area Calculator',
 'seo_title': 'Area Calculator — Square Footage & More',
 'desc': 'Work out the area of a rectangle, triangle, square, or parallelogram from its dimensions, with the formula for each shape.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the area of rectangles, triangles, squares, and parallelograms.',
 'fields': [
   {'id': 'shape', 'label': 'Shape', 'type': 'select', 'value': 'rectangle', 'options': [['rectangle', 'Rectangle'], ['triangle', 'Triangle'], ['square', 'Square'], ['parallelogram', 'Parallelogram']]},
   {'id': 'length', 'label': 'Length / Base', 'value': '10'},
   {'id': 'width', 'label': 'Width / Side', 'value': '5'},
   {'id': 'height', 'label': 'Height', 'value': '4'},
 ],
 'js': r'''function calc(inp){
  var L = inp.length, W = inp.width, H = inp.height, area = 0;
  if(inp.shape === 'triangle'){ area = 0.5*L*H; }
  else if(inp.shape === 'square'){ area = L*L; }
  else if(inp.shape === 'parallelogram'){ area = L*H; }
  else { area = L*W; }
  return [['Area', num(area, 2)]];
}''',
 'how': '''<p>Area is the amount of flat space a shape covers, and each shape has its own formula. A rectangle is length times width, a triangle is one half times base times height, a square is side times side, and a parallelogram is base times height. Pick the shape, enter the dimensions it needs, and the calculator applies the matching formula.</p>
<p>For a rectangle, the length and width are the two sides. For a triangle, the base is the bottom side and the height is the straight-line distance from that base to the opposite corner, not the slanted side. For a square, only the length is used, and for a parallelogram, the length is the base and the height is the vertical distance between the two parallel sides.</p>
<p>A practical use is working out how much material a job needs. Flooring, paint, turf, or tile all sell by area, so measuring the length and width of a room first tells you how many square feet to buy — and adding about 10% extra covers cuts and waste.</p>
<p>Example: A rectangular room 10 feet long and 5 feet wide has an area of 10 × 5 = 50.00 square feet.</p>''',
 'test': [
   {'inp': {'shape': 'rectangle', 'length': 10, 'width': 5, 'height': 4},
    'expect': [['Area', '50.00']]},
   {'inp': {'shape': 'triangle', 'length': 10, 'width': 5, 'height': 4},
    'expect': [['Area', '20.00']]},
   {'inp': {'shape': 'square', 'length': 6, 'width': 5, 'height': 4},
    'expect': [['Area', '36.00']]},
   {'inp': {'shape': 'parallelogram', 'length': 8, 'width': 5, 'height': 3},
    'expect': [['Area', '24.00']]},
 ],
}

CATKEY = 'ecommerce'
