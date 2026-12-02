#!/usr/bin/env python3
"""EMI Calculator UX P0 implementation (2026-11-24). Plan: files/ux-emi-plan-2026-11-24.md §2.
1. build_catalog.py: add 'ux_p0': True to the emi-calculator spec (after the blurb line);
   NaN fix in the spec js: _hn wraps the 4 numeric hash params; !isFinite(emi) throw
   after the hash write, before return (plan §2 item 12).
2. site/home.css: append emi-calculator to ALL 44 shared P0 selector OCCURRENCE lines
   (END of each list, after iban-calculator which is the current last entry) — comma-
   terminated continuation lines included (the IBAN lesson: the unit is the occurrence
   line, not the rule); update the shared-block comment header; add the EMI
   page-specific block after the IBAN block.
The shared append preserves the previous entry's trailing AND its terminator:
  new = l[:end] + ', ' + EMI + trailing + l[end:]   (end = after grade/iban trailing)
so no orphaned bare slugs and no double commas can result.
Verifies every trap; asserts counts; exits non-zero on any failure.
"""
import re
import sys

# ---------------------------------------------------------------- Part 1: flag + NaN fix
bc_path = 'build_catalog.py'
bc = open(bc_path, encoding='utf-8').read()
before_flags = bc.count("'ux_p0': True")
assert before_flags == 42, 'live flag count before insert: %d (expected 42)' % before_flags
start = bc.index("'slug': 'emi-calculator'")
end = bc.index('SPECS.append({', start)
seg = bc[start:end]
blurb = " 'blurb': 'Work out your monthly EMI, total interest, and total payment on any loan.',\n"
assert seg.count(blurb) == 1, 'blurb anchor not unique in emi spec segment'
assert "'ux_p0'" not in seg, 'emi spec already has a ux_p0 flag'
seg2 = seg.replace(blurb, blurb + " 'ux_p0': True,\n", 1)

# NaN fix (plan §2 item 12): _hn wrap on the 4 numeric hash params + throw guard.
old_hash = "  if (typeof document !== 'undefined' && typeof window !== 'undefined') {\n    var _hh = '#amount=' + inp.amount + '&rate=' + inp.rate + '&months=' + inp.months + '&extra=' + inp.extra;\n"
assert seg2.count(old_hash) == 1, 'hash-write anchor count: %d' % seg2.count(old_hash)
new_hash = "  var _hn = function(v){ return isFinite(v)? v: ''; };\n  if (typeof document !== 'undefined' && typeof window !== 'undefined') {\n    var _hh = '#amount=' + _hn(inp.amount) + '&rate=' + _hn(inp.rate) + '&months=' + _hn(inp.months) + '&extra=' + _hn(inp.extra);\n"
seg2 = seg2.replace(old_hash, new_hash, 1)
old_ret = "    if (_sb) _sb.style.display = '';\n  }\n  return rows;\n"
assert seg2.count(old_ret) == 1, 'return anchor count: %d' % seg2.count(old_ret)
new_ret = "    if (_sb) _sb.style.display = '';\n  }\n  if (!isFinite(emi)) throw new Error('Please check your inputs.');\n  return rows;\n"
seg2 = seg2.replace(old_ret, new_ret, 1)
bc = bc[:start] + seg2 + bc[end:]
after_flags = bc.count("'ux_p0': True")
assert after_flags == 43, 'flag count after insert: %d (expected 43)' % after_flags
assert seg2.count('_hn(inp.amount)') == 1 and seg2.count('_hn(inp.extra)') == 1, '_hn wraps missing in emi segment'
assert seg2.count("if (!isFinite(emi)) throw new Error('Please check your inputs.');") == 1, 'throw guard missing in emi segment'
open(bc_path, 'w', encoding='utf-8').write(bc)
print('flag: emi ux_p0 added; total True flags 42 -> 43; NaN fix (_hn x4 + throw guard) in spec js')

