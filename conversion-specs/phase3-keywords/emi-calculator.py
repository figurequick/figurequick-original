SPEC = {
 'slug': 'emi-calculator', 'title': 'EMI Calculator',
 'seo_title': 'EMI Calculator — Monthly Loan Payment (2026)',
 'desc': 'Free EMI calculator: work out your equated monthly instalment on any loan from the amount, interest rate, and tenure — plus total interest and total payment.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Work out your monthly EMI, total interest, and total payment on any loan.',
 'fields': [{'id': 'amount', 'label': 'Loan Amount ($)', 'value': '20000'}, {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '7'}, {'id': 'months', 'label': 'Loan Tenure (Months)', 'value': '60'}],
 'js': r'''
function calc(inp){
  var P = parseFloat(inp.amount), annual = parseFloat(inp.rate), n = parseFloat(inp.months);
  var r = annual / 100 / 12;
  var emi = (r === 0 || n <= 0) ? P / Math.max(1, n) : P * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1);
  var total = emi * n;
  var interest = Math.max(0, total - P);
  return [['Monthly EMI', money(emi)],
          ['Total Interest', money(interest)],
          ['Total Payment', money(total)]];
}
''',
 'how': '''<p>EMI stands for equated monthly instalment: the fixed amount you pay every month until the loan is cleared. It is worked out from the loan amount P, the monthly interest rate r, and the number of months n, with the formula EMI = P &times; r &times; (1 + r)<sup>n</sup> / ((1 + r)<sup>n</sup> &minus; 1). The monthly rate is the annual rate divided by 12 and by 100, so a 7% annual rate is 0.005833 per month.</p>
<p>Every EMI is part interest and part principal. Early in the loan most of the payment is interest, because the balance is at its largest; as the balance falls, more of each payment goes to principal. Total interest is the EMI times the number of months, minus the amount borrowed, and total payment is the EMI times the number of months.</p>
<p>A longer tenure lowers the monthly EMI but raises the total interest sharply, because interest is charged for more months on a balance that falls more slowly. A larger down payment or a shorter tenure is the most direct way to cut the total interest. The same formula is used for home loans, personal loans, and auto loans, and for Indian loans the figures are in rupees.</p><p>Worked example: a $20,000 loan at 7% annual interest over 60 months has a monthly rate of 0.005833, so the EMI is <b>$396.02</b> a month. Over 60 months that is <b>$23,761.44</b> in total, of which <b>$3,761.44</b> is interest.</p>''',
 'test': [{'inp': {'amount': 20000, 'rate': 7, 'months': 60}, 'expect': [['Monthly EMI', '$396.02'], ['Total Interest', '$3,761.44'], ['Total Payment', '$23,761.44']]}, {'inp': {'amount': 100000, 'rate': 9.5, 'months': 240}, 'expect': [['Monthly EMI', '$932.13'], ['Total Interest', '$123,711.49'], ['Total Payment', '$223,711.49']]}],
}

CATKEY = 'loans'
