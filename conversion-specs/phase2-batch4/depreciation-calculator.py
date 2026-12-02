SPEC = {
 'slug': 'depreciation-calculator',
 'title': 'Depreciation Calculator',
 'desc': 'Work out straight-line and double-declining-balance depreciation for an asset from its cost, salvage value, and useful life.',
 'catname': 'Small Business Finance Calculators',
 'catpage': 'small-business-calculators.html',
 'niche': 'Small Business Finance',
 'blurb': 'Compare straight-line and double-declining depreciation for an asset.',
 'fields': [
   {'id': 'cost', 'label': 'Asset Cost ($)', 'value': '10000'},
   {'id': 'salvage', 'label': 'Salvage Value ($)', 'value': '1000'},
   {'id': 'life', 'label': 'Useful Life (Years)', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  var C = Number(inp.cost), S = Number(inp.salvage), L = Number(inp.life);
  if(!(C > 0) || !(S >= 0) || !(L > 0) || S >= C){ return [['Result', 'Please enter a positive cost and useful life, and a salvage value below the cost.']]; }
  var total = C - S;
  var sl = total / L;
  var ddb1 = C * (2 / L);
  return [['Straight-Line Annual Depreciation', money(sl)], ['Double-Declining Year 1 Depreciation', money(ddb1)], ['Total Depreciable Amount', money(total)]];
}''',
 'how': '''<p>Depreciation spreads the cost of an asset over the years it is used, instead of counting the whole purchase in the year it was bought. The total amount to spread is the Total Depreciable Amount: Asset Cost minus Salvage Value, where the salvage value is what the asset is expected to be worth at the end of its useful life. An asset bought for $10,000 with a $1,000 salvage value has $9,000 to depreciate.</p>
<p>Straight-line depreciation divides that amount evenly over the useful life: Annual Depreciation = (Cost &minus; Salvage Value) / Useful Life. For the $10,000 asset above with a 5-year life, that is $1,800 every year. It is the simplest method and the easiest to plan around, because the figure never changes.</p>
<p>Double-declining-balance depreciation front-loads the cost instead. Each year it takes twice the straight-line rate — 2 / Useful Life — and applies it to the asset's remaining book value, so the first year is the largest. For the same asset, the rate is 40% and year 1 depreciation is $4,000, far more than the $1,800 straight-line figure, with smaller amounts in later years as the book value falls. The total depreciated over the asset's life is the same under both methods; only the timing differs.</p>
<p>Example: An asset costing $10,000 with a $1,000 salvage value and a 5-year life depreciates $1,800.00 per year straight-line, or $4,000.00 in year 1 under double-declining balance, from a total depreciable amount of $9,000.00.</p>''',
 'test': [
   {'inp': {'cost': 10000, 'salvage': 1000, 'life': 5},
    'expect': [['Straight-Line Annual Depreciation', '$1,800.00'], ['Double-Declining Year 1 Depreciation', '$4,000.00'], ['Total Depreciable Amount', '$9,000.00']]},
   {'inp': {'cost': 50000, 'salvage': 5000, 'life': 10},
    'expect': [['Straight-Line Annual Depreciation', '$4,500.00'], ['Double-Declining Year 1 Depreciation', '$10,000.00'], ['Total Depreciable Amount', '$45,000.00']]},
   {'inp': {'cost': 25000, 'salvage': 0, 'life': 4},
    'expect': [['Straight-Line Annual Depreciation', '$6,250.00'], ['Double-Declining Year 1 Depreciation', '$12,500.00'], ['Total Depreciable Amount', '$25,000.00']]},
 ],
}

CATKEY = 'small-business'
