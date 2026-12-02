SPEC = {
 'slug': 'fire-retirement-number-for-60k-yr',
 'title': 'FIRE Number to Retire on $60,000/Year (4% Safe Withdrawal Rule)',
 'seo_title': 'FIRE Number to Retire on $60,000/Year (2026)',
 'desc': 'Calculate the exact investment portfolio needed to generate $60,000 per year ($5000/mo) in perpetual retirement income. — free and private.',
 'base': 'fire-retirement-calculator',
 'blurb': 'FIRE number for $60,000 a year in retirement spending \u2014 $1,500,000.00 at a 4% safe withdrawal rate.',
 'fields': [
   {'id': 'spending', 'label': 'Target Annual Retirement Spending ($)', 'value': '60000'},
   {'id': 'portfolio', 'label': 'Current Invested Portfolio Balance ($)', 'value': '120000'},
   {'id': 'monthly', 'label': 'Monthly Investment Savings ($)', 'value': '2500'},
   {'id': 'retRate', 'label': 'Expected Real Annual Return (After Inflation) (%)', 'value': '7.5'},
   {'id': 'swr', 'label': 'Safe Withdrawal Rate (SWR) (%)', 'value': '4'},
 ],
 'test': [
   {'inp': {'spending': 60000, 'portfolio': 120000, 'monthly': 2500, 'retRate': 7.5, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$1,500,000.00'], ['Time to Financial Freedom', '17.3 Years'],
               ['Safe Monthly Retirement Income', '$5,000.00/mo'], ['20-Yr Coast FIRE Target', '$353,119.72']]},
   {'inp': {'spending': 60000, 'portfolio': 200000, 'monthly': 3000, 'retRate': 8, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$1,500,000.00'], ['Time to Financial Freedom', '13.8 Years'],
               ['Safe Monthly Retirement Income', '$5,000.00/mo'], ['20-Yr Coast FIRE Target', '$321,822.31']]},
 ],
}

CATKEY = 'retirement'
