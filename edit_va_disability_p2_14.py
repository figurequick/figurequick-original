#!/usr/bin/env python3
"""P2-14: add the VA Disability Calculator page (NEW).
- Splice the spec (va_disability_spec.txt) into build_catalog.py after the
  BAH spec (before the derivative-calculator spec).
- CATS: Financial calcs, right after bah-calculator.
- NEXT_STEPS: bah + va-mortgage gain va-disability; new va-disability entry.
- SLUG_TO_CATKEY: va-disability-calculator -> 'tax' (matches BAH).
- Sitemap count assertions: 394 -> 395 (two places).
- pillar-sources.json: VA.gov + eCFR methodology override.
- keyword-data/phase2-batch1.json: va-disability-calculator entry.
"""
import json

ROOT = '/home/hatch/workspace/feepilot-calcvault/'
P = ROOT + 'build_catalog.py'
src = open(P).read()

def rep_once(old, new, label):
    global src
    n = src.count(old)
    assert n == 1, f'{label}: anchor found {n}x'
    src = src.replace(old, new, 1)

# 1. Spec splice after the BAH spec (anchor: BAH spec close + derivative append).
spec = open(ROOT + 'va_disability_spec.txt').read()
assert spec.startswith('SPECS.append({') and spec.rstrip().endswith('})')
anchor = """           'expect': [['Monthly BAH', 'That ZIP code is not in the DTMO 2026 file — check the ZIP and try again.']]}],
})

SPECS.append({
 'slug': 'derivative-calculator',"""
rep_once(anchor,
         """           'expect': [['Monthly BAH', 'That ZIP code is not in the DTMO 2026 file — check the ZIP and try again.']]}],
})

""" + spec + """
SPECS.append({
 'slug': 'derivative-calculator',""",
         'spec splice')

# 2. CATS Financial calcs, right after the bah entry.
rep_once(
    """     {'slug': 'bah-calculator', 'title': 'BAH Calculator 2026',
      'blurb': 'Look up your 2026 BAH rate by ZIP code, pay grade, and dependents.'},""",
    """     {'slug': 'bah-calculator', 'title': 'BAH Calculator 2026',
      'blurb': 'Look up your 2026 BAH rate by ZIP code, pay grade, and dependents.'},
     {'slug': 'va-disability-calculator', 'title': 'VA Disability Calculator',
      'blurb': 'Combine VA disability ratings the official way and see your 2026 monthly pay.'},""",
    'CATS Financial entry')

# 3. NEXT_STEPS: bah + va-mortgage gain va-disability; new entry.
rep_once(
    "    'bah-calculator': ['salary-calculator', 'take-home-pay-calculator', 'income-tax-calculator', 'va-mortgage-calculator']",
    "    'bah-calculator': ['salary-calculator', 'take-home-pay-calculator', 'income-tax-calculator', 'va-mortgage-calculator', 'va-disability-calculator']",
    'NEXT_STEPS bah')
rep_once(
    "    'va-mortgage-calculator': ['bah-calculator', 'mortgage-payment-calculator', 'house-affordability-calculator', 'down-payment-calculator']",
    "    'va-mortgage-calculator': ['bah-calculator', 'mortgage-payment-calculator', 'house-affordability-calculator', 'down-payment-calculator', 'va-disability-calculator']",
    'NEXT_STEPS va-mortgage')
# new entry right after the va-mortgage line
rep_once(
    "    'va-mortgage-calculator': ['bah-calculator', 'mortgage-payment-calculator', 'house-affordability-calculator', 'down-payment-calculator', 'va-disability-calculator'],",
    "    'va-mortgage-calculator': ['bah-calculator', 'mortgage-payment-calculator', 'house-affordability-calculator', 'down-payment-calculator', 'va-disability-calculator'],\n    'va-disability-calculator': ['bah-calculator', 'va-mortgage-calculator', 'salary-calculator', 'take-home-pay-calculator'],",
    'NEXT_STEPS va-disability entry')

