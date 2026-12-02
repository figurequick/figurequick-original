SPEC = {
 'slug': 'ecommerce-profit-margin-calculator',
 'title': 'E-Commerce Net Profit Margin Calculator',
 'seo_title': 'E-Commerce Profit Margin Calculator (2026)',
 'desc': 'Calculate gross margin, net profit margin, COGS, shipping cost, and payment processing fees across 10 major platforms. — free and instant.',
 'catname': 'E-Commerce & Seller Tools Calculators', 'catpage': 'ecommerce-calculators.html',
 'niche': 'E-Commerce & Seller Tools',
 'blurb': 'See what you actually keep per order after platform fees, product cost, and shipping — across all 10 major selling platforms.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale / Invoice Price ($)', 'value': '100'},
   {'id': 'shippingCharged', 'label': 'Shipping Charged ($)', 'value': '0'},
   {'id': 'cogs', 'label': 'Product Cost (COGS) ($)', 'value': '25'},
   {'id': 'shippingCost', 'label': 'Shipping Cost to You ($)', 'value': '0'},
   {'id': 'monthlyOrders', 'label': 'Estimated Monthly Orders', 'value': '100'},
   {'id': 'customPercent', 'label': 'Fee % Override (%)', 'value': '2.9'},
   {'id': 'customFixed', 'label': 'Fixed Fee Override ($)', 'value': '0.30'},
   {'id': 'isIntl', 'label': 'International card?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
   {'id': 'isCurrencyConv', 'label': 'Currency conversion required?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
 ],
 'js': r'''
function calc(inp){
  // Primary platform: Shopify (Basic) — 2.9% + $0.30 via Shopify Payments; international cards +1.5%, currency conversion +1.5%; $39/month subscription.
  var P = {name: 'Shopify (Basic)', pct: 2.9, fix: 0.30, intl: 1.5, fx: 1.5, sub: 39};
  var PLATS = [
    {name: 'Stripe', pct: 2.9, fix: 0.30, intl: 1.5, fx: 1, sub: 0},
    {name: 'PayPal Business', pct: 3.49, fix: 0.49, intl: 1.5, fx: 3, sub: 0},
    {name: 'Square', pct: 2.9, fix: 0.30, intl: 0, fx: 0, sub: 0},
    {name: 'Shopify (Basic)', pct: 2.9, fix: 0.30, intl: 1.5, fx: 1.5, sub: 39},
    {name: 'Etsy', pct: 9.5, fix: 0.45, intl: 2.5, fx: 2.5, sub: 0},
    {name: 'Amazon (Referral + FBM/FBA)', pct: 15, fix: 0.99, intl: 0, fx: 1.5, sub: 39.99},
    {name: 'eBay Managed Payments', pct: 13.25, fix: 0.40, intl: 1.65, fx: 3, sub: 0},
    {name: 'TikTok Shop', pct: 8, fix: 0.30, intl: 0, fx: 0, sub: 0},
    {name: 'Gumroad', pct: 12.9, fix: 0.30, intl: 1.5, fx: 1, sub: 0},
    {name: 'Lemon Squeezy', pct: 5, fix: 0.50, intl: 1.5, fx: 1, sub: 0}
  ];
  function feeFor(pl, gross, shipCost, cogs, orders, intl, conv, cp, cf){
    var pct = (typeof cp === 'number' && !isNaN(cp)) ? cp : pl.pct;
    var fix = (typeof cf === 'number' && !isNaN(cf)) ? cf : pl.fix;
    if (intl) pct += pl.intl;
    if (conv) pct += pl.fx;
    var fee = gross > 0 ? gross * (pct / 100) + fix : 0;
    var payout = gross - fee;
    var profit = payout - shipCost - cogs;
    var margin = gross > 0 ? profit / gross * 100 : 0;
    var eff = gross > 0 ? fee / gross * 100 : 0;
    var rev = (pct < 100 && gross > 0) ? (gross + fix) / (1 - pct / 100) : gross;
    return {fee: fee, netPayout: payout, netProfit: profit, margin: margin, eff: eff,
            reverseGross: rev, monthlyFees: fee * orders,
            monthlyProfit: profit * orders - pl.sub};
  }
  var gross = (inp.salePrice || 0) + (inp.shippingCharged || 0);
  var orders = inp.monthlyOrders || 1;
  var intl = inp.isIntl === 'yes';
  var conv = inp.isCurrencyConv === 'yes';
  var shipCost = inp.shippingCost || 0, cogs = inp.cogs || 0;
  var r = feeFor(P, gross, shipCost, cogs, orders, intl, conv, inp.customPercent, inp.customFixed);
  var rows = PLATS.map(function(pl){
    var s = feeFor(pl, gross, shipCost, cogs, orders, intl, conv,
                   pl.name === P.name ? inp.customPercent : undefined,
                   pl.name === P.name ? inp.customFixed : undefined);
    var d = s.monthlyProfit - r.monthlyProfit;
    var vs = pl.name === P.name ? 'Selected' : (d >= 0 ? '+' + money(d) + '/mo' : '-' + money(Math.abs(d)) + '/mo');
    return [pl.name, pl.pct + '% + ' + money(pl.fix), money(s.fee), money(s.netPayout),
            money(s.netProfit) + ' (' + s.margin.toFixed(1) + '%)', money(s.monthlyProfit), vs];
  });
  return [['Platform Fee', money(r.fee)],
          ['Effective Fee Rate', r.eff.toFixed(2) + '%'],
          ['Net Payout', money(r.netPayout)],
          ['Net Profit / Order', money(r.netProfit)],
          ['Net Margin', r.margin.toFixed(1) + '%'],
          ['Monthly Net Profit', money(r.monthlyProfit)],
          ['Monthly Fees', money(r.monthlyFees) + '/mo'],
          ['Reverse Invoice Amount', money(r.reverseGross)],
          ['Platform comparison', {table: {headers: ['Platform', 'Standard Rate', 'Fee / Order', 'Net Payout', 'Net Profit (Margin)', 'Monthly Net', 'vs Selected'], rows: rows}}]];
}
''',
 'how': '''<p>Your margin is what is left after everyone else takes a cut. The fee on any order is Fee = Gross &times; Fee% + Fixed Fee, where Gross is the sale price plus any shipping you charged the buyer. Net Payout = Gross &minus; Fee, and Net Profit = Net Payout &minus; Product Cost (COGS) &minus; Shipping Cost. Net Margin is that profit divided by the gross sale. On a $100 sale with a $25 product cost and no shipping, Shopify Payments at 2.9% + $0.30 takes $3.20 and leaves $71.80 per order — a 71.8% margin. The same sale on Amazon at a 15% referral fee leaves only $59.01, a 59.0% margin.</p>
<p>The gap between marketplaces and your own store is the referral fee. Amazon takes 15% plus $0.99 per order, eBay 13.25% plus $0.40, Etsy 9.5% plus $0.45, and TikTok Shop 8% plus $0.30 — on top of payment processing that is already included in some of those rates. Selling on your own Shopify store costs only the 2.9% + $0.30 card fee, but you pay a $39 monthly subscription whether you sell or not, and Amazon's $39.99 monthly plan works the same way: both are subtracted from monthly profit, not from the per-order fee.</p>
<p>That subscription is why volume matters. At 100 orders a month the $39 Shopify plan costs $0.39 per order; at 10 orders it costs $3.90 per order and can wipe out the rate advantage entirely. Shipping is the other silent margin killer — processors charge their percentage on the shipping you bill the customer, and the shipping you pay the carrier comes straight out of profit. If you want to net an exact amount on an order, bill the reverse invoice amount, (Desired Net + Fixed Fee) &divide; (1 &minus; Fee%): $103.30 on a $100 Shopify sale.</p><p>Example: Sell an item for $100 with $25 of product cost and 100 orders a month through Shopify: the fee is $3.20, leaving a $96.80 payout and $71.80 profit per order — a 71.8% margin — or $7,141.00 a month after the $39 subscription.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.30, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Platform Fee', '$3.20'], ['Effective Fee Rate', '3.20%'], ['Net Payout', '$96.80'],
               ['Net Profit / Order', '$71.80'], ['Net Margin', '71.8%'], ['Monthly Net Profit', '$7,141.00'],
               ['Monthly Fees', '$320.00/mo'], ['Reverse Invoice Amount', '$103.30']]},
   {'inp': {'salePrice': 85, 'shippingCharged': 7.99, 'cogs': 30, 'shippingCost': 6.50, 'monthlyOrders': 120, 'customPercent': 2.9, 'customFixed': 0.30, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Platform Fee', '$3.00'], ['Effective Fee Rate', '3.22%'], ['Net Payout', '$89.99'],
               ['Net Profit / Order', '$53.49'], ['Net Margin', '57.5%'], ['Monthly Net Profit', '$6,380.19'],
               ['Monthly Fees', '$359.61/mo'], ['Reverse Invoice Amount', '$96.08']]},
 ],
}

CATKEY = 'shopify'
