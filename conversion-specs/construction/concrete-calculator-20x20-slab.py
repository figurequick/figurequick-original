SPEC = {
 'slug': 'concrete-calculator-20x20-slab', 'title': "How Many Yards & Bags of Concrete for a 20' × 20' Slab?",
 'seo_title': 'Concrete Calculator for 20\' × 20\' Slab (2026)',
 'desc': 'Instant concrete calculator for a 20x20 ft slab (400 sq ft): see exact cubic yards, 80-lb bags needed, and ready-mix truck cost.',
 'base': 'concrete-calculator',
 'blurb': "Concrete for a 20' × 20' slab (400 sq ft) at 4 in thick — cubic yards, 80-lb bags, and turnkey cost.",
 'fields': [
   {'id': 'length', 'label': 'Slab Length (ft)', 'value': '20'},
   {'id': 'width', 'label': 'Slab Width (ft)', 'value': '20'},
   {'id': 'thickness', 'label': 'Slab Thickness / Depth (in)', 'value': '4'},
   {'id': 'waste', 'label': 'Waste & Spillage Allowance (%)', 'value': '10'},
   {'id': 'truckCost', 'label': 'Ready-Mix Truck Cost Per Cubic Yard ($)', 'value': '165'},
   {'id': 'bagPrice', 'label': '80-lb Premix Bag Price ($)', 'value': '6.5'},
   {'id': 'laborCost', 'label': 'Finishing Labor + Rebar Cost Per Sq Ft ($)', 'value': '4.5'},
 ],
 'test': [
   {'inp': {'length': 20, 'width': 20, 'thickness': 4, 'waste': 10, 'truckCost': 165, 'bagPrice': 6.5, 'laborCost': 4.5},
    'expect': [['Concrete Needed (w/ Waste)', '5.43 Cubic Yds'], ['Pre-Mix Bags Equivalent', '245 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$896.30'], ['Total Installed Turnkey Cost', '$2,696.30']]},
   {'inp': {'length': 25, 'width': 25, 'thickness': 6, 'waste': 8, 'truckCost': 160, 'bagPrice': 6.5, 'laborCost': 5},
    'expect': [['Concrete Needed (w/ Waste)', '12.50 Cubic Yds'], ['Pre-Mix Bags Equivalent', '563 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$2,000.00'], ['Total Installed Turnkey Cost', '$5,125.00']]},
 ],
}

CATKEY = 'construction'