# ---------------------------------------------------------------- Part 2: CSS
css_path = 'site/home.css'
css = open(css_path, encoding='utf-8').read()
lines = css.split('\n')
IBAN = 'body[data-calculator-slug="iban-calculator"]'
EMI = 'body[data-calculator-slug="emi-calculator"]'
SLUG = 'body[data-calculator-slug='

# (a) append to ALL 44 shared occurrence lines (comma- and brace-terminated).
appends = 0
append_lines = []
out = []
for i, l in enumerate(lines):
    if IBAN in l and l.count(SLUG) > 1:
        assert EMI not in l, 'emi already on line %d' % (i + 1)
        assert l.count(IBAN) == 1, 'iban appears %d times on line %d' % (l.count(IBAN), i + 1)
        last = l.rfind(IBAN)
        rest = l[last + len(IBAN):]
        m = re.match(r'^( [^{,]*)([,{])', rest)
        assert m, 'no terminator after iban on line %d: %r' % (i + 1, rest[:60])
        trailing, term = m.group(1), m.group(2)
        assert SLUG not in trailing, 'iban is not the last entry on line %d' % (i + 1)
        end = last + len(IBAN) + len(trailing)
        assert l[end] == term, 'terminator mismatch on line %d' % (i + 1)
        l = l[:end] + ', ' + EMI + trailing + l[end:]
        appends += 1
        append_lines.append(i + 1)
    out.append(l)
assert appends == 44, 'shared-occurrence appends: %d (expected 44)' % appends
css = '\n'.join(out)
print('css: appended emi to 44 shared occurrence lines: %s' % append_lines)

# (b) comment header: append emi after iban.
old_head = '+ iban-calculator (2026-11-24) ----'
assert css.count(old_head) == 1, 'header anchor count: %d' % css.count(old_head)
css = css.replace(old_head, '+ iban-calculator (2026-11-24) + emi-calculator (2026-11-24) ----', 1)
print('css: shared-block header now ends with emi-calculator')

# (c) page-specific block after the IBAN block.
anchor = 'body[data-calculator-slug="iban-calculator"] .site-header a[href="./affiliate-disclosure.html"]{ min-height: 44px; display: inline-flex; align-items: center; }'
assert css.count(anchor) == 1, 'iban disclosure anchor count: %d' % css.count(anchor)
block = '''
/* EMI Calculator — hero is Monthly EMI, row 1 (.res-line:nth-child(1)): the 4 base rows are always present in the same order and the
 * 3 prepayment rows append AFTER them when extra > 0 and r > 0, so row 1 never moves — so this page JOINS the 3 shared first-child
 * hero lines (like emergency-fund, date, time, grade and iban) and carries only its own >=900px 28px rule + the overflow-wrap safety
 * net (a 7-digit value measures 179px at 28px against the 278px results box at 900px, measured by audit 2026-11-24). The share button
 * (#emiShareBtn, plain JS-created button, no class) is 21px. The three plan links carry data-cta-location="mini_bar", so the shared
 * mini-bar rule covers them once this slug joins it. The footer/back-link rules are sitewide since the 2026-11-24 P1 defect batch — NOT
 * repeated here. The email input label is template (aria-label="Email address") since the same batch — no spec-js setAttribute. No
 * guide-table scroll is needed (both guide tables fit at 360px, 328px). The header nav links (16px) and the affiliate-slot links
 * (".ftc-inline-notice a" 32px, ".sponsor-badge-link" 28px) are sized here — the verifier does not count plain <a> elements, so the P0
 * probe checks them directly. NaN fix in the spec js (plan §2 item 12): _hn wraps all 4 numeric hash params; !isFinite(emi) throw after
 * the hash write, before return. */
body[data-calculator-slug="emi-calculator"] #results .res-line:first-child b{ overflow-wrap: anywhere; }
@media (min-width: 900px) {
  body[data-calculator-slug="emi-calculator"] #results .res-line:first-child b{ font-size: 28px; line-height: 32px; overflow-wrap: anywhere; }
}
body[data-calculator-slug="emi-calculator"] #emiShareBtn{ min-height: 44px; padding: 12px 16px; }
body[data-calculator-slug="emi-calculator"] #closeProBtn{ min-width: 44px; min-height: 44px; }
body[data-calculator-slug="emi-calculator"] #wlCtaBtn{ min-height: 48px; display: inline-flex; align-items: center; }
body[data-calculator-slug="emi-calculator"] .ftc-inline-notice a{ min-height: 44px; display: inline-flex; align-items: center; }
body[data-calculator-slug="emi-calculator"] .sponsor-badge-link{ min-height: 44px; display: inline-flex; align-items: center; }
body[data-calculator-slug="emi-calculator"] .site-header nav a{ min-height: 44px; display: inline-flex; align-items: center; }'''
css = css.replace(anchor, anchor + block, 1)
open(css_path, 'w', encoding='utf-8').write(css)
print('css: emi page-specific block added after the IBAN block')

