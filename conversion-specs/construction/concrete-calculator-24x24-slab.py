SPEC = {
 'slug': 'concrete-calculator-24x24-slab', 'title': "How Many Yards & Bags of Concrete for a 24' × 24' Slab?",
 'seo_title': 'Concrete Calculator for 24\' × 24\' Slab (2026)',
 'desc': 'Instant concrete calculator for a 24x24 ft slab (576 sq ft): see exact cubic yards, 80-lb bags needed, and ready-mix truck cost.',
 'base': 'concrete-calculator',
 'blurb': "Concrete for a 24' × 24' slab (576 sq ft) at 4 in thick — cubic yards, 80-lb bags, and turnkey cost.",
 'fields': [
   {'id': 'length', 'label': 'Slab Length (ft)', 'value': '24'},
   {'id': 'width', 'label': 'Slab Width (ft)', 'value': '24'},
   {'id': 'thickness', 'label': 'Slab Thickness / Depth (in)', 'value': '4'},
   {'id': 'waste', 'label': 'Waste & Spillage Allowance (%)', 'value': '10'},
   {'id': 'truckCost', 'label': 'Ready-Mix Truck Cost Per Cubic Yard ($)', 'value': '165'},
   {'id': 'bagPrice', 'label': '80-lb Premix Bag Price ($)', 'value': '6.5'},
   {'id': 'laborCost', 'label': 'Finishing Labor + Rebar Cost Per Sq Ft ($)', 'value': '4.5'},
 ],
 'test': [
   {'inp': {'length': 24, 'width': 24, 'thickness': 4, 'waste': 10, 'truckCost': 165, 'bagPrice': 6.5, 'laborCost': 4.5},
    'expect': [['Concrete Needed (w/ Waste)', '7.82 Cubic Yds'], ['Pre-Mix Bags Equivalent', '353 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$1,290.67'], ['Total Installed Turnkey Cost', '$3,882.67']]},
   {'inp': {'length': 29, 'width': 29, 'thickness': 6, 'waste': 8, 'truckCost': 160, 'bagPrice': 6.5, 'laborCost': 5},
    'expect': [['Concrete Needed (w/ Waste)', '16.82 Cubic Yds'], ['Pre-Mix Bags Equivalent', '757 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$2,691.20'], ['Total Installed Turnkey Cost', '$6,896.20']]},
 ],
}

CATKEY = 'construction'
