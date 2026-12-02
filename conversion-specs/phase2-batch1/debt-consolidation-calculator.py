SPEC = {
 'slug': 'debt-consolidation-calculator',
 'title': 'Debt Consolidation Calculator',
 'desc': 'Compare your current debt payments with a consolidation loan: monthly payment, monthly savings, and total interest saved.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Compare current debt payments with a consolidation loan — see the savings.',
 'fields': [
   {'id': 'totalDebt', 'label': 'Total Debt ($)', 'value': '15000'},
   {'id': 'currentApr', 'label': 'Current Interest Rate (%)', 'value': '22'},
   {'id': 'currentTerm', 'label': 'Current Term Remaining (years)', 'value': '5'},
   {'id': 'newApr', 'label': 'New Loan Rate (%)', 'value': '10'},
   {'id': 'newTerm', 'label': 'New Loan Term (years)', 'value': '5'},
 ],
 'js': r'''function calc(inp){
  function pay(P, r, n){ return r>0 ? P*r/(1-Math.pow(1+r, -n)) : P/n; }
  var D = inp.totalDebt;
  var cur = pay(D, inp.currentApr/100/12, inp.currentTerm*12);
  var nw = pay(D, inp.newApr/100/12, inp.newTerm*12);
  var curInt = cur*inp.currentTerm*12 - D;
  var newInt = nw*inp.newTerm*12 - D;
  return [['Current Monthly Payment', money(cur)],
          ['New Monthly Payment', money(nw)],
          ['Monthly Savings', money(cur-nw)],
          ['Total Interest Saved', money(curInt-newInt)]];
}''',
 'how': '''<p>Consolidation replaces several debts with one loan, so the comparison is between two level payments. Each payment is PMT = Debt × r / (1 − (1 + r)^−n), using the current rate and remaining term for the old debts and the new rate and term for the consolidation loan. Monthly Savings is the old payment minus the new one, and Total Interest Saved is the difference between the two loans' total interest.</p>
<p>A lower rate usually saves money, but the term matters just as much: stretching the same debt over more years lowers the monthly payment while adding interest. A consolidation that saves $100 a month but adds three years can still cost more in total.</p>
<p>Check both numbers before deciding. Consolidation wins when the monthly payment drops and the total interest saved is positive — if the total interest saved is negative, the lower payment is being bought with a longer payoff, not a cheaper loan.</p>
<p>Example: Consolidating $15,000 of debt from 22% to a 10% loan over 5 years drops the monthly payment from $414.28 to $318.71 — saving $95.58 a month and $5,734.68 of interest in total.</p>
<p>Learn more in our guide: <a href="./debt-snowball-vs-avalanche.html">Debt Snowball vs Avalanche</a>.</p>''',
 'test': [
   {'inp': {'totalDebt': 15000, 'currentApr': 22, 'currentTerm': 5, 'newApr': 10, 'newTerm': 5},
    'expect': [['Current Monthly Payment', '$414.28'], ['New Monthly Payment', '$318.71'], ['Monthly Savings', '$95.58'], ['Total Interest Saved', '$5,734.68']]},
   {'inp': {'totalDebt': 20000, 'currentApr': 18, 'currentTerm': 4, 'newApr': 8, 'newTerm': 4},
    'expect': [['Current Monthly Payment', '$587.50'], ['New Monthly Payment', '$488.26'], ['Monthly Savings', '$99.24'], ['Total Interest Saved', '$4,763.59']]},
 ],
}

CATKEY = 'real-estate'
