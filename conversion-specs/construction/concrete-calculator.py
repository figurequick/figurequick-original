SPEC = {
 'slug': 'concrete-calculator', 'title': 'Concrete Calculator',
 'seo_title': 'Concrete Slab Calculator (2026)',
 'desc': 'Calculate exact cubic yards of ready-mix concrete, 80-lb vs 60-lb premix bags, waste factor, and turnkey slab finishing cost.',
 'catname': 'Other Calculators', 'catpage': 'other-calculators.html',
 'blurb': 'Cubic yards, 80-lb and 60-lb bags, and turnkey cost for any concrete slab — length, width, depth, and waste included.',
 'fields': [
   {'id': 'length', 'label': 'Slab Length (ft)', 'value': '24', 'step': 1},
   {'id': 'width', 'label': 'Slab Width (ft)', 'value': '24', 'step': 1},
   {'id': 'thickness', 'label': 'Slab Thickness / Depth (in)', 'value': '4', 'step': 0.5},
   {'id': 'waste', 'label': 'Waste & Spillage Allowance (%)', 'value': '10', 'step': 1},
   {'id': 'truckCost', 'label': 'Ready-Mix Truck Cost Per Cubic Yard ($)', 'value': '165', 'step': 5},
   {'id': 'bagPrice', 'label': '80-lb Premix Bag Price ($)', 'value': '6.5', 'step': 0.25},
   {'id': 'laborCost', 'label': 'Finishing Labor + Rebar Cost Per Sq Ft ($)', 'value': '4.5', 'step': 0.25},
 ],
 'js': r'''
function calc(inp){
  var a = inp.length, r = inp.width, i = inp.thickness, n = inp.waste,
      c = inp.truckCost, t = inp.bagPrice, s = inp.laborCost;
  var l = a * r;
  var o = l * (i / 12) * (1 + n / 100);
  var u = o / 27;
  var d = Math.ceil(o / 0.6);
  var b = Math.ceil(o / 0.45);
  var p = u * c;
  var x = d * t;
  var g = l * s;
  var v = p + g;
  return [['Concrete Needed (w/ Waste)', num(u, 2) + ' Cubic Yds'],
          ['Pre-Mix Bags Equivalent', num0(d) + ' Bags (80 lb)'],
          ['Ready-Mix Truck Material Cost', money(p)],
          ['Total Installed Turnkey Cost', money(v)],
          ['Concrete takeoff', {table: {headers: ['Concrete Takeoff Item', 'Quantity', 'Unit Price', 'Total Cost'], rows: [
            ['Slab Footprint (' + a + "' × " + r + "' × " + i + '")', num0(l) + ' sq ft', 'Includes ' + n + '% waste', num(o, 1) + ' cubic feet'],
            ['Option A: Ready-Mix Truck Delivery', num(u, 2) + ' cubic yards', money(c) + '/yd³', money(p)],
            ['Option B: 80-lb Concrete Bags (0.60 ft³/bag)', num0(d) + ' bags', money(t) + '/bag', money(x)],
            ['Forming, Rebar & Finishing Labor', num0(l) + ' sq ft', money(s) + '/sq ft', money(g)],
            ['Total Turnkey Slab Estimate (Truck + Labor)', num0(l) + ' sq ft', money(l > 0 ? v / l : 0) + '/sq ft', money(v)]]}}]];
}
''',
 'how': '''<p>A concrete slab is a rectangular box, so its volume is length × width × depth — but the depth is usually given in inches while the volume is sold in cubic yards. The formula is Cubic Yards = [Length (ft) × Width (ft) × (Depth (in) ÷ 12)] ÷ 27 × (1 + Waste %), because there are 27 cubic feet in one cubic yard and the depth must be converted from inches to feet first. A 10% waste allowance covers spillage, an uneven subgrade, and over-excavation.</p>
<p>For a do-it-yourself pour, each 80-lb premix bag yields about 0.60 cubic feet of concrete and each 60-lb bag about 0.45 cubic feet, so the bag count is the total cubic feet (including waste) divided by the yield per bag, always rounded up — you cannot buy part of a bag. The ready-mix truck price is the cubic yards times the cost per yard, and the turnkey total adds forming, rebar, and finishing labor per square foot.</p>
<p>Use a 4-inch slab for patios and walkways and a 5- to 6-inch slab for driveways or anything carrying heavy vehicles. Once a pour passes about 1.5 cubic yards, a ready-mix truck is almost always cheaper than bags — and far faster — because mixing dozens of 80-lb bags by hand costs a full day of labor.</p>
<p>Example: A 24 ft by 24 ft slab, 4 in thick, with a 10% waste allowance needs 7.82 cubic yards of concrete — 353 80-lb bags — at a ready-mix material cost of $1,290.67 and a total installed cost of $3,882.67.</p>''',
 'test': [
   {'inp': {'length': 24, 'width': 24, 'thickness': 4, 'waste': 10, 'truckCost': 165, 'bagPrice': 6.5, 'laborCost': 4.5},
    'expect': [['Concrete Needed (w/ Waste)', '7.82 Cubic Yds'], ['Pre-Mix Bags Equivalent', '353 Bags (80 lb)'],
               ['Ready-Mix Truck Material Cost', '$1,290.67'], ['Total Installed Turnkey Cost', '$3,882.67']]},
   {'inp': {'length': 30, 'width': 40, 'thickness': 6, 'waste': 8, 'truckCost': 160, 'bagPrice': 6.5, 'laborCost': 5},
    'expect': [['Concrete Needed (w/ Waste)', '24.00 Cubic Yds'], ['Pre-Mix Bags Equivalent', '1,080 Bags (80 lb)'],
               ['Ready-Mix Truck Material Cost', '$3,840.00'], ['Total Installed Turnkey Cost', '$9,840.00']]},
 ],
}

CATKEY = 'construction'
