SPEC = {
 'slug': 'btu-calculator',
 'title': 'BTU Calculator',
 'seo_title': 'BTU Calculator — Heating & Cooling Load',
 'desc': 'Estimate the heating or cooling a room needs in BTUs from its length, width, and ceiling height, using the standard 20 BTU per square foot rule of thumb.',
 'catname': 'Construction & Home Improvement Calculators',
 'catpage': 'construction-calculators.html',
 'niche': 'Construction & Home Improvement',
 'blurb': 'Work out how many BTUs a room needs to heat or cool it.',
 'fields': [
   {'id': 'length', 'label': 'Room length (ft)', 'value': '12'},
   {'id': 'width', 'label': 'Room width (ft)', 'value': '10'},
   {'id': 'height', 'label': 'Ceiling height (ft)', 'value': '8'},
 ],
 'js': r'''function calc(inp){
  var L = Number(inp.length), W = Number(inp.width), H = Number(inp.height);
  if(!(L > 0) || !(W > 0) || !(H > 0)){ return [['Result', 'Please enter positive values for length, width, and ceiling height.']]; }
  var area = L * W;
  var btu = area * 20 * (H / 8);
  return [['Room area (sq ft)', num(area, 2)], ['Estimated heating / cooling (BTU)', num(btu, 2)]];
}''',
 'how': '''<p>A BTU, or British Thermal Unit, is a measure of heating or cooling power, and the quickest way to size a room is the rule of thumb of 20 BTUs per square foot of floor area. Multiply the room's length by its width to get the floor area, then multiply by 20. This calculator also adjusts for ceiling height: the rule assumes a standard 8-foot ceiling, so a taller room needs proportionally more capacity, which is why the result is scaled by the ceiling height divided by 8.</p>
<p>The number you get is an estimate for a standard room with average insulation and a normal amount of windows. A room with large windows, poor insulation, a sunny south-facing wall, or a lot of people and appliances in it will need more capacity, while a well-insulated interior room may need less. The result is a starting point for choosing a heater or air conditioner, not a substitute for a professional load calculation.</p>
<p>When shopping, compare the BTU rating on the unit with your estimate and round up to the nearest available size rather than down. A slightly oversized heater or air conditioner handles the hottest and coldest days more comfortably than one that is always running at its limit.</p>
<p>Example: A room 12 feet long, 10 feet wide, with an 8-foot ceiling has 120 square feet of floor area and needs about 2,400 BTU of heating or cooling.</p>''',
 'test': [
   {'inp': {'length': 12, 'width': 10, 'height': 8},
    'expect': [['Room area (sq ft)', '120.00'], ['Estimated heating / cooling (BTU)', '2,400.00']]},
   {'inp': {'length': 15, 'width': 12, 'height': 10},
    'expect': [['Room area (sq ft)', '180.00'], ['Estimated heating / cooling (BTU)', '4,500.00']]},
   {'inp': {'length': 20, 'width': 15, 'height': 9},
    'expect': [['Room area (sq ft)', '300.00'], ['Estimated heating / cooling (BTU)', '6,750.00']]},
 ],
}

CATKEY = 'construction'
