SPEC = {
 'slug': 'amazon-vs-ebay-calculator',
 'title': 'Amazon vs eBay Seller Fee Calculator',
 'seo_title': 'Amazon vs eBay Fee Calculator (2026)',
 'desc': 'Calculate and compare Amazon\'s 15% referral fee against eBay\'s 13.25% Final Value Fee to see where your product nets higher profit.',
 'catname': 'E-Commerce & Seller Tools Calculators',
 'catpage': 'ecommerce-calculators.html',
 'niche': 'E-Commerce & Seller Tools',
 'blurb': 'Compare Amazon’s 15% referral fee against eBay’s 13.25% Final Value Fee to see which nets more per order.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '100'},
   {'id': 'shippingCharged', 'label': 'Shipping charged to buyer ($)', 'value': '0'},
   {'id': 'cogs', 'label': 'Product cost (COGS) ($)', 'value': '25'},
   {'id': 'shippingCost', 'label': 'Shipping cost you pay ($)', 'value': '0'},
   {'id': 'monthlyOrders', 'label': 'Orders per month', 'value': '100'},
   {'id': 'customPercent', 'label': 'Amazon fee rate (%)', 'value': '15'},
   {'id': 'customFixed', 'label': 'Amazon fixed fee per order ($)', 'value': '0.99'},
   {'id': 'isIntl', 'label': 'International card?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
   {'id': 'isCurrencyConv', 'label': 'Currency conversion?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
 ],
 'js': r'''function calc(inp){
  var gross = inp.salePrice + inp.shippingCharged;
  var intl = inp.isIntl === 'yes', conv = inp.isCurrencyConv === 'yes';
  // Standard 2026 rates from config.js FIGUREQUICK_PLATFORMS:
  // [percentFee, fixedFee, intlExtraPercent, currencyConvPercent, subscriptionFeeMonthly]
  function feeFor(r, useCustom){
    var pct = useCustom ? inp.customPercent : r[0];
    var fix = useCustom ? inp.customFixed : r[1];
    if (intl) pct += r[2];
    if (conv) pct += r[3];
    var fee = gross > 0 ? gross * (pct / 100) + fix : 0;
    var netPayout = gross - fee;
    var netProfit = netPayout - inp.shippingCost - inp.cogs;
    var margin = gross > 0 ? netProfit / gross * 100 : 0;
    var rev = (pct < 100 && gross > 0) ? (gross + fix) / (1 - pct / 100) : gross;
    return {fee: fee, netPayout: netPayout, netProfit: netProfit, margin: margin, rev: rev,
            monthlyFees: fee * inp.monthlyOrders,
            monthlyProfit: netProfit * inp.monthlyOrders - (r[4] || 0)};
  }
  var A = feeFor([15, 0.99, 0, 1.5, 39.99], true);  // Amazon (Referral + FBM/FBA) (primary — uses the custom rate fields)
  var B = feeFor([13.25, 0.4, 1.65, 3, 0], false); // eBay Managed Payments
  var out = [
    ['Amazon fee', money(A.fee)],
    ['Amazon net payout', money(A.netPayout)],
    ['Amazon net profit / order', money(A.netProfit)],
    ['Amazon monthly net profit', money(A.monthlyProfit)],
    ['Amazon monthly fees', money(A.monthlyFees) + '/mo'],
    ['Amazon reverse invoice amount', money(A.rev)],
    ['eBay fee', money(B.fee)],
    ['eBay net payout', money(B.netPayout)],
    ['eBay net profit / order', money(B.netProfit)],
    ['eBay monthly net profit', money(B.monthlyProfit)],
    ['eBay monthly fees', money(B.monthlyFees) + '/mo'],
    ['eBay reverse invoice amount', money(B.rev)],
  ];
  var rows = [
    ['Stripe', [2.9, 0.3, 1.5, 1, 0]],
    ['PayPal Business', [3.49, 0.49, 1.5, 3, 0]],
    ['Square', [2.9, 0.3, 0, 0, 0]],
    ['Shopify (Basic)', [2.9, 0.3, 1.5, 1.5, 39]],
    ['Etsy', [9.5, 0.45, 2.5, 2.5, 0]],
    ['Amazon (Referral + FBM/FBA)', [15, 0.99, 0, 1.5, 39.99], true],
    ['eBay Managed Payments', [13.25, 0.4, 1.65, 3, 0]],
    ['TikTok Shop', [8, 0.3, 0, 0, 0]],
    ['Gumroad', [12.9, 0.3, 1.5, 1, 0]],
    ['Lemon Squeezy', [5, 0.5, 1.5, 1, 0]]
  ].map(function(r){
    var x = feeFor(r[1], r.length > 2);
    var diff = x.monthlyProfit - A.monthlyProfit;
    return [r[0], r[1][0] + '% + ' + money(r[1][1]), money(x.fee), money(x.netPayout),
            money(x.netProfit) + ' (' + x.margin.toFixed(1) + '%)', money(x.monthlyProfit),
            r.length > 2 ? 'Selected' : (diff >= 0 ? '+ ' + money(diff) + '/mo' : '- ' + money(-diff) + '/mo')];
  });
  out.push(['All 10 platforms compared', {table: {headers: ['Platform', 'Standard rate', 'Fee / order', 'Net payout', 'Net profit / order', 'Monthly net profit', 'vs primary'], rows: rows}}]);
  return out;
}
''',
 'how': '''<p>The fee on any platform is Gross × Fee% + Fixed fee, where Gross is the sale price plus any shipping you charge the buyer. Net payout is Gross minus the fee, and net profit per order is the payout minus your product cost and the shipping you pay. The reverse invoice amount — what to charge so you net a chosen amount after fees — is (Target + Fixed fee) ÷ (1 − Fee%). International cards add the platform’s international surcharge to the percentage, and currency conversion adds its conversion surcharge.</p>
<p>Amazon charges a 15% referral fee in most categories plus $0.99 per order and a $39.99/month Professional subscription, with +1.5% for currency conversion and no international surcharge. eBay charges a 13.25% Final Value Fee plus $0.40 per order, with +1.65% for international cards and +3.0% for currency conversion. On a $100 domestic sale that is $15.99 versus $13.65 — a $2.34 gap per order in eBay’s favour. The table below runs the same inputs through all ten platforms so you can see the full ranking, not just these two.</p>
<p>Use the fee-rate override to test a negotiated or enterprise rate: type your own percentage and fixed fee and the Amazon lines and the whole table update. The monthly profit lines subtract each platform’s subscription (Amazon ($39.99/mo)), so a cheap per-order rate can still lose at low volume once the subscription is counted.</p><p>Example: On a $100 sale with $25 of product cost, Amazon takes $15.99 and eBay takes $13.65 — a $2.34 gap per order in eBay’s favour — leaving $59.01 versus $61.35 profit per order, or $5,861.01 versus $6,135.00 a month at 100 orders.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 15, 'customFixed': 0.99, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Amazon fee', '$15.99'], ['Amazon net payout', '$84.01'], ['Amazon net profit / order', '$59.01'], ['Amazon monthly net profit', '$5,861.01'], ['Amazon monthly fees', '$1,599.00/mo'], ['Amazon reverse invoice amount', '$118.81'], ['eBay fee', '$13.65'], ['eBay net payout', '$86.35'], ['eBay net profit / order', '$61.35'], ['eBay monthly net profit', '$6,135.00'], ['eBay monthly fees', '$1,365.00/mo'], ['eBay reverse invoice amount', '$115.73']]},
   {'inp': {'salePrice': 450, 'shippingCharged': 10, 'cogs': 120, 'shippingCost': 15, 'monthlyOrders': 80, 'customPercent': 15, 'customFixed': 0.99, 'isIntl': 'yes', 'isCurrencyConv': 'yes'},
    'expect': [['Amazon fee', '$76.89'], ['Amazon net payout', '$383.11'], ['Amazon net profit / order', '$248.11'], ['Amazon monthly net profit', '$19,808.81'], ['Amazon monthly fees', '$6,151.20/mo'], ['Amazon reverse invoice amount', '$552.08'], ['eBay fee', '$82.74'], ['eBay net payout', '$377.26'], ['eBay net profit / order', '$242.26'], ['eBay monthly net profit', '$19,380.80'], ['eBay monthly fees', '$6,619.20/mo'], ['eBay reverse invoice amount', '$560.78']]},
 ],
}

CATKEY = 'shopify'
