SPEC = {
 'slug': 'shopify-vs-tiktok-shop-calculator',
 'title': 'Shopify vs TikTok Shop Margin Comparison',
 'seo_title': 'Shopify vs TikTok Shop Fee Calculator (2026)',
 'desc': 'Compare TikTok Shop\'s 8% referral fee against Shopify\'s 2.9% + $0.30 rate and calculate your blended social commerce margin.',
 'catname': 'E-Commerce & Seller Tools Calculators',
 'catpage': 'ecommerce-calculators.html',
 'niche': 'E-Commerce & Seller Tools',
 'blurb': 'Compare TikTok Shop’s 8% referral fee against Shopify’s 2.9% + $0.30 rate on the same sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '100'},
   {'id': 'shippingCharged', 'label': 'Shipping charged to buyer ($)', 'value': '0'},
   {'id': 'cogs', 'label': 'Product cost (COGS) ($)', 'value': '25'},
   {'id': 'shippingCost', 'label': 'Shipping cost you pay ($)', 'value': '0'},
   {'id': 'monthlyOrders', 'label': 'Orders per month', 'value': '100'},
   {'id': 'customPercent', 'label': 'Shopify fee rate (%)', 'value': '2.9'},
   {'id': 'customFixed', 'label': 'Shopify fixed fee per order ($)', 'value': '0.3'},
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
  var A = feeFor([2.9, 0.3, 1.5, 1.5, 39], true);  // Shopify (Basic) (primary — uses the custom rate fields)
  var B = feeFor([8, 0.3, 0, 0, 0], false); // TikTok Shop
  var out = [
    ['Shopify fee', money(A.fee)],
    ['Shopify net payout', money(A.netPayout)],
    ['Shopify net profit / order', money(A.netProfit)],
    ['Shopify monthly net profit', money(A.monthlyProfit)],
    ['Shopify monthly fees', money(A.monthlyFees) + '/mo'],
    ['Shopify reverse invoice amount', money(A.rev)],
    ['TikTok Shop fee', money(B.fee)],
    ['TikTok Shop net payout', money(B.netPayout)],
    ['TikTok Shop net profit / order', money(B.netProfit)],
    ['TikTok Shop monthly net profit', money(B.monthlyProfit)],
    ['TikTok Shop monthly fees', money(B.monthlyFees) + '/mo'],
    ['TikTok Shop reverse invoice amount', money(B.rev)],
  ];
  var rows = [
    ['Stripe', [2.9, 0.3, 1.5, 1, 0]],
    ['PayPal Business', [3.49, 0.49, 1.5, 3, 0]],
    ['Square', [2.9, 0.3, 0, 0, 0]],
    ['Shopify (Basic)', [2.9, 0.3, 1.5, 1.5, 39], true],
    ['Etsy', [9.5, 0.45, 2.5, 2.5, 0]],
    ['Amazon (Referral + FBM/FBA)', [15, 0.99, 0, 1.5, 39.99]],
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
<p>Shopify (Basic) charges 2.9% + $0.30 through Shopify Payments with 0% marketplace commission, plus a $39/month subscription, +1.5% for international cards and +1.5% for currency conversion. TikTok Shop charges an 8% referral fee that already includes payment processing, with no international or conversion surcharge. On a $100 domestic sale that is $3.20 versus $8.30 — a $5.10 gap per order in Shopify’s favour. The table below runs the same inputs through all ten platforms so you can see the full ranking, not just these two.</p>
<p>Use the fee-rate override to test a negotiated or enterprise rate: type your own percentage and fixed fee and the Shopify lines and the whole table update. The monthly profit lines subtract each platform’s subscription (Shopify ($39/mo)), so a cheap per-order rate can still lose at low volume once the subscription is counted.</p><p>Example: On a $100 sale with $25 of product cost, Shopify takes $3.20 and TikTok Shop takes $8.30 — a $5.10 gap per order in Shopify’s favour — leaving $71.80 versus $66.70 profit per order, or $7,141.00 versus $6,670.00 a month at 100 orders.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$3.20'], ['Shopify net payout', '$96.80'], ['Shopify net profit / order', '$71.80'], ['Shopify monthly net profit', '$7,141.00'], ['Shopify monthly fees', '$320.00/mo'], ['Shopify reverse invoice amount', '$103.30'], ['TikTok Shop fee', '$8.30'], ['TikTok Shop net payout', '$91.70'], ['TikTok Shop net profit / order', '$66.70'], ['TikTok Shop monthly net profit', '$6,670.00'], ['TikTok Shop monthly fees', '$830.00/mo'], ['TikTok Shop reverse invoice amount', '$109.02']]},
   {'inp': {'salePrice': 450, 'shippingCharged': 10, 'cogs': 120, 'shippingCost': 15, 'monthlyOrders': 80, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'yes'},
    'expect': [['Shopify fee', '$27.44'], ['Shopify net payout', '$432.56'], ['Shopify net profit / order', '$297.56'], ['Shopify monthly net profit', '$23,765.80'], ['Shopify monthly fees', '$2,195.20/mo'], ['Shopify reverse invoice amount', '$489.16'], ['TikTok Shop fee', '$37.10'], ['TikTok Shop net payout', '$422.90'], ['TikTok Shop net profit / order', '$287.90'], ['TikTok Shop monthly net profit', '$23,032.00'], ['TikTok Shop monthly fees', '$2,968.00/mo'], ['TikTok Shop reverse invoice amount', '$500.33']]},
 ],
}

CATKEY = 'shopify'
