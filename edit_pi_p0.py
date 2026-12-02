"""P0 edit for the percentage increase calculator (NEW page, audit 2026-11-22).
catalog.json FIRST (entry + Math 48->49), sitemap asserts 400->401,
four 238 count asserts -> 239, six 238s in test-automation.js -> 239
(the '12345' trap applies only to '234'), new spec + CATS + NEXT_STEPS +
SLUG_TO_CATKEY + keyword-data. P1/P2 are separate scripts.
DOES NOT TOUCH the existing Percentage Calculator (spec, guide, FAQs,
keyword-data, NEXT_STEPS all stay exactly as they are).
"""
import json

# --- 1. catalog.json: entry was already added by the first (failed) run;
# the Math count was 47 (not 48 — the CATS Math count is 48, catalog.json
# is a separate number), so it goes 47 -> 48. Verify both, do NOT re-add. ---
cj = 'netlify/functions/catalog.json'
ctxt = open(cj).read()
assert ctxt.count('"slug": "percentage-increase-calculator"') == 1
c = json.load(open(cj))
assert len(c['calculators']) == 239, len(c['calculators'])
assert sum(x['count'] for x in c['categories']) == 239
print('catalog.json verified (239 calculators, Math 48, sums match)')

# --- 2. sitemap asserts 400 -> 401 + four 238 count asserts -> 239 ---
p = 'build_catalog.py'
src = open(p).read()
assert src.count('assert after == 400') == 1
assert src.count("assert sm.count('<url>') == 400") == 1
src = src.replace('assert after == 400', 'assert after == 401')
src = src.replace("assert sm.count('<url>') == 400", "assert sm.count('<url>') == 401")
for old in ["assert sections_html.count('<li>') == 238",
            "assert _pos == 238, _pos",
            "assert len(merged) == 238, len(merged)",
            "assert len({e['u'] for e in merged}) == 238"]:
    assert src.count(old) == 1, old
    src = src.replace(old, old.replace('238', '239'))
src = src.replace('140 main + 98 niche', '141 main + 98 niche')
open(p, 'w').write(src)
print('build asserts bumped (sitemap 401, counts 239)')

# --- 3. six 238s in test-automation.js -> 239 ---
# (the '12345' trap applies only to '234': '12345' contains '234', not '238'
#  — all 6 '238' substrings are real count asserts)
ta = 'tests/test-automation.js'
t = open(ta).read()
assert t.count('238') == 6, t.count('238')
open(ta, 'w').write(t.replace('238', '239'))
print('test-automation.js bumped to 239 (6 lines)')

