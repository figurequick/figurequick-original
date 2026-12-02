SPEC = {
 'slug': 'future-value-calculator',
 'title': 'Future Value Calculator',
 'desc': 'Project what a lump sum plus regular monthly contributions grows to with compound interest over any number of years.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Project what a lump sum plus monthly contributions grows to over time.',
 'fields': [
   {'id': 'presentValue', 'label': 'Present Value ($)', 'value': '10000'},
   {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '7'},
   {'id': 'years', 'label': 'Years to Grow', 'value': '20'},
   {'id': 'monthlyContribution', 'label': 'Monthly Contribution ($)', 'value': '200'},
 ],
 'js': r'''function calc(inp){
  var rm = inp.rate/100/12, n = inp.years*12;
  var fv = inp.presentValue*Math.pow(1+rm, n) + (rm>0 ? inp.monthlyContribution*((Math.pow(1+rm, n)-1)/rm) : inp.monthlyContribution*n);
  var contrib = inp.presentValue + inp.monthlyContribution*n;
  return [['Future Value', money(fv)],
          ['Total Contributions', money(contrib)],
          ['Total Interest Earned', money(fv-contrib)]];
}''',
 'how': '''<p>Future value combines two growing piles: the starting amount compounding on its own, FV = PV × (1 + r)^n, and the monthly contributions compounding as they are added, FV = PMT × [((1 + r)^n − 1) / r]. Here r is the monthly rate and n is the number of months. Total Contributions is the starting amount plus every monthly payment, and Total Interest Earned is the future value minus that total.</p>
<p>Time does most of the work. At 7%, $10,000 plus $200 a month reaches about $142,000 in 20 years, and more than half of that is interest — money earned on money already earned. The same plan over 10 years instead of 20 ends up closer to $48,000, because compounding needs years to snowball.</p>
<p>If the future value falls short of a goal, the levers are the monthly contribution, the rate, and the time horizon. Raising the contribution is the one you control directly, and starting even a few years earlier is worth more than a slightly higher rate later on.</p>
<p>Example: Starting with $5,000 and adding $100 a month at 5% for 10 years grows to $23,763.28 — $17,000.00 of contributions plus $6,763.28 of interest.</p>''',
 'test': [
   {'inp': {'presentValue': 10000, 'rate': 7, 'years': 20, 'monthlyContribution': 200},
    'expect': [['Future Value', '$144,572.72'], ['Total Contributions', '$58,000.00'], ['Total Interest Earned', '$86,572.72']]},
   {'inp': {'presentValue': 5000, 'rate': 5, 'years': 10, 'monthlyContribution': 100},
    'expect': [['Future Value', '$23,763.28'], ['Total Contributions', '$17,000.00'], ['Total Interest Earned', '$6,763.28']]},
 ],
}

CATKEY = 'investing'
