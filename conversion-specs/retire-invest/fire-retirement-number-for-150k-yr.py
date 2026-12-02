SPEC = {
 'slug': 'fire-retirement-number-for-150k-yr',
 'title': 'FIRE Number to Retire on $150,000/Year (4% Safe Withdrawal Rule)',
 'seo_title': 'FIRE Number to Retire on $150,000/Year (2026)',
 'desc': 'Calculate the exact investment portfolio needed to generate $150,000 per year ($12500/mo) in perpetual retirement income. — free and private.',
 'base': 'fire-retirement-calculator',
 'blurb': 'FIRE number for $150,000 a year in retirement spending \u2014 $3,750,000.00 at a 4% safe withdrawal rate.',
 'fields': [
   {'id': 'spending', 'label': 'Target Annual Retirement Spending ($)', 'value': '150000'},
   {'id': 'portfolio', 'label': 'Current Invested Portfolio Balance ($)', 'value': '120000'},
   {'id': 'monthly', 'label': 'Monthly Investment Savings ($)', 'value': '2500'},
   {'id': 'retRate', 'label': 'Expected Real Annual Return (After Inflation) (%)', 'value': '7.5'},
   {'id': 'swr', 'label': 'Safe Withdrawal Rate (SWR) (%)', 'value': '4'},
 ],
 'test': [
   {'inp': {'spending': 150000, 'portfolio': 120000, 'monthly': 2500, 'retRate': 7.5, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$3,750,000.00'], ['Time to Financial Freedom', '27.8 Years'],
               ['Safe Monthly Retirement Income', '$12,500.00/mo'], ['20-Yr Coast FIRE Target', '$882,799.31']]},
   {'inp': {'spending': 150000, 'portfolio': 200000, 'monthly': 3000, 'retRate': 8, 'swr': 4},
    'expect': [['Your Exact FIRE Number', '$3,750,000.00'], ['Time to Financial Freedom', '23.4 Years'],
               ['Safe Monthly Retirement Income', '$12,500.00/mo'], ['20-Yr Coast FIRE Target', '$804,555.78']]},
 ],
}

CATKEY = 'retirement'
