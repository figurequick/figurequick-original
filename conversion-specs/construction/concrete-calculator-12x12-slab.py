SPEC = {
 'slug': 'concrete-calculator-12x12-slab', 'title': "How Many Yards & Bags of Concrete for a 12' × 12' Slab?",
 'seo_title': 'Concrete Calculator for 12\' × 12\' Slab (2026)',
 'desc': 'Instant concrete calculator for a 12x12 ft slab (144 sq ft): see exact cubic yards, 80-lb bags needed, and ready-mix truck cost.',
 'base': 'concrete-calculator',
 'blurb': "Concrete for a 12' × 12' slab (144 sq ft) at 4 in thick — cubic yards, 80-lb bags, and turnkey cost.",
 'fields': [
   {'id': 'length', 'label': 'Slab Length (ft)', 'value': '12'},
   {'id': 'width', 'label': 'Slab Width (ft)', 'value': '12'},
   {'id': 'thickness', 'label': 'Slab Thickness / Depth (in)', 'value': '4'},
   {'id': 'waste', 'label': 'Waste & Spillage Allowance (%)', 'value': '10'},
   {'id': 'truckCost', 'label': 'Ready-Mix Truck Cost Per Cubic Yard ($)', 'value': '165'},
   {'id': 'bagPrice', 'label': '80-lb Premix Bag Price ($)', 'value': '6.5'},
   {'id': 'laborCost', 'label': 'Finishing Labor + Rebar Cost Per Sq Ft ($)', 'value': '4.5'},
 ],
 'test': [
   {'inp': {'length': 12, 'width': 12, 'thickness': 4, 'waste': 10, 'truckCost': 165, 'bagPrice': 6.5, 'laborCost': 4.5},
    'expect': [['Concrete Needed (w/ Waste)', '1.96 Cubic Yds'], ['Pre-Mix Bags Equivalent', '89 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$322.67'], ['Total Installed Turnkey Cost', '$970.67']]},
   {'inp': {'length': 17, 'width': 17, 'thickness': 6, 'waste': 8, 'truckCost': 160, 'bagPrice': 6.5, 'laborCost': 5},
    'expect': [['Concrete Needed (w/ Waste)', '5.78 Cubic Yds'], ['Pre-Mix Bags Equivalent', '261 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$924.80'], ['Total Installed Turnkey Cost', '$2,369.80']]},
 ],
}

CATKEY = 'construction'
