SPEC = {
 'slug': 'concrete-calculator-40x60-slab', 'title': "How Many Yards & Bags of Concrete for a 40' × 60' Slab?",
 'seo_title': 'Concrete Calculator for 40\' × 60\' Slab (2026)',
 'desc': 'Instant concrete calculator for a 40x60 ft slab (2400 sq ft): see exact cubic yards, 80-lb bags needed, and ready-mix truck cost.',
 'base': 'concrete-calculator',
 'blurb': "Concrete for a 40' × 60' slab (2400 sq ft) at 4 in thick — cubic yards, 80-lb bags, and turnkey cost.",
 'fields': [
   {'id': 'length', 'label': 'Slab Length (ft)', 'value': '40'},
   {'id': 'width', 'label': 'Slab Width (ft)', 'value': '60'},
   {'id': 'thickness', 'label': 'Slab Thickness / Depth (in)', 'value': '4'},
   {'id': 'waste', 'label': 'Waste & Spillage Allowance (%)', 'value': '10'},
   {'id': 'truckCost', 'label': 'Ready-Mix Truck Cost Per Cubic Yard ($)', 'value': '165'},
   {'id': 'bagPrice', 'label': '80-lb Premix Bag Price ($)', 'value': '6.5'},
   {'id': 'laborCost', 'label': 'Finishing Labor + Rebar Cost Per Sq Ft ($)', 'value': '4.5'},
 ],
 'test': [
   {'inp': {'length': 40, 'width': 60, 'thickness': 4, 'waste': 10, 'truckCost': 165, 'bagPrice': 6.5, 'laborCost': 4.5},
    'expect': [['Concrete Needed (w/ Waste)', '32.59 Cubic Yds'], ['Pre-Mix Bags Equivalent', '1,467 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$5,377.78'], ['Total Installed Turnkey Cost', '$16,177.78']]},
   {'inp': {'length': 45, 'width': 65, 'thickness': 6, 'waste': 8, 'truckCost': 160, 'bagPrice': 6.5, 'laborCost': 5},
    'expect': [['Concrete Needed (w/ Waste)', '58.50 Cubic Yds'], ['Pre-Mix Bags Equivalent', '2,633 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$9,360.00'], ['Total Installed Turnkey Cost', '$23,985.00']]},
 ],
}

CATKEY = 'construction'
