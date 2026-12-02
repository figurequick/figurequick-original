SPEC = {
 'slug': 'gratuity-calculator', 'title': 'Gratuity Calculator',
 'seo_title': 'Gratuity Calculator India (2026)',
 'desc': 'Free gratuity calculator for India: work out your gratuity under the Payment of Gratuity Act, 1972, from your last drawn salary and years of service.',
 'catname': 'Personal Finance & Retirement Calculators', 'catpage': 'retirement-calculators.html',
 'niche': 'Personal Finance & Retirement',
 'blurb': 'Work out your gratuity under the Payment of Gratuity Act.',
 'fields': [{'id': 'salary', 'label': 'Last Drawn Monthly Salary — Basic + DA (₹)', 'value': '50000'}, {'id': 'years', 'label': 'Completed Years of Service', 'value': '10'}],
 'js': r'''
function inr(v){ return '₹' + Number(v).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}); }
function calc(inp){
  var sal = parseFloat(inp.salary), yrs = parseFloat(inp.years);
  var g = sal * 15 / 26 * yrs;
  var taxfree = Math.min(g, 2000000);
  var taxable = Math.max(0, g - 2000000);
  return [['Gratuity Amount', inr(g)],
          ['Tax-Free Portion', inr(taxfree)],
          ['Taxable Portion', inr(taxable)]];
}
''',
 'how': '''<p>Gratuity is a lump sum an employer in India pays an employee who leaves after long service, under the Payment of Gratuity Act, 1972. The formula is gratuity = last drawn monthly salary (basic pay plus dearness allowance) &times; 15 / 26 &times; completed years of service. The 15/26 comes from 15 days' wages for each year, counted on a 26-working-day month.</p>
<p>You become eligible after five years of continuous service with the same employer, waived where service ends because of death or disablement. A part of a year over six months in the final year counts as a full year. The Act applies to establishments with 10 or more employees, and the statutory figure is capped at ₹20 lakh — an employer can pay more by agreement, but the Act itself does not require it.</p>
<p>For tax, gratuity received by a non-government employee is exempt from income tax up to ₹20 lakh in a lifetime across all employers, under Section 10(10) of the Income Tax Act. Any amount above that is taxed as salary income. Government employees have their gratuity fully exempt with no ceiling.</p><p>Worked example: a last drawn monthly salary of ₹50,000 with 10 completed years gives ₹50,000 &times; 15 / 26 &times; 10 = <b>₹288,461.54</b>. That is below the ₹20 lakh limit, so the whole amount is <b>tax-free</b>.</p>''',
 'test': [{'inp': {'salary': 50000, 'years': 10}, 'expect': [['Gratuity Amount', '₹288,461.54'], ['Tax-Free Portion', '₹288,461.54'], ['Taxable Portion', '₹0.00']]}, {'inp': {'salary': 100000, 'years': 30}, 'expect': [['Gratuity Amount', '₹1,730,769.23'], ['Tax-Free Portion', '₹1,730,769.23'], ['Taxable Portion', '₹0.00']]}, {'inp': {'salary': 150000, 'years': 30}, 'expect': [['Gratuity Amount', '₹2,596,153.85'], ['Tax-Free Portion', '₹2,000,000.00'], ['Taxable Portion', '₹596,153.85']]}],
}

CATKEY = 'retirement'
