SPEC = {
 'slug': 'freelance-hourly-rate-calculator', 'title': 'Freelance Hourly Rate Calculator',
 'seo_title': 'Freelance Hourly Rate Calculator (2026)',
 'desc': 'Calculate the exact hourly rate and 8-hour day rate required to hit your target take-home income after 15.3% SE taxes, overhead, and unpaid PTO.',
 'catname': 'Freelance & Gig Work Calculators', 'catpage': 'freelance-calculators.html',
 'niche': 'Freelance & Gig Work',
 'blurb': 'Find the hourly and day rate you need to hit your take-home income after taxes and overhead.',
 'fields': [
   {'id': 'targetIncome', 'label': 'Target Annual Take-Home Pay (After Tax) ($)', 'value': '100000', 'step': 5000},
   {'id': 'weeks', 'label': 'Working Weeks Per Year (wks)', 'value': '48', 'step': 1},
   {'id': 'billableHrs', 'label': 'True Billable Hours Per Week (hrs)', 'value': '28', 'step': 1},
   {'id': 'overhead', 'label': 'Monthly Business Overhead & Health Ins ($)', 'value': '650', 'step': 50},
   {'id': 'taxRate', 'label': 'Combined Self-Employment + Income Tax (%)', 'value': '28', 'step': 1},
 ],
 'js': r'''
function m(v){ return isFinite(v) ? (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}) : '$0.00'; }
function calc(inp){
  var a = inp.targetIncome, r = Math.max(1, inp.weeks), i = Math.max(1, inp.billableHrs), n = inp.overhead, c = inp.taxRate;
  var t = r * i, s = n * 12, l = a / Math.max(0.1, 1 - c / 100), o = l + s, u = o / t, d = u * 8;
  return [['Minimum Billable Hourly Rate', m(u) + '/hr'],
          ['Full Day Rate (8 Hrs)', m(d) + '/day'],
          ['Gross Annual Billings Needed', m(o)],
          ['Monthly Revenue Target', m(o / 12) + '/mo'],
          ['Annual P&L breakdown', {table: {headers: ['Annual Freelance P&L Breakdown', 'Annual Total', 'Monthly Average', 'Per Billable Hour'], rows: [
            ['Gross Client Billings', m(o), m(o / 12), m(u)],
            ['Business Overhead & Health Ins', '-' + m(s), '-' + m(n), '-' + m(s / t)],
            ['Self-Employment + Income Tax (' + c + '%)', '-' + m(l - a), '-' + m((l - a) / 12), '-' + m((l - a) / t)],
            ['Net Take-Home Income', m(a), m(a / 12), m(a / t)]]}}]];
}
''',
 'how': '''<p>A freelancer's rate has to cover three things the salary never shows: taxes, overhead, and unpaid time. The formula is Minimum Hourly Rate = [(Target Net Income / (1 − Tax Rate)) + Annual Business Overhead] / (Working Weeks × Billable Hours/Week). Dividing by (1 − tax rate) grosses the take-home target up to the pre-tax earnings needed, overhead is added on top, and the total is spread over the hours that are actually billable.</p>
<p>The billable-hours number is where most people underprice themselves. Only the hours a client pays for count — admin, sales calls, invoicing, and learning do not — so 28 billable hours a week across 48 working weeks is 1,344 hours a year, not 2,080. Charging a salary-equivalent hourly rate against that smaller base guarantees a shortfall.</p>
<p>Use the day rate for project quotes: it is simply the hourly rate times 8, and it keeps small scope creep from quietly eating the margin. Re-run the numbers whenever the tax rate or overhead changes, and treat the rate as a floor — the minimum that keeps the lights on — not the price for premium work.</p>
<p>Example: To take home $100,000 a year working 48 weeks at 28 billable hours a week, with $650 a month in overhead and a 28% combined tax rate entered, you need a minimum billable rate of $109.14 per hour — $873.15 per day, or $146,688.89 in gross annual billings.</p>''',
 'test': [
   {'inp': {'targetIncome': 100000, 'weeks': 48, 'billableHrs': 28, 'overhead': 650, 'taxRate': 28},
    'expect': [['Minimum Billable Hourly Rate', '$109.14/hr'], ['Full Day Rate (8 Hrs)', '$873.15/day'],
               ['Gross Annual Billings Needed', '$146,688.89'], ['Monthly Revenue Target', '$12,224.07/mo']]},
   {'inp': {'targetIncome': 160000, 'weeks': 46, 'billableHrs': 30, 'overhead': 900, 'taxRate': 32},
    'expect': [['Minimum Billable Hourly Rate', '$178.33/hr'], ['Full Day Rate (8 Hrs)', '$1,426.63/day'],
               ['Gross Annual Billings Needed', '$246,094.12'], ['Monthly Revenue Target', '$20,507.84/mo']]},
 ],
}

CATKEY = 'freelance'
