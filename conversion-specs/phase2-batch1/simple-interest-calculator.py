SPEC = {
 'slug': 'simple-interest-calculator',
 'title': 'Simple Interest Calculator',
 'desc': 'Work out simple interest on a principal amount: interest earned and the total amount, with no compounding.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Work out simple interest — no compounding, just principal, rate, time.',
 'fields': [
   {'id': 'principal', 'label': 'Principal ($)', 'value': '10000'},
   {'id': 'rate', 'label': 'Annual Interest Rate (%)', 'value': '5'},
   {'id': 'years', 'label': 'Time (years)', 'value': '3'},
 ],
 'js': r'''function calc(inp){
  var interest = inp.principal*inp.rate/100*inp.years;
  return [['Interest Earned', money(interest)],
          ['Total Amount', money(inp.principal+interest)]];
}''',
 'how': '''<p>Simple interest is charged only on the original principal, never on interest already earned. The formula is I = P × r × t: principal times the annual rate times the number of years. The Total Amount is the principal plus that interest.</p>
<p>Because interest never earns interest of its own, simple interest grows in a straight line — $10,000 at 5% earns the same $500 every year, $1,500 after three years and $2,500 after five. Compound interest, by contrast, earns interest on the interest and pulls ahead more each year.</p>
<p>Simple interest shows up in short-term loans and some savings products. If a loan quotes simple interest, the cost is easy to check by hand, and comparing it with the compound-interest result shows exactly what compounding would have added.</p>
<p>Example: $10,000 at 5% simple interest for 3 years earns $1,500.00 of interest, for a total of $11,500.00.</p>''',
 'test': [
   {'inp': {'principal': 10000, 'rate': 5, 'years': 3},
    'expect': [['Interest Earned', '$1,500.00'], ['Total Amount', '$11,500.00']]},
   {'inp': {'principal': 2500, 'rate': 7.5, 'years': 4},
    'expect': [['Interest Earned', '$750.00'], ['Total Amount', '$3,250.00']]},
 ],
}

CATKEY = 'real-estate'
