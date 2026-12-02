#!/usr/bin/env python3
"""IBAN UX P0 implementation (2026-11-24). Plan: files/ux-iban-plan-2026-11-24.md §2.
1. build_catalog.py: add 'ux_p0': True to the iban-calculator spec (after the blurb line).
2. site/home.css: append iban-calculator to the 35 shared P0 selector rules (END of each
   list, after grade-calculator which is the current last entry); add the IBAN
   page-specific block after the Grade block.
Verifies every trap; asserts counts; exits non-zero on any failure.
"""
import re
import sys

# ---------------------------------------------------------------- Part 1: flag
bc_path = 'build_catalog.py'
bc = open(bc_path, encoding='utf-8').read()
before_flags = bc.count("'ux_p0': True")
assert before_flags == 41, 'live flag count before insert: %d (expected 41)' % before_flags
start = bc.index("'slug': 'iban-calculator'")
end = bc.index('SPECS.append({', start)
seg = bc[start:end]
blurb = " 'blurb': 'Validate an IBAN and work out its check digits.',\n"
assert seg.count(blurb) == 1, 'blurb anchor not unique in iban spec segment'
assert "'ux_p0'" not in seg, 'iban spec already has a ux_p0 flag'
seg2 = seg.replace(blurb, blurb + " 'ux_p0': True,\n", 1)
bc = bc[:start] + seg2 + bc[end:]
after_flags = bc.count("'ux_p0': True")
assert after_flags == 42, 'flag count after insert: %d (expected 42)' % after_flags
open(bc_path, 'w', encoding='utf-8').write(bc)
print('flag: iban ux_p0 added; total True flags 41 -> 42')

# ---------------------------------------------------------------- Part 2: CSS
css_path = 'site/home.css'
css = open(css_path, encoding='utf-8').read()
lines = css.split('\n')
GRADE = 'body[data-calculator-slug="grade-calculator"]'
IBAN = 'body[data-calculator-slug="iban-calculator"]'
SLUG = 'body[data-calculator-slug='

# (a) append to the shared rules: line has grade + '{' + more than one slug
# (solo page-specific lines have exactly one slug and are excluded; the
# comment line has no '{' and is excluded).
appends = 0
append_lines = []
out = []
for i, l in enumerate(lines):
    if GRADE in l and '{' in l and l.count(SLUG) > 1:
        assert l.count(GRADE) == 1, 'grade appears %d times on line %d' % (l.count(GRADE), i + 1)
        last = l.rfind(GRADE)
        brace = l.index('{', last)
        trailing = l[last + len(GRADE):brace]
        # grade must be the LAST entry in this rule: no slug between it and '{'
        assert SLUG not in trailing, 'grade is not the last entry on line %d: %r' % (i + 1, trailing)
        assert trailing.startswith(' ') and ',' not in trailing, 'bad trailing on line %d: %r' % (i + 1, trailing)
        l = l[:brace] + ', ' + IBAN + trailing + l[brace:]
        appends += 1
        append_lines.append(i + 1)
    out.append(l)
assert appends == 35, 'shared-rule appends: %d (expected 35)' % appends
css = '\n'.join(out)
print('css: appended iban to 35 shared rules (lines %s)' % append_lines)

