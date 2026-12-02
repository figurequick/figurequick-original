SPEC = {
 'slug': 'surface-area-calculator',
 'title': 'Surface Area Calculator',
 'desc': 'Work out the surface area of a cube, rectangular box, sphere, or cylinder from its dimensions.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the surface area of cubes, boxes, spheres, and cylinders.',
 'fields': [
   {'id': 'shape', 'label': 'Shape', 'type': 'select', 'value': 'cube', 'options': [['cube', 'Cube'], ['box', 'Rectangular box'], ['sphere', 'Sphere'], ['cylinder', 'Cylinder']]},
   {'id': 'length', 'label': 'Length (cm)', 'value': '3'},
   {'id': 'width', 'label': 'Width (cm)', 'value': '3'},
   {'id': 'height', 'label': 'Height (cm)', 'value': '3'},
   {'id': 'radius', 'label': 'Radius (cm)', 'value': '3'},
 ],
 'js': r'''function calc(inp){
  var L = Number(inp.length), W = Number(inp.width), H = Number(inp.height), R = Number(inp.radius), a = 0;
  if(inp.shape === 'cube'){ if(L <= 0){ return [['Result', 'Enter a positive length']]; } a = 6 * L * L; }
  else if(inp.shape === 'box'){ if(L <= 0 || W <= 0 || H <= 0){ return [['Result', 'Enter positive lengths']]; } a = 2 * (L * W + L * H + W * H); }
  else if(inp.shape === 'sphere'){ if(R <= 0){ return [['Result', 'Enter a positive radius']]; } a = 4 * Math.PI * R * R; }
  else { if(R <= 0 || H <= 0){ return [['Result', 'Enter a positive radius and height']]; } a = 2 * Math.PI * R * (R + H); }
  return [['Surface area', num(a, 2)]];
}''',
 'how': '''<p>Surface area is the total area of the outside of a solid shape, and each shape has its own formula. A cube has six identical square faces, so its area is 6 times the side squared. A rectangular box adds up its three pairs of faces: 2(lw + lh + wh). A sphere is 4&pi;r&sup2;, and a cylinder is 2&pi;r(r + h), which covers the two round ends plus the curved side unrolled into a rectangle.</p>
<p>Only the dimensions the shape needs matter. A cube uses just its length, a sphere just its radius, and a box or cylinder uses the rest. Enter the numbers in the same unit, and the answer comes back in square units of that unit.</p>
<p>A practical use is working out how much material a job needs. Paint, wrapping paper, and sheet metal are all bought by area, so the surface area of the box, tank, or ball you are covering tells you how much to buy — with a little extra for overlap and waste.</p>
<p>Example: A cube with a side of 3 has a surface area of 54.00.</p>''',
 'test': [
   {'inp': {'shape': 'cube', 'length': 3, 'width': 3, 'height': 3, 'radius': 3},
    'expect': [['Surface area', '54.00']]},
   {'inp': {'shape': 'box', 'length': 2, 'width': 3, 'height': 4, 'radius': 3},
    'expect': [['Surface area', '52.00']]},
   {'inp': {'shape': 'sphere', 'length': 3, 'width': 3, 'height': 3, 'radius': 3},
    'expect': [['Surface area', '113.10']]},
   {'inp': {'shape': 'cylinder', 'length': 3, 'width': 3, 'height': 5, 'radius': 2},
    'expect': [['Surface area', '87.96']]},
 ],
}

CATKEY = 'ecommerce'
