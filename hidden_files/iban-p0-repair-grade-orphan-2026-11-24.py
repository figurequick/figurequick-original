#!/usr/bin/env python3
"""REPAIR (2026-11-24): restore the grade-calculator trailing selectors that the
iban-p0-fix script orphaned.

The fix script's slice dropped the ORIGINAL grade trailing on each comma line:
  ...grade-calculator"] .calc-form,   ->   ...grade-calculator"], body[slug="iban-calculator"] .calc-form,
i.e. the grade entry became a BARE slug (the SLUG-EXTENSION ORPHAN TRAP from
AGENTS.md): grade's BODY then receives the rule's declarations, and grade's
form inputs lose their P0 styling (35px / #999 — measured live after the fix).
This script puts the trailing back on the grade entry of each affected line:
  ...grade-calculator"], body[slug="iban-calculator"] <trailing>,
  ->  ...grade-calculator"] <trailing>, body[slug="iban-calculator"] <trailing>,
The trailing is read from the IBAN entry on the same line (it is the same
selector the grade entry originally carried).
Verifies every trap; exits non-zero on any failure.
"""
import re

css_path = 'site/home.css'
css = open(css_path, encoding='utf-8').read()
lines = css.split('\n')
GRADE = 'body[data-calculator-slug="grade-calculator"]'
IBAN = 'body[data-calculator-slug="iban-calculator"]'
SLUG = 'body[data-calculator-slug='

repaired = []
out = []
for i, l in enumerate(lines):
    # broken pattern: grade bare (immediately followed by a comma), then the
    # iban entry with its trailing selector, then a comma.
    m = re.search(re.escape(GRADE) + r', ' + re.escape(IBAN) + r'( [^{,]*),', l)
    if m:
        trailing = m.group(1)
        assert SLUG not in trailing, 'trailing contains a slug on line %d' % (i + 1)
        # replace ONLY the bare-grade comma with grade + trailing + comma
        l2 = l[:m.start()] + GRADE + trailing + ',' + l[m.start() + len(GRADE):]
        # the line must now have grade+trailing AND iban+trailing, in that order
        assert (GRADE + trailing + ',') in l2, 'grade trailing not restored on line %d' % (i + 1)
        assert (IBAN + trailing + ',') in l2, 'iban trailing lost on line %d' % (i + 1)
        l = l2
        repaired.append(i + 1)
    out.append(l)
assert len(repaired) == 9, 'repaired lines: %s (expected 9)' % repaired
css = '\n'.join(out)
open(css_path, 'w', encoding='utf-8').write(css)
print('css: restored grade trailing on 9 lines: %s' % repaired)

# traps
assert css.count('body[data-calculator-slug="iban-calculator"]') == 52, \
    'iban attr occurrences: %d (expected 44 shared + 8 page-specific)' % css.count('body[data-calculator-slug="iban-calculator"]')
assert css.count('body[data-calculator-slug="grade-calculator"]') == 52, \
    'grade attr occurrences: %d (expected 52)' % css.count('body[data-calculator-slug="grade-calculator"]')
assert css.count('],body[') == 0, '],body[ hits'
assert css.count('body[data-calculator-slug="iban-calculator"],body[') == 0, 'precise iban ],body[ hits'
assert len(re.findall(r'body\[data-calculator-slug="iban-calculator"\],', css)) == 0, 'orphaned bare iban slug'
assert len(re.findall(r'body\[data-calculator-slug="grade-calculator"\],', css)) == 0, 'orphaned bare grade slug STILL PRESENT'
assert css.count('iban-calculator"]]]') == 0, 'doubled bracket after iban slug'
assert css.count('grade-calculator"]]]') == 0, 'doubled bracket after grade slug'
assert css.count('{') == css.count('}'), 'braces unbalanced'
# every shared grade line carries iban AND a trailing descendant (no bare slug)
for i, l in enumerate(out):
    if GRADE in l and l.count(SLUG) > 1:
        assert IBAN in l, 'shared grade line %d lacks iban' % (i + 1)
        # the grade entry must be followed by a descendant selector, not a comma
        gi = l.rfind(GRADE)
        nxt = l[gi + len(GRADE):gi + len(GRADE) + 2]
        assert nxt.startswith(' '), 'grade entry bare on line %d' % (i + 1)
print('traps: 0 ],body[ / 0 orphaned iban / 0 orphaned grade / 0 doubled ]] / braces balanced')
print('REPAIR OK')