# ---------------------------------------------------------------- Part 3: traps
assert css.count('body[data-calculator-slug="emi-calculator"]') == 52, \
    'emi attr occurrences: %d (expected 44 shared + 8 page-specific)' % css.count('body[data-calculator-slug="emi-calculator"]')
assert css.count('emi-calculator') == 53, 'emi plain occurrences: %d (expected 52 + 1 header)' % css.count('emi-calculator')
assert css.count('body[data-calculator-slug="iban-calculator"]') == 52, 'iban attr occurrences changed: %d' % css.count('body[data-calculator-slug="iban-calculator"]')
assert css.count('body[data-calculator-slug="grade-calculator"]') == 52, 'grade attr occurrences changed: %d' % css.count('body[data-calculator-slug="grade-calculator"]')
assert css.count(',,') == 0, 'double commas: %d' % css.count(',,')
assert css.count('],body[') == 0, '],body[ hits: %d' % css.count('],body[')
assert css.count('body[data-calculator-slug="emi-calculator"],body[') == 0, 'precise emi ],body[ hits'
assert len(re.findall(r'body\[data-calculator-slug="emi-calculator"\],', css)) == 0, 'orphaned bare emi slug'
assert css.count('emi-calculator"]]]') == 0, 'doubled bracket after emi slug'
assert css.count('{') == css.count('}'), 'braces unbalanced: %d { vs %d }' % (css.count('{'), css.count('}'))
# every shared iban line now also carries emi
for i, l in enumerate(css.split('\n')):
    if IBAN in l and l.count(SLUG) > 1:
        assert EMI in l, 'shared iban line %d still lacks emi' % (i + 1)
# hero lines: 3 shared first-child lines + page-specific overflow-wrap + page-specific 28px = 5
hero = [i + 1 for i, l in enumerate(css.split('\n')) if '.res-line:first-child' in l and 'emi-calculator' in l]
assert len(hero) == 5, 'emi first-child hero lines: %d (expected 5: 3 shared + overflow-wrap + 28px)' % hero
concrete = [l for l in css.split('\n') if 'concrete-calculator-10x10-slab' in l and 'res-line:first-child' in l and 'grade-calculator' not in l]
assert len(concrete) == 1 and 'emi-calculator' not in concrete[0], 'concrete-family hero line touched'
assert css.count('emi-calculator"] #results .res-line:first-child b{ font-size: 28px') == 1, 'emi 28px rule missing'
# no 32px HERO override at >=900px: the only emi 32px hero hit is the shared <=640px rule
for i, l in enumerate(css.split('\n')):
    if 'emi-calculator' in l and '.res-line:first-child b{ font-size: 32px' in l:
        ctx = ''
        for j in range(i, max(0, i - 6), -1):
            if '@media' in css.split('\n')[j]:
                ctx = css.split('\n')[j]
                break
        assert 'max-width: 640px' in ctx, 'emi 32px hero rule outside <=640px at line %d' % (i + 1)
print('traps: 0 ,, / 0 ],body[ / 0 orphaned / 0 doubled ]] / braces balanced / all 44 shared lines carry emi / hero lines %s / concrete-family untouched / 28px present, no 32px >=900px override' % hero)
print('EMI P0 IMPLEMENT OK')
