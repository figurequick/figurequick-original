"""P0 edit for the salary calculator rework (audit 2026-11-22).
Adds the salary -> hourly mode, retitles in place (same slug), adds
overtime at 1.5x, unpaid weeks, biweekly output, guide rewrite with
conversion table, new test cases. P1/P2 are separate scripts.
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'salary-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
old_block = '\n'.join(lines[start - 1:end + 1])
assert "'slug': 'salary-calculator'" in old_block and 'wage' in old_block
assert old_block.count('})') == 1

NEW = r"""SPECS.append({
 'slug': 'salary-calculator', 'title': 'Salary to Hourly Calculator 2026',
 'seo_title': 'Salary to Hourly Calculator — Convert Salary to Hourly Pay',
 'desc': 'Convert an annual salary to an hourly rate, or an hourly wage to annual, monthly, weekly, and daily pay.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Convert an annual salary to an hourly rate — or an hourly wage to an annual salary.',
 'wl_line': 'HR software, payroll services, and job boards embed this salary to hourly calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'mode', 'label': 'What do you know?', 'type': 'select', 'value': 'salary', 'options': [['salary', 'My annual salary'], ['hourly', 'My hourly wage']]},
   {'id': 'salary', 'label': 'Annual salary ($)', 'value': '60000'},
   {'id': 'wage', 'label': 'Hourly wage ($)', 'value': '25'},
   {'id': 'hours', 'label': 'Hours worked per week', 'value': '40'},
   {'id': 'unpaid', 'label': 'Unpaid weeks per year', 'value': '0'},
   {'id': 'overtime', 'label': 'Overtime hours per week', 'value': '0'},
 ],
 'js': r'''
function calc(inp){
  var hours = inp.hours || 0;
  var unpaid = inp.unpaid || 0;
  var paidWeeks = 52 - unpaid;
  if (paidWeeks < 1) paidWeeks = 1;
  if (inp.mode === 'salary'){
    var sal = inp.salary || 0;
    var hourly = hours > 0 ? sal / (hours * paidWeeks) : 0;
    var weekly = sal / paidWeeks;
    return [['Hourly rate', money(hourly)],
            ['Weekly pay', money(weekly)],
            ['Biweekly pay', money(weekly * 2)],
            ['Monthly pay', money(sal / 12)],
            ['Daily pay (8-hour day)', money(hourly * 8)],
            ['Annual salary', money(sal)]];
  }
  var weekly = inp.wage * hours;
  var otHrs = inp.overtime || 0;
  var otPay = otHrs * inp.wage * 1.5;
  var weeklyOT = weekly + otPay;
  var out = [['Annual salary', money(weekly * 52)],
             ['Monthly pay', money(weekly * 52 / 12)],
             ['Weekly pay', money(weekly)],
             ['Daily pay (8-hour day)', money(inp.wage * 8)]];
  if (otHrs > 0){
    out.push(['Weekly pay with overtime', money(weeklyOT)]);
    out.push(['Overtime pay per week', money(otPay)]);
    out.push(['Annual salary with overtime', money(weeklyOT * 52)]);
  }
  return out;
}
''',
 'how': '''<h2>How to calculate hourly rate from salary</h2><p>How do you calculate annual salary to hourly rate? Divide the salary by the number of hours you work in a year: hourly rate = annual salary ÷ (hours per week × paid weeks per year). A $60,000 salary at 40 hours a week for 52 paid weeks is $60,000 ÷ 2,080 = <b>$28.85 an hour</b>. A $52,000 salary is $25.00 an hour, $75,000 is $36.06, and $100,000 is $48.08. This salary to hourly calculator does the same math in either direction — it also works as an hourly to salary calculator: enter your hourly wage and hours per week and it converts the other way (annual salary = hourly wage × hours per week × 52). If you searched for an hour to salary calculator, you are in the right place.</p>
<h2>How many hours are in a work year?</h2><p>A full-time work year is 40 hours a week × 52 weeks = <b>2,080 hours</b>. That is the standard every salary converter uses, and it is what this page uses by default. The federal government is the exception: under 5 U.S.C. 5504(b) it divides annual pay by <b>2,087 hours</b>, the average over a 28-year calendar cycle — $60,000 ÷ 2,087 = $28.75 an hour, a dime less than the 2,080 figure. (2026 and 2027 both have 261 weekdays, or 2,088 hours.) If your employer quotes an hourly rate from your salary, ask which divisor they used.</p>
<h2>Unpaid time off</h2><p>Unpaid weeks raise your effective hourly rate, because the same salary is spread over fewer paid hours. Two unpaid weeks on a 40-hour schedule means 40 × 50 = 2,000 paid hours: $60,000 ÷ 2,000 = <b>$30.00 an hour</b>, and $75,000 ÷ 2,000 = $37.50. Enter your unpaid weeks above and the calculator divides by your paid weeks instead of 52. Paid vacation and sick leave do not count — only weeks you are not paid for.</p>
<h2>Overtime</h2><p>Under the Fair Labor Standards Act, non-exempt workers are paid time-and-a-half — 1.5× their regular rate — for hours over 40 in a week. At $20 an hour, a 45-hour week pays $800 for the first 40 hours plus 5 × $30 = $150 of overtime, for <b>$950 a week</b>. Salaried workers who are exempt from the FLSA get no overtime pay; the exemption generally applies to salaried workers paid at least $684 a week ($35,568 a year). If you regularly work overtime, enter your overtime hours above and the calculator adds the time-and-a-half pay to your weekly and annual figures.</p>
<h2>Which pays more per hour?</h2><p>A bigger salary is not always a better hourly rate. A $70,000 salary at 50 hours a week is $70,000 ÷ 2,600 = <b>$26.92 an hour</b>, while a $72,000 salary at 40 hours a week is $72,000 ÷ 2,080 = <b>$34.62 an hour</b> — the lower salary pays almost $8 more per hour. A $60,000 salary at 45 hours a week is $25.64 an hour. When you compare job offers, compare the hourly rate at the hours you will actually work, and weigh benefits such as health insurance and paid leave, since a slightly lower wage with strong benefits can be worth more overall. If your hours vary week to week, use your average week rather than your busiest one.</p>
<h2>Salary to hourly conversion table</h2><p>Hourly rates at 40 hours a week, 2,080 hours a year, gross pay before taxes:</p><table><tr><th>Annual salary</th><th>Hourly rate</th></tr><tr><td>$30,000</td><td>$14.42</td></tr><tr><td>$40,000</td><td>$19.23</td></tr><tr><td>$50,000</td><td>$24.04</td></tr><tr><td>$52,000</td><td>$25.00</td></tr><tr><td>$60,000</td><td>$28.85</td></tr><tr><td>$70,000</td><td>$33.65</td></tr><tr><td>$80,000</td><td>$38.46</td></tr><tr><td>$90,000</td><td>$43.27</td></tr><tr><td>$100,000</td><td>$48.08</td></tr><tr><td>$110,000</td><td>$52.88</td></tr><tr><td>$120,000</td><td>$57.69</td></tr><tr><td>$130,000</td><td>$62.50</td></tr><tr><td>$140,000</td><td>$67.31</td></tr><tr><td>$150,000</td><td>$72.12</td></tr><tr><td>$160,000</td><td>$76.92</td></tr><tr><td>$170,000</td><td>$81.73</td></tr><tr><td>$180,000</td><td>$86.54</td></tr><tr><td>$190,000</td><td>$91.35</td></tr><tr><td>$200,000</td><td>$96.15</td></tr></table>
<p>This is gross pay before taxes and deductions. Worked example (hourly to salary): $30 an hour at 35 hours a week is <b>$1,050.00</b> a week, <b>$54,600.00</b> a year, <b>$4,550.00</b> a month, and <b>$240.00</b> for an 8-hour day.</p><p>Sources: the 2,080-hour work year (40 hours × 52 weeks); the federal 2,087-hour divisor (5 U.S.C. 5504(b); U.S. Office of Personnel Management); overtime at time-and-a-half for hours over 40 a week (Fair Labor Standards Act, 29 CFR 778.113); the Bureau of Labor Statistics median wage ($25.67 an hour, 2025).</p>''',
 'test': [{'inp': {'wage': 25, 'hours': 40},
           'expect': [['Annual salary', '$52,000.00'], ['Monthly pay', '$4,333.33'], ['Weekly pay', '$1,000.00'], ['Daily pay (8-hour day)', '$200.00']]},
   {'inp': {'mode': 'salary', 'salary': 60000, 'hours': 40, 'unpaid': 0},
    'expect': [['Hourly rate', '$28.85'], ['Weekly pay', '$1,153.85'], ['Biweekly pay', '$2,307.69'], ['Monthly pay', '$5,000.00'], ['Daily pay (8-hour day)', '$230.77'], ['Annual salary', '$60,000.00']]},
   {'inp': {'mode': 'salary', 'salary': 52000, 'hours': 40, 'unpaid': 0},
    'expect': [['Hourly rate', '$25.00'], ['Weekly pay', '$1,000.00'], ['Biweekly pay', '$2,000.00'], ['Monthly pay', '$4,333.33'], ['Daily pay (8-hour day)', '$200.00'], ['Annual salary', '$52,000.00']]},
   {'inp': {'mode': 'salary', 'salary': 60000, 'hours': 40, 'unpaid': 2},
    'expect': [['Hourly rate', '$30.00'], ['Weekly pay', '$1,200.00'], ['Biweekly pay', '$2,400.00'], ['Monthly pay', '$5,000.00'], ['Daily pay (8-hour day)', '$240.00'], ['Annual salary', '$60,000.00']]},
   {'inp': {'mode': 'hourly', 'wage': 20, 'hours': 40, 'overtime': 5},
    'expect': [['Annual salary', '$41,600.00'], ['Monthly pay', '$3,466.67'], ['Weekly pay', '$800.00'], ['Daily pay (8-hour day)', '$160.00'], ['Weekly pay with overtime', '$950.00'], ['Overtime pay per week', '$150.00'], ['Annual salary with overtime', '$49,400.00']]},
 ],
})"""

lines[start - 1:end + 1] = NEW.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P0 spec replaced')

# --- CATS entry title + blurb ---
src = open(p).read()
old_cats = """     {'slug': 'salary-calculator', 'title': 'Salary Calculator',
      'blurb': 'Convert an hourly wage to annual, monthly, weekly, and daily pay.'},"""
assert src.count(old_cats) == 1
new_cats = """     {'slug': 'salary-calculator', 'title': 'Salary to Hourly Calculator 2026',
      'blurb': 'Convert an annual salary to an hourly rate — or an hourly wage to an annual salary.'},"""
open(p, 'w').write(src.replace(old_cats, new_cats))
print('CATS entry updated')

# --- keyword-data: primary/variants/meta/intro ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
e = kd['salary-calculator']
e['primary'] = 'salary to hourly calculator'
e['variants'] = ['hourly to salary calculator', 'salary to hourly', 'hour to salary calculator', 'how to calculate hourly rate from salary', 'how do you calculate annual salary to hourly rate', 'salary calculator', 'salary after tax']
e['meta'] = 'Free salary to hourly calculator: convert salary to an hourly rate (and back) with hours per week, unpaid time off, and overtime. No sign-up.'
e['intro'] = 'Use this free salary to hourly calculator to convert an annual salary to an hourly rate — or an hourly wage to an annual salary. Enter your salary (or wage), hours per week, and any unpaid weeks to see your hourly rate, weekly, biweekly, monthly, and daily pay.'
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data updated')
