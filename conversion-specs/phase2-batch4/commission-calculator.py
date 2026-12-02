SPEC = {
 'slug': 'commission-calculator',
 'title': 'Commission Calculator',
 'desc': 'Work out commission earned from total sales and a commission rate, plus total pay when a base salary is included.',
 'catname': 'Small Business Finance Calculators',
 'catpage': 'small-business-calculators.html',
 'niche': 'Small Business Finance',
 'blurb': 'Find commission earned on sales, plus total pay with a base salary.',
 'fields': [
   {'id': 'sales', 'label': 'Total Sales ($)', 'value': '25000'},
   {'id': 'rate', 'label': 'Commission Rate (%)', 'value': '10'},
   {'id': 'baseSalary', 'label': 'Base Salary ($)', 'value': '2000'},
 ],
 'js': r'''function calc(inp){
  var S = Number(inp.sales), R = Number(inp.rate), B = Number(inp.baseSalary);
  if(!(S >= 0) || !(R >= 0) || !(B >= 0)){ return [['Result', 'Please enter sales, a commission rate, and a base salary of zero or more.']]; }
  var comm = S * (R / 100);
  var total = comm + B;
  return [['Commission Earned', money(comm)], ['Total Pay', money(total)]];
}''',
 'how': '''<p>Commission is a share of the sales a person brings in. The formula is Commission = Total Sales &times; Commission Rate, with the rate written as a decimal — a 10% rate on $25,000 of sales earns $2,500. Total Pay adds the base salary on top: Base Salary + Commission. With no base salary, total pay is simply the commission itself.</p>
<p>The rate is the lever that matters most. A small change in the rate moves earnings a lot on large sales: one extra percentage point on $120,000 of sales is $1,200 more commission. That is why it pays to be clear, before a sale closes, whether the rate applies to the full sale value or only to part of it, and whether any sales are excluded.</p>
<p>Use the calculator to test different sales totals at your rate to see what a good month and a slow month each pay. If the base salary is zero, every dollar of pay depends on sales, so a slow month pays nothing — plan for that uneven income rather than treating a good month as the normal one.</p>
<p>Example: $25,000 in sales at a 10% commission rate earns $2,500.00 in commission, which plus a $2,000 base salary is $4,500.00 in total pay.</p>''',
 'test': [
   {'inp': {'sales': 25000, 'rate': 10, 'baseSalary': 2000},
    'expect': [['Commission Earned', '$2,500.00'], ['Total Pay', '$4,500.00']]},
   {'inp': {'sales': 80000, 'rate': 7.5, 'baseSalary': 0},
    'expect': [['Commission Earned', '$6,000.00'], ['Total Pay', '$6,000.00']]},
   {'inp': {'sales': 120000, 'rate': 12, 'baseSalary': 5000},
    'expect': [['Commission Earned', '$14,400.00'], ['Total Pay', '$19,400.00']]},
 ],
}

CATKEY = 'small-business'
