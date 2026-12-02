SPEC = {
 'slug': 'life-insurance-calculator', 'title': 'Life Insurance Calculator',
 'seo_title': 'Term Life Insurance Calculator (2026)',
 'desc': 'Calculate your exact life insurance protection gap using the financial-planner DIME formula (Debt, Income, Mortgage, Education minus Assets).',
 'catname': 'Insurance Calculators', 'catpage': 'insurance-calculators.html',
 'niche': 'Insurance',
 'blurb': 'Find your life insurance protection gap with the DIME method — debt, income, mortgage, education minus assets.',
 'fields': [
   {'id': 'income', 'label': 'Annual Income to Replace ($)', 'value': '95000', 'step': 5000},
   {'id': 'years', 'label': 'Years of Income Needed for Family (yrs)', 'value': '15', 'step': 1},
   {'id': 'mortgage', 'label': 'Remaining Mortgage Balance ($)', 'value': '320000', 'step': 10000},
   {'id': 'debts', 'label': 'Other Debts (Auto, Student, Credit) ($)', 'value': '25000', 'step': 2500},
   {'id': 'education', 'label': "Children's College + Final Expenses ($)", 'value': '120000', 'step': 10000},
   {'id': 'assets', 'label': 'Existing Savings & Life Insurance ($)', 'value': '65000', 'step': 5000},
   {'id': 'age', 'label': 'Current Age (yrs)', 'value': '34', 'step': 1},
 ],
 'js': r'''
function m(v){ return isFinite(v) ? (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}) : '$0.00'; }
function calc(inp){
  var a = inp.income, r = inp.years, i = inp.mortgage, n = inp.debts, c = inp.education, t = inp.assets, s = inp.age;
  var l = a * r, o = l + i + n + c, u = Math.max(0, o - t), d = Math.ceil(u / 50000) * 50000,
      b = s < 35 ? 0.052 : s < 45 ? 0.085 : s < 55 ? 0.19 : 0.42, p = d / 1000 * b;
  return [['Recommended Term Policy', m(d)],
          ['Est. 20-Yr Term Cost', m(p) + '/mo'],
          ['Income Replacement Pool', m(l)],
          ['Total Debt + Mortgage Shield', m(i + n + c)],
          ['DIME breakdown', {table: {headers: ['DIME Formula Component', 'Calculation', 'Amount', 'Coverage Role'], rows: [
            ['D — Debts & Final Expenses', 'Auto, Student, Credit', m(n), 'Clears non-mortgage liabilities'],
            ['I — Income Replacement', m(a) + ' × ' + r + ' yrs', m(l), 'Replaces family paycheck'],
            ['M — Mortgage Balance', 'Full Home Payoff', m(i), 'Keeps family in the home debt-free'],
            ['E — Education & Childcare', 'College Tuition Fund', m(c), 'Funds higher education'],
            ['Less: Existing Liquid Assets', 'Savings + Current Policies', '-' + m(t), 'Reduces required policy size'],
            ['Total Recommended Coverage', 'Rounded to Nearest $50k', m(d), 'Est. ' + m(p) + '/mo']]}}]];
}
''',
 'how': '''<p>Financial planners size life insurance with the DIME method: Coverage Needed = (Annual Income × Years) + Mortgage Balance + Debts + College Fund − Existing Liquid Assets. Each letter is a job the policy has to do — D clears debts, I replaces the paycheck for the years the family still needs it, M pays off the house, and E funds education — and the assets you already have reduce the gap, since the family would spend those first.</p>
<p>The recommended policy is the exact DIME need rounded up to the nearest $50,000, because term policies are sold in round face amounts. The estimated monthly cost uses a preferred non-smoker rate per $1,000 of coverage that rises steeply with age — about $0.052 at 34 and under, $0.085 at 35–44, $0.19 at 45–54, and $0.42 at 55 and over — which is why locking in a 20-year level term policy early is so much cheaper than waiting.</p>
<p>Pick the income years honestly: the common rule is until the youngest child finishes college, but a stay-at-home spouse re-entering work or a second income can shorten it. And remember this covers the gap only — any coverage you already own through work counts in the assets line.</p>
<p>Example: Earning $95,000 a year with 15 years of income to replace, a $320,000 mortgage, $25,000 in other debts, $120,000 for college and final expenses, and $65,000 in existing assets, the recommended term policy is $1,850,000.00 at an estimated cost of $96.20 per month.</p>''',
 'test': [
   {'inp': {'income': 95000, 'years': 15, 'mortgage': 320000, 'debts': 25000, 'education': 120000, 'assets': 65000, 'age': 34},
    'expect': [['Recommended Term Policy', '$1,850,000.00'], ['Est. 20-Yr Term Cost', '$96.20/mo'],
               ['Income Replacement Pool', '$1,425,000.00'], ['Total Debt + Mortgage Shield', '$465,000.00']]},
   {'inp': {'income': 165000, 'years': 12, 'mortgage': 480000, 'debts': 40000, 'education': 180000, 'assets': 190000, 'age': 40},
    'expect': [['Recommended Term Policy', '$2,500,000.00'], ['Est. 20-Yr Term Cost', '$212.50/mo'],
               ['Income Replacement Pool', '$1,980,000.00'], ['Total Debt + Mortgage Shield', '$700,000.00']]},
 ],
}

CATKEY = 'insurance'
