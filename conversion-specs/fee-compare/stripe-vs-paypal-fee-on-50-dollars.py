SPEC = {
 'slug': 'stripe-vs-paypal-fee-on-50-dollars',
 'title': 'Stripe vs PayPal Fee on $50 — Exact Payout & Reverse Invoice Amount',
 'seo_title': 'Stripe vs PayPal Fee on $50 — Exact Payout',
 'desc': 'See exactly how much Stripe (2.9% + $0.30) and PayPal (3.49% + $0.49) deduct from a $50 payment—and how much to bill to net 100%.',
 'base': 'stripe-vs-paypal-calculator',
 'blurb': 'Stripe vs PayPal fees on a $50 sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '50'},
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
   {'inp': {'salePrice': 50, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$1.75'], ['Stripe net payout', '$48.25'], ['Stripe net profit / order', '$23.25'], ['Stripe monthly net profit', '$2,325.00'], ['Stripe monthly fees', '$175.00/mo'], ['Stripe reverse invoice amount', '$51.80'], ['PayPal fee', '$2.24'], ['PayPal net payout', '$47.77'], ['PayPal net profit / order', '$22.77'], ['PayPal monthly net profit', '$2,276.50'], ['PayPal monthly fees', '$223.50/mo'], ['PayPal reverse invoice amount', '$52.32']]},
   {'inp': {'salePrice': 50, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$2.72'], ['Stripe net payout', '$52.28'], ['Stripe net profit / order', '$37.28'], ['Stripe monthly net profit', '$1,864.00'], ['Stripe monthly fees', '$136.00/mo'], ['Stripe reverse invoice amount', '$57.85'], ['PayPal fee', '$3.23'], ['PayPal net payout', '$51.77'], ['PayPal net profit / order', '$36.77'], ['PayPal monthly net profit', '$1,838.28'], ['PayPal monthly fees', '$161.73/mo'], ['PayPal reverse invoice amount', '$58.40']]},
 ],
}

CATKEY = 'mercury'
