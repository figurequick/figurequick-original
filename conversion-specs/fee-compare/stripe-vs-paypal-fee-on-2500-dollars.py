SPEC = {
 'slug': 'stripe-vs-paypal-fee-on-2500-dollars',
 'title': 'Stripe vs PayPal Fee on $2500 — Exact Payout & Reverse Invoice Amount',
 'seo_title': 'Stripe vs PayPal Fee on $2500 — Exact Payout',
 'desc': 'See exactly how much Stripe (2.9% + $0.30) and PayPal (3.49% + $0.49) deduct from a $2500 payment—and how much to bill to net 100%.',
 'base': 'stripe-vs-paypal-calculator',
 'blurb': 'Stripe vs PayPal fees on a $2,500 sale.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '2500'},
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
   {'inp': {'salePrice': 2500, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$72.80'], ['Stripe net payout', '$2,427.20'], ['Stripe net profit / order', '$2,402.20'], ['Stripe monthly net profit', '$240,220.00'], ['Stripe monthly fees', '$7,280.00/mo'], ['Stripe reverse invoice amount', '$2,574.97'], ['PayPal fee', '$87.74'], ['PayPal net payout', '$2,412.26'], ['PayPal net profit / order', '$2,387.26'], ['PayPal monthly net profit', '$238,726.00'], ['PayPal monthly fees', '$8,774.00/mo'], ['PayPal reverse invoice amount', '$2,590.91']]},
   {'inp': {'salePrice': 2500, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Stripe fee', '$110.52'], ['Stripe net payout', '$2,394.48'], ['Stripe net profit / order', '$2,379.48'], ['Stripe monthly net profit', '$118,974.00'], ['Stripe monthly fees', '$5,526.00/mo'], ['Stripe reverse invoice amount', '$2,620.61'], ['PayPal fee', '$125.49'], ['PayPal net payout', '$2,379.51'], ['PayPal net profit / order', '$2,364.51'], ['PayPal monthly net profit', '$118,225.53'], ['PayPal monthly fees', '$6,274.47/mo'], ['PayPal reverse invoice amount', '$2,637.08']]},
 ],
}

CATKEY = 'mercury'
