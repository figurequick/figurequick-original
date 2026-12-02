SPEC = {
 'slug': 'rent-calculator',
 'title': 'Rent Calculator',
 'seo_title': 'Rent Calculator — How Much Rent Can I Afford',
 'desc': 'Check how much rent you can afford on your income, what share of your pay your current rent takes, and what is left over each month.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'See how much rent fits your income and what your current rent really costs you.',
 'fields': [
   {'id': 'monthlyIncome', 'label': 'Monthly Gross Income ($)', 'value': '6000'},
   {'id': 'currentRent', 'label': 'Current Monthly Rent ($)', 'value': '1800'},
 ],
 'js': r'''
function calc(inp){
  var income = inp.monthlyIncome, rent = inp.currentRent;
  var maxRent = income * 0.30;
  var burden = income > 0 ? rent / income * 100 : 0;
  var leftover = income - rent;
  var annual = rent * 12;
  return [['Max Affordable Rent (30% Rule)', money(maxRent)],
          ['Rent Burden', pct(burden)],
          ['Monthly Leftover After Rent', money(leftover)],
          ['Annual Rent Cost', money(annual)]];
}
''',
 'how': '''<p>The 30% rule is the standard rent affordability screen: your rent should stay at or under 30% of your gross monthly income. On a $6,000 monthly income, that means a maximum rent of $1,800. The rule exists because rent is usually the biggest fixed bill, and once it passes 30%, there is little room left for savings, debt payments, and everything else.</p>
<p>Rent burden is your current rent divided by your income, shown as a percentage. At 30% you are at the line; above it you are rent-burdened, and above 50% you are severely burdened, which is the point where most budgets start breaking. The leftover after rent is what your income actually leaves you to live on — the number that matters more than the rent itself.</p>
<p>The annual rent cost puts the decision in yearly terms: $1,800 a month is $21,600 a year. That makes it easy to compare a cheaper place further out against a pricier one close to work — if the cheaper rent saves $200 a month but adds $150 a month in commuting, the real saving is only $50, and the extra time may not be worth it.</p>
<p>Example: On $6,000 of monthly income with $1,800 rent, the rent burden is 30.00% — exactly at the 30% rule's $1,800.00 maximum — leaving $4,200.00 a month after rent, or $21,600.00 of rent a year.</p>''',
 'test': [
   {'inp': {'monthlyIncome': 6000, 'currentRent': 1800},
    'expect': [['Max Affordable Rent (30% Rule)', '$1,800.00'], ['Rent Burden', '30.00%'],
               ['Monthly Leftover After Rent', '$4,200.00'], ['Annual Rent Cost', '$21,600.00']]},
   {'inp': {'monthlyIncome': 4500, 'currentRent': 1600},
    'expect': [['Max Affordable Rent (30% Rule)', '$1,350.00'], ['Rent Burden', '35.56%'],
               ['Monthly Leftover After Rent', '$2,900.00'], ['Annual Rent Cost', '$19,200.00']]},
 ],
}

CATKEY = 'real-estate'
