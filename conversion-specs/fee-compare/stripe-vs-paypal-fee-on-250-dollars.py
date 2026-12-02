SPEC = {
 'slug': 'stripe-vs-paypal-fee-on-250-dollars',
 'title': 'Stripe vs PayPal Fee on $250 — Exact Payout & Reverse Invoice Amount',
 'seo_title': 'Stripe vs PayPal Fee on $250 — Exact Payout',
 'desc': 'See exactly how much Stripe (2.9% + $0.30) and PayPal (3.49% + $0.49) deduct from a $250 payment—and how much to bill to net 100%.',
 'base': 'stripe-vs-paypal-calculator',
 'blurb': 'Stripe vs PayPal fees on a $250 sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '250'},
   {'id': 'shippingCharged', 'label': 'Shipping charged to buyer ($)', 'value': '0'},
   {'id': 'cogs', 'label': 'Product cost (COGS) ($)', 'value': '25'},
   {'id': 'shippingCost', 'label': 'Shipping cost you pay ($)', 'value': '0'},
   {'id': 'monthlyOrders', 'label': 'Orders per month', 'value': '100'},
   {'id': 'customPercent', 'label': 'Stripe fee rate (%)', 'value': '2.9'},
   {'id': 'customFixed', 'label': 'Stripe fixed fee per order ($)', 'value': '0.3'},
   {'id': 'isIntl', 'label': 'International card?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
   {'id': 'isCurrencyConv', 'label': 'Currency conversion?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
 ],
 'test': [
   {'inp': {'salePrice': 250, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$7.55'], ['Stripe net payout', '$242.45'], ['Stripe net profit / order', '$217.45'], ['Stripe monthly net profit', '$21,745.00'], ['Stripe monthly fees', '$755.00/mo'], ['Stripe reverse invoice amount', '$257.78'], ['PayPal fee', '$9.22'], ['PayPal net payout', '$240.79'], ['PayPal net profit / order', '$215.79'], ['PayPal monthly net profit', '$21,578.50'], ['PayPal monthly fees', '$921.50/mo'], ['PayPal reverse invoice amount', '$259.55']]},
   {'inp': {'salePrice': 250, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$11.52'], ['Stripe net payout', '$243.48'], ['Stripe net profit / order', '$228.48'], ['Stripe monthly net profit', '$11,424.00'], ['Stripe monthly fees', '$576.00/mo'], ['Stripe reverse invoice amount', '$267.05'], ['PayPal fee', '$13.21'], ['PayPal net payout', '$241.79'], ['PayPal net profit / order', '$226.79'], ['PayPal monthly net profit', '$11,339.28'], ['PayPal monthly fees', '$660.73/mo'], ['PayPal reverse invoice amount', '$268.91']]},
 ],
}

CATKEY = 'mercury'
