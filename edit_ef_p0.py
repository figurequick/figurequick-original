"""P0 edit for the emergency fund calculator (NEW page, audit 2026-11-22).
catalog.json FIRST (entry + Financial 40->41), sitemap asserts 399->400,
four 237 count asserts -> 238, six 237s in test-automation.js -> 238
(the '12345' trap applies only to '234'), new spec + CATS + NEXT_STEPS +
SLUG_TO_CATKEY + keyword-data. P1/P2 are separate scripts.
"""
import json

# --- 1. catalog.json FIRST (raw-text, preserves indent=1 formatting) ---
cj = 'netlify/functions/catalog.json'
ctxt = open(cj).read()
ot_entry = """  {
   "slug": "overtime-calculator",
   "title": "Overtime Calculator",
   "category": "Financial Calculators",
   "categoryPage": "financial-calculators"
  },"""
assert ctxt.count(ot_entry) == 1
ef_entry = """
  {
   "slug": "emergency-fund-calculator",
   "title": "Emergency Fund Calculator",
   "category": "Financial Calculators",
   "categoryPage": "financial-calculators"
  },"""
open(cj, 'w').write(ctxt.replace(ot_entry, ot_entry + ef_entry))
ctxt = open(cj).read()
fin_count = """   "page": "financial-calculators",
   "count": 40"""
assert ctxt.count(fin_count) == 1
open(cj, 'w').write(ctxt.replace(fin_count, fin_count.replace('"count": 40', '"count": 41')))
c = json.load(open(cj))
assert len(c['calculators']) == 238, len(c['calculators'])
assert sum(x['count'] for x in c['categories']) == 238
print('catalog.json updated (238 calculators, Financial 41)')

# --- 2. sitemap asserts 399 -> 400 + four 237 count asserts -> 238 ---
p = 'build_catalog.py'
src = open(p).read()
assert src.count('assert after == 399') == 1
assert src.count("assert sm.count('<url>') == 399") == 1
src = src.replace('assert after == 399', 'assert after == 400')
src = src.replace("assert sm.count('<url>') == 399", "assert sm.count('<url>') == 400")
for old in ["assert sections_html.count('<li>') == 237",
            "assert _pos == 237, _pos",
            "assert len(merged) == 237, len(merged)",
            "assert len({e['u'] for e in merged}) == 237"]:
    assert src.count(old) == 1, old
    src = src.replace(old, old.replace('237', '238'))
src = src.replace('139 main + 98 niche', '140 main + 98 niche')
open(p, 'w').write(src)
print('build asserts bumped (sitemap 400, counts 238)')

# --- 3. six 237s in test-automation.js -> 238 ---
# (the '12345' trap applies only to '234': '12345' contains '234', not '237'
#  — all 6 '237' substrings are real count asserts)
ta = 'tests/test-automation.js'
t = open(ta).read()
assert t.count('237') == 6, t.count('237')
open(ta, 'w').write(t.replace('237', '238'))
print('test-automation.js bumped to 238 (6 lines)')

