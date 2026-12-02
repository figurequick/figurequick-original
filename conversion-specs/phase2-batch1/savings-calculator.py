SPEC = {
 'slug': 'savings-calculator',
 'title': 'Savings Calculator',
 'desc': 'Project what your savings grow to: an initial deposit plus regular monthly deposits, with compound interest over time.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Project what savings grow to — deposit plus monthly savings, compounded.',
 'fields': [
   {'id': 'initialDeposit', 'label': 'Initial Deposit ($)', 'value': '5000'},
   {'id': 'monthlyDeposit', 'label': 'Monthly Deposit ($)', 'value': '300'},
   {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '5'},
   {'id': 'years', 'label': 'Years to Save', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var rm = inp.rate/100/12, n = inp.years*12;
  var fv = inp.initialDeposit*Math.pow(1+rm, n) + (rm>0 ? inp.monthlyDeposit*((Math.pow(1+rm, n)-1)/rm) : inp.monthlyDeposit*n);
  var dep = inp.initialDeposit + inp.monthlyDeposit*n;
  return [['Future Value', money(fv)],
          ['Total Deposits', money(dep)],
          ['Interest Earned', money(fv-dep)]];
}''',
 'how': '''<p>Savings grow from two sources at once: the initial deposit compounding, FV = Deposit × (1 + r)^n, and each monthly deposit compounding from the month it goes in, FV = Deposit × [((1 + r)^n − 1) / r]. Here r is the monthly rate and n is the number of months. Total Deposits is the initial deposit plus every monthly deposit, and Interest Earned is the future value minus that total.</p>
<p>The monthly deposit usually matters more than the starting amount. With a $5,000 start and $300 a month at 5% for 10 years, the deposits total $41,000 and the interest adds about $13,800 on top — and the interest share keeps growing the longer the money stays in.</p>
<p>Automating the deposit is the habit that makes the math work: the same amount going in every month, without a decision each time, is what lets compounding run for years. Even $100 a month at 5% becomes about $15,500 after 10 years from $12,000 of deposits.</p>
<p>Example: Start with $5,000, save $300 a month at 5% for 10 years, and the balance grows to $54,819.73 from $41,000.00 of deposits, earning $13,819.73 of interest.</p>''',
 'test': [
   {'inp': {'initialDeposit': 5000, 'monthlyDeposit': 300, 'rate': 5, 'years': 10},
    'expect': [['Future Value', '$54,819.73'], ['Total Deposits', '$41,000.00'], ['Interest Earned', '$13,819.73']]},
   {'inp': {'initialDeposit': 1000, 'monthlyDeposit': 100, 'rate': 4, 'years': 15},
    'expect': [['Future Value', '$26,429.35'], ['Total Deposits', '$19,000.00'], ['Interest Earned', '$7,429.35']]},
 ],
}

CATKEY = 'real-estate'