# --- 4. new spec, inserted after the last spec (emergency-fund) ---
lines = src.split('\n')
spec_starts = [i for i, l in enumerate(lines) if l == 'SPECS.append({']
end = next(i for i in range(spec_starts[-1], len(lines)) if lines[i] == '})')
assert 'emergency-fund-calculator' in lines[spec_starts[-1] + 1], lines[spec_starts[-1]:spec_starts[-1] + 2]
NEW_SPEC = r"""SPECS.append({
 'slug': 'percentage-increase-calculator', 'title': 'Percentage Increase Calculator 2026',
 'seo_title': 'Percentage Increase Calculator — Find the Increase, the New Value, or the Original',
 'desc': 'Find the percentage increase between two values, apply a percentage to a number, or work out the original value before the rise — with the multiplier, the percentage-point distinction, and successive increases.',
 'catname': 'Math Calculators', 'catpage': 'math-calculators.html',
 'blurb': 'Find the percentage increase, apply a percentage, or work out the original value.',
 'wl_line': 'Math teachers, tutoring sites, and finance blogs embed this percentage increase calculator on their own site, under their own brand.',
 'fields': [
   {'id': 'mode', 'label': 'What to calculate', 'type': 'select', 'value': 'change',
    'options': [['change', 'Percentage increase from old to new'], ['forward', 'New value after a percentage increase'], ['inverse', 'Original value before a percentage increase']]},
   {'id': 'old', 'label': 'Original value', 'value': '50'},
   {'id': 'new', 'label': 'New value', 'value': '75'},
   {'id': 'pct', 'label': 'Percentage (%)', 'value': '25'},
 ],
 'js': r'''
function calc(inp){
  var old = inp.old || 0, nw = inp.new || 0, pct = inp.pct || 0;
  var rows = [];
  if (inp.mode === 'forward') {
    var fNew = old * (1 + pct / 100);
    rows.push(['New value', money(fNew)]);
    rows.push(['Amount added', money(fNew - old)]);
    rows.push(['Multiplier', num(1 + pct / 100, 2) + '×']);
  } else if (inp.mode === 'inverse') {
    var orig = nw / (1 + pct / 100);
    rows.push(['Original value', money(orig)]);
    rows.push(['Amount added', money(nw - orig)]);
    rows.push(['Multiplier', num(1 + pct / 100, 2) + '×']);
  } else {
    if (old === 0) return [['Percentage increase', 'Undefined — the original value cannot be zero']];
    var ch = (nw - old) / Math.abs(old) * 100;
    rows.push(['Percentage increase', num(ch, 2) + '%']);
    rows.push(['Amount added', money(nw - old)]);
    rows.push(['Multiplier', num(nw / old, 2) + '×']);
  }
  return rows;
}
''',
 'how': '''<h2>How to calculate a percentage increase</h2><p>How do I calculate a percentage increase? Subtract the old value from the new value, divide by the old value, and multiply by 100. A percentage increase calculator does exactly that: enter the old and new values and it shows the increase as a percentage. At 50 → 75, the increase is 25, and 25 ÷ 50 = 0.5, so the increase is 50%. If the new value is smaller, the answer is negative — 100 → 80 is a 20% decrease, which is what a percentage decrease calculator shows. To calculate percentage increase by hand, the same formula works for prices, salaries, and test scores: a price that rises from $50 to $75 went up 50%.</p>
<h2>How to increase a number by a percentage</h2><p>Multiply by one plus the percentage as a decimal. To increase 80 by 25%, multiply 80 × 1.25 = 100. The 1.25 is the multiplier: 1 for the original value plus 0.25 for the increase. A 100% increase doubles the value (×2), a 200% increase triples it (×3), and a negative percentage is a decrease — 80 decreased by 20% is 80 × 0.8 = 64. Calculating percentage increase the other way round — finding the new value from the old value and the percentage — is the forward mode of this calculator.</p>
<h2>How to find the original value after a percentage increase</h2><p>Divide the new value by one plus the percentage as a decimal. A price of $210 after a 40% increase was $210 ÷ 1.40 = $150 before the rise. The amount added was $60. This is the question to ask when a price, a salary, or a bill has gone up by a known percentage and you want to know what it was before.</p>
<h2>Percentage points vs percent</h2><p>When the values are percentages, the two are different. A rate rising from 4% to 5% is a rise of 1 percentage point — but a percentage increase of 25%, because 1 ÷ 4 = 0.25. A test score rising from 64% to 80% is a 25% increase, or 16 percentage points. Always say which one you mean: a percentage-point change is the simple difference, a percentage increase is the difference divided by the starting value.</p>
<h2>Successive increases — and how to undo one</h2><p>Successive increases multiply, they don't add. A 10% increase followed by a 20% increase is 1.1 × 1.2 = 1.32 — a total increase of 32%, not 30%. And an increase followed by the same percentage decrease gives less than the initial value: $1,000 + 20% = $1,200, and $1,200 − 20% = $960. To undo a 20% increase you need a decrease of 20 ÷ 120 × 100% ≈ 16.67%.</p>
<h2>What is the multiplier?</h2><p>The multiplier is the number you multiply the original value by to get the new value: 1 plus the percentage as a decimal. A 25% increase has a multiplier of 1.25; a 20% decrease has a multiplier of 0.8. The multiplier table below shows the common ones from a starting value of 50. Two special cases: if the original value is zero, the percentage increase is undefined — you can't divide by zero. And if the original value is negative, the increase is measured against its absolute value, so −10 → −5 is a 50% increase. To find a percentage of a number, or what percent one number is of another, see the <a href='/percentage-calculator'>percentage calculator</a>; to work out a sale price, see the <a href='/percent-off-calculator'>percent off calculator</a>; to compare a measured value with the true value, see the <a href='/percent-error-calculator'>percent error calculator</a>.</p>
<p>Worked example: a salary rising from $50,000 to $54,000 is an increase of $4,000, and $4,000 ÷ $50,000 = 0.08, so the increase is 8% — and a further 8% the next year would take it to $54,000 × 1.08 = $58,320.</p><p>Sources: percentage increase = (new value − original value) ÷ original value × 100; new value = original value × (1 + percentage ÷ 100); original value = new value ÷ (1 + percentage ÷ 100); multiplier = 1 + percentage ÷ 100.</p>''',
 'test': [{'inp': {'mode': 'change', 'old': 50, 'new': 75, 'pct': 25},
           'expect': [['Percentage increase', '50.00%'], ['Amount added', '$25.00'], ['Multiplier', '1.50×']]},
   {'inp': {'mode': 'change', 'old': 100, 'new': 80, 'pct': 25},
    'expect': [['Percentage increase', '-20.00%'], ['Amount added', '$-20.00'], ['Multiplier', '0.80×']]},
   {'inp': {'mode': 'forward', 'old': 80, 'new': 75, 'pct': 25},
    'expect': [['New value', '$100.00'], ['Amount added', '$20.00'], ['Multiplier', '1.25×']]},
   {'inp': {'mode': 'inverse', 'old': 50, 'new': 210, 'pct': 40},
    'expect': [['Original value', '$150.00'], ['Amount added', '$60.00'], ['Multiplier', '1.40×']]},
 ],
})"""
lines[end + 1:end + 1] = NEW_SPEC.split('\n')
open(p, 'w').write('\n'.join(lines))
print('new spec inserted')

