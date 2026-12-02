SPEC = {
 'slug': 'sip-calculator', 'title': 'SIP Calculator',
 'seo_title': 'SIP Calculator — Mutual Fund Returns (2026)',
 'desc': 'Free SIP calculator: estimate the maturity value of a monthly systematic investment plan from your monthly amount, expected return, and years.',
 'catname': 'Investing & Wealth Calculators', 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Estimate what a monthly SIP grows to over time.',
 'fields': [{'id': 'monthly', 'label': 'Monthly Investment ($)', 'value': '5000'}, {'id': 'ret', 'label': 'Expected Annual Return (%)', 'value': '12'}, {'id': 'years', 'label': 'Investment Period (Years)', 'value': '10'}],
 'js': r'''
function calc(inp){
  var P = parseFloat(inp.monthly), annual = parseFloat(inp.ret), years = parseFloat(inp.years);
  var i = annual / 100 / 12, n = years * 12;
  var fv = (i === 0) ? P * n : P * (Math.pow(1 + i, n) - 1) / i * (1 + i);
  var invested = P * n;
  var gains = Math.max(0, fv - invested);
  return [['Amount Invested', money(invested)],
          ['Estimated Gains', money(gains)],
          ['Maturity Value', money(fv)]];
}
''',
 'how': '''<p>A SIP (systematic investment plan) is a fixed amount invested every month, usually into a mutual fund. The maturity value grows from two things at once: the money you put in, and the returns compounding on earlier contributions. The formula is FV = P &times; ((1 + i)<sup>n</sup> &minus; 1) / i &times; (1 + i), where P is the monthly amount, i is the monthly return (annual return divided by 12 and by 100), and n is the number of months.</p>
<p>The extra (1 + i) at the end is there because each instalment is assumed to be invested at the start of the month, so it earns a return in its first month too. The amount invested is simply the monthly amount times the number of months, and the estimated gains are the maturity value minus the amount invested.</p>
<p>The return you enter is an assumption, not a promise: mutual fund returns vary year to year, and a 12% average can hide years well above and well below it. Starting early matters more than the exact rate, because compounding needs time — doubling the years grows the result far more than doubling the monthly amount.</p><p>Worked example: investing $5,000 a month at an expected 12% annual return for 10 years means $600,000 invested over 120 months. The maturity value is <b>$1,161,695.38</b>, of which <b>$561,695.38</b> is estimated gains.</p>''',
 'test': [{'inp': {'monthly': 5000, 'ret': 12, 'years': 10}, 'expect': [['Amount Invested', '$600,000.00'], ['Estimated Gains', '$561,695.38'], ['Maturity Value', '$1,161,695.38']]}, {'inp': {'monthly': 10000, 'ret': 12, 'years': 15}, 'expect': [['Amount Invested', '$1,800,000.00'], ['Estimated Gains', '$3,245,760.00'], ['Maturity Value', '$5,045,760.00']]}],
}

CATKEY = 'investing'
