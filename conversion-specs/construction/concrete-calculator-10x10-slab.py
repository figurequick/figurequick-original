SPEC = {
 'slug': 'concrete-calculator-10x10-slab', 'title': "How Many Yards & Bags of Concrete for a 10' × 10' Slab?",
 'seo_title': 'Concrete Calculator for 10\' × 10\' Slab (2026)',
 'desc': 'Instant concrete calculator for a 10x10 ft slab (100 sq ft): see exact cubic yards, 80-lb bags needed, and ready-mix truck cost.',
 'base': 'concrete-calculator',
 'blurb': "Concrete for a 10' × 10' slab (100 sq ft) at 4 in thick — cubic yards, 80-lb bags, and turnkey cost.",
 'fields': [
   {'id': 'length', 'label': 'Slab Length (ft)', 'value': '10'},
   {'id': 'width', 'label': 'Slab Width (ft)', 'value': '10'},
   {'id': 'thickness', 'label': 'Slab Thickness / Depth (in)', 'value': '4'},
   {'id': 'waste', 'label': 'Waste & Spillage Allowance (%)', 'value': '10'},
   {'id': 'truckCost', 'label': 'Ready-Mix Truck Cost Per Cubic Yard ($)', 'value': '165'},
   {'id': 'bagPrice', 'label': '80-lb Premix Bag Price ($)', 'value': '6.5'},
   {'id': 'laborCost', 'label': 'Finishing Labor + Rebar Cost Per Sq Ft ($)', 'value': '4.5'},
 ],
 'test': [
   {'inp': {'length': 10, 'width': 10, 'thickness': 4, 'waste': 10, 'truckCost': 165, 'bagPrice': 6.5, 'laborCost': 4.5},
    'expect': [['Concrete Needed (w/ Waste)', '1.36 Cubic Yds'], ['Pre-Mix Bags Equivalent', '62 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$224.07'], ['Total Installed Turnkey Cost', '$674.07']]},
   {'inp': {'length': 15, 'width': 15, 'thickness': 6, 'waste': 8, 'truckCost': 160, 'bagPrice': 6.5, 'laborCost': 5},
    'expect': [['Concrete Needed (w/ Waste)', '4.50 Cubic Yds'], ['Pre-Mix Bags Equivalent', '203 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$720.00'], ['Total Installed Turnkey Cost', '$1,845.00']]},
 ],
}

CATKEY = 'construction'
