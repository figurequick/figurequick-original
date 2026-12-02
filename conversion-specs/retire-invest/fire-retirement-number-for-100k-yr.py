SPEC = {
 'slug': 'fire-retirement-number-for-100k-yr',
 'title': 'FIRE Number to Retire on $100,000/Year (4% Safe Withdrawal Rule)',
 'seo_title': 'FIRE Number to Retire on $100,000/Year (2026)',
 'desc': 'Calculate the exact investment portfolio needed to generate $100,000 per year ($8333/mo) in perpetual retirement income. — free and private.',
 'base': 'fire-retirement-calculator',
 'blurb': 'FIRE number for $100,000 a year in retirement spending \u2014 $2,500,000.00 at a 4% safe withdrawal rate.',
 'fields': [
   {'id': 'spending', 'label': 'Target Annual Retirement Spending ($)', 'value': '100000'},
   {'id': 'portfolio', 'label': 'Current Invested Portfolio Balance ($)', 'value': '120000'},
   {'id': 'monthly', 'label': 'Monthly Investment Savings ($)', 'value': '2500'},
   {'id': 'retRate', 'label': 'Expected Real Annual Return (After Inflation) (%)', 'value': '7.5'},
   {'id': 'swr', 'label': 'Safe Withdrawal Rate (SWR) (%)', 'value': '4'},
 ],
 'test': [
   {'inp': {'spending': 100000, 'portfolio': 120000, 'monthly': 2500, 'retRate': 7.5, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$2,500,000.00'], ['Time to Financial Freedom', '23.0 Years'],
               ['Safe Monthly Retirement Income', '$8,333.33/mo'], ['20-Yr Coast FIRE Target', '$588,532.87']]},
   {'inp': {'spending': 100000, 'portfolio': 200000, 'monthly': 3000, 'retRate': 8, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$2,500,000.00'], ['Time to Financial Freedom', '19.0 Years'],
               ['Safe Monthly Retirement Income', '$8,333.33/mo'], ['20-Yr Coast FIRE Target', '$536,370.52']]},
 ],
}

CATKEY = 'retirement'
