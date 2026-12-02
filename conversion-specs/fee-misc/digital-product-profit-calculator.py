SPEC = {
 'slug': 'digital-product-profit-calculator',
 'title': 'Digital Product Fee & Revenue Calculator',
 'seo_title': 'Digital Product Profit Calculator (2026)',
 'desc': 'Calculate net revenue on ebooks, Notion templates, SaaS boilerplates, and online courses across Lemon Squeezy, Gumroad, Shopify, and Stripe.',
 'catname': 'E-Commerce & Seller Tools Calculators', 'catpage': 'ecommerce-calculators.html',
 'niche': 'E-Commerce & Seller Tools',
 'blurb': 'Price your ebook, template, or course after the platform takes its cut — compare Lemon Squeezy, Gumroad, Shopify, and Stripe on the same sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale / Invoice Price ($)', 'value': '100'},
   {'id': 'shippingCharged', 'label': 'Shipping Charged ($)', 'value': '0'},
   {'id': 'cogs', 'label': 'Product Cost (COGS) ($)', 'value': '25'},
   {'id': 'shippingCost', 'label': 'Shipping Cost to You ($)', 'value': '0'},
   {'id': 'monthlyOrders', 'label': 'Estimated Monthly Orders', 'value': '100'},
   {'id': 'customPercent', 'label': 'Fee % Override (%)', 'value': '5'},
   {'id': 'customFixed', 'label': 'Fixed Fee Override ($)', 'value': '0.50'},
   {'id': 'isIntl', 'label': 'International card?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
   {'id': 'isCurrencyConv', 'label': 'Currency conversion required?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
 ],
 'js': r'''
function calc(inp){
  // Primary platform: Lemon Squeezy — 5% + $0.50 all-inclusive; international cards +1.5%, currency conversion +1.0%; no monthly subscription.
  var P = {name: 'Lemon Squeezy', pct: 5, fix: 0.50, intl: 1.5, fx: 1, sub: 0};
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
 'how': '''<p>Digital products have almost no cost of goods and no shipping, so the platform fee is usually the whole story. The fee on any sale is Fee = Gross &times; Fee% + Fixed Fee, where Gross is the sale price plus any shipping charged. Net Payout = Gross &minus; Fee, and Net Profit = Net Payout &minus; Product Cost &minus; Shipping Cost — with digital goods those last two are often zero, so your margin is simply 100% minus the effective fee rate. On a $49 course sold through Lemon Squeezy at 5% + $0.50, the fee is $2.95 and you keep $46.05, a 94.0% margin.</p>
<p>The platforms differ more than their headline rates suggest. Lemon Squeezy charges 5% + $0.50 all-inclusive and acts as the merchant of record, which means it handles global VAT and sales tax for you. Gumroad charges a 10% flat fee on top of card processing (2.9% + $0.30), for a combined 12.9% + $0.30 — on that same $49 course the fee is $6.62, or $3.67 more per sale than Lemon Squeezy. Stripe is cheapest per transaction at 2.9% + $0.30, but you build and host the checkout yourself, while Shopify adds a $39 monthly subscription to the same 2.9% + $0.30 rate.</p>
<p>Watch the fixed fee on low prices: it is a much bigger share of a $9 template than of a $199 course. At $9, Lemon Squeezy's $0.50 fixed fee alone is 5.6% of the price, so the effective rate is 10.6% before any other cost. If you sell mostly cheap items, a lower fixed fee matters more than a lower percentage — and if you want to net an exact amount per sale, bill the reverse invoice amount, (Desired Net + Fixed Fee) &divide; (1 &minus; Fee%): $52.11 on a $49 course through Lemon Squeezy.</p><p>Example: Sell a $100 digital product with $25 of product cost and 100 orders a month at a 5% fee plus $0.50 per order: the fee is $5.50, leaving a $94.50 payout and $69.50 profit per order — $6,950.00 a month.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 5, 'customFixed': 0.50, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Platform Fee', '$5.50'], ['Effective Fee Rate', '5.50%'], ['Net Payout', '$94.50'],
               ['Net Profit / Order', '$69.50'], ['Net Margin', '69.5%'], ['Monthly Net Profit', '$6,950.00'],
               ['Monthly Fees', '$550.00/mo'], ['Reverse Invoice Amount', '$105.79']]},
   {'inp': {'salePrice': 49, 'shippingCharged': 0, 'cogs': 0, 'shippingCost': 0, 'monthlyOrders': 200, 'customPercent': 5, 'customFixed': 0.50, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Platform Fee', '$2.95'], ['Effective Fee Rate', '6.02%'], ['Net Payout', '$46.05'],
               ['Net Profit / Order', '$46.05'], ['Net Margin', '94.0%'], ['Monthly Net Profit', '$9,210.00'],
               ['Monthly Fees', '$590.00/mo'], ['Reverse Invoice Amount', '$52.11']]},
 ],
}

CATKEY = 'sellfy'