# --- 4. new spec, inserted after the last spec (overtime) ---
lines = src.split('\n')
spec_starts = [i for i, l in enumerate(lines) if l == 'SPECS.append({']
end = next(i for i in range(spec_starts[-1], len(lines)) if lines[i] == '})')
assert 'overtime-calculator' in lines[spec_starts[-1] + 1], lines[spec_starts[-1]:spec_starts[-1] + 2]
NEW_SPEC = r"""SPECS.append({
 'slug': 'emergency-fund-calculator', 'title': 'Emergency Fund Calculator 2026',
 'seo_title': 'Emergency Fund Calculator — How Much Do You Need & How Long to Save It',
 'desc': 'Work out your emergency fund target, the gap, and how many months it takes to get there — with the 3–6 month rule and the latest Fed and Bankrate figures.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Work out your emergency fund target, the gap, and how long it takes to get there.',
 'wl_line': 'Financial advisors, banks, and personal finance blogs embed this emergency fund calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'expenses', 'label': 'Monthly essential expenses ($)', 'value': '4000'},
   {'id': 'months', 'label': 'Months of coverage', 'type': 'select', 'value': '6',
    'options': [['3', '3 months'], ['6', '6 months'], ['9', '9 months'], ['12', '12 months']]},
   {'id': 'saved', 'label': 'Already saved ($)', 'value': '6000'},
   {'id': 'monthly', 'label': 'Saving each month ($)', 'value': '500'},
   {'id': 'apy', 'label': 'Savings APY (%)', 'value': '4'},
 ],
 'js': r'''
function calc(inp){
  var exp = inp.expenses || 0, months = parseFloat(inp.months) || 6;
  var saved = inp.saved || 0, contrib = inp.monthly || 0;
  var apy = inp.apy || 0;
  var target = exp * months;
  var gap = Math.max(0, target - saved);
  var covered = exp > 0 ? saved / exp : 0;
  var r = apy > 0 ? Math.pow(1 + apy / 100, 1 / 12) - 1 : 0;
  var n = 0, bal = saved;
  if (gap > 0) {
    if (r > 0 || contrib > 0) {
      while (bal < target && n < 600) { bal = bal * (1 + r) + contrib; n++; }
    } else { n = 600; }
  }
  var interest = bal - (saved + contrib * n);
  var rows = [];
  rows.push(['Target emergency fund', money(target)]);
  rows.push(['Still to save', money(gap)]);
  rows.push(['Months covered now', num(covered, 1)]);
  rows.push(['Months to goal', num0(n)]);
  rows.push(['Interest earned', money(interest)]);
  return rows;
}
''',
 'how': '''<h2>How much emergency fund do I need?</h2><p>How much emergency fund do I need? Three to six months of essential expenses is the standard rule — and how much should I have in an emergency fund depends on how stable your income is. Three months fits a stable salaried job with a dual income and few dependents. Six months is the safe default for most people, and the right floor for a single-income household. Nine to twelve months fits the self-employed, commission or freelance income, a specialized role that takes longer to rehire, or a single earner supporting a family. At $4,000 a month of essential expenses, three months is $12,000 and six months is $24,000. How many months of expenses should I save? Start with the number that fits your situation — the calculator works it out from the months you choose.</p>
<h2>How long does it take to build an emergency fund?</h2><p>Divide the gap by your monthly contribution, and let the interest help. At $4,000 a month of expenses and six months of cover, the target is $24,000. With $6,000 saved, the gap is $18,000 — and saving $500 a month at 4% in a high-yield savings account closes it in 33 months, earning $1,577.57 in interest along the way. With no interest at all it takes 36 months. The monthly contribution moves the timeline far more than the interest rate does: at $1,000 a month the same gap closes in 18 months. People search for an emergency fund calculator how many months it will take to build the fund — enter your numbers and read the months to goal.</p>
<h2>Where should I keep my emergency fund?</h2><p>In a high-yield savings account: FDIC-insured, same-day access, and around 4–5% a year today, against a national average savings rate of 0.38%. A certificate of deposit can hold a slice via a ladder, never the whole fund — the money is locked until maturity. Stocks and index funds are ruled out for the core fund: they can be down 20% on the exact day you get laid off, and you are most likely to need the money during a recession.</p>
<h2>What counts as an emergency?</h2><p>The unexpected, the necessary, and the urgent. Job loss, reduced hours, an unexpected medical or dental bill, an urgent car repair you need to get to work, a burst pipe, a failed furnace, an essential appliance failure. Vacations, holiday gifts, sales, planned purchases, and new gadgets do not qualify — those belong in a sinking fund, not the emergency fund.</p>
<h2>What counts as a must-pay cost?</h2><p>Housing, basic food, transport to work, utilities, phone, insurance, minimum debt payments, and childcare you need to work. Annual bills — car insurance, licence fees — divided by 12. Use the minimum on debts, not the amount you would like to pay. Check against a recent bank statement: people guess low. If your costs vary month to month, use a high month.</p>
<h2>Should I build an emergency fund or pay off debt first?</h2><p>Build a starter fund first — $500 is the usual first goal — then aggressively pay down high-interest debt, cards above roughly 10%, then finish the full fund. Always keep enough cash to capture any employer 401(k) match. The fund's real return is the debt it stops you taking on: without it, a $1,000 car repair goes on a card at 20% or more.</p>
<h2>What happens once the fund is full?</h2><p>Stop and redirect it. Emergency cash beyond 6–12 months gives up years of compound growth: $24,000 at 4% grows to about $35,500 in 10 years, against about $47,200 at 7% — roughly $11,700 forgone. And the fund is meant to be tapped and replenished: when you use it, refill it first, and the calculator tells you how long that takes. To see what the monthly contribution does as a savings goal, use the <a href='/savings-calculator'>savings calculator</a>; to see what the interest earns over the years, see the <a href='/compound-interest-calculator'>compound interest calculator</a>; to see the fund as the first layer of your wealth, see the <a href='/net-worth-calculator'>net worth calculator</a>.</p>
<p>Worked example: $4,000 a month of essential expenses, six months of cover — target $24,000. With $2,000 saved, the gap is $22,000, and saving $500 a month at 4% reaches it in 41 months — 3 years 5 months — earning $1,687.97 in interest.</p><p>Sources: 63% of adults would cover a $400 emergency expense with cash or its equivalent, and 55% had set aside money for three months of expenses (Federal Reserve, Report on the Economic Well-Being of U.S. Households in 2025, published May 2026); 24% of Americans have no emergency savings at all (Bankrate, 2026 Emergency Savings Report, survey December 2–8, 2025).</p>''',
 'test': [{'inp': {'expenses': 4000, 'months': 6, 'saved': 6000, 'monthly': 500, 'apy': 4},
           'expect': [['Target emergency fund', '$24,000.00'], ['Still to save', '$18,000.00'], ['Months covered now', '1.5'], ['Months to goal', '33'], ['Interest earned', '$1,577.57']]},
   {'inp': {'expenses': 4000, 'months': 6, 'saved': 6000, 'monthly': 500, 'apy': 0},
    'expect': [['Target emergency fund', '$24,000.00'], ['Still to save', '$18,000.00'], ['Months covered now', '1.5'], ['Months to goal', '36'], ['Interest earned', '$0.00']]},
   {'inp': {'expenses': 4000, 'months': 6, 'saved': 2000, 'monthly': 500, 'apy': 4},
    'expect': [['Target emergency fund', '$24,000.00'], ['Still to save', '$22,000.00'], ['Months covered now', '0.5'], ['Months to goal', '41'], ['Interest earned', '$1,687.97']]},
   {'inp': {'expenses': 3000, 'months': 6, 'saved': 2000, 'monthly': 500, 'apy': 3},
    'expect': [['Target emergency fund', '$18,000.00'], ['Still to save', '$16,000.00'], ['Months covered now', '0.7'], ['Months to goal', '31'], ['Interest earned', '$746.02']]},
 ],
})"""
lines[end + 1:end + 1] = NEW_SPEC.split('\n')
open(p, 'w').write('\n'.join(lines))
print('new spec inserted')

