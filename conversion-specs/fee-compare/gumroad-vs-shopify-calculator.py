SPEC = {
 'slug': 'gumroad-vs-shopify-calculator',
 'title': 'Gumroad vs Shopify Profit Calculator',
 'seo_title': 'Gumroad vs Shopify Fee Calculator (2026)',
 'desc': 'Calculate how much you save moving digital products or merch from Gumroad (12.9% fee) to Shopify (2.9% fee). Free, instant, and private.',
 'catname': 'E-Commerce & Seller Tools Calculators',
 'catpage': 'ecommerce-calculators.html',
 'niche': 'E-Commerce & Seller Tools',
 'blurb': 'Compare Gumroad’s 12.9% fee against Shopify’s 2.9% fee on the same digital sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '100'},
   {'id': 'shippingCharged', 'label': 'Shipping charged to buyer ($)', 'value': '0'},
   {'id': 'cogs', 'label': 'Product cost (COGS) ($)', 'value': '25'},
   {'id': 'shippingCost', 'label': 'Shipping cost you pay ($)', 'value': '0'},
   {'id': 'monthlyOrders', 'label': 'Orders per month', 'value': '100'},
   {'id': 'customPercent', 'label': 'Gumroad fee rate (%)', 'value': '12.9'},
   {'id': 'customFixed', 'label': 'Gumroad fixed fee per order ($)', 'value': '0.3'},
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
  var A = feeFor([12.9, 0.3, 1.5, 1, 0], true);  // Gumroad (primary — uses the custom rate fields)
  var B = feeFor([2.9, 0.3, 1.5, 1.5, 39], false); // Shopify (Basic)
  var out = [
    ['Gumroad fee', money(A.fee)],
    ['Gumroad net payout', money(A.netPayout)],
    ['Gumroad net profit / order', money(A.netProfit)],
    ['Gumroad monthly net profit', money(A.monthlyProfit)],
    ['Gumroad monthly fees', money(A.monthlyFees) + '/mo'],
    ['Gumroad reverse invoice amount', money(A.rev)],
    ['Shopify fee', money(B.fee)],
    ['Shopify net payout', money(B.netPayout)],
    ['Shopify net profit / order', money(B.netProfit)],
    ['Shopify monthly net profit', money(B.monthlyProfit)],
    ['Shopify monthly fees', money(B.monthlyFees) + '/mo'],
    ['Shopify reverse invoice amount', money(B.rev)],
  ];
  var rows = [
    ['Stripe', [2.9, 0.3, 1.5, 1, 0]],
    ['PayPal Business', [3.49, 0.49, 1.5, 3, 0]],
    ['Square', [2.9, 0.3, 0, 0, 0]],
    ['Shopify (Basic)', [2.9, 0.3, 1.5, 1.5, 39]],
    ['Etsy', [9.5, 0.45, 2.5, 2.5, 0]],
    ['Amazon (Referral + FBM/FBA)', [15, 0.99, 0, 1.5, 39.99]],
    ['eBay Managed Payments', [13.25, 0.4, 1.65, 3, 0]],
    ['TikTok Shop', [8, 0.3, 0, 0, 0]],
    ['Gumroad', [12.9, 0.3, 1.5, 1, 0], true],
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
<p>Gumroad charges a 10% platform fee plus card processing (2.9% + $0.30), modelled here as 12.9% + $0.30, with +1.5% for international cards and +1.0% for currency conversion. Shopify (Basic) charges 2.9% + $0.30 through Shopify Payments with 0% marketplace commission, plus a $39/month subscription, +1.5% for international cards and +1.5% for currency conversion. On a $100 domestic sale that is $13.20 versus $3.20 — a $10.00 gap per order in Shopify’s favour. The table below runs the same inputs through all ten platforms so you can see the full ranking, not just these two.</p>
<p>Use the fee-rate override to test a negotiated or enterprise rate: type your own percentage and fixed fee and the Gumroad lines and the whole table update. The monthly profit lines subtract each platform’s subscription (Shopify ($39/mo)), so a cheap per-order rate can still lose at low volume once the subscription is counted.</p><p>Example: On a $100 sale with $25 of product cost, Gumroad takes $13.20 and Shopify takes $3.20 — a $10.00 gap per order in Shopify’s favour — leaving $61.80 versus $71.80 profit per order, or $6,180.00 versus $7,141.00 a month at 100 orders.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 12.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Gumroad fee', '$13.20'], ['Gumroad net payout', '$86.80'], ['Gumroad net profit / order', '$61.80'], ['Gumroad monthly net profit', '$6,180.00'], ['Gumroad monthly fees', '$1,320.00/mo'], ['Gumroad reverse invoice amount', '$115.15'], ['Shopify fee', '$3.20'], ['Shopify net payout', '$96.80'], ['Shopify net profit / order', '$71.80'], ['Shopify monthly net profit', '$7,141.00'], ['Shopify monthly fees', '$320.00/mo'], ['Shopify reverse invoice amount', '$103.30']]},
   {'inp': {'salePrice': 450, 'shippingCharged': 10, 'cogs': 120, 'shippingCost': 15, 'monthlyOrders': 80, 'customPercent': 12.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'yes'},
    'expect': [['Gumroad fee', '$71.14'], ['Gumroad net payout', '$388.86'], ['Gumroad net profit / order', '$253.86'], ['Gumroad monthly net profit', '$20,308.80'], ['Gumroad monthly fees', '$5,691.20/mo'], ['Gumroad reverse invoice amount', '$544.09'], ['Shopify fee', '$27.44'], ['Shopify net payout', '$432.56'], ['Shopify net profit / order', '$297.56'], ['Shopify monthly net profit', '$23,765.80'], ['Shopify monthly fees', '$2,195.20/mo'], ['Shopify reverse invoice amount', '$489.16']]},
 ],
}

CATKEY = 'sellfy'
