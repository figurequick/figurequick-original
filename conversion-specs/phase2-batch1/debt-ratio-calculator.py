SPEC = {
 'slug': 'debt-ratio-calculator',
 'title': 'Debt-to-Income Ratio Calculator',
 'desc': 'Work out your debt-to-income ratio from monthly income and debt payments, plus the housing share of your income.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Work out your debt-to-income ratio from income and monthly debts.',
 'fields': [
   {'id': 'income', 'label': 'Gross Monthly Income ($)', 'value': '6000'},
   {'id': 'housing', 'label': 'Housing Payment ($)', 'value': '1800'},
   {'id': 'car', 'label': 'Car Payment ($)', 'value': '350'},
   {'id': 'other', 'label': 'Other Monthly Debts ($)', 'value': '400'},
 ],
 'js': r'''function calc(inp){
  var debt = inp.housing + inp.car + inp.other;
  var dti = inp.income>0 ? debt/inp.income*100 : 0;
  var front = inp.income>0 ? inp.housing/inp.income*100 : 0;
  return [['Debt-to-Income Ratio', pct(dti, 1)],
          ['Total Monthly Debt', money(debt)],
          ['Housing Ratio', pct(front, 1)]];
}''',
 'how': '''<p>Your debt-to-income ratio, or DTI, is Total Monthly Debt divided by Gross Monthly Income, times 100. Total Monthly Debt adds up housing, car, and other debt payments — the fixed bills that come out every month. The Housing Ratio is the same idea for housing alone.</p>
<p>Lenders use DTI to judge how much room a new payment leaves in your budget. A lower ratio means more of your income is free after debts, which is why paying down a card or a car loan before applying can improve the result more than a small raise would.</p>
<p>Use gross income before taxes, not take-home pay, because that is the income lenders measure against. If the ratio is above 50%, the budget has very little slack — trimming a monthly debt or two is usually the fastest way to bring it down.</p>
<p>Example: With $6,000 of gross monthly income, $1,800 of housing, a $350 car payment, and $400 of other debts, total monthly debt is $2,550.00 — a debt-to-income ratio of 42.5%, with housing alone at 30.0%.</p>''',
 'test': [
   {'inp': {'income': 6000, 'housing': 1800, 'car': 350, 'other': 400},
    'expect': [['Debt-to-Income Ratio', '42.5%'], ['Total Monthly Debt', '$2,550.00'], ['Housing Ratio', '30.0%']]},
   {'inp': {'income': 4500, 'housing': 1400, 'car': 0, 'other': 250},
    'expect': [['Debt-to-Income Ratio', '36.7%'], ['Total Monthly Debt', '$1,650.00'], ['Housing Ratio', '31.1%']]},
 ],
}

CATKEY = 'real-estate'
