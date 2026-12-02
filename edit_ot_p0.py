"""P0 edit for the overtime calculator (NEW page, audit 2026-11-22).
catalog.json FIRST (entry + Financial 39->40), sitemap asserts 398->399,
four 236 count asserts -> 237, six 236s in test-automation.js -> 237
(the '12345' trap applies only to '234'), new spec + CATS + NEXT_STEPS +
SLUG_TO_CATKEY + keyword-data. P1/P2 are separate scripts.
"""
import json

# --- 1. catalog.json FIRST (raw-text, preserves indent=1 formatting) ---
cj = 'netlify/functions/catalog.json'
ctxt = open(cj).read()
cc_entry = """  {
   "slug": "closing-cost-calculator",
   "title": "Closing Cost Calculator",
   "category": "Financial Calculators",
   "categoryPage": "financial-calculators"
  },"""
assert ctxt.count(cc_entry) == 1
ot_entry = """
  {
   "slug": "overtime-calculator",
   "title": "Overtime Calculator",
   "category": "Financial Calculators",
   "categoryPage": "financial-calculators"
  },"""
open(cj, 'w').write(ctxt.replace(cc_entry, cc_entry + ot_entry))
ctxt = open(cj).read()
fin_count = """   "page": "financial-calculators",
   "count": 39"""
assert ctxt.count(fin_count) == 1
open(cj, 'w').write(ctxt.replace(fin_count, fin_count.replace('"count": 39', '"count": 40')))
c = json.load(open(cj))
assert len(c['calculators']) == 237, len(c['calculators'])
assert sum(x['count'] for x in c['categories']) == 237
print('catalog.json updated (237 calculators, Financial 40)')

# --- 2. sitemap asserts 398 -> 399 + four 236 count asserts -> 237 ---
p = 'build_catalog.py'
src = open(p).read()
assert src.count('assert after == 398') == 1
assert src.count("assert sm.count('<url>') == 398") == 1
src = src.replace('assert after == 398', 'assert after == 399')
src = src.replace("assert sm.count('<url>') == 398", "assert sm.count('<url>') == 399")
for old in ["assert sections_html.count('<li>') == 236",
            "assert _pos == 236, _pos",
            "assert len(merged) == 236, len(merged)",
            "assert len({e['u'] for e in merged}) == 236"]:
    assert src.count(old) == 1, old
    src = src.replace(old, old.replace('236', '237'))
src = src.replace('138 main + 98 niche', '139 main + 98 niche')
open(p, 'w').write(src)
print('build asserts bumped (sitemap 399, counts 237)')

# --- 3. six 236s in test-automation.js -> 237 ---
# (the '12345' trap applies only to '234': '12345' contains '234', not '236'
#  — all 6 '236' substrings are real count asserts)
ta = 'tests/test-automation.js'
t = open(ta).read()
assert t.count('236') == 6, t.count('236')
open(ta, 'w').write(t.replace('236', '237'))
print('test-automation.js bumped to 237 (6 lines)')

