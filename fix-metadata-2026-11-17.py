#!/usr/bin/env python3
"""Fix stale FigureQuick metadata/counts (2026-11-17).

Replaces old calculator counts (57+, 131+, 160+) and the stale homepage
meta/OG description with current values (213 calculators, 14 categories).
Validates every expected count BEFORE writing anything.
"""
import re
import sys

SITE = '/home/hatch/workspace/feepilot-calcvault/site'

OLD_HOME_DESC = ("Free online calculators for ecommerce fees, small business, real estate, "
                  "taxes, retirement, investing, freelance income, and construction costs.")
NEW_HOME_DESC = ("213 free online calculators for finance, fitness, math and more \u2014 "
                 "mortgage, loans, taxes, retirement, BMI, ecommerce fees and hundreds "
                 "more. Free, no sign-up.")

OLD_ABOUT_DESC = ("Learn how FigureQuick verifies its 131+ financial, e-commerce, tax, "
                  "real estate, and construction formulas, plus our ADA/WCAG 2.1 AA "
                  "Accessibility Statement.")
NEW_ABOUT_DESC = ("Learn how FigureQuick verifies its 213 financial, fitness, math, tax, "
                  "real estate, and construction formulas, plus our ADA/WCAG 2.1 AA "
                  "Accessibility Statement.")

# (path, old, new, expected_count)
JOBS = [
    (f'{SITE}/index.html',
     '<title>FigureQuick \u2014 Free Online Calculators</title>',
     '<title>FigureQuick \u2014 213 Free Online Calculators</title>', 1),
    (f'{SITE}/index.html', OLD_HOME_DESC, NEW_HOME_DESC, 5),
    (f'{SITE}/index.html',
     'content="FigureQuick \u2014 Free Online Calculators"',
     'content="FigureQuick \u2014 213 Free Online Calculators"', 2),
    (f'{SITE}/config.js',
     'tagline:"160+ Precision Financial, E-Commerce & Business Calculators"',
     'tagline:"213 Free Online Calculators for Finance, Fitness, Math & More"', 1),
    (f'{SITE}/llms.txt',
     '# FigureQuick \u2014 131+ Enterprise Calculators Across 11 Niches',
     '# FigureQuick \u2014 213 Free Calculators', 1),
    (f'{SITE}/about.html', OLD_ABOUT_DESC, NEW_ABOUT_DESC, 5),
    (f'{SITE}/404.html',
     'Use the instant search bar below to filter all 57+ core calculators across all 57+ calculators immediately.',
     'Use the instant search bar below to filter all 213 calculators immediately.', 1),
    (f'{SITE}/marketplace-fee-comparison-chart.html',
     'All 57 Enterprise Calculators', 'All 213 Calculators', 1),
    (f'{SITE}/marketplace-fee-comparison-chart.html',
     'Search all 57 calculators', 'Search all 213 calculators', 1),
    (f'{SITE}/marketplace-fee-comparison-chart.html',
     'All Calculators (57)', 'All Calculators (213)', 1),
    (f'{SITE}/marketplace-fee-comparison-chart.html',
     'across all 57+ calculators.', 'across all 213 calculators.', 1),
    (f'{SITE}/app.js',
     'across all 57+ calculators.', 'across all 213 calculators.', 1),
    (f'{SITE}/guide.js',
     'all 57+ calculators are free to use',
     'all 213 calculators are free to use', 1),
    (f'{SITE}/guide.js',
     'browse all 57+ calculators by category',
     'browse all 213 calculators by category', 1),
]

# Validate all counts first (read with utf-8-sig so the llms.txt BOM is handled).
contents = {}
for path, old, new, expected in JOBS:
    if path not in contents:
        with open(path, encoding='utf-8-sig') as f:
            contents[path] = f.read()
    n = contents[path].count(old)
    if n != expected:
        sys.exit(f'ABORT: {path}: expected {expected}x {old[:60]!r}, found {n}x')

# Apply.
for path, old, new, expected in JOBS:
    contents[path] = contents[path].replace(old, new)
    print(f'{path}: {expected}x {old[:50]!r} -> {new[:50]!r}')

# Nav category counts in app.js (old 11-niche list -> current section counts
# from all-calculators.html).
NAV_NEW = [15, 14, 6, 21, 9, 11, 8, 11, 13, 26, 13]  # RE, SB, Ins, Ecom, Freel, Constr, Tax, Ret, Inv, Health, Auto
app = contents[f'{SITE}/app.js']
start = app.index('var i=[{name:"Real Estate"')
end = app.index('}],', start)
nav = app[start:end]
counts = re.findall(r'count:\d+', nav)
assert len(counts) == 11, f'nav counts found: {len(counts)}'
for old_c, new_c in zip(counts, NAV_NEW):
    nav = nav.replace(old_c, f'count:{new_c}', 1)
contents[f'{SITE}/app.js'] = app[:start] + nav + app[end:]
print(f"{SITE}/app.js: nav counts {counts} -> {NAV_NEW}")

for path, text in contents.items():
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
print('ALL EDITS APPLIED')
