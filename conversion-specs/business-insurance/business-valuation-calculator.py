SPEC = {
 'slug': 'business-valuation-calculator', 'title': 'Business Valuation Calculator',
 'seo_title': 'Small Business Valuation Calculator (2026)',
 'desc': "Estimate your company's fair market sale price using Seller's Discretionary Earnings (SDE), owner add-backs, and industry multiples.",
 'catname': 'Small Business Finance Calculators', 'catpage': 'small-business-calculators.html',
 'niche': 'Small Business Finance',
 'blurb': 'Estimate what your business could sell for using SDE, add-backs, and industry multiples.',
 'fields': [
   {'id': 'revenue', 'label': 'Annual Gross Revenue ($)', 'value': '650000', 'step': 25000},
   {'id': 'netProfit', 'label': 'Annual Net Profit (On Tax Return) ($)', 'value': '140000', 'step': 5000},
   {'id': 'addBacks', 'label': 'Owner Salary & Discretionary Add-Backs ($)', 'value': '45000', 'step': 5000},
   {'id': 'multiple', 'label': 'Industry Multiple', 'type': 'select', 'value': 3.2, 'options': [[4.2, 'SaaS / Recurring Digital (4.2x SDE)'], [3.2, 'E-Commerce Brand (3.2x SDE)'], [2.8, 'Home Services / Trades (2.8x SDE)'], [2.5, 'Marketing / B2B Agency (2.5x SDE)'], [2.2, 'Brick & Mortar / Retail (2.2x SDE)']]},
   {'id': 'growth', 'label': 'Year-Over-Year Revenue Growth (%)', 'value': '20', 'step': 5},
 ],
 'js': r'''
function m(v){ return isFinite(v) ? (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}) : '$0.00'; }
function calc(inp){
  var a = inp.revenue, r = inp.netProfit, i = inp.addBacks, n = Number(inp.multiple), c = inp.growth;
  var t = r + i, s = a > 0 ? t / a * 100 : 0, l = c >= 20 ? 1.15 : c >= 10 ? 1.05 : c < 0 ? 0.85 : 1,
      o = n * l, u = t * o, d = t * (o * 0.85), b = t * (o * 1.18);
  return [['Estimated Market Valuation', m(u)],
          ["Seller's Discretionary Earnings", m(t) + '/yr'],
          ['Valuation Range (Low–High)', m(d)],
          ['10% SBA Buyer Down Payment', m(u * 0.1)],
          ['Valuation tiers', {table: {headers: ['Valuation Tier', 'SDE Multiple', 'Estimated Sale Price', 'Typical Deal Structure'], rows: [
            ['Conservative / Quick Sale', (o * 0.85).toFixed(2) + 'x SDE', m(d), '80% Cash at Close + 20% Seller Note'],
            ['Fair Market Valuation (Mid)', o.toFixed(2) + 'x SDE', m(u), 'SBA 7(a) Financed (90% Cash to Seller)'],
            ['Strategic / High-Growth Premium', (o * 1.18).toFixed(2) + 'x SDE', m(b), 'Includes Earnout / Growth Bonus']]}}]];
}
''',
 'how': '''<p>Small businesses are usually valued on Seller's Discretionary Earnings (SDE), not on revenue or on the profit shown on the tax return. The formula is Valuation = (Annual Net Profit + Owner Salary + Discretionary Add-Backs) × Growth-Adjusted Industry Multiple. SDE is the cash the business truly throws off in a year: reported profit plus the owner's pay and any personal or one-time expenses run through the business, since a buyer would not have to keep paying those.</p>
<p>The multiple depends on the industry — recurring-revenue software commands more than a brick-and-mortar shop — and this calculator adjusts it for growth: 20% or faster growth earns a 15% premium on the multiple, 10% or faster earns 5%, and shrinking revenue takes a 15% discount. The range rows show the same SDE at 85% of the adjusted multiple (a quick sale) and 118% (a strategic buyer paying for growth).</p>
<p>The single biggest lever on exit price is SDE itself: every extra dollar of annual SDE is worth the full multiple at sale, so $20,000 more SDE a year is worth roughly $70,000–$95,000 more at closing. Keep clean books and document every add-back — undocumented add-backs are the first thing a buyer discounts.</p>
<p>Example: A business with $650,000 in revenue, $140,000 in net profit, and $45,000 in owner add-backs has $185,000.00 in seller's discretionary earnings, which at a 3.2x multiple with 20% growth is worth an estimated $680,800.00.</p>''',
 'test': [
   {'inp': {'revenue': 650000, 'netProfit': 140000, 'addBacks': 45000, 'multiple': '3.2', 'growth': 20},
    'expect': [['Estimated Market Valuation', '$680,800.00'], ["Seller's Discretionary Earnings", '$185,000.00/yr'],
               ['Valuation Range (Low–High)', '$578,680.00'], ['10% SBA Buyer Down Payment', '$68,080.00']]},
   {'inp': {'revenue': 480000, 'netProfit': 160000, 'addBacks': 50000, 'multiple': '4.2', 'growth': 35},
    'expect': [['Estimated Market Valuation', '$1,014,300.00'], ["Seller's Discretionary Earnings", '$210,000.00/yr'],
               ['Valuation Range (Low–High)', '$862,155.00'], ['10% SBA Buyer Down Payment', '$101,430.00']]},
 ],
}

CATKEY = 'small-business'
