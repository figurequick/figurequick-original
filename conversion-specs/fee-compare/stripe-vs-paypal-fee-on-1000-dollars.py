SPEC = {
 'slug': 'stripe-vs-paypal-fee-on-1000-dollars',
 'title': 'Stripe vs PayPal Fee on $1000 — Exact Payout & Reverse Invoice Amount',
 'seo_title': 'Stripe vs PayPal Fee on $1000 — Exact Payout',
 'desc': 'See exactly how much Stripe (2.9% + $0.30) and PayPal (3.49% + $0.49) deduct from a $1000 payment—and how much to bill to net 100%.',
 'base': 'stripe-vs-paypal-calculator',
 'blurb': 'Stripe vs PayPal fees on a $1,000 sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '1000'},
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
   {'inp': {'salePrice': 1000, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$29.30'], ['Stripe net payout', '$970.70'], ['Stripe net profit / order', '$945.70'], ['Stripe monthly net profit', '$94,570.00'], ['Stripe monthly fees', '$2,930.00/mo'], ['Stripe reverse invoice amount', '$1,030.18'], ['PayPal fee', '$35.39'], ['PayPal net payout', '$964.61'], ['PayPal net profit / order', '$939.61'], ['PayPal monthly net profit', '$93,961.00'], ['PayPal monthly fees', '$3,539.00/mo'], ['PayPal reverse invoice amount', '$1,036.67']]},
   {'inp': {'salePrice': 1000, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$44.52'], ['Stripe net payout', '$960.48'], ['Stripe net profit / order', '$945.48'], ['Stripe monthly net profit', '$47,274.00'], ['Stripe monthly fees', '$2,226.00/mo'], ['Stripe reverse invoice amount', '$1,051.57'], ['PayPal fee', '$50.64'], ['PayPal net payout', '$954.36'], ['PayPal net profit / order', '$939.36'], ['PayPal monthly net profit', '$46,968.03'], ['PayPal monthly fees', '$2,531.98/mo'], ['PayPal reverse invoice amount', '$1,058.30']]},
 ],
}

CATKEY = 'mercury'
