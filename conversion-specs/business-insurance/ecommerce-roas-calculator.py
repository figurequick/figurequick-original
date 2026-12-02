SPEC = {
 'slug': 'ecommerce-roas-calculator', 'title': 'E-Commerce ROAS Calculator',
 'seo_title': 'E-Commerce ROAS Calculator (2026)',
 'desc': 'Calculate your exact Break-Even Return on Ad Spend (ROAS), Maximum Cost Per Acquisition (CPA), Day-1 net profit, and 90-day LTV profit.',
 'catname': 'E-Commerce & Seller Tools Calculators', 'catpage': 'ecommerce-calculators.html',
 'niche': 'E-Commerce & Seller Tools',
 'blurb': 'Find your break-even ROAS, max CPA, and day-1 and 90-day ad profit.',
 'fields': [
   {'id': 'aov', 'label': 'Average Order Value (AOV) ($)', 'value': '68', 'step': 2},
   {'id': 'cogs', 'label': 'Product COGS + Fulfillment Cost ($)', 'value': '16', 'step': 1},
   {'id': 'feePct', 'label': 'Payment Processing Fee (%)', 'value': '3.2', 'step': 0.1},
   {'id': 'adSpend', 'label': 'Monthly Meta / Google Ad Spend ($)', 'value': '10000', 'step': 500},
   {'id': 'roas', 'label': 'Current Ad Campaign ROAS (x)', 'value': '2.8', 'step': 0.1},
   {'id': 'ltv', 'label': '90-Day Repeat Customer LTV Multiplier (x)', 'value': '1.3', 'step': 0.05},
 ],
 'js': r'''
function m(v){ return isFinite(v) ? (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}) : '$0.00'; }
function calc(inp){
  var a = inp.aov, r = inp.cogs, i = inp.feePct, n = inp.adSpend, c = inp.roas, t = inp.ltv;
  var s = a * (i / 100) + 0.3, l = a - r - s, o = a > 0 ? l / a * 100 : 0, u = l > 0 ? a / l : 0,
      d = n * c, p = (a > 0 ? d / a : 0) * l, x = p - n, g = p * t - n;
  return [['Break-Even ROAS', u.toFixed(2) + 'x'],
          ['Unit Margin (Before Ads)', m(l)],
          ['Day-1 Net Ad Profit', m(x)],
          ['90-Day LTV Net Profit', m(g)],
          ['ROAS performance tiers', {table: {headers: ['ROAS Performance Tier', 'ROAS', 'Monthly Ad Revenue', 'Net Profit (Day 1)', 'Net Profit (90-Day LTV)'], rows: [
            ['Break-Even Threshold', u.toFixed(2) + 'x', m(n * u), '$0.00', m(n * (t - 1))],
            ['Current Campaign Performance', c.toFixed(2) + 'x', m(d), m(x), m(g)],
            ['Scale Target (+0.75x ROAS)', (c + 0.75).toFixed(2) + 'x', m(n * (c + 0.75)), m(n * (c + 0.75) / a * l - n), m(n * (c + 0.75) / a * l * t - n)]]}}]];
}
''',
 'how': '''<p>Break-even ROAS is the ad return at which a campaign exactly pays for itself. The formula is Break-Even ROAS = Average Order Value / (AOV − COGS − Shipping − Processing Fee), where the processing fee is the entered percentage of the order plus a $0.30 per-order fixed fee. The denominator is the unit margin before ads — the cash each order leaves to pay for its own acquisition — and the break-even CPA is that same margin: the most you can spend to acquire one order without losing money on day one.</p>
<p>Day-1 profit comes from the orders the spend actually buys: ad revenue divided by AOV gives the order count, times unit margin, minus the spend. The 90-day LTV view multiplies that margin by the repeat-purchase multiplier, because a customer who comes back is worth more than the first order — at break-even ROAS the day-1 profit is zero, but the LTV profit is the spend times (LTV − 1).</p>
<p>The practical rule is to scale only above break-even and kill or fix anything below it: a campaign at 2.8x ROAS against a 1.37x break-even is profitable, but raising AOV or cutting COGS moves break-even down and makes every campaign more profitable at once, which is usually cheaper than buying better ads.</p>
<p>Example: With a $68 average order, $16 in product and fulfilment costs, a 3.2% processing fee, $10,000 in monthly ad spend, and a 2.8x ROAS, the unit margin is $49.52, break-even ROAS is 1.37x, and the campaign nets $10,392.24 on day one.</p>''',
 'test': [
   {'inp': {'aov': 68, 'cogs': 16, 'feePct': 3.2, 'adSpend': 10000, 'roas': 2.8, 'ltv': 1.3},
    'expect': [['Break-Even ROAS', '1.37x'], ['Unit Margin (Before Ads)', '$49.52'],
               ['Day-1 Net Ad Profit', '$10,392.24'], ['90-Day LTV Net Profit', '$16,509.91']]},
   {'inp': {'aov': 240, 'cogs': 95, 'feePct': 3, 'adSpend': 15000, 'roas': 3.4, 'ltv': 1.15},
    'expect': [['Break-Even ROAS', '1.75x'], ['Unit Margin (Before Ads)', '$137.50'],
               ['Day-1 Net Ad Profit', '$14,218.75'], ['90-Day LTV Net Profit', '$18,601.56']]},
 ],
}

CATKEY = 'ecommerce'
