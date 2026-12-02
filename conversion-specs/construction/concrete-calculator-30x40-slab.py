SPEC = {
 'slug': 'concrete-calculator-30x40-slab', 'title': "How Many Yards & Bags of Concrete for a 30' × 40' Slab?",
 'seo_title': 'Concrete Calculator for 30\' × 40\' Slab (2026)',
 'desc': 'Instant concrete calculator for a 30x40 ft slab (1200 sq ft): see exact cubic yards, 80-lb bags needed, and ready-mix truck cost.',
 'base': 'concrete-calculator',
 'blurb': "Concrete for a 30' × 40' slab (1200 sq ft) at 4 in thick — cubic yards, 80-lb bags, and turnkey cost.",
 'fields': [
   {'id': 'length', 'label': 'Slab Length (ft)', 'value': '30'},
   {'id': 'width', 'label': 'Slab Width (ft)', 'value': '40'},
   {'id': 'thickness', 'label': 'Slab Thickness / Depth (in)', 'value': '4'},
   {'id': 'waste', 'label': 'Waste & Spillage Allowance (%)', 'value': '10'},
   {'id': 'truckCost', 'label': 'Ready-Mix Truck Cost Per Cubic Yard ($)', 'value': '165'},
   {'id': 'bagPrice', 'label': '80-lb Premix Bag Price ($)', 'value': '6.5'},
   {'id': 'laborCost', 'label': 'Finishing Labor + Rebar Cost Per Sq Ft ($)', 'value': '4.5'},
 ],
 'test': [
   {'inp': {'length': 30, 'width': 40, 'thickness': 4, 'waste': 10, 'truckCost': 165, 'bagPrice': 6.5, 'laborCost': 4.5},
    'expect': [['Concrete Needed (w/ Waste)', '16.30 Cubic Yds'], ['Pre-Mix Bags Equivalent', '734 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$2,688.89'], ['Total Installed Turnkey Cost', '$8,088.89']]},
   {'inp': {'length': 35, 'width': 45, 'thickness': 6, 'waste': 8, 'truckCost': 160, 'bagPrice': 6.5, 'laborCost': 5},
    'expect': [['Concrete Needed (w/ Waste)', '31.50 Cubic Yds'], ['Pre-Mix Bags Equivalent', '1,418 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$5,040.00'], ['Total Installed Turnkey Cost', '$12,915.00']]},
 ],
}

CATKEY = 'construction'
