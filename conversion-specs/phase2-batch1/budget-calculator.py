SPEC = {
 'slug': 'budget-calculator',
 'title': 'Budget Calculator',
 'desc': 'Add up your monthly spending against your income to see what is left over and what share of your income you are saving.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Add up monthly spending against income — see what is left over.',
 'fields': [
   {'id': 'income', 'label': 'Monthly Income ($)', 'value': '5000'},
   {'id': 'housing', 'label': 'Housing ($)', 'value': '1500'},
   {'id': 'food', 'label': 'Food & Groceries ($)', 'value': '600'},
   {'id': 'transport', 'label': 'Transportation ($)', 'value': '400'},
   {'id': 'other', 'label': 'Other Expenses ($)', 'value': '800'},
 ],
 'js': r'''function calc(inp){
  var exp = inp.housing + inp.food + inp.transport + inp.other;
  var left = inp.income - exp;
  var rate = inp.income>0 ? left/inp.income*100 : 0;
  return [['Total Monthly Expenses', money(exp)],
          ['Money Left Over', money(left)],
          ['Savings Rate', pct(rate, 1)]];
}''',
 'how': '''<p>A budget is just income minus spending. Total Monthly Expenses adds up housing, food, transportation, and everything else you enter, and Money Left Over is your income minus that total. The Savings Rate is what is left over as a share of your income — the part of each paycheck that is not already spoken for.</p>
<p>If Money Left Over is negative, spending is higher than income and something has to give: the biggest categories are usually housing and food, so those are the first places to look. A positive number is the amount you can save, invest, or put toward debt each month without changing anything else.</p>
<p>A useful target is to keep the savings rate above zero every month and grow it a little at a time. Even a 10% savings rate on a $5,000 monthly income is $500 a month — $6,000 a year — and small, steady surpluses add up far faster than occasional big ones.</p>
<p>Example: With $5,000 of monthly income and $3,300.00 of expenses ($1,500 housing, $600 food, $400 transport, $800 other), $1,700.00 is left over — a savings rate of 34.0%.</p>''',
 'test': [
   {'inp': {'income': 5000, 'housing': 1500, 'food': 600, 'transport': 400, 'other': 800},
    'expect': [['Total Monthly Expenses', '$3,300.00'], ['Money Left Over', '$1,700.00'], ['Savings Rate', '34.0%']]},
   {'inp': {'income': 3500, 'housing': 1200, 'food': 400, 'transport': 250, 'other': 500},
    'expect': [['Total Monthly Expenses', '$2,350.00'], ['Money Left Over', '$1,150.00'], ['Savings Rate', '32.9%']]},
 ],
}

CATKEY = 'real-estate'
