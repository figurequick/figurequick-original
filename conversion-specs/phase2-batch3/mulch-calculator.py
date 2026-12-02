SPEC = {
 'slug': 'mulch-calculator',
 'title': 'Mulch Calculator',
 'desc': 'Work out how much mulch you need for a garden bed from its length, width, and depth, in cubic feet, cubic yards, and standard 2 cubic foot bags.',
 'catname': 'Construction & Home Improvement Calculators',
 'catpage': 'construction-calculators.html',
 'niche': 'Construction & Home Improvement',
 'blurb': 'Find how much mulch a garden bed needs, in bulk or by the bag.',
 'fields': [
   {'id': 'length', 'label': 'Length (ft)', 'value': '20'},
   {'id': 'width', 'label': 'Width (ft)', 'value': '10'},
   {'id': 'depth', 'label': 'Depth (in)', 'value': '3'},
 ],
 'js': r'''function calc(inp){
  var L = Number(inp.length), W = Number(inp.width), D = Number(inp.depth);
  if(!(L > 0) || !(W > 0) || !(D > 0)){ return [['Result', 'Please enter positive values for length, width, and depth.']]; }
  var cuFt = L * W * (D / 12);
  var cuYd = cuFt / 27;
  var bags = Math.ceil(cuFt / 2);
  return [['Volume (cubic feet)', num(cuFt, 2)], ['Volume (cubic yards)', num(cuYd, 2)], ['Bags needed (2 cu ft bags)', num0(bags)]];
}''',
 'how': '''<p>Mulch is sold by volume, in bulk by the cubic yard or in bags that usually hold 2 cubic feet each. Multiply the bed's length by its width to get the area, then multiply by the depth — converted from inches to feet by dividing by 12 — to get cubic feet. Divide by 27 for cubic yards, or divide by 2 and round up for the number of standard 2 cubic foot bags.</p>
<p>The bag count is rounded up because you cannot buy part of a bag, and it is better to have a little mulch left over than to run short halfway through a bed. If your bags are a different size, divide the cubic feet by that bag size instead.</p>
<p>For most garden beds, a depth of 2 to 3 inches is enough to hold in moisture and keep weeds down. Piling mulch deeper than 4 inches, or heaping it against the trunk of a tree or shrub, can trap too much moisture and cause rot, so keep it a few inches away from stems and trunks.</p>
<p>Example: A 20-foot by 10-foot bed mulched 3 inches deep needs 50.00 cubic feet of mulch, or 1.85 cubic yards — 25 bags of 2 cubic feet each.</p>''',
 'test': [
   {'inp': {'length': 20, 'width': 10, 'depth': 3},
    'expect': [['Volume (cubic feet)', '50.00'], ['Volume (cubic yards)', '1.85'], ['Bags needed (2 cu ft bags)', '25']]},
   {'inp': {'length': 30, 'width': 12, 'depth': 2},
    'expect': [['Volume (cubic feet)', '60.00'], ['Volume (cubic yards)', '2.22'], ['Bags needed (2 cu ft bags)', '30']]},
   {'inp': {'length': 15, 'width': 8, 'depth': 4},
    'expect': [['Volume (cubic feet)', '40.00'], ['Volume (cubic yards)', '1.48'], ['Bags needed (2 cu ft bags)', '20']]},
 ],
}

CATKEY = 'construction'
