SPEC = {
 'slug': 'roof-replacement-cost-1500-sq-ft', 'title': 'Roof Replacement Cost & Squares for a 1500 Sq Ft House (2026)',
 'seo_title': 'Roof Replacement Cost for 1500 Sq Ft (2026)',
 'desc': 'Calculate exact roofing squares, shingle bundles, pitch multiplier, and full replacement labor + material cost for a 1500 sq ft home.',
 'base': 'roofing-calculator',
 'blurb': 'Roof replacement cost for a 1500 sq ft home at a 6/12 pitch — squares, shingle bundles, and turnkey cost.',
 'fields': [
   {'id': 'footprint', 'label': 'Building Ground Footprint (sq ft)', 'value': '1500'},
   {'id': 'pitch', 'label': 'Roof Pitch (Slope Multiplier)', 'type': 'select', 'value': '1.118',
    'options': [[1.054, 'Low Pitch 4/12 (1.054x)'], [1.118, 'Medium Pitch 6/12 (1.118x)'],
                [1.202, 'Steep Pitch 8/12 (1.202x)'], [1.302, 'Very Steep 10/12 (1.302x)'],
                [1.414, 'Mansard / 12/12 (1.414x)']]},
   {'id': 'waste', 'label': 'Ridge, Hip & Valley Waste Factor (%)', 'value': '12'},
   {'id': 'bundleCost', 'label': 'Cost Per Bundle of Shingles ($)', 'value': '42'},
   {'id': 'laborCost', 'label': 'Labor, Underlayment & Tear-Off Per Square ($)', 'value': '260'},
 ],
 'test': [
   {'inp': {'footprint': 1500, 'pitch': '1.118', 'waste': 12, 'bundleCost': 42, 'laborCost': 260},
    'expect': [['Total Roofing Squares', '18.8 Squares'], ['Shingle Bundles Needed', '57 Bundles'], ['Shingle Material Cost', '$2,394.00'], ['Total Turnkey Roof Estimate', '$7,277.42']]},
   {'inp': {'footprint': 1750, 'pitch': '1.202', 'waste': 15, 'bundleCost': 45, 'laborCost': 290},
    'expect': [['Total Roofing Squares', '24.2 Squares'], ['Shingle Bundles Needed', '73 Bundles'], ['Shingle Material Cost', '$3,285.00'], ['Total Turnkey Roof Estimate', '$10,300.17']]},
 ],
}

CATKEY = 'construction'
