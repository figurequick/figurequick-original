SPEC = {
 'slug': 'shopify-vs-etsy-fees-on-25-dollar-item',
 'title': 'Shopify vs Etsy Fees & Profit on a $25 Product (2026)',
 'seo_title': 'Shopify vs Etsy Fees on a $25 Item (2026)',
 'desc': 'Compare Etsy\'s 9.5% combined transaction + payment fees against Shopify\'s 2.9% + $0.30 rate on a $25 item. Free, instant, and private.',
 'base': 'shopify-vs-etsy-calculator',
 'blurb': 'Shopify vs Etsy fees on a $25 item.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '25'},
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
   {'inp': {'salePrice': 25, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$1.03'], ['Shopify net payout', '$23.98'], ['Shopify net profit / order', '$-1.02'], ['Shopify monthly net profit', '$-141.50'], ['Shopify monthly fees', '$102.50/mo'], ['Shopify reverse invoice amount', '$26.06'], ['Etsy fee', '$2.83'], ['Etsy net payout', '$22.18'], ['Etsy net profit / order', '$-2.82'], ['Etsy monthly net profit', '$-282.50'], ['Etsy monthly fees', '$282.50/mo'], ['Etsy reverse invoice amount', '$28.12']]},
   {'inp': {'salePrice': 25, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$1.62'], ['Shopify net payout', '$28.38'], ['Shopify net profit / order', '$13.38'], ['Shopify monthly net profit', '$630.00'], ['Shopify monthly fees', '$81.00/mo'], ['Shopify reverse invoice amount', '$31.69'], ['Etsy fee', '$4.05'], ['Etsy net payout', '$25.95'], ['Etsy net profit / order', '$10.95'], ['Etsy monthly net profit', '$547.50'], ['Etsy monthly fees', '$202.50/mo'], ['Etsy reverse invoice amount', '$34.60']]},
 ],
}

CATKEY = 'shopify'
