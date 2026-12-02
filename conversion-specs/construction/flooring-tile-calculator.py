SPEC = {
 'slug': 'flooring-tile-calculator', 'title': 'Flooring & Tile Calculator',
 'seo_title': 'Flooring & Tile Calculator (2026)',
 'desc': 'Calculate net room sq ft, pattern/cut waste allowance, exact full cartons to purchase, and total material + installation labor cost.',
 'catname': 'Construction & Home Improvement Calculators', 'catpage': 'construction-calculators.html',
 'niche': 'Construction & Home Improvement',
 'blurb': 'Net room area, waste allowance, full cartons to buy, and installed cost for flooring or tile.',
 'fields': [
   {'id': 'length', 'label': 'Room Length (ft)', 'value': '18', 'step': 1},
   {'id': 'width', 'label': 'Room Width (ft)', 'value': '22', 'step': 1},
   {'id': 'waste', 'label': 'Cut & Pattern Waste Factor (%)', 'value': '10', 'step': 1},
   {'id': 'coverage', 'label': 'Sq Ft Coverage Per Box/Carton (sq ft)', 'value': '23.6', 'step': 0.5},
   {'id': 'boxPrice', 'label': 'Price Per Box of Flooring/Tile ($)', 'value': '68', 'step': 2},
   {'id': 'laborCost', 'label': 'Installation Labor + Prep Per Sq Ft ($)', 'value': '3.25', 'step': 0.25},
 ],
 'js': r'''
function calc(inp){
  var a = inp.length, r = inp.width, i = inp.waste,
      n = Math.max(1, inp.coverage), c = inp.boxPrice, t = inp.laborCost;
  var s = a * r;
  var l = s * (1 + i / 100);
  var o = Math.ceil(l / n);
  var u = o * n;
  var d = o * c;
  var b = s * t;
  var p = d + b;
  return [['Boxes / Cartons to Order', num0(o) + ' Boxes'],
          ['Total Area + ' + i + '% Waste', num(l, 1) + ' sq ft'],
          ['Flooring Material Cost', money(d)],
          ['Total Material + Installation', money(p)],
          ['Flooring takeoff', {table: {headers: ['Flooring Takeoff Item', 'Quantity', 'Rate', 'Extended Cost'], rows: [
            ['Net Room Area (' + a + "' × " + r + "')", num0(s) + ' sq ft', 'Exact room footprint', '-'],
            ['Gross Area Required (+' + i + '% Waste)', num(l, 1) + ' sq ft', n + ' sq ft per box', num0(o) + ' boxes (rounded up)'],
            ['Flooring / Tile Cartons', num0(o) + ' boxes', money(c) + '/box', money(d)],
            ['Installation Labor & Underlayment', num0(s) + ' sq ft', money(t) + '/sq ft', money(b)],
            ['Total Installed Project Cost', num0(s) + ' sq ft', money(s > 0 ? p / s : 0) + '/sq ft', money(p)]]}}]];
}
''',
 'how': '''<p>Ordering flooring starts with the net room area — length times width — then adds a waste allowance for cuts, pattern matching, and damaged pieces. The formula is Boxes Required = CEILING([Length × Width × (1 + Waste %)] ÷ Sq Ft Per Box). The result is always rounded up to whole cartons, because flooring is sold by the box and a partial box cannot be ordered.</p>
<p>Material cost is simply the number of boxes times the price per box, and the covered area of those boxes is always a little more than the gross area you need — that leftover is your repair stock. Installation labor is charged on the net room area, not the gross area, since the installer is not laying the waste pieces. The total installed cost is material plus labor.</p>
<p>Use a 10% waste factor for a straight lay and 15% for herringbone or diagonal tile, where every angled cut leaves a scrap. Check the actual coverage printed on the box rather than assuming it — coverage varies by plank and tile size — and keep at least one spare box from the same dye lot for future repairs, because a later batch can be a slightly different shade.</p>
<p>Example: An 18 ft by 22 ft room with a 10% waste allowance, 23.6 sq ft per box, and boxes at $68 each needs 19 boxes covering 435.6 sq ft, at a material cost of $1,292.00 and a total installed cost of $2,579.00.</p>''',
 'test': [
   {'inp': {'length': 18, 'width': 22, 'waste': 10, 'coverage': 23.6, 'boxPrice': 68, 'laborCost': 3.25},
    'expect': [['Boxes / Cartons to Order', '19 Boxes'], ['Total Area + 10% Waste', '435.6 sq ft'],
               ['Flooring Material Cost', '$1,292.00'], ['Total Material + Installation', '$2,579.00']]},
   {'inp': {'length': 12, 'width': 14, 'waste': 15, 'coverage': 15, 'boxPrice': 54, 'laborCost': 7.5},
    'expect': [['Boxes / Cartons to Order', '13 Boxes'], ['Total Area + 15% Waste', '193.2 sq ft'],
               ['Flooring Material Cost', '$702.00'], ['Total Material + Installation', '$1,962.00']]},
 ],
}

CATKEY = 'construction'