# --- 5. CATS Math entry (after the percentage-calculator CATS entry) ---
src = open(p).read()
old_cats = """     {'slug': 'percentage-calculator', 'title': 'Percentage Calculator',
      'blurb': 'Find percentages, percent of a number, and percent change.'},"""
assert src.count(old_cats) == 1, src.count(old_cats)
new_cats = old_cats + """
     {'slug': 'percentage-increase-calculator', 'title': 'Percentage Increase Calculator 2026',
      'blurb': 'Find the percentage increase, apply a percentage, or work out the original value.'},"""
open(p, 'w').write(src.replace(old_cats, new_cats))
print('CATS entry added')

# --- 6. NEXT_STEPS entry (after emergency-fund) ---
src = open(p).read()
old_ns = "    'emergency-fund-calculator': ['savings-calculator', 'compound-interest-calculator', 'net-worth-calculator', 'retirement-calculator'],"
assert src.count(old_ns) == 1
new_ns = old_ns + "\n    'percentage-increase-calculator': ['percentage-calculator', 'percent-off-calculator', 'percent-error-calculator', 'gratuity-calculator'],"
open(p, 'w').write(src.replace(old_ns, new_ns))
print('NEXT_STEPS entry added')

# --- 7. SLUG_TO_CATKEY entry (after emergency-fund, 'ecommerce' like its Math siblings) ---
src = open(p).read()
old_ck = " 'emergency-fund-calculator': 'shopify',"
assert src.count(old_ck) == 1
open(p, 'w').write(src.replace(old_ck, old_ck + "\n 'percentage-increase-calculator': 'ecommerce',"))
print('SLUG_TO_CATKEY entry added')

# --- 8. keyword-data entry (cats-math-loans.json — the existing percentage-calculator file) ---
kf = 'keyword-data/cats-math-loans.json'
kd = json.load(open(kf))
assert 'percentage-increase-calculator' not in kd
kd['percentage-increase-calculator'] = {
  'primary': 'percentage increase calculator',
  'variants': ['calculate percentage increase', 'how to calculate percentage increase', 'calculating percentage increase', 'percentage decrease calculator'],
  'meta': 'Free percentage increase calculator: find the percentage increase between two values, apply a percentage to a number, or work out the original value. No sign-up.',
  'intro': 'Use this free percentage increase calculator to find the percentage increase between two values, apply a percentage to a number, or work out the original value before the rise.',
  'faq': [],
}
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('keyword-data entry added')
