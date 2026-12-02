SPEC = {
 'slug': 'roofing-calculator', 'title': 'Roofing Calculator',
 'seo_title': 'Roofing Squares Calculator (2026)',
 'desc': 'Convert house footprint sq ft into sloped roof area, roofing squares (100 sq ft), shingle bundles (3/sq), and full roof replacement cost.',
 'catname': 'Construction & Home Improvement Calculators', 'catpage': 'construction-calculators.html',
 'niche': 'Construction & Home Improvement',
 'blurb': 'Turn a house footprint into roofing squares, shingle bundles, and a full replacement cost — pitch and waste included.',
 'fields': [
   {'id': 'footprint', 'label': 'Building Ground Footprint (sq ft)', 'value': '2000', 'step': 100},
   {'id': 'pitch', 'label': 'Roof Pitch (Slope Multiplier)', 'type': 'select', 'value': '1.118',
    'options': [[1.054, 'Low Pitch 4/12 (1.054x)'], [1.118, 'Medium Pitch 6/12 (1.118x)'],
                [1.202, 'Steep Pitch 8/12 (1.202x)'], [1.302, 'Very Steep 10/12 (1.302x)'],
                [1.414, 'Mansard / 12/12 (1.414x)']]},
   {'id': 'waste', 'label': 'Ridge, Hip & Valley Waste Factor (%)', 'value': '12', 'step': 1},
   {'id': 'bundleCost', 'label': 'Cost Per Bundle of Shingles ($)', 'value': '42', 'step': 2},
   {'id': 'laborCost', 'label': 'Labor, Underlayment & Tear-Off Per Square ($)', 'value': '260', 'step': 10},
 ],
 'js': r'''
function calc(inp){
  var a = inp.footprint, r = parseFloat(inp.pitch), i = inp.waste,
      n = inp.bundleCost, c = inp.laborCost;
  var t = a * r;
  var s = t * (1 + i / 100);
  var l = s / 100;
  var o = Math.ceil(l * 3);
  var u = o * n;
  var d = l * c;
  var b = u + d;
  return [['Total Roofing Squares', num(l, 1) + ' Squares'],
          ['Shingle Bundles Needed', num0(o) + ' Bundles'],
          ['Shingle Material Cost', money(u)],
          ['Total Turnkey Roof Estimate', money(b)],
          ['Roofing takeoff', {table: {headers: ['Roofing Takeoff Component', 'Measurement / Qty', 'Unit Rate', 'Total Estimate'], rows: [
            ['Flat Footprint × Pitch (' + r + 'x)', num0(t) + ' sq ft', 'Before waste', num(t / 100, 1) + ' net squares'],
            ['Gross Roof Area (+' + i + '% Waste)', num0(s) + ' sq ft', num(l, 1) + ' squares', 'Order quantity'],
            ['Architectural Shingles (3 Bundles/Sq)', num0(o) + ' bundles', money(n) + '/bundle', money(u)],
            ['Tear-Off, Underlayment, Flashing & Labor', num(l, 1) + ' squares', money(c) + '/square', money(d)],
            ['Total Roof Replacement Estimate', num(l, 1) + ' squares', money(b / Math.max(1, s)) + '/sq ft', money(b)]]}}]];
}
''',
 'how': '''<p>A roof is bigger than the footprint of the house it covers, because the slope stretches the surface. The formula is Roofing Squares = [(Footprint Sq Ft × Roof Pitch Multiplier) × (1 + Waste %)] ÷ 100. One roofing square is 100 square feet of roof surface. The pitch multiplier turns a flat footprint into sloped area — a 4/12 pitch is 1.054x, a common 6/12 pitch is 1.118x, an 8/12 pitch is 1.202x, and a steep 12/12 mansard is 1.414x.</p>
<p>Shingles are sold by the bundle, with 3 bundles per square, and the bundle count is always rounded up — a half bundle cannot be ordered and the extra covers starter strips and ridge caps. Shingle material cost is bundles times the price per bundle. Tear-off, underlayment, flashing, and labor are charged per square, so the turnkey estimate is material plus labor per square times the number of squares.</p>
<p>Use about 10% waste for a simple gable roof and 15% for a roof with hips, valleys, and dormers, where every cut leaves a scrap. Include the roof overhangs in the footprint — roughly 100 to 150 extra square feet — and get the pitch right: a steep roof can have 20% to 40% more surface than the footprint it covers, which is the most common reason a roofing estimate comes in low.</p>
<p>Example: A 2,000 sq ft footprint with a 6/12 pitch (1.118x) and 12% waste needs 25.0 roofing squares and 76 shingle bundles, at a material cost of $3,192.00 and a total turnkey estimate of $9,703.23.</p>''',
 'test': [
   {'inp': {'footprint': 2000, 'pitch': '1.118', 'waste': 12, 'bundleCost': 42, 'laborCost': 260},
    'expect': [['Total Roofing Squares', '25.0 Squares'], ['Shingle Bundles Needed', '76 Bundles'],
               ['Shingle Material Cost', '$3,192.00'], ['Total Turnkey Roof Estimate', '$9,703.23']]},
   {'inp': {'footprint': 2600, 'pitch': '1.202', 'waste': 15, 'bundleCost': 45, 'laborCost': 290},
    'expect': [['Total Roofing Squares', '35.9 Squares'], ['Shingle Bundles Needed', '108 Bundles'],
               ['Shingle Material Cost', '$4,860.00'], ['Total Turnkey Roof Estimate', '$15,282.54']]},
 ],
}

CATKEY = 'construction'