# (b) page-specific block after the Grade block
anchor = 'body[data-calculator-slug="grade-calculator"] .site-header a[href="./affiliate-disclosure.html"]{ min-height: 44px; display: inline-flex; align-items: center; }'
assert css.count(anchor) == 1, 'grade disclosure anchor count: %d' % css.count(anchor)
block = '''
/* IBAN Calculator — hero is the FIRST row in both modes + the 2-row fallback + share button + Pro modal close + sidebar WL link + affiliate small links:
 * hero is the first .res-line ("IBAN Valid" in validate mode, "GB IBAN" in build mode — and "GB IBAN" showing '—' in the 2-row
 * unknown-sort-code fallback) — the row count VARIES with the mode and the sort code (5 / 5 / 2) but the hero is index 0 in all three —
 * so this page JOINS the 3 shared first-child hero lines (like emergency-fund, date, time and grade) and carries only its own >=900px
 * 28px rule + the overflow-wrap safety net (NOT a 32px override — the build-mode hero is a 27-character IBAN, which wraps to 3 lines at
 * 32px at 900px and 2 lines at 28px, measured by probe 2026-11-24). The share button (#ibanShareBtn, plain JS-created button, no class) is
 * 21px — the shortest of any P0 page, tied with VA/net-worth/closing-cost/emergency-fund/EPS/date/time/grade. The three plan links carry
 * data-cta-location="mini_bar", so the shared mini-bar rule covers them once this slug joins it (verified in the built page: 46
 * data-cta-location="mini_bar" occurrences). The footer/back-link rules are sitewide since the 2026-11-24 P1 defect batch — NOT repeated
 * here; the footer links (56px) and badge links (76/92/102px) already pass at every width, measured 2026-11-24. The email input label is
 * template (aria-label="Email address") since the same batch — no spec-js setAttribute. No guide-table scroll is needed (the country-length
 * table fits at 360px) and there is no ZIP lead widget on this page. The header "Disclosure" link (16px) and the affiliate-slot links
 * (".ftc-inline-notice a" 32px, ".sponsor-badge-link" 28px) are sized here — the verifier does not count plain <a> elements, so the P0
 * probe checks them directly. No NaN defect on this page (no parseFloat, no data-f="num" field — cleared fields write empty strings, never
 * NaN); no sanitizer added. The cleared-sort-code fallback returns early before the hash write, so the address bar keeps the previous hash —
 * verified as measured, not changed (plan §2 item 12). */
body[data-calculator-slug="iban-calculator"] #results .res-line:first-child b{ overflow-wrap: anywhere; }
@media (min-width: 900px) {
  body[data-calculator-slug="iban-calculator"] #results .res-line:first-child b{ font-size: 28px; line-height: 32px; overflow-wrap: anywhere; }
}
body[data-calculator-slug="iban-calculator"] #ibanShareBtn{ min-height: 44px; padding: 12px 16px; }
body[data-calculator-slug="iban-calculator"] #closeProBtn{ min-width: 44px; min-height: 44px; }
body[data-calculator-slug="iban-calculator"] #wlCtaBtn{ min-height: 48px; display: inline-flex; align-items: center; }
body[data-calculator-slug="iban-calculator"] .ftc-inline-notice a{ min-height: 44px; display: inline-flex; align-items: center; }
body[data-calculator-slug="iban-calculator"] .sponsor-badge-link{ min-height: 44px; display: inline-flex; align-items: center; }
body[data-calculator-slug="iban-calculator"] .site-header a[href="./affiliate-disclosure.html"]{ min-height: 44px; display: inline-flex; align-items: center; }'''
css = css.replace(anchor, anchor + block, 1)
open(css_path, 'w', encoding='utf-8').write(css)
print('css: iban page-specific block added after the Grade block')

# ---------------------------------------------------------------- Part 3: traps
assert css.count('iban-calculator') == 43, 'iban slug occurrences: %d (expected 35 shared + 8 page-specific)' % css.count('iban-calculator')
assert css.count('body[data-calculator-slug="grade-calculator"]') == 52, 'grade slug occurrences changed: %d (expected 52)' % css.count('body[data-calculator-slug="grade-calculator"]')
assert css.count('],body[') == 0, '],body[ hits: %d' % css.count('],body[')
assert css.count('body[data-calculator-slug="iban-calculator"],body[') == 0, 'precise iban ],body[ hits'
assert len(re.findall(r'body\[data-calculator-slug="iban-calculator"\],', css)) == 0, 'orphaned bare iban slug'
assert css.count('iban-calculator"]]]') == 0, 'doubled bracket after iban slug'
assert css.count('{') == css.count('}'), 'braces unbalanced: %d { vs %d }' % (css.count('{'), css.count('}'))
# hero lines: 3 shared first-child lines + page-specific overflow-wrap + page-specific 28px = 5
hero = [i + 1 for i, l in enumerate(css.split('\n')) if '.res-line:first-child' in l and 'iban-calculator' in l]
assert len(hero) == 5, 'iban first-child hero lines: %d (expected 5: 3 shared + overflow-wrap + 28px)' % len(hero)
concrete = [l for l in css.split('\n') if 'concrete-calculator-10x10-slab' in l and 'res-line:first-child' in l and 'grade-calculator' not in l]
assert len(concrete) == 1 and 'iban-calculator' not in concrete[0], 'concrete-family hero line touched'
assert css.count('iban-calculator"] #results .res-line:first-child b{ font-size: 28px') == 1, 'iban 28px rule missing'
# no 32px HERO override at >=900px: the only iban 32px hero hit is the shared <=640px rule
for i, l in enumerate(css.split('\n')):
    if 'iban-calculator' in l and '.res-line:first-child b{ font-size: 32px' in l:
        ctx = ''
        for j in range(i, max(0, i - 6), -1):
            if '@media' in css.split('\n')[j]:
                ctx = css.split('\n')[j]
                break
        assert 'max-width: 640px' in ctx, 'iban 32px hero rule outside <=640px at line %d' % (i + 1)
print('traps: 0 ],body[ / 0 orphaned / 0 doubled ]] / braces balanced / hero lines %s / concrete-family untouched / 28px present, no 32px >=900px override' % hero)
print('IBAN P0 IMPLEMENT OK')
