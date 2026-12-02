"""Step 1.4: tdee-macro + bmi overflow fix + D5 coach Section 7 Pro card.
1. Overflow: cap the select width at narrow viewports (media query) so the
   select+toggle form row fits 390px; allow the row to wrap as a safety net.
   Desktop untouched (media query only). No math/copy change.
2. D5: insert the coach-oriented Section 7 Pro card (mirrors sip's card;
   badge "For Health & Fitness Coaches", 4th bullet "Coach-Ready Health
   Templates") between emailSection and SECTION 8.
3. Set isProfessionalIntent: true for tdee-macro + bmi in
   calculators-config.js — the Section 7 gate REMOVES proSection when this
   is false, so without this the inserted card would never display. This
   flag is used ONLY by the Section 7 gate (no math, no health copy).
"""
import re

CSS_FIX = """  /* 1.4 overflow fix (2026-11-28): the select+toggle form rows (label +
     wide select + toggle) are wider than 390px — the select's longest
     option forces the row past the viewport. Cap the select at narrow
     widths so the row fits; the label wraps. Desktop untouched. */
  @media (max-width:480px){
    div[data-input-id] select{max-width:160px;min-width:0;}
    div[data-input-id]>div{flex-wrap:wrap;}
  }
"""

CARD = """<!-- ============ SECTION 7: PRO UPGRADE (CONDITIONAL B2B/COACH TIER) ============ -->
<section id="proSection" class="px-4 sm:px-6 lg:px-8 py-4">
  <div class="max-w-3xl mx-auto bg-slate-900 text-white rounded-2xl p-6 md:p-8">
    <p class="inline-block text-[11px] font-bold tracking-widest uppercase bg-white/10 border border-white/15 text-blue-200 rounded-full px-3 py-1">For Health &amp; Fitness Coaches</p>
    <h2 class="mt-4 text-xl md:text-2xl font-extrabold tracking-tight">Create Client-Ready Reports</h2>
    <p class="mt-2 text-sm text-slate-300">Included in FigureQuick Pro ($39/yr \u2014 Save 35%, or $4.99/mo) \u2014 the same unified plan, with your branding on every report.</p>
    <ul class="mt-5 grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-3 text-sm font-medium text-slate-200 list-none">
      <li class="flex items-start gap-2"><span class="text-emerald-400 font-bold">\u2713</span> Custom Branded Reports (Your Logo &amp; Colors)</li>
      <li class="flex items-start gap-2"><span class="text-emerald-400 font-bold">\u2713</span> Shareable Live Client Dashboards</li>
      <li class="flex items-start gap-2"><span class="text-emerald-400 font-bold">\u2713</span> Export-Ready Client Presentations</li>
      <li class="flex items-start gap-2"><span class="text-emerald-400 font-bold">\u2713</span> Coach-Ready Health Templates</li>
    </ul>
    <div class="mt-7">
      <button id="proCta" type="button" class="inline-flex items-center justify-center w-full sm:w-auto rounded-xl bg-white hover:bg-slate-100 text-slate-900 font-bold text-base px-8 py-3.5 transition-colors">Start 30-Day Pro Trial</button>
      <p class="mt-3 text-xs text-slate-400">30 days free, then $39/yr (Save 35%) or $4.99/mo \u2022 Cancel anytime in 1 click</p>
    </div>
  </div>
</section>

"""

for slug in ['tdee-macro-calculator', 'bmi-calculator']:
    p = f'site/{slug}.html'
    s = open(p).read()
    # 1. CSS overflow fix — anchor on the gate-fix rule.
    anchor_css = '  #guideSections { overflow-x: auto; }'
    assert s.count(anchor_css) == 1, f'{slug}: guideSections anchor count {s.count(anchor_css)}'
    assert 'max-width:160px' not in s, f'{slug}: overflow fix already present'
    s = s.replace(anchor_css, anchor_css + '\n' + CSS_FIX, 1)
    # 2. Section 7 card — insert before the SECTION 8 comment.
    anchor_s8 = '<!-- ============ SECTION 8: BUSINESS EMBED CTA (HIGH-LTV B2B LEAD GEN) ============ -->'
    assert s.count(anchor_s8) == 1, f'{slug}: SECTION 8 anchor count {s.count(anchor_s8)}'
    assert '<section id="proSection"' not in s, f'{slug}: proSection already present'
    assert 'For Health &amp; Fitness Coaches' not in s, f'{slug}: coach card already present'
    s = s.replace(anchor_s8, CARD + anchor_s8, 1)
    open(p, 'w').write(s)
    print(f'OK {slug}: overflow CSS + Section 7 coach card inserted')

# 3. isProfessionalIntent: true for tdee-macro + bmi (the only two false).
p = 'site/js/calculators-config.js'
s = open(p).read()
n_false = s.count('isProfessionalIntent: false')
assert n_false == 2, f'calculators-config.js: expected 2 isProfessionalIntent:false, found {n_false}'
# Anchor each to its entry slug so we only flip tdee + bmi.
for slug in ['tdee-macro-calculator', 'bmi-calculator']:
    i = s.find(f"ENTRIES['{slug}']")
    assert i >= 0, f'{slug} entry not found'
    j = s.find('isProfessionalIntent: false', i)
    assert j >= 0 and j - i < 600, f'{slug}: isProfessionalIntent:false not in entry'
    s = s[:j] + 'isProfessionalIntent: true' + s[j + len('isProfessionalIntent: false'):]
print('OK calculators-config.js: isProfessionalIntent true for tdee-macro + bmi')
assert s.count('isProfessionalIntent: false') == 0
assert s.count('isProfessionalIntent: true') == 15, f"expected 15 true, found {s.count('isProfessionalIntent: true')}"
open(p, 'w').write(s)
print('1.4 + D5 done.')
