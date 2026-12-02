SPEC = {
 'slug': 'reverse-invoice-fee-calculator',
 'title': 'Reverse Client Invoice Fee Calculator',
 'seo_title': 'Reverse Invoice Fee Calculator (2026)',
 'desc': 'Need to receive an exact net payout after Stripe or PayPal fees? Calculate the exact gross invoice amount to pass processing fees to your client.',
 'catname': 'Freelance & Gig Work Calculators', 'catpage': 'freelance-calculators.html',
 'niche': 'Freelance & Gig Work',
 'blurb': 'Enter the amount you want to keep — this works out the gross invoice to charge so the processing fee comes out of your client, not your pocket.',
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
  return [['Reverse Invoice Amount', money(r.reverseGross)],
          ['Platform Fee', money(r.fee)],
          ['Effective Fee Rate', r.eff.toFixed(2) + '%'],
          ['Net Payout', money(r.netPayout)],
          ['Net Profit / Order', money(r.netProfit)],
          ['Net Margin', r.margin.toFixed(1) + '%'],
          ['Monthly Net Profit', money(r.monthlyProfit)],
          ['Monthly Fees', money(r.monthlyFees) + '/mo'],
          ['Platform comparison', {table: {headers: ['Platform', 'Standard Rate', 'Fee / Order', 'Net Payout', 'Net Profit (Margin)', 'Monthly Net', 'vs Selected'], rows: rows}}]];
}
''',
 'how': '''<p>When a client pays you through Stripe or PayPal, the processor takes its cut before the money reaches you — so invoicing exactly what you want to keep leaves you short. The fee on any payment is Fee = Gross &times; Fee% + Fixed Fee, where Gross is the full amount the client pays. To receive a chosen net amount in full, you have to gross the invoice up: Reverse Invoice = (Desired Net + Fixed Fee) &divide; (1 &minus; Fee%). The division matters — simply adding the fee to your price understates it, because the processor also takes its percentage of the extra amount you added.</p>
<p>On Stripe's standard 2.9% + $0.30 rate, receiving $100 net means billing $103.30: the fee on $103.30 is $3.30, leaving exactly $100.00. On a $500 invoice the gross-up is $515.24, and the fee is $15.24. The same math works for any platform — PayPal's 3.49% + $0.49 turns a $500 net into a $518.59 invoice — and for international cards, where Stripe adds 1.5% and currency conversion adds another 1%, pushing the gross-up higher still.</p>
<p>Two things to keep straight: first, the reverse amount covers the processing fee only — your product cost and shipping still come out of the net, so Net Profit = Net Payout &minus; Product Cost &minus; Shipping Cost, and the margin is that profit divided by the gross. Second, tell the client the total up front. A line on the invoice such as "processing fee included" avoids a surprise, and in some places and industries passing the fee through has legal limits — check your local rules before adding it as a separate surcharge rather than building it into the price.</p><p>Example: To receive exactly $100 after fees at 2.9% plus $0.30 per order, charge $103.30 — the fee on that amount is $3.30, leaving you with $100.00.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.30, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Reverse Invoice Amount', '$103.30'], ['Platform Fee', '$3.20'], ['Effective Fee Rate', '3.20%'],
               ['Net Payout', '$96.80'], ['Net Profit / Order', '$71.80'], ['Net Margin', '71.8%'],
               ['Monthly Net Profit', '$7,180.00'], ['Monthly Fees', '$320.00/mo']]},
   {'inp': {'salePrice': 500, 'shippingCharged': 0, 'cogs': 0, 'shippingCost': 0, 'monthlyOrders': 25, 'customPercent': 2.9, 'customFixed': 0.30, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Reverse Invoice Amount', '$515.24'], ['Platform Fee', '$14.80'], ['Effective Fee Rate', '2.96%'],
               ['Net Payout', '$485.20'], ['Net Profit / Order', '$485.20'], ['Net Margin', '97.0%'],
               ['Monthly Net Profit', '$12,130.00'], ['Monthly Fees', '$370.00/mo']]},
 ],
}

CATKEY = 'mercury'
