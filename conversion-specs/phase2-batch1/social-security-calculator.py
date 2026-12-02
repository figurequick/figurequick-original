SPEC = {
 'slug': 'social-security-calculator',
 'title': 'Social Security Calculator',
 'seo_title': 'Social Security Calculator',
 'desc': 'Estimate your monthly Social Security benefit at any claiming age, from your benefit at full retirement age — plus your annual and lifetime totals.',
 'catname': 'Personal Finance & Retirement Calculators',
 'catpage': 'retirement-calculators.html',
 'niche': 'Personal Finance & Retirement',
 'blurb': 'Estimate your monthly Social Security benefit at any claiming age, from your full retirement age benefit.',
 'fields': [
   {'id': 'benefitFRA', 'label': 'Monthly Benefit at Full Retirement Age ($)', 'value': '2500'},
   {'id': 'fraAge', 'label': 'Full Retirement Age (yrs)', 'value': '67'},
   {'id': 'claimAge', 'label': 'Age You Claim Benefits (yrs)', 'value': '62'},
   {'id': 'lifeExp', 'label': 'Life Expectancy (yrs)', 'value': '85'},
 ],
 'js': r'''
function calc(inp){
  var b = inp.benefitFRA, f = inp.fraAge, c = inp.claimAge, l = inp.lifeExp;
  var e = Math.max(0, (f - c)*12);
  var d = Math.min(Math.max(0, (c - f)*12), Math.max(0, (70 - f)*12));
  var red = Math.min(e, 36)*(5/9)/100 + Math.max(0, e - 36)*(5/12)/100;
  var inc = d*(8/12)/100;
  var m = b*(1 - red + inc);
  var a = m*12;
  var t = a*Math.max(0, l - c);
  return [['Monthly Benefit at Age ' + c, money(m)],
          ['Annual Benefit', money(a)],
          ['Estimated Lifetime Benefits', money(t)],
          ['Monthly Benefit at Full Retirement Age', money(b)]];
}
''',
 'how': '''<p>Your Social Security benefit depends on when you claim it. This calculator starts from your monthly benefit at full retirement age and adjusts it for your claiming age: claiming early reduces the benefit, and waiting past full retirement age raises it, up to age 70. The adjustment is applied month by month, so claiming even a few months earlier or later changes the monthly check.</p>
<p>Claiming early costs roughly 5/9 of 1% per month for the first 36 months early, then 5/12 of 1% per month after that — claiming at 62 instead of 67 cuts the benefit by about 30%. Waiting earns about 8% a year in delayed credits, so claiming at 70 instead of 67 raises the same benefit by about 24%. The calculator applies exactly those monthly adjustments to the benefit you enter.</p>
<p>The lifetime total multiplies the annual benefit by the years from your claiming age to your life expectancy. That trade-off is the heart of the claiming decision: claiming early means smaller checks for more years, while waiting means larger checks for fewer years. Enter the benefit figure from your Social Security statement for the most accurate estimate.</p>
<p>Example: With a $2,500 monthly benefit at a full retirement age of 67, claiming at 62 gives $1,750.00 a month ($21,000.00 a year), or $483,000.00 over 23 years to age 85.</p>''',
 'test': [
   {'inp': {'benefitFRA': 2500, 'fraAge': 67, 'claimAge': 62, 'lifeExp': 85},
    'expect': [['Monthly Benefit at Age 62', '$1,750.00'], ['Annual Benefit', '$21,000.00'],
               ['Estimated Lifetime Benefits', '$483,000.00'], ['Monthly Benefit at Full Retirement Age', '$2,500.00']]},
   {'inp': {'benefitFRA': 3000, 'fraAge': 67, 'claimAge': 70, 'lifeExp': 87},
    'expect': [['Monthly Benefit at Age 70', '$3,720.00'], ['Annual Benefit', '$44,640.00'],
               ['Estimated Lifetime Benefits', '$758,880.00'], ['Monthly Benefit at Full Retirement Age', '$3,000.00']]},
 ],
}

CATKEY = 'retirement'
