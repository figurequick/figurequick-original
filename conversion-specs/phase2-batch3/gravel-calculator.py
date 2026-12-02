SPEC = {
 'slug': 'gravel-calculator',
 'title': 'Gravel Calculator',
 'desc': 'Work out how much gravel you need for a driveway, path, or patio from its length, width, and depth, in cubic feet, cubic yards, and tons.',
 'catname': 'Construction & Home Improvement Calculators',
 'catpage': 'construction-calculators.html',
 'niche': 'Construction & Home Improvement',
 'blurb': 'Find how much gravel a driveway, path, or patio needs.',
 'fields': [
   {'id': 'length', 'label': 'Length (ft)', 'value': '10'},
   {'id': 'width', 'label': 'Width (ft)', 'value': '10'},
   {'id': 'depth', 'label': 'Depth (in)', 'value': '4'},
 ],
 'js': r'''function calc(inp){
  var L = Number(inp.length), W = Number(inp.width), D = Number(inp.depth);
  if(!(L > 0) || !(W > 0) || !(D > 0)){ return [['Result', 'Please enter positive values for length, width, and depth.']]; }
  var cuFt = L * W * (D / 12);
  var cuYd = cuFt / 27;
  var tons = cuYd * 1.4;
  return [['Volume (cubic feet)', num(cuFt, 2)], ['Volume (cubic yards)', num(cuYd, 2)], ['Weight (tons)', num(tons, 2)]];
}''',
 'how': '''<p>Gravel is sold by volume, usually by the cubic yard, and sometimes by weight in tons. Multiply the length by the width to get the area, then multiply by the depth — converted from inches to feet by dividing by 12 — to get cubic feet. Divide by 27 to convert cubic feet to cubic yards, since a cubic yard is 3 feet by 3 feet by 3 feet.</p>
<p>To estimate the weight, this calculator uses the standard estimate that one cubic yard of gravel weighs about 1.4 tons. The exact weight varies with the type of stone and how wet it is, so treat the tons figure as a planning estimate for ordering and delivery, not an exact scale weight.</p>
<p>Order a little extra, around 5 to 10 percent more than the calculator shows, to cover uneven ground, compaction, and spreading losses. For a driveway, a depth of 4 inches is a common choice over a prepared base; a thinner layer works for a footpath but will not hold up under vehicle traffic.</p>
<p>Example: A 10-foot by 10-foot area covered 4 inches deep needs 33.33 cubic feet of gravel, or 1.23 cubic yards weighing 1.73 tons.</p>''',
 'test': [
   {'inp': {'length': 10, 'width': 10, 'depth': 4},
    'expect': [['Volume (cubic feet)', '33.33'], ['Volume (cubic yards)', '1.23'], ['Weight (tons)', '1.73']]},
   {'inp': {'length': 20, 'width': 15, 'depth': 6},
    'expect': [['Volume (cubic feet)', '150.00'], ['Volume (cubic yards)', '5.56'], ['Weight (tons)', '7.78']]},
   {'inp': {'length': 12, 'width': 8, 'depth': 3},
    'expect': [['Volume (cubic feet)', '24.00'], ['Volume (cubic yards)', '0.89'], ['Weight (tons)', '1.24']]},
 ],
}

CATKEY = 'construction'
