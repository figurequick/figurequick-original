SPEC = {
 'slug': 'shopify-vs-etsy-fees-on-300-dollar-item',
 'title': 'Shopify vs Etsy Fees & Profit on a $300 Product (2026)',
 'seo_title': 'Shopify vs Etsy Fees on a $300 Item (2026)',
 'desc': 'Compare Etsy\'s 9.5% combined transaction + payment fees against Shopify\'s 2.9% + $0.30 rate on a $300 item. Free, instant, and private.',
 'base': 'shopify-vs-etsy-calculator',
 'blurb': 'Shopify vs Etsy fees on a $300 item.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '300'},
   {'id': 'shippingCharged', 'label': 'Shipping charged to buyer ($)', 'value': '0'},
   {'id': 'cogs', 'label': 'Product cost (COGS) ($)', 'value': '25'},
   {'id': 'shippingCost', 'label': 'Shipping cost you pay ($)', 'value': '0'},
   {'id': 'monthlyOrders', 'label': 'Orders per month', 'value': '100'},
   {'id': 'customPercent', 'label': 'Shopify fee rate (%)', 'value': '2.9'},
   {'id': 'customFixed', 'label': 'Shopify fixed fee per order ($)', 'value': '0.3'},
   {'id': 'isIntl', 'label': 'International card?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
   {'id': 'isCurrencyConv', 'label': 'Currency conversion?', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes']]},
 ],
 'test': [
   {'inp': {'salePrice': 300, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$9.00'], ['Shopify net payout', '$291.00'], ['Shopify net profit / order', '$266.00'], ['Shopify monthly net profit', '$26,561.00'], ['Shopify monthly fees', '$900.00/mo'], ['Shopify reverse invoice amount', '$309.27'], ['Etsy fee', '$28.95'], ['Etsy net payout', '$271.05'], ['Etsy net profit / order', '$246.05'], ['Etsy monthly net profit', '$24,605.00'], ['Etsy monthly fees', '$2,895.00/mo'], ['Etsy reverse invoice amount', '$331.99']]},
   {'inp': {'salePrice': 300, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$13.72'], ['Shopify net payout', '$291.28'], ['Shopify net profit / order', '$276.28'], ['Shopify monthly net profit', '$13,775.00'], ['Shopify monthly fees', '$686.00/mo'], ['Shopify reverse invoice amount', '$319.35'], ['Etsy fee', '$37.05'], ['Etsy net payout', '$267.95'], ['Etsy net profit / order', '$252.95'], ['Etsy monthly net profit', '$12,647.50'], ['Etsy monthly fees', '$1,852.50/mo'], ['Etsy reverse invoice amount', '$347.10']]},
 ],
}

CATKEY = 'shopify'
