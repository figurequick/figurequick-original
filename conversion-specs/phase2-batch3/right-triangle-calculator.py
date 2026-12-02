SPEC = {
 'slug': 'right-triangle-calculator',
 'title': 'Right Triangle Calculator',
 'desc': 'Solve a right triangle from two known values: find the missing side and both acute angles.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the missing side and angles of a right triangle.',
 'fields': [
   {'id': 'known', 'label': 'Known values', 'type': 'select', 'value': 'legs', 'options': [['legs', 'Two legs (a and b)'], ['leghyp', 'Leg a and hypotenuse (c)']]},
   {'id': 'a', 'label': 'Side a', 'value': '3'},
   {'id': 'b', 'label': 'Side b', 'value': '4'},
   {'id': 'c', 'label': 'Hypotenuse (c)', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  var a = Number(inp.a), b = Number(inp.b), c = Number(inp.c), missing = 0, angA = 0, angB = 0;
  if(inp.known === 'legs'){
    if(a <= 0 || b <= 0){ return [['Result', 'Enter positive lengths for sides a and b']]; }
    missing = Math.sqrt(a * a + b * b);
    angA = Math.atan(a / b) * 180 / Math.PI;
    angB = 90 - angA;
  } else {
    if(c <= a || a <= 0 || c <= 0){ return [['Result', 'The hypotenuse must be longer than side a']]; }
    missing = Math.sqrt(c * c - a * a);
    angA = Math.asin(a / c) * 180 / Math.PI;
    angB = 90 - angA;
  }
  return [['Missing side', num(missing, 2)], ['Angle A (\u00b0)', num(angA, 2)], ['Angle B (\u00b0)', num(angB, 2)]];
}''',
 'how': '''<p>A right triangle has one 90-degree angle, and its other two angles always add up to 90 degrees. Give the calculator any two known values — two legs, or one leg and the hypotenuse — and it finds the missing side with the Pythagorean theorem, then works out both acute angles with inverse trigonometry.</p>
<p>The angles come from the ratios of the sides. The angle opposite side a has a tangent of a / b when both legs are known, or a sine of a / c when the hypotenuse is known. Once one acute angle is known, the other is simply 90 degrees minus that angle, since all three angles in any triangle add up to 180.</p>
<p>A practical use is finding the height of something you cannot climb. Measure the distance to its base and the angle up to its top, and the height follows from the tangent of that angle times the distance — the same triangle math surveyors use every day.</p>
<p>Example: A right triangle with legs of 3 and 4 has a hypotenuse of 5.00, with angles of 36.87° and 53.13°.</p>''',
 'test': [
   {'inp': {'known': 'legs', 'a': 3, 'b': 4, 'c': 5},
    'expect': [['Missing side', '5.00'], ['Angle A (\u00b0)', '36.87'], ['Angle B (\u00b0)', '53.13']]},
   {'inp': {'known': 'leghyp', 'a': 5, 'b': 4, 'c': 13},
    'expect': [['Missing side', '12.00'], ['Angle A (\u00b0)', '22.62'], ['Angle B (\u00b0)', '67.38']]},
   {'inp': {'known': 'legs', 'a': 5, 'b': 12, 'c': 13},
    'expect': [['Missing side', '13.00'], ['Angle A (\u00b0)', '22.62'], ['Angle B (\u00b0)', '67.38']]},
 ],
}

CATKEY = 'ecommerce'
