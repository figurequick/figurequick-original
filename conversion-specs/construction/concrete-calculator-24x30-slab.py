SPEC = {
 'slug': 'concrete-calculator-24x30-slab', 'title': "How Many Yards & Bags of Concrete for a 24' × 30' Slab?",
 'seo_title': 'Concrete Calculator for 24\' × 30\' Slab (2026)',
 'desc': 'Instant concrete calculator for a 24x30 ft slab (720 sq ft): see exact cubic yards, 80-lb bags needed, and ready-mix truck cost.',
 'base': 'concrete-calculator',
 'blurb': "Concrete for a 24' × 30' slab (720 sq ft) at 4 in thick — cubic yards, 80-lb bags, and turnkey cost.",
 'fields': [
   {'id': 'length', 'label': 'Slab Length (ft)', 'value': '24'},
   {'id': 'width', 'label': 'Slab Width (ft)', 'value': '30'},
   {'id': 'thickness', 'label': 'Slab Thickness / Depth (in)', 'value': '4'},
   {'id': 'waste', 'label': 'Waste & Spillage Allowance (%)', 'value': '10'},
   {'id': 'truckCost', 'label': 'Ready-Mix Truck Cost Per Cubic Yard ($)', 'value': '165'},
   {'id': 'bagPrice', 'label': '80-lb Premix Bag Price ($)', 'value': '6.5'},
   {'id': 'laborCost', 'label': 'Finishing Labor + Rebar Cost Per Sq Ft ($)', 'value': '4.5'},
 ],
 'test': [
   {'inp': {'length': 24, 'width': 30, 'thickness': 4, 'waste': 10, 'truckCost': 165, 'bagPrice': 6.5, 'laborCost': 4.5},
    'expect': [['Concrete Needed (w/ Waste)', '9.78 Cubic Yds'], ['Pre-Mix Bags Equivalent', '440 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$1,613.33'], ['Total Installed Turnkey Cost', '$4,853.33']]},
   {'inp': {'length': 29, 'width': 35, 'thickness': 6, 'waste': 8, 'truckCost': 160, 'bagPrice': 6.5, 'laborCost': 5},
    'expect': [['Concrete Needed (w/ Waste)', '20.30 Cubic Yds'], ['Pre-Mix Bags Equivalent', '914 Bags (80 lb)'], ['Ready-Mix Truck Material Cost', '$3,248.00'], ['Total Installed Turnkey Cost', '$8,323.00']]},
 ],
}

CATKEY = 'construction'
