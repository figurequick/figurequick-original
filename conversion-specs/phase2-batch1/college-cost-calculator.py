SPEC = {
 'slug': 'college-cost-calculator',
 'title': 'College Cost Calculator',
 'desc': 'Project what college will cost by enrollment, add up the full degree, and see how much to save each month starting now.',
 'catname': 'Financial Calculators',
 'catpage': 'financial-calculators.html',
 'niche': 'Financial Calculators',
 'blurb': 'Project college costs by enrollment — and the monthly savings to get there.',
 'fields': [
   {'id': 'currentCost', 'label': 'Current Annual Cost ($)', 'value': '25000'},
   {'id': 'yearsUntil', 'label': 'Years Until Enrollment', 'value': '10'},
   {'id': 'inflation', 'label': 'Annual Cost Increase (%)', 'value': '3'},
   {'id': 'yearsOfCollege', 'label': 'Years of College', 'value': '4'},
 ],
 'js': r'''function calc(inp){
  var C = inp.currentCost, y = inp.yearsUntil, i = inp.inflation/100, Y = inp.yearsOfCollege;
  var first = C*Math.pow(1+i, y);
  var total = 0;
  for(var k=0;k<Y;k++){ total += first*Math.pow(1+i, k); }
  var monthly = y>0 ? total/(y*12) : total;
  return [['First-Year Cost', money(first)],
          ['Total College Cost', money(total)],
          ['Monthly Savings Needed', money(monthly)]];
}''',
 'how': '''<p>College costs rise every year, so today's price is not the price you will pay. The first-year cost is today's annual cost grown by the annual increase for each year until enrollment: First Year = Current Cost × (1 + increase)^years. Each following year costs a little more again, and Total College Cost adds up all the years of the degree.</p>
<p>Monthly Savings Needed is the total cost divided by the number of months until enrollment. It assumes the savings themselves earn nothing — it is the plain amount to set aside each month to have the full total on hand when college starts.</p>
<p>The earlier you start, the smaller the monthly number: ten years of saving spreads the same total over 120 months instead of 60, cutting the monthly amount in half. If the monthly figure looks too high, a lower-cost school or a shorter program moves it far more than trimming the inflation guess.</p>
<p>Example: If college costs $25,000 a year now and rises 3% a year, starting 10 years from now means a first-year cost of $33,597.91, a four-year total of $140,561.12, and $1,171.34 to save each month.</p>''',
 'test': [
   {'inp': {'currentCost': 25000, 'yearsUntil': 10, 'inflation': 3, 'yearsOfCollege': 4},
    'expect': [['First-Year Cost', '$33,597.91'], ['Total College Cost', '$140,561.12'], ['Monthly Savings Needed', '$1,171.34']]},
   {'inp': {'currentCost': 40000, 'yearsUntil': 5, 'inflation': 4, 'yearsOfCollege': 4},
    'expect': [['First-Year Cost', '$48,666.12'], ['Total College Cost', '$206,658.91'], ['Monthly Savings Needed', '$3,444.32']]},
 ],
}

CATKEY = 'real-estate'
