SPEC = {
 'slug': 'stripe-vs-paypal-fee-on-5000-dollars',
 'title': 'Stripe vs PayPal Fee on $5000 — Exact Payout & Reverse Invoice Amount',
 'seo_title': 'Stripe vs PayPal Fee on $5000 — Exact Payout',
 'desc': 'See exactly how much Stripe (2.9% + $0.30) and PayPal (3.49% + $0.49) deduct from a $5000 payment—and how much to bill to net 100%.',
 'base': 'stripe-vs-paypal-calculator',
 'blurb': 'Stripe vs PayPal fees on a $5,000 sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '5000'},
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
   {'inp': {'salePrice': 5000, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$145.30'], ['Stripe net payout', '$4,854.70'], ['Stripe net profit / order', '$4,829.70'], ['Stripe monthly net profit', '$482,970.00'], ['Stripe monthly fees', '$14,530.00/mo'], ['Stripe reverse invoice amount', '$5,149.64'], ['PayPal fee', '$174.99'], ['PayPal net payout', '$4,825.01'], ['PayPal net profit / order', '$4,800.01'], ['PayPal monthly net profit', '$480,001.00'], ['PayPal monthly fees', '$17,499.00/mo'], ['PayPal reverse invoice amount', '$5,181.32']]},
   {'inp': {'salePrice': 5000, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$220.52'], ['Stripe net payout', '$4,784.48'], ['Stripe net profit / order', '$4,769.48'], ['Stripe monthly net profit', '$238,474.00'], ['Stripe monthly fees', '$11,026.00/mo'], ['Stripe reverse invoice amount', '$5,235.67'], ['PayPal fee', '$250.24'], ['PayPal net payout', '$4,754.76'], ['PayPal net profit / order', '$4,739.76'], ['PayPal monthly net profit', '$236,988.03'], ['PayPal monthly fees', '$12,511.98/mo'], ['PayPal reverse invoice amount', '$5,268.38']]},
 ],
}

CATKEY = 'mercury'
