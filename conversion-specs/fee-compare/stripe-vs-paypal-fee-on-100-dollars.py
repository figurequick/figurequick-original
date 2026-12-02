SPEC = {
 'slug': 'stripe-vs-paypal-fee-on-100-dollars',
 'title': 'Stripe vs PayPal Fee on $100 — Exact Payout & Reverse Invoice Amount',
 'seo_title': 'Stripe vs PayPal Fee on $100 — Exact Payout',
 'desc': 'See exactly how much Stripe (2.9% + $0.30) and PayPal (3.49% + $0.49) deduct from a $100 payment—and how much to bill to net 100%.',
 'base': 'stripe-vs-paypal-calculator',
 'blurb': 'Stripe vs PayPal fees on a $100 sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '100'},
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
   {'inp': {'salePrice': 100, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$3.20'], ['Stripe net payout', '$96.80'], ['Stripe net profit / order', '$71.80'], ['Stripe monthly net profit', '$7,180.00'], ['Stripe monthly fees', '$320.00/mo'], ['Stripe reverse invoice amount', '$103.30'], ['PayPal fee', '$3.98'], ['PayPal net payout', '$96.02'], ['PayPal net profit / order', '$71.02'], ['PayPal monthly net profit', '$7,102.00'], ['PayPal monthly fees', '$398.00/mo'], ['PayPal reverse invoice amount', '$104.12']]},
   {'inp': {'salePrice': 100, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$4.92'], ['Stripe net payout', '$100.08'], ['Stripe net profit / order', '$85.08'], ['Stripe monthly net profit', '$4,254.00'], ['Stripe monthly fees', '$246.00/mo'], ['Stripe reverse invoice amount', '$110.15'], ['PayPal fee', '$5.73'], ['PayPal net payout', '$99.27'], ['PayPal net profit / order', '$84.27'], ['PayPal monthly net profit', '$4,213.53'], ['PayPal monthly fees', '$286.47/mo'], ['PayPal reverse invoice amount', '$111.03']]},
 ],
}

CATKEY = 'mercury'
