SPEC = {
 'slug': 'homeowners-insurance-calculator', 'title': 'Homeowners Insurance Calculator',
 'seo_title': 'Homeowners Insurance Calculator (2026)',
 'desc': 'Estimate Dwelling Coverage A rebuild cost, Personal Property Coverage C, Loss of Use, and the 80% co-insurance threshold.',
 'catname': 'Insurance Calculators', 'catpage': 'insurance-calculators.html',
 'niche': 'Insurance',
 'blurb': 'Estimate rebuild cost, coverage limits, and the 80% co-insurance threshold for your home.',
 'fields': [
   {'id': 'sqft', 'label': 'Total Heated Living Area (sq ft)', 'value': '2200', 'step': 100},
   {'id': 'rebuildCost', 'label': 'Local Construction Rebuild Cost / Sq Ft ($)', 'value': '195', 'step': 5},
   {'id': 'otherPct', 'label': 'Detached Structures Coverage (% of Dwelling)', 'value': '10', 'step': 5},
   {'id': 'personalPct', 'label': 'Personal Property Coverage (% of Dwelling)', 'value': '50', 'step': 5},
   {'id': 'liability', 'label': 'Personal Liability Limit', 'type': 'select', 'value': 300000, 'options': [[300000, '$300,000 Liability'], [500000, '$500,000 Liability (Recommended)'], [1000000, '$1,000,000 Liability']]},
   {'id': 'deductible', 'label': 'Policy Deductible', 'type': 'select', 'value': 1000, 'options': [[500, '$500 Deductible'], [1000, '$1,000 Deductible'], [2500, '$2,500 Deductible (Saves ~14%)'], [5000, '$5,000 Deductible (Saves ~22%)']]},
 ],
 'js': r'''
function m(v){ return isFinite(v) ? (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}) : '$0.00'; }
function calc(inp){
  var a = inp.sqft, r = inp.rebuildCost, i = inp.otherPct, n = inp.personalPct, c = Number(inp.liability), t = Number(inp.deductible);
  var s = a * r, l = s * (i / 100), o = s * (n / 100), u = s * 0.2, d = s * 0.8,
      b = t >= 5000 ? 0.78 : t >= 2500 ? 0.86 : t >= 1000 ? 1 : 1.12, p = s / 1000 * 4.15 * b;
  return [['Dwelling Rebuild (Coverage A)', m(s)],
          ['Personal Property (Cov C)', m(o)],
          ['80% Rule Co-Insurance Min', m(d)],
          ['Est. Annual Premium', m(p) + '/yr'],
          ['Coverage breakdown', {table: {headers: ['Policy Coverage Section', 'Recommended Limit', 'What It Protects'], rows: [
            ['Coverage A: Dwelling Structure', m(s), '100% full rebuild of main house (' + num0(a) + ' sq ft)'],
            ['Coverage B: Other Structures (' + i + '%)', m(l), 'Detached garage, fence, shed, guest suite'],
            ['Coverage C: Personal Property (' + n + '%)', m(o), 'Furniture, appliances, electronics, clothing'],
            ['Coverage D: Loss of Use (20%)', m(u), 'Hotel & living expenses during rebuild'],
            ['Coverage E: Personal Liability', m(c), 'Lawsuits & guest medical claims']]}}]];
}
''',
 'how': '''<p>Homeowners insurance should cover what it costs to rebuild, not what the house would sell for — land is not insurable, but construction is. The formula is Dwelling Coverage A = Total Heated Sq Ft × Local Per-Sq-Ft Reconstruction Cost, and the other coverages are set as percentages of it: other structures at your chosen percent, personal property at your chosen percent, and loss of use at a flat 20% for hotel and living expenses while the home is rebuilt.</p>
<p>The number to respect is the 80% co-insurance rule: Minimum Safe Coverage = 80% × Coverage A. If your Coverage A limit falls below 80% of replacement cost, the insurer can penalize even a partial claim, paying only a fraction of the damage. Insuring the full rebuild cost avoids the penalty entirely.</p>
<p>The premium estimate starts at $4.15 per $1,000 of Coverage A and is adjusted for the deductible — a $2,500 deductible saves about 14% and a $5,000 deductible about 22% versus the $1,000 baseline, while a $500 deductible costs about 12% more. Rebuild costs run roughly $180–$250 per square foot in 2026, so check local contractor rates rather than guessing.</p>
<p>Example: A 2,200 sq ft home at a $195 per sq ft rebuild cost needs $429,000.00 in dwelling coverage and $214,500.00 in personal property coverage, with an 80% co-insurance minimum of $343,200.00 and an estimated annual premium of $1,780.35.</p>''',
 'test': [
   {'inp': {'sqft': 2200, 'rebuildCost': 195, 'otherPct': 10, 'personalPct': 50, 'liability': '300000', 'deductible': '1000'},
    'expect': [['Dwelling Rebuild (Coverage A)', '$429,000.00'], ['Personal Property (Cov C)', '$214,500.00'],
               ['80% Rule Co-Insurance Min', '$343,200.00'], ['Est. Annual Premium', '$1,780.35/yr']]},
   {'inp': {'sqft': 3400, 'rebuildCost': 235, 'otherPct': 15, 'personalPct': 60, 'liability': '500000', 'deductible': '2500'},
    'expect': [['Dwelling Rebuild (Coverage A)', '$799,000.00'], ['Personal Property (Cov C)', '$479,400.00'],
               ['80% Rule Co-Insurance Min', '$639,200.00'], ['Est. Annual Premium', '$2,851.63/yr']]},
 ],
}

CATKEY = 'insurance'
