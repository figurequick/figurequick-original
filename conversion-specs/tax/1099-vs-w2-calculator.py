SPEC = {
 'slug': '1099-vs-w2-calculator',
 'title': '1099 vs W-2 Calculator',
 'seo_title': '1099 vs W-2 Salary Calculator (2026)',
 'desc': 'Compare a W-2 salary (with health benefits, 401k match, PTO, and employer FICA) against a 1099 hourly rate (with write-offs and QBI deduction).',
 'catname': 'Freelance & Gig Work Calculators',
 'catpage': 'freelance-calculators.html',
 'niche': 'Freelance & Gig Work',
 'blurb': 'Compare a W-2 salary package against a 1099 hourly rate, after taxes, benefits, and time off.',
 'fields': [
   {'id': 'w2Salary', 'label': 'W-2 Annual Base Salary Offer ($)', 'value': '110000'},
   {'id': 'benefits', 'label': 'Employer-Paid Health & Benefits Value/Yr ($)', 'value': '8400'},
   {'id': 'matchPct', 'label': 'Employer 401(k) Match (%)', 'value': '4'},
   {'id': 'ptoDays', 'label': 'W-2 Paid Time Off + Holidays (Days)', 'value': '20'},
   {'id': 'rate1099', 'label': '1099 Contractor Hourly Rate Offer ($)', 'value': '75'},
   {'id': 'expenses', 'label': 'Annual 1099 Tax-Deductible Expenses ($)', 'value': '9000'},
 ],
 'js': r'''
function calc(inp){
  function m(v){ return (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}); }
  var s = Math.max(180, 260 - inp.ptoDays);
  var l = s * 8;
  var o = inp.rate1099 * l;
  var u = Math.max(0, o - inp.expenses);
  var d = u * 0.9235 * 0.153;
  var b = u * 0.2;
  var p = Math.max(0, u - d * 0.5 - b - 14600) * 0.2;
  var x = u - d - p;
  var g = inp.w2Salary + inp.benefits + inp.w2Salary * (inp.matchPct / 100);
  var v = inp.w2Salary * 0.0765;
  var k = Math.max(0, inp.w2Salary - 14600) * 0.2;
  var w = inp.w2Salary - v - k + inp.benefits + inp.w2Salary * (inp.matchPct / 100);
  var T = x - w;
  var be = g * 1.08 / l;
  return [['1099 Net Total Value', m(x) + '/yr'],
          ['W-2 Net Total Value (w/ Perks)', m(w) + '/yr'],
          ['Winner & Annual Difference', (T >= 0 ? '1099 +' : 'W-2 +') + m(Math.abs(T))],
          ['Break-Even 1099 Rate', m(be) + '/hr'],
          ['Compensation comparison', {table: {headers: ['Compensation Component', 'W-2 Employee', '1099 Contractor', 'Advantage'], rows: [
            ['Gross Cash Earnings', m(inp.w2Salary), m(o), m(o - inp.w2Salary)],
            ['Health Benefits + 401(k) Match', '+' + m(inp.benefits + inp.w2Salary * (inp.matchPct / 100)), '-' + m(inp.expenses) + ' expenses', 'W-2 Perks'],
            ['FICA / Self-Employment Tax', '-' + m(v) + ' (7.65%)', '-' + m(d) + ' (15.3%)', 'W-2 saves ' + m(d - v)],
            ['Net Total Annual Value', m(w), m(x), (T >= 0 ? '1099 wins by ' : 'W-2 wins by ') + m(Math.abs(T))]]}}]];
}
''',
 'how': '''<p>A W-2 salary is not just the paycheck: the employer pays half of FICA (7.65%), plus health benefits and a 401(k) match, and pays you for days off. A 1099 rate looks bigger because none of that is included. This calculator puts both sides on the same footing. Billable days are 260 working days minus your PTO days (floored at 180), at 8 hours a day, so a $75/hr rate at 240 billable days is $144,000 gross — before any of the costs of working for yourself.</p>
<p>On the 1099 side, taxable income is gross minus deductible expenses, then self-employment tax of 15.3% on 92.35% of it, a 20% QBI deduction, and federal income tax at a flat 20% after half the self-employment tax, the QBI deduction, and the $14,600 standard deduction — the simplified federal treatment this calculator has always used. On the W-2 side, net value is salary minus 7.65% employee FICA and 20% federal tax on salary above $14,600, plus benefits and the 401(k) match.</p>
<p>The break-even rate is the hourly rate that makes the 1099 side equal the full W-2 package, with the package value multiplied by 1.08 — the old formula's uplift for the costs of self-employment. As a rule of thumb, a 1099 rate needs to be roughly 30–40% above the equivalent W-2 hourly rate to come out even, and this calculator shows exactly where your offer lands.</p>
<p>Example: A $110,000 W-2 salary with $8,400 in benefits, a 4% 401(k) match, and 20 days off is worth $95,305.00 a year net, while a $75 per hour 1099 rate with $9,000 in expenses is worth $99,152.60 — so the 1099 offer wins by $3,847.60, and the break-even 1099 rate is $69.08 per hour.</p>''',
 'test': [
   {'inp': {'w2Salary': 110000, 'benefits': 8400, 'matchPct': 4, 'ptoDays': 20, 'rate1099': 75, 'expenses': 9000},
    'expect': [['1099 Net Total Value', '$99,152.60/yr'], ['W-2 Net Total Value (w/ Perks)', '$95,305.00/yr'],
               ['Winner & Annual Difference', '1099 +$3,847.60'], ['Break-Even 1099 Rate', '$69.08/hr']]},
   {'inp': {'w2Salary': 145000, 'benefits': 10500, 'matchPct': 5, 'ptoDays': 25, 'rate1099': 100, 'expenses': 14000},
    'expect': [['1099 Net Total Value', '$126,953.12/yr'], ['W-2 Net Total Value (w/ Perks)', '$125,577.50/yr'],
               ['Winner & Annual Difference', '1099 +$1,375.62'], ['Break-Even 1099 Rate', '$93.49/hr']]},
   {'inp': {'w2Salary': 75000, 'benefits': 6000, 'matchPct': 3, 'ptoDays': 15, 'rate1099': 50, 'expenses': 5000},
    'expect': [['1099 Net Total Value', '$69,213.57/yr'], ['W-2 Net Total Value (w/ Perks)', '$65,432.50/yr'],
               ['Winner & Annual Difference', '1099 +$3,781.07'], ['Break-Even 1099 Rate', '$45.87/hr']]},
 ],
}

CATKEY = 'freelance'