# --- 4. new spec, inserted after the last spec (closing-cost) ---
lines = src.split('\n')
spec_starts = [i for i, l in enumerate(lines) if l == 'SPECS.append({']
end = next(i for i in range(spec_starts[-1], len(lines)) if lines[i] == '})')
assert 'closing-cost-calculator' in lines[spec_starts[-1] + 1], lines[spec_starts[-1]:spec_starts[-1] + 2]
NEW_SPEC = r"""SPECS.append({
 'slug': 'overtime-calculator', 'title': 'Overtime Calculator 2026',
 'seo_title': 'Overtime Calculator — Calculate Overtime Pay & the 2025–2028 Tax Deduction',
 'desc': 'Work out your regular pay, overtime pay at time and a half or double time, and your 2025–2028 overtime tax deduction — with the state rules for California, Alaska, Nevada, and Colorado.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Work out your overtime pay at time and a half or double time, and your tax deduction.',
 'wl_line': 'Payroll software, HR blogs, and staffing agencies embed this overtime calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'rate', 'label': 'Hourly rate ($)', 'value': '20'},
   {'id': 'hours', 'label': 'Hours worked this week', 'value': '45'},
   {'id': 'multiplier', 'label': 'Overtime multiplier', 'type': 'select', 'value': '1.5',
    'options': [['1.5', '1.5× (time and a half)'], ['2', '2× (double time)']]},
   {'id': 'weeks', 'label': 'Weeks like this per year', 'value': '52'},
   {'id': 'taxRate', 'label': 'Your tax rate (%)', 'type': 'select', 'value': '22',
    'options': [['12', '12%'], ['22', '22%'], ['24', '24%']]},
 ],
 'js': r'''
function calc(inp){
  var rate = inp.rate || 0, hours = inp.hours || 0;
  var mult = parseFloat(inp.multiplier) || 1.5;
  var weeks = inp.weeks || 0;
  var tax = parseFloat(inp.taxRate) || 0;
  var regH = Math.min(hours, 40), otH = Math.max(0, hours - 40);
  var regPay = regH * rate;
  var otRate = rate * mult;
  var otPay = otH * otRate;
  var total = regPay + otPay;
  var eff = hours > 0 ? total / hours : 0;
  var annGross = total * weeks;
  var annOt = otPay * weeks;
  var premium = otH * rate * 0.5 * weeks;
  var saving = premium * tax / 100;
  var rows = [];
  rows.push(['Regular pay', money(regPay)]);
  rows.push(['Overtime rate', money(otRate) + '/hr']);
  rows.push(['Overtime pay', money(otPay)]);
  rows.push(['Total gross pay (per week)', money(total)]);
  rows.push(['Effective hourly rate', money(eff) + '/hr']);
  rows.push(['Annual gross pay', money(annGross)]);
  rows.push(['Annual overtime pay', money(annOt)]);
  rows.push(['Annual overtime premium (tax-deductible)', money(premium)]);
  rows.push(['Estimated annual tax saving', money(saving)]);
  return rows;
}
''',
 'how': '''<h2>How to calculate overtime pay</h2><p>How do you calculate overtime pay? Take the hours over 40 in the workweek, multiply them by the hourly rate times the multiplier — 1.5 for time and a half, 2 for double time — and add the result to the regular pay for the first 40 hours. An overtime pay calculator does the same math: at $20 an hour for 45 hours, the regular pay is 40 × $20 = $800, the overtime rate is $20 × 1.5 = $30, the overtime pay is 5 × $30 = $150, and the total is $950.</p>
<h2>What is time and a half?</h2><p>Time and a half is 1.5 times the regular hourly rate — the rate federal law requires for overtime. At $20 an hour, time and a half is $30 an hour. The 'half' is the premium: the extra $10 an hour over the regular rate. That premium is also the part that is tax-deductible under the 2025–2028 overtime deduction — the full $30 is not.</p>
<h2>Is overtime calculated per week or per pay period?</h2><p>Per week. Federal law tests each workweek separately against 40 hours — averaging across two weeks is not allowed. A biweekly example: $20 an hour, 45 hours in week one and 42 in week two, pays $950 + $860 = $1,810. The 87 total hours are not 7 hours over an 80-hour threshold; week one has 5 overtime hours and week two has 2.</p>
<h2>Is overtime taxed differently?</h2><p>Yes, for 2025–2028 — but not the way the name suggests. The One Big Beautiful Bill Act (signed July 4, 2025) created a federal income tax deduction for qualified overtime compensation, not tax-free overtime: the pay is still included in gross income and still subject to withholding, Social Security, Medicare, and FUTA. Only the premium portion qualifies — the 'half' in time and a half. At $20 an hour with a $30 overtime rate, only the $10 an hour premium is deductible. The cap is $12,500 per return ($25,000 for married filing jointly, per return not per spouse), and it phases out above $150,000 of modified adjusted gross income ($300,000 joint), shrinking $100 for every $1,000 over the limit and disappearing at $275,000 ($550,000 joint). It is below the line — it reduces taxable income but not AGI, and you can claim it whether you take the standard deduction or itemize. From tax year 2026, employers report qualified overtime on Form W-2, box 12, code TT. The calculator's estimated annual tax saving uses your tax rate against the deductible premium. A no tax on overtime calculator is the same tool with the deduction as the headline — this calculator shows both the pay and the deduction.</p>
<h2>Who is exempt from overtime?</h2><p>Salaried executive, administrative, and professional employees are exempt if they earn at least $684 a week ($35,568 a year) and meet the duties test — the level in force since the Department of Labor rescinded its 2024 rule on May 14, 2026. The 2024 rule would have raised the threshold to $844 a week and then $1,128, but a Texas federal judge vacated it nationwide in November 2024. Highly compensated employees are exempt at $107,432 a year. Everyone else who is non-exempt gets time and a half over 40 hours.</p>
<h2>Does double time exist under federal law?</h2><p>No. Double time is not federal law — it comes from state law (California), union agreements, employer policy, or holiday agreements. California is the only state with a general double-time rule: 2× after 12 hours in a day, and after 8 hours on the seventh consecutive workday. The calculator's 2× multiplier covers those cases. Note the tax point: the extra pay in double time above the FLSA-required premium does not qualify for the overtime deduction — at $20 an hour, the deductible premium is still $10 an hour, not $20.</p>
<h2>How to turn a salary into an hourly rate</h2><p>Divide the annual salary by 2,080 — 40 hours a week times 52 weeks. A $52,000 salary covering 40 hours is $25 an hour, and the overtime rate is $37.50; 8 extra hours add $300 on top of the salary. A monthly salary converts as monthly × 12 ÷ 52 ÷ weekly hours. To work out the hourly rate from a salary in both directions, see the <a href='/salary-calculator'>salary to hourly calculator</a>; to see what the pay is worth after tax, see the <a href='/take-home-pay-calculator'>take-home-pay calculator</a>; to see how the deduction changes your taxable income, see the <a href='/income-tax-calculator'>income tax calculator</a>.</p>
<p>Worked example: $25 an hour, 50 hours a week — regular pay 40 × $25 = $1,000, overtime pay 10 × $37.50 = $375, total $1,375 a week, $71,500 a year at that pace. The annual overtime premium is 10 × $12.50 × 52 = $6,500, and at a 22% tax rate the estimated annual tax saving is $1,430.</p><p>Sources: non-exempt employees must be paid at least 1.5× their regular rate for every hour over 40 in a workweek (Fair Labor Standards Act; DOL Fact Sheet 23; 29 CFR 778.113); the overtime deduction is IRC §225, added by the One Big Beautiful Bill Act (P.L. 119-21, signed July 4, 2025), cap $12,500 ($25,000 joint), tax years 2025–2028; IRS Fact Sheet FS-2026-13 (August 2026); exempt salary threshold $684 a week ($35,568 a year), restored by the DOL's May 14, 2026 rescission of the 2024 rule.</p>''',
 'test': [{'inp': {'rate': 20, 'hours': 45, 'multiplier': '1.5', 'weeks': 52, 'taxRate': 22},
           'expect': [['Regular pay', '$800.00'], ['Overtime rate', '$30.00/hr'], ['Overtime pay', '$150.00'], ['Total gross pay (per week)', '$950.00'], ['Effective hourly rate', '$21.11/hr'], ['Annual gross pay', '$49,400.00'], ['Annual overtime pay', '$7,800.00'], ['Annual overtime premium (tax-deductible)', '$2,600.00'], ['Estimated annual tax saving', '$572.00']]},
   {'inp': {'rate': 20, 'hours': 45, 'multiplier': '2', 'weeks': 52, 'taxRate': 22},
    'expect': [['Regular pay', '$800.00'], ['Overtime rate', '$40.00/hr'], ['Overtime pay', '$200.00'], ['Total gross pay (per week)', '$1,000.00'], ['Effective hourly rate', '$22.22/hr'], ['Annual gross pay', '$52,000.00'], ['Annual overtime pay', '$10,400.00'], ['Annual overtime premium (tax-deductible)', '$2,600.00'], ['Estimated annual tax saving', '$572.00']]},
   {'inp': {'rate': 25, 'hours': 40, 'multiplier': '1.5', 'weeks': 52, 'taxRate': 22},
    'expect': [['Regular pay', '$1,000.00'], ['Overtime rate', '$37.50/hr'], ['Overtime pay', '$0.00'], ['Total gross pay (per week)', '$1,000.00'], ['Effective hourly rate', '$25.00/hr'], ['Annual gross pay', '$52,000.00'], ['Annual overtime pay', '$0.00'], ['Annual overtime premium (tax-deductible)', '$0.00'], ['Estimated annual tax saving', '$0.00']]},
   {'inp': {'rate': 25, 'hours': 50, 'multiplier': '1.5', 'weeks': 52, 'taxRate': 22},
    'expect': [['Regular pay', '$1,000.00'], ['Overtime rate', '$37.50/hr'], ['Overtime pay', '$375.00'], ['Total gross pay (per week)', '$1,375.00'], ['Effective hourly rate', '$27.50/hr'], ['Annual gross pay', '$71,500.00'], ['Annual overtime pay', '$19,500.00'], ['Annual overtime premium (tax-deductible)', '$6,500.00'], ['Estimated annual tax saving', '$1,430.00']]},
 ],
})"""
lines[end + 1:end + 1] = NEW_SPEC.split('\n')
open(p, 'w').write('\n'.join(lines))
print('new spec inserted')

