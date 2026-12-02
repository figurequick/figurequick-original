SPEC = {
 'slug': 'paypal-vs-square-calculator',
 'title': 'PayPal vs Square Invoice Fee Calculator',
 'seo_title': 'PayPal vs Square Invoice Fee Calculator (2026)',
 'desc': 'See how much freelancers and agencies save switching from PayPal\'s 3.49% + $0.49 rate to Square\'s 2.9% + $0.30 invoicing fee.',
 'catname': 'Freelance & Gig Work Calculators',
 'catpage': 'freelance-calculators.html',
 'niche': 'Freelance & Gig Work',
 'blurb': 'Compare PayPal invoicing fees against Square on the same invoice, including international and currency-conversion costs.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '100'},
   {'id': 'shippingCharged', 'label': 'Shipping charged to buyer ($)', 'value': '0'},
   {'id': 'cogs', 'label': 'Product cost (COGS) ($)', 'value': '25'},
   {'id': 'shippingCost', 'label': 'Shipping cost you pay ($)', 'value': '0'},
   {'id': 'monthlyOrders', 'label': 'Orders per month', 'value': '100'},
   {'id': 'customPercent', 'label': 'PayPal fee rate (%)', 'value': '3.49'},
   {'id': 'customFixed', 'label': 'PayPal fixed fee per order ($)', 'value': '0.49'},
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
  var A = feeFor([3.49, 0.49, 1.5, 3, 0], true);  // PayPal Business (primary — uses the custom rate fields)
  var B = feeFor([2.9, 0.3, 0, 0, 0], false); // Square
  var out = [
    ['PayPal fee', money(A.fee)],
    ['PayPal net payout', money(A.netPayout)],
    ['PayPal net profit / order', money(A.netProfit)],
    ['PayPal monthly net profit', money(A.monthlyProfit)],
    ['PayPal monthly fees', money(A.monthlyFees) + '/mo'],
    ['PayPal reverse invoice amount', money(A.rev)],
    ['Square fee', money(B.fee)],
    ['Square net payout', money(B.netPayout)],
    ['Square net profit / order', money(B.netProfit)],
    ['Square monthly net profit', money(B.monthlyProfit)],
    ['Square monthly fees', money(B.monthlyFees) + '/mo'],
    ['Square reverse invoice amount', money(B.rev)],
  ];
  var rows = [
    ['Stripe', [2.9, 0.3, 1.5, 1, 0]],
    ['PayPal Business', [3.49, 0.49, 1.5, 3, 0], true],
    ['Square', [2.9, 0.3, 0, 0, 0]],
    ['Shopify (Basic)', [2.9, 0.3, 1.5, 1.5, 39]],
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
<p>PayPal charges 3.49% + $0.49, with +1.5% for international cards and +3.0% for currency conversion. Square charges 2.9% + $0.30 for online payments and adds nothing for international cards or currency conversion. On a $100 domestic sale that is $3.98 versus $3.20 — a $0.78 gap per order in Square’s favour. The table below runs the same inputs through all ten platforms so you can see the full ranking, not just these two.</p>
<p>Use the fee-rate override to test a negotiated or enterprise rate: type your own percentage and fixed fee and the PayPal lines and the whole table update. Neither platform charges a monthly subscription, so monthly profit is simply the per-order profit times your order volume.</p><p>Example: On a $100 sale with $25 of product cost, PayPal takes $3.98 and Square takes $3.20 — a $0.78 gap per order in Square’s favour — leaving $71.02 versus $71.80 profit per order, or $7,102.00 versus $7,180.00 a month at 100 orders.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 3.49, 'customFixed': 0.49, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['PayPal fee', '$3.98'], ['PayPal net payout', '$96.02'], ['PayPal net profit / order', '$71.02'], ['PayPal monthly net profit', '$7,102.00'], ['PayPal monthly fees', '$398.00/mo'], ['PayPal reverse invoice amount', '$104.12'], ['Square fee', '$3.20'], ['Square net payout', '$96.80'], ['Square net profit / order', '$71.80'], ['Square monthly net profit', '$7,180.00'], ['Square monthly fees', '$320.00/mo'], ['Square reverse invoice amount', '$103.30']]},
   {'inp': {'salePrice': 450, 'shippingCharged': 10, 'cogs': 120, 'shippingCost': 15, 'monthlyOrders': 80, 'customPercent': 3.49, 'customFixed': 0.49, 'isIntl': 'yes', 'isCurrencyConv': 'yes'},
    'expect': [['PayPal fee', '$37.24'], ['PayPal net payout', '$422.76'], ['PayPal net profit / order', '$287.76'], ['PayPal monthly net profit', '$23,020.48'], ['PayPal monthly fees', '$2,979.52/mo'], ['PayPal reverse invoice amount', '$500.48'], ['Square fee', '$13.64'], ['Square net payout', '$446.36'], ['Square net profit / order', '$311.36'], ['Square monthly net profit', '$24,908.80'], ['Square monthly fees', '$1,091.20/mo'], ['Square reverse invoice amount', '$474.05']]},
 ],
}

CATKEY = 'wise'