# --- 5. CATS Financial entry (after overtime) ---
src = open(p).read()
old_cats = """     {'slug': 'overtime-calculator', 'title': 'Overtime Calculator 2026',
      'blurb': 'Work out your overtime pay at time and a half or double time, and your tax deduction.'},"""
assert src.count(old_cats) == 1
new_cats = old_cats + """
     {'slug': 'emergency-fund-calculator', 'title': 'Emergency Fund Calculator 2026',
      'blurb': 'Work out your emergency fund target, the gap, and how long it takes to get there.'},"""
open(p, 'w').write(src.replace(old_cats, new_cats))
print('CATS entry added')

# --- 6. NEXT_STEPS entry (after overtime) ---
src = open(p).read()
old_ns = "    'overtime-calculator': ['salary-calculator', 'take-home-pay-calculator', 'income-tax-calculator', 'gratuity-calculator'],"
assert src.count(old_ns) == 1
new_ns = old_ns + "\n    'emergency-fund-calculator': ['savings-calculator', 'compound-interest-calculator', 'net-worth-calculator', 'retirement-calculator'],"
open(p, 'w').write(src.replace(old_ns, new_ns))
print('NEXT_STEPS entry added')

# --- 7. SLUG_TO_CATKEY entry (after overtime) ---
src = open(p).read()
old_ck = " 'overtime-calculator': 'shopify',"
assert src.count(old_ck) == 1
open(p, 'w').write(src.replace(old_ck, old_ck + "\n 'emergency-fund-calculator': 'shopify',"))
print('SLUG_TO_CATKEY entry added')

# --- 8. keyword-data entry ---
kf = 'keyword-data/cats-financial.json'
kd = json.load(open(kf))
assert 'emergency-fund-calculator' not in kd
kd['emergency-fund-calculator'] = {
  'primary': 'emergency fund calculator',
  'variants': ['how much emergency fund', 'emergency fund calculator how many months', 'how much should I have in an emergency fund', 'how many months of expenses should I save'],
  'meta': 'Free emergency fund calculator: work out your target, the gap, and how many months it takes to get there — with the 3–6 month rule and the latest Fed and Bankrate figures. No sign-up.',
  'intro': 'Use this free emergency fund calculator to work out your target, the gap, and how many months it takes to get there — with the 3–6 month rule and the latest Fed and Bankrate figures.',
  'faq': [],
}
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data entry added')
