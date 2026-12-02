SPEC = {
 'slug': 'roof-replacement-cost-3500-sq-ft', 'title': 'Roof Replacement Cost & Squares for a 3500 Sq Ft House (2026)',
 'seo_title': 'Roof Replacement Cost for 3500 Sq Ft (2026)',
 'desc': 'Calculate exact roofing squares, shingle bundles, pitch multiplier, and full replacement labor + material cost for a 3500 sq ft home.',
 'base': 'roofing-calculator',
 'blurb': 'Roof replacement cost for a 3500 sq ft home at a 6/12 pitch — squares, shingle bundles, and turnkey cost.',
 'fields': [
   {'id': 'footprint', 'label': 'Building Ground Footprint (sq ft)', 'value': '3500'},
   {'id': 'pitch', 'label': 'Roof Pitch (Slope Multiplier)', 'type': 'select', 'value': '1.118',
    'options': [[1.054, 'Low Pitch 4/12 (1.054x)'], [1.118, 'Medium Pitch 6/12 (1.118x)'],
                [1.202, 'Steep Pitch 8/12 (1.202x)'], [1.302, 'Very Steep 10/12 (1.302x)'],
                [1.414, 'Mansard / 12/12 (1.414x)']]},
   {'id': 'waste', 'label': 'Ridge, Hip & Valley Waste Factor (%)', 'value': '12'},
   {'id': 'bundleCost', 'label': 'Cost Per Bundle of Shingles ($)', 'value': '42'},
   {'id': 'laborCost', 'label': 'Labor, Underlayment & Tear-Off Per Square ($)', 'value': '260'},
 ],
 'test': [
   {'inp': {'footprint': 3500, 'pitch': '1.118', 'waste': 12, 'bundleCost': 42, 'laborCost': 260},
    'expect': [['Total Roofing Squares', '43.8 Squares'], ['Shingle Bundles Needed', '132 Bundles'], ['Shingle Material Cost', '$5,544.00'], ['Total Turnkey Roof Estimate', '$16,938.66']]},
   {'inp': {'footprint': 3750, 'pitch': '1.202', 'waste': 15, 'bundleCost': 45, 'laborCost': 290},
    'expect': [['Total Roofing Squares', '51.8 Squares'], ['Shingle Bundles Needed', '156 Bundles'], ['Shingle Material Cost', '$7,020.00'], ['Total Turnkey Roof Estimate', '$22,052.51']]},
 ],
}

CATKEY = 'construction'
