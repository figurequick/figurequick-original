SPEC = {
 'slug': 'fire-retirement-number-for-80k-yr',
 'title': 'FIRE Number to Retire on $80,000/Year (4% Safe Withdrawal Rule)',
 'seo_title': 'FIRE Number to Retire on $80,000/Year (2026)',
 'desc': 'Calculate the exact investment portfolio needed to generate $80,000 per year ($6667/mo) in perpetual retirement income. — free and private.',
 'base': 'fire-retirement-calculator',
 'blurb': 'FIRE number for $80,000 a year in retirement spending \u2014 $2,000,000.00 at a 4% safe withdrawal rate.',
 'fields': [
   {'id': 'spending', 'label': 'Target Annual Retirement Spending ($)', 'value': '80000'},
   {'id': 'portfolio', 'label': 'Current Invested Portfolio Balance ($)', 'value': '120000'},
   {'id': 'monthly', 'label': 'Monthly Investment Savings ($)', 'value': '2500'},
   {'id': 'retRate', 'label': 'Expected Real Annual Return (After Inflation) (%)', 'value': '7.5'},
   {'id': 'swr', 'label': 'Safe Withdrawal Rate (SWR) (%)', 'value': '4'},
 ],
 'test': [
   {'inp': {'spending': 80000, 'portfolio': 120000, 'monthly': 2500, 'retRate': 7.5, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$2,000,000.00'], ['Time to Financial Freedom', '20.5 Years'],
               ['Safe Monthly Retirement Income', '$6,666.67/mo'], ['20-Yr Coast FIRE Target', '$470,826.30']]},
   {'inp': {'spending': 80000, 'portfolio': 200000, 'monthly': 3000, 'retRate': 8, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$2,000,000.00'], ['Time to Financial Freedom', '16.7 Years'],
               ['Safe Monthly Retirement Income', '$6,666.67/mo'], ['20-Yr Coast FIRE Target', '$429,096.41']]},
 ],
}

CATKEY = 'retirement'
