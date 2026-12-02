SPEC = {
 'slug': 'circle-calculator',
 'title': 'Circle Calculator',
 'desc': 'Find the area, circumference, and diameter of a circle from its radius, using pi.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Get the area, circumference, and diameter of a circle from its radius.',
 'fields': [
   {'id': 'radius', 'label': 'Radius', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  var r = inp.radius;
  return [['Area', num(Math.PI*r*r, 2)],
          ['Circumference', num(2*Math.PI*r, 2)],
          ['Diameter', num(2*r, 2)]];
}''',
 'how': '''<p>A circle is fully described by its radius, the distance from the center to the edge. The diameter is twice the radius, the circumference is 2 times pi times the radius, and the area is pi times the radius squared. Enter the radius and all three follow at once.</p>
<p>Pi is about 3.14159, and it is the ratio of any circle's circumference to its diameter. Because the area formula squares the radius, doubling the radius makes the area four times bigger, while the circumference only doubles.</p>
<p>These three numbers cover most everyday circle jobs: the circumference gives the length of edging or trim around a round table or garden bed, the diameter tells you whether a round object fits a space, and the area tells you how much paint, turf, or fabric a round surface needs.</p>
<p>Example: A circle with a radius of 3 has a diameter of 6.00, a circumference of 2 × π × 3 = 18.85, and an area of π × 3² = 28.27.</p>''',
 'test': [
   {'inp': {'radius': 5},
    'expect': [['Area', '78.54'], ['Circumference', '31.42'], ['Diameter', '10.00']]},
   {'inp': {'radius': 3},
    'expect': [['Area', '28.27'], ['Circumference', '18.85'], ['Diameter', '6.00']]},
 ],
}

CATKEY = 'ecommerce'
