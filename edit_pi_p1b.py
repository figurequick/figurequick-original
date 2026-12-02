"""P1 remainder for the percentage increase calculator (steps 7's ALLOW
entries + FAQs + methodology). The build_catalog.py edits from edit_pi_p1.py
were already applied; this script does only what the first run did not reach.
"""
import json

# --- ALLOW_FIELD_WRITE entries for the 4 percentage-increase fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('emergency-fund-calculator.html', 'apy'),"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + "\n                     ('percentage-increase-calculator.html', 'mode'), ('percentage-increase-calculator.html', 'old'),\n                     ('percentage-increase-calculator.html', 'new'), ('percentage-increase-calculator.html', 'pct'),")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- 9. FAQs 0 -> 9 ---
kf = 'keyword-data/cats-math-loans.json'
kd = json.load(open(kf))
faq = kd['percentage-increase-calculator']['faq']
assert len(faq) == 0
kd['percentage-increase-calculator']['faq'] = [
  {'q': 'How do I calculate a percentage increase?', 'a': 'Subtract the old value from the new value, divide by the old value, and multiply by 100. At 50 → 75, the increase is 25, and 25 ÷ 50 = 0.5, so the increase is 50%.'},
  {'q': 'How do I increase a number by a percentage?', 'a': 'Multiply by one plus the percentage as a decimal. To increase 80 by 25%, multiply 80 × 1.25 = 100. A 100% increase doubles the value, a 200% increase triples it.'},
  {'q': 'How do I find the original value after a percentage increase?', 'a': 'Divide the new value by one plus the percentage as a decimal. A price of $210 after a 40% increase was $210 ÷ 1.40 = $150 before the rise.'},
  {'q': 'What is the difference between a percentage increase and percentage points?', 'a': 'A percentage-point change is the simple difference; a percentage increase is the difference divided by the starting value. A rate rising from 4% to 5% is a rise of 1 percentage point but a percentage increase of 25%.'},
  {'q': 'What happens when I apply two percentage increases in a row?', 'a': 'They multiply, they don\'t add. A 10% increase followed by a 20% increase is 1.1 × 1.2 = 1.32 — a total increase of 32%, not 30%.'},
  {'q': 'How do I undo a percentage increase?', 'a': 'Divide by the multiplier, or apply a smaller decrease. To undo a 20% increase you need a decrease of 20 ÷ 120 × 100% ≈ 16.67% — $1,200 − 16.67% = $1,000.'},
  {'q': 'What if the original value is zero?', 'a': 'The percentage increase is undefined — you can\'t divide by zero. Enter a non-zero original value, or work out the new value directly with the forward mode.'},
  {'q': 'Can a percentage increase be negative?', 'a': 'Yes — a negative result means a decrease. 100 → 80 is a −20% increase, i.e. a 20% decrease. A negative percentage in the forward mode is also a decrease: 80 decreased by 20% is 80 × 0.8 = 64.'},
  {'q': 'What is the multiplier for a percentage increase?', 'a': 'The multiplier is 1 plus the percentage as a decimal: 1.25 for a 25% increase, 2 for a 100% increase, 0.8 for a 20% decrease. Multiply the original value by it to get the new value.'},
]
assert len(kd['percentage-increase-calculator']['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs added (9)')

# --- 10. Methodology override (raw-text insert, preserves indent=1) ---
ps = 'pillar-sources.json'
ptxt = open(ps).read()
ef_line = '    "emergency-fund-calculator": "Methodology: target = monthly essential expenses × months of coverage; gap = target − current savings; months covered now = current savings ÷ monthly essential expenses; months to goal by monthly compounding at the APY-equivalent rate r = (1 + APY)^(1/12) − 1 with the contribution added at month-end; interest earned = the balance at the goal month − (saved + monthly contribution × months to goal). Maintained by Jacob Levy."\n'
assert ptxt.count(ef_line) == 1
pi_line = '    "percentage-increase-calculator": "Methodology: percentage increase = (new value − original value) ÷ original value × 100 (dividing by the absolute value for negative starting values); new value = original value × (1 + percentage ÷ 100); original value = new value ÷ (1 + percentage ÷ 100); multiplier = 1 + percentage ÷ 100. Maintained by Jacob Levy."\n'
open(ps, 'w').write(ptxt.replace(ef_line, ef_line.rstrip('\n') + ',\n' + pi_line))
print('methodology override added')
