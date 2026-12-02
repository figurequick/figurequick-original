SPEC = {
 'slug': 'shopify-vs-etsy-fees-on-150-dollar-item',
 'title': 'Shopify vs Etsy Fees & Profit on a $150 Product (2026)',
 'seo_title': 'Shopify vs Etsy Fees on a $150 Item (2026)',
 'desc': 'Compare Etsy\'s 9.5% combined transaction + payment fees against Shopify\'s 2.9% + $0.30 rate on a $150 item. Free, instant, and private.',
 'base': 'shopify-vs-etsy-calculator',
 'blurb': 'Shopify vs Etsy fees on a $150 item.',
 'fields': [
   {'id': 'salePrice', 'label': 'Sale price ($)', 'value': '150'},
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
   {'inp': {'salePrice': 150, 'shippingCharged': 0, 'cogs': 25, 'shippingCost': 0, 'monthlyOrders': 100, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'no', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$4.65'], ['Shopify net payout', '$145.35'], ['Shopify net profit / order', '$120.35'], ['Shopify monthly net profit', '$11,996.00'], ['Shopify monthly fees', '$465.00/mo'], ['Shopify reverse invoice amount', '$154.79'], ['Etsy fee', '$14.70'], ['Etsy net payout', '$135.30'], ['Etsy net profit / order', '$110.30'], ['Etsy monthly net profit', '$11,030.00'], ['Etsy monthly fees', '$1,470.00/mo'], ['Etsy reverse invoice amount', '$166.24']]},
   {'inp': {'salePrice': 150, 'shippingCharged': 5, 'cogs': 10, 'shippingCost': 5, 'monthlyOrders': 50, 'customPercent': 2.9, 'customFixed': 0.3, 'isIntl': 'yes', 'isCurrencyConv': 'no'},
    'expect': [['Shopify fee', '$7.12'], ['Shopify net payout', '$147.88'], ['Shopify net profit / order', '$132.88'], ['Shopify monthly net profit', '$6,605.00'], ['Shopify monthly fees', '$356.00/mo'], ['Shopify reverse invoice amount', '$162.45'], ['Etsy fee', '$19.05'], ['Etsy net payout', '$135.95'], ['Etsy net profit / order', '$120.95'], ['Etsy monthly net profit', '$6,047.50'], ['Etsy monthly fees', '$952.50/mo'], ['Etsy reverse invoice amount', '$176.65']]},
 ],
}

CATKEY = 'shopify'