# 4. SLUG_TO_CATKEY.
rep_once(
    " 'bah-calculator': 'tax',",
    " 'bah-calculator': 'tax',\n 'va-disability-calculator': 'tax',",
    'SLUG_TO_CATKEY')

# 5. Sitemap count assertions 394 -> 395 (exactly two).
assert src.count('assert after == 394') == 1
assert src.count("assert sm.count('<url>') == 394") == 1
src = src.replace('assert after == 394', 'assert after == 395', 1)
src = src.replace("assert sm.count('<url>') == 394", "assert sm.count('<url>') == 395", 1)

open(P, 'w').write(src)
print('build_catalog.py edits OK')

# 6. pillar-sources.json override.
pj = ROOT + 'pillar-sources.json'
d = json.load(open(pj))
assert 'va-disability-calculator' not in d['overrides']
d['overrides']['va-disability-calculator'] = (
    "Rates: VA.gov disability compensation rates, effective December 1, 2025 "
    "(2.8% cost-of-living increase). Combined ratings: 38 CFR 4.25; bilateral "
    "factor: 38 CFR 4.26. Maintained by Jacob Levy."
)
json.dump(d, open(pj, 'w'), indent=2, ensure_ascii=False)
print('pillar-sources.json OK')

# 7. keyword-data entry (phase2-batch1.json, with va-mortgage).
kj = ROOT + 'keyword-data/phase2-batch1.json'
kd = json.load(open(kj))
assert 'va-disability-calculator' not in kd
kd['va-disability-calculator'] = {
    'faq': [
        {'q': 'How does the VA combine multiple disability ratings?',
         'a': 'The VA does not add ratings. Under 38 CFR 4.25 it sorts them highest to lowest and combines them two at a time: each new rating applies only to the efficiency left after the earlier ones. A 50% and a 30% combine to 65%, which rounds to 70%. Every step rounds to a whole percent; only the final value rounds to the nearest 10%.'},
        {'q': 'What is the bilateral factor?',
         'a': 'Under 38 CFR 4.26, if you have rated disabilities on both arms, both legs, or paired muscles, the VA combines those ratings first and adds 10% of the combined value before combining with your other ratings. Two 10% knee ratings combine to 19%, plus 10% (1.9%) gives 21%.'},
        {'q': 'How much does the VA pay at 70% disability in 2026?',
         'a': '$1,808.45 a month for a veteran with no dependents — $21,701.40 a year, tax-free. The rate rises with a spouse, children, or dependent parents.'},
        {'q': 'Is VA disability compensation taxable?',
         'a': 'No. VA disability compensation is tax-free at the federal level and in most states.'},
        {'q': 'Do VA disability rates go up with dependents?',
         'a': 'At 10% and 20%, no — the rate is the same with or without dependents. At 30% and above, the rate rises with a spouse, children, or dependent parents; the full tables are on VA.gov.'},
        {'q': 'When do the 2026 VA disability rates take effect?',
         'a': 'December 1, 2025, through November 30, 2026. They reflect the 2.8% cost-of-living adjustment. New rates take effect each December 1.'},
    ],
    'intro': 'Use this free VA disability calculator to combine your ratings the way the VA does — highest first, each new rating applied to the efficiency that is left — and see your 2026 monthly compensation. Enter up to four rated conditions; if any affect both arms or both legs, mark the side and the calculator adds the bilateral factor.',
    'meta': 'Free VA disability calculator: combine your ratings the official way (38 CFR 4.25 + bilateral factor) and see your 2026 monthly pay, tax-free. No sign-up.',
    'primary': 'va disability calculator',
    'variants': ['va disability rating calculator', 'va combined rating calculator', 'va disability pay calculator', 'va compensation calculator'],
}
json.dump(kd, open(kj, 'w'), indent=2, ensure_ascii=False)
print('keyword-data OK')
print('P2-14 edits done')
