SPEC = {
 'slug': 'present-value-calculator',
 'title': 'Present Value Calculator',
 'desc': 'Discount a future amount back to today: see what a future lump sum and monthly contributions are worth right now.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Discount a future amount back to today — see what it is worth now.',
 'fields': [
   {'id': 'futureValue', 'label': 'Future Value ($)', 'value': '100000'},
   {'id': 'rate', 'label': 'Annual Discount Rate (%)', 'value': '6'},
   {'id': 'years', 'label': 'Years Until Receipt', 'value': '10'},
   {'id': 'monthlyContribution', 'label': 'Monthly Contribution ($)', 'value': '200'},
 ],
 'js': r'''function calc(inp){
  var rm = inp.rate/100/12, n = inp.years*12;
  var pvLump = inp.futureValue/Math.pow(1+rm, n);
  var pvContrib = rm>0 ? inp.monthlyContribution*(1-Math.pow(1+rm, -n))/rm : inp.monthlyContribution*n;
  return [['Present Value', money(pvLump+pvContrib)],
          ['Present Value of Lump Sum', money(pvLump)],
          ['Present Value of Contributions', money(pvContrib)]];
}''',
 'how': '''<p>Present value answers one question: what is a future amount worth today? A lump sum is discounted with PV = FV / (1 + r)^n, where r is the monthly rate and n is the number of months — the same compounding as future value, run backwards. A stream of monthly contributions is discounted with PV = PMT × [1 − (1 + r)^−n] / r, and the two parts add up to the total Present Value.</p>
<p>The higher the discount rate or the further away the money, the smaller the present value. At 6%, $100,000 received in 10 years is worth about $54,800 today, because that smaller amount would grow to $100,000 if invested at 6% for 10 years.</p>
<p>Use it to compare money at different times: a smaller amount today can beat a bigger amount later if the later amount is discounted enough. It is also the check behind loan and annuity pricing — a loan is just a present value that gets repaid in monthly instalments.</p>
<p>Example: $100,000 to be received in 10 years, discounted at 6%, plus $200 a month over the same period, has a present value of $72,977.96 — $54,963.27 for the lump sum and $18,014.69 for the monthly contributions.</p>''',
 'test': [
   {'inp': {'futureValue': 100000, 'rate': 6, 'years': 10, 'monthlyContribution': 200},
    'expect': [['Present Value', '$72,977.96'], ['Present Value of Lump Sum', '$54,963.27'], ['Present Value of Contributions', '$18,014.69']]},
   {'inp': {'futureValue': 50000, 'rate': 4, 'years': 5, 'monthlyContribution': 0},
    'expect': [['Present Value', '$40,950.16'], ['Present Value of Lump Sum', '$40,950.16'], ['Present Value of Contributions', '$0.00']]},
 ],
}

CATKEY = 'investing'
