SPEC = {
 'slug': 'shopify-vs-etsy-fees-on-50-dollar-item',
 'title': 'Shopify vs Etsy Fees & Profit on a $50 Product (2026)',
 'seo_title': 'Shopify vs Etsy Fees on a $50 Item (2026)',
 'desc': 'Compare Etsy\'s 9.5% combined transaction + payment fees against Shopify\'s 2.9% + $0.30 rate on a $50 item. Free, instant, and private.',
 'base': 'shopify-vs-etsy-calculator',
 'blurb': 'Shopify vs Etsy fees on a $50 item.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '50'},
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
   {'inp': {'salePrice': 50, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$1.75'], ['Shopify net payout', '$48.25'], ['Shopify net profit / order', '$23.25'], ['Shopify monthly net profit', '$2,286.00'], ['Shopify monthly fees', '$175.00/mo'], ['Shopify reverse invoice amount', '$51.80'], ['Etsy fee', '$5.20'], ['Etsy net payout', '$44.80'], ['Etsy net profit / order', '$19.80'], ['Etsy monthly net profit', '$1,980.00'], ['Etsy monthly fees', '$520.00/mo'], ['Etsy reverse invoice amount', '$55.75']]},
   {'inp': {'salePrice': 50, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$2.72'], ['Shopify net payout', '$52.28'], ['Shopify net profit / order', '$37.28'], ['Shopify monthly net profit', '$1,825.00'], ['Shopify monthly fees', '$136.00/mo'], ['Shopify reverse invoice amount', '$57.85'], ['Etsy fee', '$7.05'], ['Etsy net payout', '$47.95'], ['Etsy net profit / order', '$32.95'], ['Etsy monthly net profit', '$1,647.50'], ['Etsy monthly fees', '$352.50/mo'], ['Etsy reverse invoice amount', '$63.01']]},
 ],
}

CATKEY = 'shopify'