# --- 5. CATS Financial entry (after closing-cost) ---
src = open(p).read()
old_cats = """     {'slug': 'closing-cost-calculator', 'title': 'Closing Cost Calculator 2026',
      'blurb': 'Estimate your closing costs item by item and find your cash to close.'},"""
assert src.count(old_cats) == 1
new_cats = old_cats + """
     {'slug': 'overtime-calculator', 'title': 'Overtime Calculator 2026',
      'blurb': 'Work out your overtime pay at time and a half or double time, and your tax deduction.'},"""
open(p, 'w').write(src.replace(old_cats, new_cats))
print('CATS entry added')

# --- 6. NEXT_STEPS entry (after closing-cost) ---
src = open(p).read()
old_ns = "    'closing-cost-calculator': ['mortgage-payment-calculator', 'house-affordability-calculator', 'va-mortgage-calculator', 'amortization-calculator'],"
assert src.count(old_ns) == 1
new_ns = old_ns + "\n    'overtime-calculator': ['salary-calculator', 'take-home-pay-calculator', 'income-tax-calculator', 'gratuity-calculator'],"
open(p, 'w').write(src.replace(old_ns, new_ns))
print('NEXT_STEPS entry added')

# --- 7. SLUG_TO_CATKEY entry (after closing-cost) ---
src = open(p).read()
old_ck = " 'closing-cost-calculator': 'shopify',"
assert src.count(old_ck) == 1
open(p, 'w').write(src.replace(old_ck, old_ck + "\n 'overtime-calculator': 'shopify',"))
print('SLUG_TO_CATKEY entry added')

# --- 8. keyword-data entry ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
assert 'overtime-calculator' not in kd
kd['overtime-calculator'] = {
  'primary': 'overtime calculator',
  'variants': ['overtime pay calculator', 'no tax on overtime calculator', 'how to calculate overtime pay', 'how do you calculate overtime pay'],
  'meta': 'Free overtime calculator: work out your regular pay, overtime pay at time and a half or double time, and your 2025–2028 overtime tax deduction. No sign-up.',
  'intro': 'Use this free overtime calculator to work out your regular pay, your overtime pay at time and a half or double time, and how much of it is tax-deductible for 2025–2028.',
  'faq': [],
}
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data entry added')
