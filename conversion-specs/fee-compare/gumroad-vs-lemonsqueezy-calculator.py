SPEC = {
 'slug': 'gumroad-vs-lemonsqueezy-calculator',
 'title': 'Gumroad vs Lemon Squeezy Fee Calculator',
 'seo_title': 'Gumroad vs Lemon Squeezy Fees (2026)',
 'desc': 'See how much Gumroad\'s 10% + processing fee costs you per year compared to Lemon Squeezy\'s 5% + $0.50 flat rate. Free, instant, and private.',
 'catname': 'E-Commerce & Seller Tools Calculators',
 'catpage': 'ecommerce-calculators.html',
 'niche': 'E-Commerce & Seller Tools',
 'blurb': 'See what Gumroad’s 10% + processing fee costs you versus Lemon Squeezy’s 5% + $0.50 flat rate.',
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
  var B = feeFor([5, 0.5, 1.5, 1, 0], false); // Lemon Squeezy
  var out = [
    ['Gumroad fee', money(A.fee)],
    ['Gumroad net payout', money(A.netPayout)],
    ['Gumroad net profit / order', money(A.netProfit)],
    ['Gumroad monthly net profit', money(A.monthlyProfit)],
    ['Gumroad monthly fees', money(A.monthlyFees) + '/mo'],
    ['Gumroad reverse invoice amount', money(A.rev)],
    ['Lemon Squeezy fee', money(B.fee)],
    ['Lemon Squeezy net payout', money(B.netPayout)],
    ['Lemon Squeezy net profit / order', money(B.netProfit)],
    ['Lemon Squeezy monthly net profit', money(B.monthlyProfit)],
    ['Lemon Squeezy monthly fees', money(B.monthlyFees) + '/mo'],
    ['Lemon Squeezy reverse invoice amount', money(B.rev)],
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
<p>Gumroad charges a 10% platform fee plus card processing (2.9% + $0.30), modelled here as 12.9% + $0.30, with +1.5% for international cards and +1.0% for currency conversion. Lemon Squeezy charges 5% + $0.50 all-in as merchant of record, with +1.5% for international cards and +1.0% for currency conversion. On a $100 domestic sale that is $13.20 versus $5.50 — a $7.70 gap per order in Lemon Squeezy’s favour. The table below runs the same inputs through all ten platforms so you can see the full ranking, not just these two.</p>
<p>Use the fee-rate override to test a negotiated or enterprise rate: type your own percentage and fixed fee and the Gumroad lines and the whole table update. Neither platform charges a monthly subscription, so monthly profit is simply the per-order profit times your order volume.</p><p>Example: On a $100 sale with $25 of product cost, Gumroad takes $13.20 and Lemon Squeezy takes $5.50 — a $7.70 gap per order in Lemon Squeezy’s favour — leaving $61.80 versus $69.50 profit per order, or $6,180.00 versus $6,950.00 a month at 100 orders.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 12.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Gumroad fee', '$13.20'], ['Gumroad net payout', '$86.80'], ['Gumroad net profit / order', '$61.80'], ['Gumroad monthly net profit', '$6,180.00'], ['Gumroad monthly fees', '$1,320.00/mo'], ['Gumroad reverse invoice amount', '$115.15'], ['Lemon Squeezy fee', '$5.50'], ['Lemon Squeezy net payout', '$94.50'], ['Lemon Squeezy net profit / order', '$69.50'], ['Lemon Squeezy monthly net profit', '$6,950.00'], ['Lemon Squeezy monthly fees', '$550.00/mo'], ['Lemon Squeezy reverse invoice amount', '$105.79']]},
   {'inp': {'salePrice': 450, 'shippingCharged': 10, 'cogs': 120, 'shippingCost': 15, 'monthlyOrders': 80, 'customPercent': 12.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'yes'},
    'expect': [['Gumroad fee', '$71.14'], ['Gumroad net payout', '$388.86'], ['Gumroad net profit / order', '$253.86'], ['Gumroad monthly net profit', '$20,308.80'], ['Gumroad monthly fees', '$5,691.20/mo'], ['Gumroad reverse invoice amount', '$544.09'], ['Lemon Squeezy fee', '$35.00'], ['Lemon Squeezy net payout', '$425.00'], ['Lemon Squeezy net profit / order', '$290.00'], ['Lemon Squeezy monthly net profit', '$23,200.00'], ['Lemon Squeezy monthly fees', '$2,800.00/mo'], ['Lemon Squeezy reverse invoice amount', '$497.84']]},
 ],
}

CATKEY = 'sellfy'
