"""P2 edit for the VA disability audit (item 14).
Extend from 4 to 6 condition slots (rating5/limb5 + rating6/limb6).
Items 13/15 are verification (after deploy); 16 is Jacob's task.
"""
p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'va-disability-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'VA_RATES' in block and 'rating4' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- rating5/limb5 + rating6/limb6 fields, after limb4 ---
rep("""   {'id': 'limb4', 'label': 'Disability 4 — arm or leg', 'type': 'select', 'value': 'none', 'options': [['none', 'Not an arm or leg'], ['left-arm', 'Left arm'], ['right-arm', 'Right arm'], ['left-leg', 'Left leg'], ['right-leg', 'Right leg']]},
   {'id': 'spouse',""",
    """   {'id': 'limb4', 'label': 'Disability 4 — arm or leg', 'type': 'select', 'value': 'none', 'options': [['none', 'Not an arm or leg'], ['left-arm', 'Left arm'], ['right-arm', 'Right arm'], ['left-leg', 'Left leg'], ['right-leg', 'Right leg']]},
   {'id': 'rating5', 'label': 'Disability 5 rating', 'type': 'select', 'value': '0', 'options': [['0', 'No rating (0%)'], ['10', '10%'], ['20', '20%'], ['30', '30%'], ['40', '40%'], ['50', '50%'], ['60', '60%'], ['70', '70%'], ['80', '80%'], ['90', '90%'], ['100', '100%']]},
   {'id': 'limb5', 'label': 'Disability 5 — arm or leg', 'type': 'select', 'value': 'none', 'options': [['none', 'Not an arm or leg'], ['left-arm', 'Left arm'], ['right-arm', 'Right arm'], ['left-leg', 'Left leg'], ['right-leg', 'Right leg']]},
   {'id': 'rating6', 'label': 'Disability 6 rating', 'type': 'select', 'value': '0', 'options': [['0', 'No rating (0%)'], ['10', '10%'], ['20', '20%'], ['30', '30%'], ['40', '40%'], ['50', '50%'], ['60', '60%'], ['70', '70%'], ['80', '80%'], ['90', '90%'], ['100', '100%']]},
   {'id': 'limb6', 'label': 'Disability 6 — arm or leg', 'type': 'select', 'value': 'none', 'options': [['none', 'Not an arm or leg'], ['left-arm', 'Left arm'], ['right-arm', 'Right arm'], ['left-leg', 'Left leg'], ['right-leg', 'Right leg']]},
   {'id': 'spouse',""")

# --- js loop 4 -> 6 ---
rep("  for (var n = 1; n <= 4; n++){", "  for (var n = 1; n <= 6; n++){")

# --- hash restore allowed map: add rating5/limb5/rating6/limb6 ---
rep("""    rating4: ['0','10','20','30','40','50','60','70','80','90','100'],
    limb1: ['none','left-arm','right-arm','left-leg','right-leg'],""",
    """    rating4: ['0','10','20','30','40','50','60','70','80','90','100'],
    rating5: ['0','10','20','30','40','50','60','70','80','90','100'],
    rating6: ['0','10','20','30','40','50','60','70','80','90','100'],
    limb1: ['none','left-arm','right-arm','left-leg','right-leg'],""")
rep("""    limb4: ['none','left-arm','right-arm','left-leg','right-leg'],
    spouse: ['no','yes'], spouseAA: ['no','yes'],""",
    """    limb4: ['none','left-arm','right-arm','left-leg','right-leg'],
    limb5: ['none','left-arm','right-arm','left-leg','right-leg'],
    limb6: ['none','left-arm','right-arm','left-leg','right-leg'],
    spouse: ['no','yes'], spouseAA: ['no','yes'],""")

# --- share hash: add rating5/limb5/rating6/limb6 ---
rep(" + '&rating4=' + inp.rating4 + '&limb4=' + inp.limb4 + '&spouse='",
    " + '&rating4=' + inp.rating4 + '&limb4=' + inp.limb4 + '&rating5=' + inp.rating5 + '&limb5=' + inp.limb5 + '&rating6=' + inp.rating6 + '&limb6=' + inp.limb6 + '&spouse='")

# --- 2 new test cases (5 and 6 ratings), after the schoolchildren case ---
rep("""   {'inp': {'rating1': '50', 'schoolchildren': '2'},
    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,484.90'], ['Dependent addition', '$352.00'], ['Annual compensation (tax-free)', '$17,818.80'], ['Monthly compensation, veteran alone', '$1,132.90'], ['Next threshold', '5 points away from 60% ($1,435.02/mo)']]},
 ],""",
    """   {'inp': {'rating1': '50', 'schoolchildren': '2'},
    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,484.90'], ['Dependent addition', '$352.00'], ['Annual compensation (tax-free)', '$17,818.80'], ['Monthly compensation, veteran alone', '$1,132.90'], ['Next threshold', '5 points away from 60% ($1,435.02/mo)']]},
   {'inp': {'rating1': '50', 'rating2': '40', 'rating3': '30', 'rating4': '20', 'rating5': '10'},
    'expect': [['Combined disability rating', '90%'], ['Monthly compensation (tax-free)', '$2,362.30'], ['Annual compensation (tax-free)', '$28,347.60'], ['Next threshold', '10 points away from 100% ($3,938.58/mo)']]},
   {'inp': {'rating1': '60', 'rating2': '30', 'rating3': '20', 'rating4': '10', 'rating5': '10', 'limb5': 'left-leg', 'rating6': '10', 'limb6': 'right-leg'},
    'expect': [['Combined disability rating', '80%'], ['Monthly compensation (tax-free)', '$2,102.15'], ['Annual compensation (tax-free)', '$25,225.80'], ['Next threshold', '1 point away from 90% ($2,362.30/mo)']]},
 ],""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P2 build_catalog.py edits written')

# --- intro: four -> six rated conditions ---
kf = 'keyword-data/phase2-batch1.json'
kd = json.load(open(kf))
va = kd['va-disability-calculator']
assert 'four rated conditions' in va['intro']
va['intro'] = va['intro'].replace('Enter up to four rated conditions', 'Enter up to six rated conditions')
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('intro updated (six conditions)')

# --- ALLOW_FIELD_WRITE entries for rating5/limb5/rating6/limb6 ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('va-disability-calculator.html', 'rating4'), ('va-disability-calculator.html', 'limb4')"
assert gsrc.count(anchor) == 1
gsrc = gsrc.replace(anchor, anchor + ",\n                     ('va-disability-calculator.html', 'rating5'), ('va-disability-calculator.html', 'limb5'),\n                     ('va-disability-calculator.html', 'rating6'), ('va-disability-calculator.html', 'limb6')")
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')
