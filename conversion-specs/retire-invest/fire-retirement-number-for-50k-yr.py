SPEC = {
 'slug': 'fire-retirement-number-for-50k-yr',
 'title': 'FIRE Number to Retire on $50,000/Year (4% Safe Withdrawal Rule)',
 'seo_title': 'FIRE Number to Retire on $50,000/Year (2026)',
 'desc': 'Calculate the exact investment portfolio needed to generate $50,000 per year ($4167/mo) in perpetual retirement income. — free and private.',
 'base': 'fire-retirement-calculator',
 'blurb': 'FIRE number for $50,000 a year in retirement spending \u2014 $1,250,000.00 at a 4% safe withdrawal rate.',
 'fields': [
   {'id': 'spending', 'label': 'Target Annual Retirement Spending ($)', 'value': '50000'},
   {'id': 'portfolio', 'label': 'Current Invested Portfolio Balance ($)', 'value': '120000'},
   {'id': 'monthly', 'label': 'Monthly Investment Savings ($)', 'value': '2500'},
   {'id': 'retRate', 'label': 'Expected Real Annual Return (After Inflation) (%)', 'value': '7.5'},
   {'id': 'swr', 'label': 'Safe Withdrawal Rate (SWR) (%)', 'value': '4'},
 ],
 'test': [
   {'inp': {'spending': 50000, 'portfolio': 120000, 'monthly': 2500, 'retRate': 7.5, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$1,250,000.00'], ['Time to Financial Freedom', '15.5 Years'],
               ['Safe Monthly Retirement Income', '$4,166.67/mo'], ['20-Yr Coast FIRE Target', '$294,266.44']]},
   {'inp': {'spending': 50000, 'portfolio': 200000, 'monthly': 3000, 'retRate': 8, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$1,250,000.00'], ['Time to Financial Freedom', '12.1 Years'],
               ['Safe Monthly Retirement Income', '$4,166.67/mo'], ['20-Yr Coast FIRE Target', '$268,185.26']]},
 ],
}

CATKEY = 'retirement'
