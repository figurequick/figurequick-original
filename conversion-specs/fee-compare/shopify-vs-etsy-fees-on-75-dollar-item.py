SPEC = {
 'slug': 'shopify-vs-etsy-fees-on-75-dollar-item',
 'title': 'Shopify vs Etsy Fees & Profit on a $75 Product (2026)',
 'seo_title': 'Shopify vs Etsy Fees on a $75 Item (2026)',
 'desc': 'Compare Etsy\'s 9.5% combined transaction + payment fees against Shopify\'s 2.9% + $0.30 rate on a $75 item. Free, instant, and private.',
 'base': 'shopify-vs-etsy-calculator',
 'blurb': 'Shopify vs Etsy fees on a $75 item.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '75'},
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
   {'inp': {'salePrice': 75, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$2.47'], ['Shopify net payout', '$72.53'], ['Shopify net profit / order', '$47.53'], ['Shopify monthly net profit', '$4,713.50'], ['Shopify monthly fees', '$247.50/mo'], ['Shopify reverse invoice amount', '$77.55'], ['Etsy fee', '$7.58'], ['Etsy net payout', '$67.43'], ['Etsy net profit / order', '$42.43'], ['Etsy monthly net profit', '$4,242.50'], ['Etsy monthly fees', '$757.50/mo'], ['Etsy reverse invoice amount', '$83.37']]},
   {'inp': {'salePrice': 75, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$3.82'], ['Shopify net payout', '$76.18'], ['Shopify net profit / order', '$61.18'], ['Shopify monthly net profit', '$3,020.00'], ['Shopify monthly fees', '$191.00/mo'], ['Shopify reverse invoice amount', '$84.00'], ['Etsy fee', '$10.05'], ['Etsy net payout', '$69.95'], ['Etsy net profit / order', '$54.95'], ['Etsy monthly net profit', '$2,747.50'], ['Etsy monthly fees', '$502.50/mo'], ['Etsy reverse invoice amount', '$91.42']]},
 ],
}

CATKEY = 'shopify'
