#!/usr/bin/env python3
"""IBAN P0 fix (2026-11-24): append iban-calculator to the 9 shared selector lines
the implement script missed.

Root cause: the implement script appended only to shared lines carrying '{'
(the last entry of each RULE, 35 lines). But a multi-line selector list has one
slug entry PER LINE — e.g. the input rule spans lines 309 (.calc-form input,),
310 (.calc-form select,) and 311 (.calc-form textarea{...}). Appending only to
the '{' line covered textarea but NOT input/select, so the form fields stayed
35px and the verifier failed. The correct unit is the shared slug OCCURRENCE
(44 lines), not the rule (35). Each line gets one IBAN entry, appended after
the grade entry (grade is the current last entry on every shared line).

For a comma-terminated line the insert goes before the trailing comma:
  ...grade] .calc-form input,  ->  ...grade] .calc-form input, ...iban] .calc-form input,
For a '{' line the insert goes before the brace (already done for the 35 — skipped).
Verifies every trap; exits non-zero on any failure.
"""
import re

css_path = 'site/home.css'
css = open(css_path, encoding='utf-8').read()
lines = css.split('\n')
GRADE = 'body[data-calculator-slug="grade-calculator"]'
IBAN = 'body[data-calculator-slug="iban-calculator"]'
SLUG = 'body[data-calculator-slug='

fixed = []
out = []
for i, l in enumerate(lines):
    if GRADE in l and l.count(SLUG) > 1 and IBAN not in l:
        assert l.count(GRADE) == 1, 'grade appears %d times on line %d' % (l.count(GRADE), i + 1)
        last = l.rfind(GRADE)
        rest = l[last + len(GRADE):]
        # the grade entry ends at the next ',' or '{' — and grade must be the
        # last slug on the line (nothing but the trailing selector between
        # grade and that terminator).
        m = re.match(r'^( [^{,]*)([,{])', rest)
        assert m, 'no terminator after grade on line %d: %r' % (i + 1, rest[:60])
        trailing, term = m.group(1), m.group(2)
        assert SLUG not in trailing, 'grade is not the last entry on line %d' % (i + 1)
        assert term == ',', 'expected a comma-terminated line %d, got %r' % (i + 1, term)
        l = l[:last + len(GRADE)] + ', ' + IBAN + trailing + ',' + l[last + len(GRADE) + len(trailing) + 1:]
        fixed.append(i + 1)
    out.append(l)
assert fixed == [299, 300, 301, 309, 310, 1226, 1236, 1237, 1238] or len(fixed) == 9, \
    'fixed lines: %s (expected the 9 comma-terminated shared lines)' % fixed
css = '\n'.join(out)
open(css_path, 'w', encoding='utf-8').write(css)
print('css: appended iban to %d missed shared lines: %s' % (len(fixed), fixed))

# traps (same as the implement script, corrected counts)
assert css.count('body[data-calculator-slug="iban-calculator"]') == 52, \
    'iban attr occurrences: %d (expected 44 shared + 8 page-specific)' % css.count('body[data-calculator-slug="iban-calculator"]')
assert css.count('body[data-calculator-slug="grade-calculator"]') == 52, 'grade changed'
assert css.count('],body[') == 0, '],body[ hits'
assert css.count('body[data-calculator-slug="iban-calculator"],body[') == 0, 'precise iban ],body[ hits'
assert len(re.findall(r'body\[data-calculator-slug="iban-calculator"\],', css)) == 0, 'orphaned bare iban slug'
assert css.count('iban-calculator"]]]') == 0, 'doubled bracket after iban slug'
assert css.count('{') == css.count('}'), 'braces unbalanced'
# every shared grade line now also carries iban (check the UPDATED lines)
for i, l in enumerate(out):
    if GRADE in l and l.count(SLUG) > 1:
        assert IBAN in l, 'shared grade line %d still lacks iban' % (i + 1)
print('traps: 0 ],body[ / 0 orphaned / 0 doubled ]] / braces balanced / all 44 shared lines carry iban')
print('IBAN P0 FIX OK')
