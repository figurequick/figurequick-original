SPEC = {
 'slug': 'paye-calculator', 'title': 'PAYE Calculator',
 'seo_title': 'PAYE Calculator UK - Take-Home Pay 2026-27',
 'desc': 'Free PAYE calculator UK: work out your take-home pay for 2026-27 — income tax, National Insurance, and pension — from gross pay, tax code, and pay period.',
 'catname': 'Tax & S-Corp Strategy Calculators', 'catpage': 'tax-calculators.html',
 'niche': 'Tax & S-Corp Strategy',
 'blurb': 'Work out UK take-home pay — income tax and National Insurance for 2026-27.',
 'fields': [{'id': 'gross', 'label': 'Gross pay (£)', 'value': '35000'}, {'id': 'period', 'label': 'Pay period', 'type': 'select', 'value': 'annual', 'options': [['annual', 'Annual'], ['monthly', 'Monthly'], ['weekly', 'Weekly']]}, {'id': 'taxcode', 'label': 'Tax code', 'type': 'text', 'value': '1257L'}, {'id': 'pension', 'label': 'Pension contribution (% of gross pay)', 'value': '0'}],
 'js': r'''
function gbp(v){ return '£' + Number(v).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}); }
function calc(inp){
  var per = inp.period;
  var gross = parseFloat(inp.gross) * (per === 'monthly' ? 12 : per === 'weekly' ? 52 : 1);
  var code = String(inp.taxcode || '').toUpperCase().replace(/\s/g, '');
  var allowance = 12570;
  var m = code.match(/(\d+)/);
  if (code === 'BR') allowance = 0;
  else if (m) allowance = parseInt(m[1], 10) * 10;
  if (gross > 100000) allowance = Math.max(0, allowance - (gross - 100000) / 2);
  var pension = gross * parseFloat(inp.pension) / 100;
  var taxable = Math.max(0, gross - pension - allowance);
  var tax = 0, prev = 0;
  var bands = [[37700, 0.20], [112570, 0.40], [Infinity, 0.45]];
  for (var i = 0; i < bands.length; i++){
    var cap = bands[i][0], rate = bands[i][1];
    if (taxable > prev) tax += (Math.min(taxable, cap) - prev) * rate;
    prev = cap;
  }
  var ni = Math.max(0, Math.min(gross, 50270) - 12570) * 0.08 + Math.max(0, gross - 50270) * 0.02;
  var take = gross - tax - ni - pension;
  return [['Annual gross pay', gbp(gross)],
          ['Income tax (per year)', gbp(tax)],
          ['National Insurance (per year)', gbp(ni)],
          ['Pension contribution (per year)', gbp(pension)],
          ['Take-home pay (per year)', gbp(take)],
          ['Take-home pay (per month)', gbp(take / 12)],
          ['Take-home pay (per week)', gbp(take / 52)]];
}
''',
 'how': '''<p>PAYE (Pay As You Earn) is how UK employers take income tax and National Insurance from your pay before it reaches your bank account. This calculator works out your take-home pay for the 2026-27 tax year (6 April 2026 to 5 April 2027), using the rates published on GOV.UK: a personal allowance of &pound;12,570, income tax at 20% up to &pound;50,270, 40% up to &pound;125,140, and 45% above that, and employee National Insurance at 8% between &pound;12,570 and &pound;50,270 and 2% above that.</p>
<p>Your tax code sets your personal allowance: the standard code 1257L means &pound;12,570 (1257 &times; &pound;10). Enter your own code and the calculator uses the number in it — BR means the basic rate on everything, with no allowance. If your income is over &pound;100,000, your personal allowance shrinks by &pound;1 for every &pound;2 above that, and disappears entirely at &pound;125,140.</p>
<p>Pension contributions taken from your pay reduce the income that is taxed, so they cut your tax bill as well as your take-home pay; National Insurance is worked out on your gross pay before the pension. The figures here are annualised, which is exact for tax but an estimate for National Insurance, because NI is really worked out separately on each pay period — a one-off bonus month can push more of that month's pay into the 2% band.</p>
<p>These are the rates for England, Wales, and Northern Ireland — Scotland has different income tax bands. The results are estimates, not tax advice: student loan repayments, salary sacrifice, and other deductions are not included.</p><p>Worked example: &pound;35,000 a year on tax code 1257L with no pension gives income tax of <b>&pound;4,486.00</b> and National Insurance of <b>&pound;1,794.40</b>, leaving take-home pay of <b>&pound;28,719.60</b> a year — <b>&pound;2,393.30</b> a month.</p>''',
 'test': [{'inp': {'gross': 35000, 'period': 'annual', 'taxcode': '1257L', 'pension': 0},
           'expect': [['Annual gross pay', '£35,000.00'], ['Income tax (per year)', '£4,486.00'], ['National Insurance (per year)', '£1,794.40'], ['Pension contribution (per year)', '£0.00'], ['Take-home pay (per year)', '£28,719.60'], ['Take-home pay (per month)', '£2,393.30'], ['Take-home pay (per week)', '£552.30']]},
          {'inp': {'gross': 60000, 'period': 'annual', 'taxcode': '1257L', 'pension': 0},
           'expect': [['Annual gross pay', '£60,000.00'], ['Income tax (per year)', '£11,432.00'], ['National Insurance (per year)', '£3,210.60'], ['Pension contribution (per year)', '£0.00'], ['Take-home pay (per year)', '£45,357.40'], ['Take-home pay (per month)', '£3,779.78'], ['Take-home pay (per week)', '£872.26']]},
          {'inp': {'gross': 130000, 'period': 'annual', 'taxcode': '1257L', 'pension': 0},
           'expect': [['Annual gross pay', '£130,000.00'], ['Income tax (per year)', '£45,331.50'], ['National Insurance (per year)', '£4,610.60'], ['Pension contribution (per year)', '£0.00'], ['Take-home pay (per year)', '£80,057.90'], ['Take-home pay (per month)', '£6,671.49'], ['Take-home pay (per week)', '£1,539.57']]},
          {'inp': {'gross': 50000, 'period': 'annual', 'taxcode': '1257L', 'pension': 5},
           'expect': [['Annual gross pay', '£50,000.00'], ['Income tax (per year)', '£6,986.00'], ['National Insurance (per year)', '£2,994.40'], ['Pension contribution (per year)', '£2,500.00'], ['Take-home pay (per year)', '£37,519.60'], ['Take-home pay (per month)', '£3,126.63'], ['Take-home pay (per week)', '£721.53']]}],
}

CATKEY = 'tax'
