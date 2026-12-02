SPEC = {
 'slug': 'stripe-vs-paypal-fee-on-10000-dollars',
 'title': 'Stripe vs PayPal Fee on $10000 — Exact Payout & Reverse Invoice Amount',
 'seo_title': 'Stripe vs PayPal Fee on $10000 — Exact Payout',
 'desc': 'See exactly how much Stripe (2.9% + $0.30) and PayPal (3.49% + $0.49) deduct from a $10000 payment—and how much to bill to net 100%.',
 'base': 'stripe-vs-paypal-calculator',
 'blurb': 'Stripe vs PayPal fees on a $10,000 sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '10000'},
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
   {'inp': {'salePrice': 10000, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$290.30'], ['Stripe net payout', '$9,709.70'], ['Stripe net profit / order', '$9,684.70'], ['Stripe monthly net profit', '$968,470.00'], ['Stripe monthly fees', '$29,030.00/mo'], ['Stripe reverse invoice amount', '$10,298.97'], ['PayPal fee', '$349.49'], ['PayPal net payout', '$9,650.51'], ['PayPal net profit / order', '$9,625.51'], ['PayPal monthly net profit', '$962,551.00'], ['PayPal monthly fees', '$34,949.00/mo'], ['PayPal reverse invoice amount', '$10,362.13']]},
   {'inp': {'salePrice': 10000, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$440.52'], ['Stripe net payout', '$9,564.48'], ['Stripe net profit / order', '$9,549.48'], ['Stripe monthly net profit', '$477,474.00'], ['Stripe monthly fees', '$22,026.00/mo'], ['Stripe reverse invoice amount', '$10,465.79'], ['PayPal fee', '$499.74'], ['PayPal net payout', '$9,505.26'], ['PayPal net profit / order', '$9,490.26'], ['PayPal monthly net profit', '$474,513.03'], ['PayPal monthly fees', '$24,986.98/mo'], ['PayPal reverse invoice amount', '$10,530.99']]},
 ],
}

CATKEY = 'mercury'
