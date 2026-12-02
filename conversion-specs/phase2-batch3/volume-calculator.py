SPEC = {
 'slug': 'volume-calculator',
 'title': 'Volume Calculator',
 'desc': 'Work out the volume of a cube, rectangular box, sphere, cylinder, or cone from its dimensions.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the volume of cubes, boxes, spheres, cylinders, and cones.',
 'fields': [
   {'id': 'shape', 'label': 'Shape', 'type': 'select', 'value': 'cube', 'options': [['cube', 'Cube'], ['box', 'Rectangular box'], ['sphere', 'Sphere'], ['cylinder', 'Cylinder'], ['cone', 'Cone']]},
   {'id': 'length', 'label': 'Length (cm)', 'value': '3'},
   {'id': 'width', 'label': 'Width (cm)', 'value': '3'},
   {'id': 'height', 'label': 'Height (cm)', 'value': '3'},
   {'id': 'radius', 'label': 'Radius (cm)', 'value': '3'},
 ],
 'js': r'''function calc(inp){
  var L = Number(inp.length), W = Number(inp.width), H = Number(inp.height), R = Number(inp.radius), v = 0;
  if(inp.shape === 'cube'){ if(L <= 0){ return [['Result', 'Enter a positive length']]; } v = L * L * L; }
  else if(inp.shape === 'box'){ if(L <= 0 || W <= 0 || H <= 0){ return [['Result', 'Enter positive lengths']]; } v = L * W * H; }
  else if(inp.shape === 'sphere'){ if(R <= 0){ return [['Result', 'Enter a positive radius']]; } v = 4 / 3 * Math.PI * R * R * R; }
  else if(inp.shape === 'cylinder'){ if(R <= 0 || H <= 0){ return [['Result', 'Enter a positive radius and height']]; } v = Math.PI * R * R * H; }
  else { if(R <= 0 || H <= 0){ return [['Result', 'Enter a positive radius and height']]; } v = 1 / 3 * Math.PI * R * R * H; }
  return [['Volume', num(v, 2)]];
}''',
 'how': '''<p>Volume is the amount of space inside a solid shape, and each shape has its own formula. A cube is side cubed, a rectangular box is length times width times height, a sphere is 4/3 &pi;r&sup3;, a cylinder is &pi;r&sup2;h, and a cone is one third of a cylinder with the same base and height: 1/3 &pi;r&sup2;h.</p>
<p>Only the dimensions the shape needs matter. A cube uses just its length, a sphere just its radius, and the rest use the radius and height or all three sides. Enter the numbers in the same unit, and the answer comes back in cubic units of that unit.</p>
<p>A practical use is figuring out capacity. A cylindrical tank, a rectangular planter, or a conical pile of gravel all hold a volume you can work out from a few measurements — which tells you how much water, soil, or stone to order before the delivery truck arrives.</p>
<p>Example: A cube with a side of 3 has a volume of 27.00.</p>''',
 'test': [
   {'inp': {'shape': 'cube', 'length': 3, 'width': 3, 'height': 3, 'radius': 3},
    'expect': [['Volume', '27.00']]},
   {'inp': {'shape': 'box', 'length': 2, 'width': 3, 'height': 4, 'radius': 3},
    'expect': [['Volume', '24.00']]},
   {'inp': {'shape': 'sphere', 'length': 3, 'width': 3, 'height': 3, 'radius': 3},
    'expect': [['Volume', '113.10']]},
   {'inp': {'shape': 'cylinder', 'length': 3, 'width': 3, 'height': 5, 'radius': 2},
    'expect': [['Volume', '62.83']]},
   {'inp': {'shape': 'cone', 'length': 3, 'width': 3, 'height': 4, 'radius': 3},
    'expect': [['Volume', '37.70']]},
 ],
}

CATKEY = 'ecommerce'
