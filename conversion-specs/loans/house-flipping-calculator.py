SPEC = {
 'slug': 'house-flipping-calculator', 'title': 'House Flipping Calculator',
 'seo_title': 'House Flipping Calculator (2026)',
 'desc': 'Calculate Maximum Allowable Offer (70% Rule), hard-money financing costs, rehab budget, agent selling fees, and net house flip ROI.',
 'catname': 'Real Estate & Mortgages Calculators', 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'Check whether a house flip pencils out, from the 70% rule to the final profit.',
 'fields': [{'id': 'price', 'label': 'Purchase Price ($)', 'value': '240000'}, {'id': 'rehab', 'label': 'Rehab / Renovation Budget ($)', 'value': '45000'}, {'id': 'arv', 'label': 'After-Repair Value (ARV) ($)', 'value': '365000'}, {'id': 'months', 'label': 'Project Holding Time (Months)', 'value': '5'}, {'id': 'apr', 'label': 'Hard Money / Financing APR (%)', 'value': '10.5'}, {'id': 'monthlyCosts', 'label': 'Monthly Taxes, Insurance & Utilities ($)', 'value': '950'}, {'id': 'sellPct', 'label': 'Selling Agent + Closing Costs (%)', 'value': '7'}],
 'js': r'''
function calc(inp){
  var price = inp.price, rehab = inp.rehab, arv = inp.arv, months = Math.max(1, inp.months);
  var apr = inp.apr, mCosts = inp.monthlyCosts, sellPct = inp.sellPct;
  var hold = (price + rehab) * 0.8 * (apr / 100 / 12) * months + mCosts * months;
  var sellFees = arv * (sellPct / 100);
  var totalCost = price + rehab + hold + sellFees;
  var profit = arv - totalCost;
  var roi = totalCost > 0 ? profit / totalCost * 100 : 0;
  var mao = arv * 0.7 - rehab;
  function pctArv(v){ return arv > 0 ? (v / arv * 100).toFixed(1) + '%' : '0.0%'; }
  return [['Estimated Net Flip Profit', money(profit)],
          ['70% Rule Max Offer (MAO)', money(mao)],
          ['Total Holding & Financing', money(hold)],
          ['Selling & Agent Fees', money(sellFees)],
          ['Flip breakdown', {table: {headers: ['House Flip Cost Category', 'Amount', '% of ARV', 'Notes'], rows: [
            ['After-Repair Resale Value (ARV)', money(arv), '100.0%', 'Target sale price'],
            ['Acquisition / Purchase Price', '-' + money(price), pctArv(price), '70% Rule Max: ' + money(mao)],
            ['Renovation & Rehab Budget', '-' + money(rehab), pctArv(rehab), 'Materials, permits & contractors'],
            ['Financing & Holding Costs (' + months + ' mos)', '-' + money(hold), pctArv(hold), 'Interest + Taxes/Utils'],
            ['Realtor Commissions & Closing (' + sellPct + '%)', '-' + money(sellFees), sellPct.toFixed(1) + '%', 'Seller closing costs'],
            ['Net Pre-Tax Flip Profit', money(profit), pctArv(profit), roi.toFixed(1) + '% Total ROI']]}}]];
}
''',
 'how': '''<p>A flip makes money only if the resale price covers everything: the purchase price, the rehab budget, the financing and holding costs while you own the house, and the selling costs at the end. Holding costs are the interest on the money borrowed — here estimated on 80% of the purchase price plus rehab, at the hard-money APR — plus monthly taxes, insurance, and utilities for every month the project runs.</p>
<p>The 70% rule is the quick screen flippers use: the most you should pay is 70% of the after-repair value (ARV) minus the rehab budget. Pay more than that and the deal has no cushion for the inevitable surprise — a repair that runs over, a month of extra holding time, or a sale price that comes in under the ARV.</p>
<p>Time is the silent cost in a flip. Every extra month adds another month of interest and carrying costs, and it pushes the sale into a different season. A project that looks profitable at five months can go underwater at nine, so budget the holding time honestly and keep a reserve for overruns.</p>
<p>Example: Buying for $240,000, spending $45,000 on rehab, and selling at a $365,000 after-repair value after 5 months at 10.5% APR with $950 a month in carrying costs and 7% selling costs leaves an estimated net profit of $39,725.00, and the 70% rule caps the offer at $210,500.00.</p>''',
 'test': [{'inp': {'price': 240000, 'rehab': 45000, 'arv': 365000, 'months': 5, 'apr': 10.5, 'monthlyCosts': 950, 'sellPct': 7}, 'expect': [['Estimated Net Flip Profit', '$39,725.00'], ['70% Rule Max Offer (MAO)', '$210,500.00'], ['Total Holding & Financing', '$14,725.00'], ['Selling & Agent Fees', '$25,550.00']]}, {'inp': {'price': 310000, 'rehab': 85000, 'arv': 520000, 'months': 7, 'apr': 11, 'monthlyCosts': 1400, 'sellPct': 7}, 'expect': [['Estimated Net Flip Profit', '$58,523.33'], ['70% Rule Max Offer (MAO)', '$279,000.00'], ['Total Holding & Financing', '$30,076.67'], ['Selling & Agent Fees', '$36,400.00']]}],
}

CATKEY = 'real-estate'
