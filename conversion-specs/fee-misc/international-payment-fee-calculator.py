SPEC = {
 'slug': 'international-payment-fee-calculator',
 'title': 'International Card & FX Fee Calculator',
 'seo_title': 'International Payment Fee Calculator (2026)',
 'desc': 'Calculate hidden cross-border card fees (+1.5%) and currency conversion markups (1%–4%) on Stripe, PayPal, and global gateways.',
 'catname': 'Small Business Finance Calculators', 'catpage': 'small-business-calculators.html',
 'niche': 'Small Business Finance',
 'blurb': 'See the true cost of getting paid from abroad — cross-border card surcharges and currency conversion markups on Stripe, PayPal, and other gateways.',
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
  // Primary platform: Stripe — 2.9% + $0.30; international cards +1.5%, currency conversion +1.0%; no monthly subscription.
  var P = {name: 'Stripe', pct: 2.9, fix: 0.30, intl: 1.5, fx: 1, sub: 0};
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
 'how': '''<p>An international sale costs more to collect than a domestic one, because the card networks and the processor each take an extra cut. The fee on any sale is Fee = Gross &times; Fee% + Fixed Fee, where Gross is the sale price plus any shipping you charged the buyer. A cross-border card adds a surcharge on top of the base rate — Stripe adds 1.5%, PayPal adds 1.5% — and if the payment has to be converted into another currency, a conversion markup is added as well: 1% on Stripe, 3% on PayPal, up to 2.5% on Etsy. The effective rate you actually pay is the total fee divided by the gross sale.</p>
<p>What lands in your bank is Net Payout = Gross &minus; Fee, and what you keep after costs is Net Profit = Net Payout &minus; Product Cost (COGS) &minus; Shipping Cost. Net Margin is that profit divided by the gross sale. A $100 order that costs you $25 in product looks like a 75% margin before fees, but after a 5.4% international-plus-conversion fee on Stripe it keeps $69.30 per order, not $75.</p>
<p>Two practical tips: first, charge the fee to the right base — processors take their percentage of the whole amount the buyer pays, including shipping charged, so free-shipping offers also cut your fee bill slightly. Second, if you want to receive the full sale price after fees, bill the reverse invoice amount: (Desired Net + Fixed Fee) &divide; (1 &minus; Fee%). On a $100 domestic Stripe sale that is $103.30; with international and conversion surcharges it rises to $277.80 on a $262.50 gross. Compare the table below before choosing a gateway — on cross-border volume, a processor with no conversion markup can beat a cheaper headline rate.</p><p>Example: On a $100 domestic Stripe sale with $25 of product cost, the fee is $3.20, leaving a $96.80 payout and $71.80 profit per order — $7,180.00 a month at 100 orders.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.30, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Platform Fee', '$3.20'], ['Effective Fee Rate', '3.20%'], ['Net Payout', '$96.80'],
               ['Net Profit / Order', '$71.80'], ['Net Margin', '71.8%'], ['Monthly Net Profit', '$7,180.00'],
               ['Monthly Fees', '$320.00/mo'], ['Reverse Invoice Amount', '$103.30']]},
   {'inp': {'salePrice': 250, 'shippingCharged': 12.50, 'cogs': 60, 'shippingCost': 8, 'monthlyOrders': 40, 'customPercent': 2.9, 'customFixed': 0.30, 'isIntl': 'yes', 'isCurrencyConv': 'yes'},
    'expect': [['Platform Fee', '$14.48'], ['Effective Fee Rate', '5.51%'], ['Net Payout', '$248.03'],
               ['Net Profit / Order', '$180.03'], ['Net Margin', '68.6%'], ['Monthly Net Profit', '$7,201.00'],
               ['Monthly Fees', '$579.00/mo'], ['Reverse Invoice Amount', '$277.80']]},
 ],
}

CATKEY = 'mercury'
