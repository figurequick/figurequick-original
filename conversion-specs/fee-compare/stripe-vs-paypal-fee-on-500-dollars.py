SPEC = {
 'slug': 'stripe-vs-paypal-fee-on-500-dollars',
 'title': 'Stripe vs PayPal Fee on $500 — Exact Payout & Reverse Invoice Amount',
 'seo_title': 'Stripe vs PayPal Fee on $500 — Exact Payout',
 'desc': 'See exactly how much Stripe (2.9% + $0.30) and PayPal (3.49% + $0.49) deduct from a $500 payment—and how much to bill to net 100%.',
 'base': 'stripe-vs-paypal-calculator',
 'blurb': 'Stripe vs PayPal fees on a $500 sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '500'},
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
   {'inp': {'salePrice': 500, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$14.80'], ['Stripe net payout', '$485.20'], ['Stripe net profit / order', '$460.20'], ['Stripe monthly net profit', '$46,020.00'], ['Stripe monthly fees', '$1,480.00/mo'], ['Stripe reverse invoice amount', '$515.24'], ['PayPal fee', '$17.94'], ['PayPal net payout', '$482.06'], ['PayPal net profit / order', '$457.06'], ['PayPal monthly net profit', '$45,706.00'], ['PayPal monthly fees', '$1,794.00/mo'], ['PayPal reverse invoice amount', '$518.59']]},
   {'inp': {'salePrice': 500, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$22.52'], ['Stripe net payout', '$482.48'], ['Stripe net profit / order', '$467.48'], ['Stripe monthly net profit', '$23,374.00'], ['Stripe monthly fees', '$1,126.00/mo'], ['Stripe reverse invoice amount', '$528.56'], ['PayPal fee', '$25.69'], ['PayPal net payout', '$479.31'], ['PayPal net profit / order', '$464.31'], ['PayPal monthly net profit', '$23,215.52'], ['PayPal monthly fees', '$1,284.48/mo'], ['PayPal reverse invoice amount', '$532.04']]},
 ],
}

CATKEY = 'mercury'
