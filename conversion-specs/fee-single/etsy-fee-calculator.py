SPEC = {
 'slug': 'etsy-fee-calculator',
 'title': 'Etsy Fee Calculator',
 'seo_title': 'Etsy Fee Calculator (2026)',
 'desc': 'See your true Etsy take-home profit after the $0.20 listing fee, 6.5% transaction fee, 3% + $0.25 Etsy Payments fee, and Offsite Ads.',
 'catname': 'E-Commerce & Seller Tools Calculators',
 'catpage': 'ecommerce-calculators.html',
 'niche': 'E-Commerce & Seller Tools',
 'blurb': 'See your true Etsy take-home after listing, transaction, and payment fees.',
 'fields': [{'id': 'salePrice', 'label': 'Sale price ($)', 'value': '100'}, {'id': 'shippingCharged', 'label': 'Shipping charged to buyer ($)', 'value': '0'}, {'id': 'cogs', 'label': 'Product cost / COGS ($)', 'value': '25'}, {'id': 'shippingCost', 'label': 'Your shipping cost ($)', 'value': '0'}, {'id': 'monthlyOrders', 'label': 'Orders per month', 'value': '100'}, {'id': 'customPercent', 'label': 'Fee rate (%)', 'value': '9.5'}, {'id': 'customFixed', 'label': 'Fixed fee per order ($)', 'value': '0.45'}, {'id': 'isIntl', 'label': 'International card?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]}, {'id': 'isCurrencyConv', 'label': 'Currency conversion?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]}],
 'js': r'''
// Etsy — rates from FIGUREQUICK_PLATFORMS in config.js: 9.5% + $0.45 per order, +2.5% international, +2.5% currency conversion, $0/mo subscription
var PRIMARY = {id: 'etsy', name: 'Etsy', percentFee: 9.5, fixedFee: 0.45, intlExtraPercent: 2.5, currencyConvPercent: 2.5, subscriptionFeeMonthly: 0};
var PLATFORMS = [
  {id: 'stripe', name: 'Stripe', percentFee: 2.9, fixedFee: 0.3, intlExtraPercent: 1.5, currencyConvPercent: 1, subscriptionFeeMonthly: 0},
  {id: 'paypal', name: 'PayPal Business', percentFee: 3.49, fixedFee: 0.49, intlExtraPercent: 1.5, currencyConvPercent: 3, subscriptionFeeMonthly: 0},
  {id: 'square', name: 'Square', percentFee: 2.9, fixedFee: 0.3, intlExtraPercent: 0, currencyConvPercent: 0, subscriptionFeeMonthly: 0},
  {id: 'shopify', name: 'Shopify (Basic)', percentFee: 2.9, fixedFee: 0.3, intlExtraPercent: 1.5, currencyConvPercent: 1.5, subscriptionFeeMonthly: 39},
  {id: 'etsy', name: 'Etsy', percentFee: 9.5, fixedFee: 0.45, intlExtraPercent: 2.5, currencyConvPercent: 2.5, subscriptionFeeMonthly: 0},
  {id: 'amazon', name: 'Amazon (Referral + FBM/FBA)', percentFee: 15, fixedFee: 0.99, intlExtraPercent: 0, currencyConvPercent: 1.5, subscriptionFeeMonthly: 39.99},
  {id: 'ebay', name: 'eBay Managed Payments', percentFee: 13.25, fixedFee: 0.4, intlExtraPercent: 1.65, currencyConvPercent: 3, subscriptionFeeMonthly: 0},
  {id: 'tiktok', name: 'TikTok Shop', percentFee: 8, fixedFee: 0.3, intlExtraPercent: 0, currencyConvPercent: 0, subscriptionFeeMonthly: 0},
  {id: 'gumroad', name: 'Gumroad', percentFee: 12.9, fixedFee: 0.3, intlExtraPercent: 1.5, currencyConvPercent: 1, subscriptionFeeMonthly: 0},
  {id: 'lemonsqueezy', name: 'Lemon Squeezy', percentFee: 5, fixedFee: 0.5, intlExtraPercent: 1.5, currencyConvPercent: 1, subscriptionFeeMonthly: 0}
];
function feeFor(p, gross, shipCost, cogs, orders, intl, conv, custPct, custFix){
  var pct = (typeof custPct === 'number') ? custPct : p.percentFee;
  var fix = (typeof custFix === 'number') ? custFix : p.fixedFee;
  if (intl) pct += p.intlExtraPercent || 0;
  if (conv) pct += p.currencyConvPercent || 0;
  var fee = gross > 0 ? gross * (pct / 100) + fix : 0;
  var net = gross - fee;
  var profit = net - shipCost - cogs;
  var margin = gross > 0 ? profit / gross * 100 : 0;
  var eff = gross > 0 ? fee / gross * 100 : 0;
  var rev = (pct < 100 && gross > 0) ? (gross + fix) / (1 - pct / 100) : gross;
  return {fee: fee, netPayout: net, netProfit: profit, margin: margin, effectiveFeePct: eff,
          reverseGross: rev, monthlyFees: fee * orders,
          monthlyProfit: profit * orders - (p.subscriptionFeeMonthly || 0)};
}
function m(v){ return v < 0 ? '-' + money(-v) : money(v); }
function calc(inp){
  var gross = inp.salePrice + inp.shippingCharged;
  var intl = inp.isIntl === 'yes';
  var conv = inp.isCurrencyConv === 'yes';
  var r = feeFor(PRIMARY, gross, inp.shippingCost, inp.cogs, inp.monthlyOrders, intl, conv, inp.customPercent, inp.customFixed);
  var rows = PLATFORMS.map(function(p){
    var s = feeFor(p, gross, inp.shippingCost, inp.cogs, inp.monthlyOrders, intl, conv,
                   p.id === PRIMARY.id ? inp.customPercent : undefined,
                   p.id === PRIMARY.id ? inp.customFixed : undefined);
    var diff = s.monthlyProfit - r.monthlyProfit;
    var vs = p.id === PRIMARY.id ? 'Selected' : (diff >= 0 ? '+' + m(diff) : m(diff)) + '/mo';
    return [p.name, p.percentFee + '% + ' + money(p.fixedFee), m(s.fee), m(s.netPayout),
            m(s.netProfit) + ' (' + s.margin.toFixed(1) + '%)', m(s.monthlyProfit), vs];
  });
  return [['Platform Fee', m(r.fee)],
          ['Net Payout', m(r.netPayout)],
          ['Net Profit / Order', m(r.netProfit)],
          ['Monthly Net Profit', m(r.monthlyProfit)],
          ['Effective Fee Rate', r.effectiveFeePct.toFixed(2) + '%'],
          ['Net Margin', r.margin.toFixed(1) + '%'],
          ['Monthly Fees', m(r.monthlyFees)],
          ['Reverse Invoice Amount', m(r.reverseGross)],
          ['Platform comparison', {table: {headers: ['Platform', 'Rate', 'Platform Fee', 'Net Payout', 'Net Profit / Order', 'Monthly Net Profit', 'vs Selected'], rows: rows}}]];
}
''',
 'how': '''<p>Every Etsy sale loses two slices to fees: a percentage of the gross sale (sale price plus shipping charged to the buyer) and a fixed amount per order. Etsy's combined rate is 9.5% plus $0.45: a 6.5% transaction fee, a 3% plus $0.25 Etsy Payments fee, and the $0.20 listing fee rolled into the fixed amount. An international sale adds another 2.5%, and a currency conversion adds 2.5% more. The fee is Fee = Gross × Rate% + Fixed Fee, so the fee grows with the sale price while the fixed amount stays the same.</p><p>What reaches your bank is the net payout — gross minus the fee. Subtract your product cost and what you paid to ship, and you get net profit per order; multiply that by your monthly orders for monthly net profit. Etsy has no monthly subscription, so monthly profit is simply per-order profit times orders. On a $100 sale with $25 of product cost, Etsy takes $9.95, leaving $65.05 of profit per order — $6,505.00 a month at 100 orders.</p><p>If you need to receive an exact amount, work backwards: charge (Desired Net + Fixed Fee) ÷ (1 − Rate%). That reverse invoice amount is what to put on the invoice so the fee comes out of the buyer's payment instead of your margin. The comparison table runs the same sale through all ten platforms, so check the monthly column, not just the per-order rate: a low headline rate can still lose at low volume, and a subscription plan only wins once your orders cover its monthly cost.</p><p>Example: Sell an item for $100 with $25 of product cost and 100 orders a month: Etsy takes a $9.95 fee, leaving a $90.05 payout and $65.05 profit per order — $6,505.00 a month.</p><p>Learn more in our guide: <a href="./how-to-price-an-etsy-listing.html">How to Price an Etsy Listing</a>.</p>''',
 'test': [{'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 9.5, 'customFixed': 0.45, 'isIntl': 'no', 'isCurrencyConv': 'no'}, 'expect': [['Platform Fee', '$9.95'], ['Net Payout', '$90.05'], ['Net Profit / Order', '$65.05'], ['Monthly Net Profit', '$6,505.00'], ['Effective Fee Rate', '9.95%'], ['Net Margin', '65.0%'], ['Monthly Fees', '$995.00'], ['Reverse Invoice Amount', '$110.99']]}, {'inp': {'salePrice': 250, 'shippingCharged': 12.5, 'cogs': 80, 'shippingCost': 9.99, 'monthlyOrders': 40, 'customPercent': 9.5, 'customFixed': 0.45, 'isIntl': 'yes', 'isCurrencyConv': 'yes'}, 'expect': [['Platform Fee', '$38.51'], ['Net Payout', '$223.99'], ['Net Profit / Order', '$134.00'], ['Monthly Net Profit', '$5,359.90'], ['Effective Fee Rate', '14.67%'], ['Net Margin', '51.0%'], ['Monthly Fees', '$1,540.50'], ['Reverse Invoice Amount', '$307.54']]}, {'inp': {'salePrice': 49.99, 'shippingCharged': 4.99, 'cogs': 12, 'shippingCost': 3.5, 'monthlyOrders': 250, 'customPercent': 2.0, 'customFixed': 0.1, 'isIntl': 'no', 'isCurrencyConv': 'no'}, 'expect': [['Platform Fee', '$1.20'], ['Net Payout', '$53.78'], ['Net Profit / Order', '$38.28'], ['Monthly Net Profit', '$9,570.10'], ['Effective Fee Rate', '2.18%'], ['Net Margin', '69.6%'], ['Monthly Fees', '$299.90'], ['Reverse Invoice Amount', '$56.20']]}],
}

CATKEY = 'shopify'
