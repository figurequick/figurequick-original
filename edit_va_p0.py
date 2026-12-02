"""P0 edit for the VA disability audit (items 1-6).
1. Dependents in the tool (spouse / children under 18 / spouse A&A) — verified VA.gov tables only.
2. H1 -> 'VA Disability Calculator 2026'.
3. 4.26(d) favorable exception — compute both paths, take the higher final rating.
4. Next-threshold line (points away = (final+5) - raw).
5. Guide rewrite (dependents H2, 4.26(d), 2027, SMC-K, pay-chart H2, 0x variants, 2025 comparison).
6. New test cases (7) + Next threshold row added to the 8 existing expects.
"""
p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'va-disability-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'va-disability-calculator' in block and 'VA_RATES' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- (2) H1 ---
rep(" 'title': 'VA Disability Calculator',", " 'title': 'VA Disability Calculator 2026',")

# --- (1) dependent fields, after limb4 ---
rep("""   {'id': 'limb4', 'label': 'Disability 4 — arm or leg', 'type': 'select', 'value': 'none', 'options': [['none', 'Not an arm or leg'], ['left-arm', 'Left arm'], ['right-arm', 'Right arm'], ['left-leg', 'Left leg'], ['right-leg', 'Right leg']]},
 ],""",
    """   {'id': 'limb4', 'label': 'Disability 4 — arm or leg', 'type': 'select', 'value': 'none', 'options': [['none', 'Not an arm or leg'], ['left-arm', 'Left arm'], ['right-arm', 'Right arm'], ['left-leg', 'Left leg'], ['right-leg', 'Right leg']]},
   {'id': 'spouse', 'label': 'Spouse', 'type': 'select', 'value': 'no', 'options': [['no', 'No spouse'], ['yes', 'Spouse']]},
   {'id': 'children', 'label': 'Children under 18', 'type': 'select', 'value': '0', 'options': [['0', 'No children under 18'], ['1', '1 child under 18'], ['2', '2 children under 18'], ['3', '3 children under 18'], ['4', '4 children under 18']]},
   {'id': 'spouseAA', 'label': 'Spouse needs aid and attendance (A&A)', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes — spouse needs aid and attendance']]},
 ],""")

# --- (1) dependent rate tables, after VA_RATES ---
rep("var VA_RATES = {10: 180.42, 20: 356.66, 30: 552.47, 40: 795.84, 50: 1132.90, 60: 1435.02, 70: 1808.45, 80: 2102.15, 90: 2362.30, 100: 3938.58};",
    "var VA_RATES = {10: 180.42, 20: 356.66, 30: 552.47, 40: 795.84, 50: 1132.90, 60: 1435.02, 70: 1808.45, 80: 2102.15, 90: 2362.30, 100: 3938.58};\n"
    "var VA_DEP_SPOUSE = {30: 617.47, 40: 882.84, 50: 1241.90, 60: 1566.02, 70: 1961.45, 80: 2277.15, 90: 2559.30, 100: 4158.17};\n"
    "var VA_DEP_SPOUSE_CHILD = {30: 666.47, 40: 947.84, 50: 1322.90, 60: 1663.02, 70: 2074.45, 80: 2406.15, 90: 2704.30, 100: 4318.99};\n"
    "var VA_DEP_CHILD = {30: 596.47, 40: 853.84, 50: 1205.90, 60: 1523.02, 70: 1910.45, 80: 2219.15, 90: 2494.30, 100: 4085.43};\n"
    "var VA_DEP_ADD_CHILD = {30: 32.00, 40: 43.00, 50: 54.00, 60: 65.00, 70: 76.00, 80: 87.00, 90: 98.00, 100: 109.11};\n"
    "var VA_DEP_SPOUSE_AA = {30: 61.00, 40: 81.00, 50: 101.00, 60: 121.00, 70: 141.00, 80: 161.00, 90: 181.00, 100: 201.41};")

# --- (3) 4.26(d): compute both paths, take the higher final rating ---
rep("""  var steps = [], combined = [];
  if (bil.length > 0){
    var bc = _vaCombineList(bil);
    var bVal = _vaRound(bc.value * 1.10);
    var bNames = bil.map(function(v){ return v + '%'; }).join(' + ');
    steps.push(['Bilateral factor (38 CFR 4.26): ' + bNames + ' combine to ' + bc.value + '%, add 10% (' + (bc.value * 0.10).toFixed(1) + '%)', bVal + '%']);
    combined.push(bVal);
    rest.forEach(function(v){ combined.push(v); });
  } else {
    conds.forEach(function(c){ combined.push(c.r); });
  }
  var res = _vaCombineList(combined);
  res.steps.forEach(function(s){ steps.push(s); });
  var raw = res.value;
  var final = Math.min(100, Math.round(raw / 10) * 10);
  steps.push(['Round ' + raw + '% to the nearest 10% (5 rounds up)', final + '%']);""",
    """  var steps = [], combined = [];
  if (bil.length > 0){
    var bc = _vaCombineList(bil);
    var bVal = _vaRound(bc.value * 1.10);
    var bNames = bil.map(function(v){ return v + '%'; }).join(' + ');
    var withList = [bVal].concat(rest);
    var withRes = _vaCombineList(withList);
    var withFinal = Math.min(100, Math.round(withRes.value / 10) * 10);
    var noList = conds.map(function(c){ return c.r; });
    var noRes = _vaCombineList(noList);
    var noFinal = Math.min(100, Math.round(noRes.value / 10) * 10);
    if (noFinal > withFinal) {
      steps.push(['Bilateral factor (38 CFR 4.26): ' + bNames + ' combine to ' + bc.value + '%, add 10% (' + (bc.value * 0.10).toFixed(1) + '%) = ' + bVal + '% \\u2014 but that gives ' + withFinal + '%', 'Not applied: combining separately is more favorable (38 CFR 4.26(d))']);
      conds.forEach(function(c){ combined.push(c.r); });
    } else {
      steps.push(['Bilateral factor (38 CFR 4.26): ' + bNames + ' combine to ' + bc.value + '%, add 10% (' + (bc.value * 0.10).toFixed(1) + '%)', bVal + '%']);
      combined.push(bVal);
      rest.forEach(function(v){ combined.push(v); });
    }
  } else {
    conds.forEach(function(c){ combined.push(c.r); });
  }
  var res = _vaCombineList(combined);
  res.steps.forEach(function(s){ steps.push(s); });
  var raw = res.value;
  var final = Math.min(100, Math.round(raw / 10) * 10);
  steps.push(['Round ' + raw + '% to the nearest 10% (5 rounds up)', final + '%']);""")

# --- (1)+(4) dependent pay + next threshold, in the rows block ---
rep("""  var monthly = VA_RATES[final] || 0;
  var rows = [];
  rows.push(['Combined disability rating', final + '%']);
  rows.push(['Monthly compensation (tax-free)', money(monthly)]);
  rows.push(['Annual compensation (tax-free)', money(monthly * 12)]);""",
    """  var monthly = VA_RATES[final] || 0;
  var hasSpouse = inp.spouse === 'yes';
  var nChild = parseInt(inp.children, 10) || 0;
  var hasAA = hasSpouse && inp.spouseAA === 'yes';
  var hasDeps = hasSpouse || nChild > 0;
  var depMonthly = monthly;
  if (final >= 30) {
    if (hasSpouse && nChild > 0) depMonthly = VA_DEP_SPOUSE_CHILD[final] + (nChild - 1) * VA_DEP_ADD_CHILD[final];
    else if (hasSpouse) depMonthly = VA_DEP_SPOUSE[final];
    else if (nChild > 0) depMonthly = VA_DEP_CHILD[final] + (nChild - 1) * VA_DEP_ADD_CHILD[final];
    if (hasAA) depMonthly += VA_DEP_SPOUSE_AA[final];
  }
  depMonthly = Math.round(depMonthly * 100) / 100;
  var rows = [];
  rows.push(['Combined disability rating', final + '%']);
  rows.push(['Monthly compensation (tax-free)', money(depMonthly)]);
  if (hasDeps) rows.push(['Dependent addition', money(depMonthly - monthly)]);
  rows.push(['Annual compensation (tax-free)', money(depMonthly * 12)]);
  if (hasDeps) rows.push(['Monthly compensation, veteran alone', money(monthly)]);
  if (final < 100) {
    var nextBand = final + 10;
    var ptsAway = (final + 5) - raw;
    rows.push(['Next threshold', ptsAway + (ptsAway === 1 ? ' point' : ' points') + ' away from ' + nextBand + '% (' + money(VA_RATES[nextBand]) + '/mo)']);
  } else {
    rows.push(['Next threshold', 'Maximum rating reached \\u2014 100% is the highest combined rating.']);
  }""")

# --- (5) guide rewrite: splice the whole 'how' by markers ---
hstart = block.index(" 'how': '''")
hend = block.index("</p>'''", hstart) + len("</p>'''")
new_how = """ 'how': '''<h2>How does the VA combine disability ratings?</h2>
<p>The VA does not add your ratings together. Under 38 CFR 4.25, the VA lines your disabilities up from the highest rating to the lowest and combines them two at a time: each new rating applies only to the efficiency that is left. A 50% rating and a 30% rating combine to 65%, not 80% — and 65% rounds to a 70% combined rating. Every step rounds to the nearest whole percent; only the final combined value rounds to the nearest 10%, and a value ending in 5 rounds up. Use this VA combined rating calculator to work it out: enter each condition highest first and the calculator shows every step.</p>
<h2>What is the bilateral factor?</h2>
<p>If you have disabilities on both arms, both legs, or paired muscles, 38 CFR 4.26 adds a bilateral factor: the VA combines the ratings on the paired limbs first, then adds 10% of that combined value before folding it in with your other ratings. Mark the arm or leg for each condition and this calculator applies the factor for you. There is one exception: under 38 CFR 4.26(d), if including a bilateral disability in the factor would lower your combined evaluation, the VA leaves it out of the factor and combines it separately — whichever result is more favorable. This calculator checks both ways and takes the higher rating.</p>
<h2>How much does the VA pay with dependents?</h2>
<p>At 10% and 20%, the rate is the same with or without dependents. At 30% and above, the rate rises with a spouse, children, or dependent parents. This VA disability calculator with dependents works it out: a veteran rated 70% gets $1,808.45 a month alone, $1,961.45 with a spouse, and $2,074.45 with a spouse and one child under 18. Each additional child under 18 adds more ($76.00 at 70%), and a spouse who needs aid and attendance adds $141.00 at 70%. Enter your spouse and children above and the calculator shows the dependent addition separately from the veteran-alone rate. Dependent parents and children aged 18 to 22 in school also raise the rate — the full tables are on the <a href='https://www.va.gov/disability/compensation-rates/veteran-rates/'>VA.gov compensation rates page</a>.</p>
<h2>2026 VA disability pay chart</h2>
<p>The table below is the official 2026 VA disability pay chart for a veteran with no dependents, effective December 1, 2025 (a 2.8% cost-of-living increase). VA disability compensation is tax-free. At 100%, the 2026 rate is $3,938.58 a month, up $107.28 from $3,831.30 in 2025. This VA disability pay calculator shows the veteran-alone rate and, when you enter dependents, the rate with your household included.</p>
<h2>What about 2027?</h2>
<p>The Social Security Administration announced a 3.6% cost-of-living adjustment for 2027 on October 14, 2026. The VA has not published official 2027 disability rates yet — this page publishes no 2027 estimates, only the official 2026 rates, which run through November 30, 2026. When the VA posts the 2027 tables, this VA compensation calculator will be updated to them.</p>
<h2>What is SMC-K?</h2>
<p>Special Monthly Compensation (SMC) is extra pay for more severe cases. SMC-K pays $139.87 a month for the loss of use of a creative organ or an anatomical loss, and higher SMC levels pay more. This calculator does not compute SMC — it covers the standard combined rating and monthly compensation only. If SMC applies to you, the amount is added on top of the rate shown here.</p>
<p>Worked example: a veteran rated 60% for a back condition, 20% for hearing loss, and 10% on each knee. The two 10% knee ratings are bilateral: they combine to 19%, and the bilateral factor adds 10% of 19 (1.9%), giving 21%. Then 60% and 21% combine to 68%, and 68% and 20% combine to 74%, which rounds to a 70% combined rating — $1,808.45 a month in 2026, tax-free. With a spouse, the same 70% rating pays $1,961.45 a month.</p>
<p>Your combined rating also sets your housing allowance. The <a href='/bah-calculator'>BAH Calculator</a> looks up your 2026 rate by duty-station ZIP code and pay grade, and the <a href='/va-mortgage-calculator'>VA Mortgage Calculator</a> works out the monthly payment on a VA home loan.</p>
<p>Sources: VA.gov disability compensation rates, effective December 1, 2025 (veteran alone and with dependents); 38 CFR 4.25 (combined ratings table); 38 CFR 4.26 (bilateral factor, including the 4.26(d) favorable exception, interim final rule April 2023); 38 U.S.C. 1114(k) (SMC-K).</p>'''"""
block = block[:hstart] + new_how + block[hend:]
assert 'va disability calculator with dependents' in block.lower()
assert '4.26(d)' in block
assert 'SMC-K' in block
assert 'What about 2027?' in block
assert 'va combined rating calculator' in block.lower()
assert 'va disability pay chart' in block.lower()

# --- (6) Next threshold row in the 8 existing expects ---
old_new = [
    ("{'inp': {'rating1': '50'},\n    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,132.90'], ['Annual compensation (tax-free)', '$13,594.80']]}",
     "{'inp': {'rating1': '50'},\n    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,132.90'], ['Annual compensation (tax-free)', '$13,594.80'], ['Next threshold', '5 points away from 60% ($1,435.02/mo)']]}"),
    ("{'inp': {'rating1': '50', 'rating2': '30'},\n    'expect': [['Combined disability rating', '70%'], ['Monthly compensation (tax-free)', '$1,808.45'], ['Annual compensation (tax-free)', '$21,701.40']]}",
     "{'inp': {'rating1': '50', 'rating2': '30'},\n    'expect': [['Combined disability rating', '70%'], ['Monthly compensation (tax-free)', '$1,808.45'], ['Annual compensation (tax-free)', '$21,701.40'], ['Next threshold', '10 points away from 80% ($2,102.15/mo)']]}"),
    ("{'inp': {'rating1': '60', 'rating2': '40', 'rating3': '20'},\n    'expect': [['Combined disability rating', '80%'], ['Monthly compensation (tax-free)', '$2,102.15'], ['Annual compensation (tax-free)', '$25,225.80']]}",
     "{'inp': {'rating1': '60', 'rating2': '40', 'rating3': '20'},\n    'expect': [['Combined disability rating', '80%'], ['Monthly compensation (tax-free)', '$2,102.15'], ['Annual compensation (tax-free)', '$25,225.80'], ['Next threshold', '4 points away from 90% ($2,362.30/mo)']]}"),
    ("{'inp': {'rating1': '20', 'limb1': 'left-leg', 'rating2': '20', 'limb2': 'right-leg'},\n    'expect': [['Combined disability rating', '40%'], ['Monthly compensation (tax-free)', '$795.84'], ['Annual compensation (tax-free)', '$9,550.08']]}",
     "{'inp': {'rating1': '20', 'limb1': 'left-leg', 'rating2': '20', 'limb2': 'right-leg'},\n    'expect': [['Combined disability rating', '40%'], ['Monthly compensation (tax-free)', '$795.84'], ['Annual compensation (tax-free)', '$9,550.08'], ['Next threshold', '5 points away from 50% ($1,132.90/mo)']]}"),
    ("{'inp': {'rating1': '60', 'rating2': '20', 'rating3': '10', 'limb3': 'left-leg', 'rating4': '10', 'limb4': 'right-leg'},\n    'expect': [['Combined disability rating', '70%'], ['Monthly compensation (tax-free)', '$1,808.45'], ['Annual compensation (tax-free)', '$21,701.40']]}",
     "{'inp': {'rating1': '60', 'rating2': '20', 'rating3': '10', 'limb3': 'left-leg', 'rating4': '10', 'limb4': 'right-leg'},\n    'expect': [['Combined disability rating', '70%'], ['Monthly compensation (tax-free)', '$1,808.45'], ['Annual compensation (tax-free)', '$21,701.40'], ['Next threshold', '1 point away from 80% ($2,102.15/mo)']]}"),
    ("{'inp': {'rating1': '100'},\n    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$3,938.58'], ['Annual compensation (tax-free)', '$47,262.96']]}",
     "{'inp': {'rating1': '100'},\n    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$3,938.58'], ['Annual compensation (tax-free)', '$47,262.96'], ['Next threshold', 'Maximum rating reached \\u2014 100% is the highest combined rating.']]}"),
    ("{'inp': {'rating1': '90', 'rating2': '30', 'rating3': '10', 'rating4': '10'},\n    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$3,938.58'], ['Annual compensation (tax-free)', '$47,262.96']]}",
     "{'inp': {'rating1': '90', 'rating2': '30', 'rating3': '10', 'rating4': '10'},\n    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$3,938.58'], ['Annual compensation (tax-free)', '$47,262.96'], ['Next threshold', 'Maximum rating reached \\u2014 100% is the highest combined rating.']]}"),
    ("{'inp': {'rating1': '30', 'rating2': '20', 'rating3': '10'},\n    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,132.90'], ['Annual compensation (tax-free)', '$13,594.80']]}",
     "{'inp': {'rating1': '30', 'rating2': '20', 'rating3': '10'},\n    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,132.90'], ['Annual compensation (tax-free)', '$13,594.80'], ['Next threshold', '5 points away from 60% ($1,435.02/mo)']]}"),
]
for old, new in old_new:
    rep(old, new)

# --- (6) 7 new test cases, after the last existing case ---
rep("""   {'inp': {'rating1': '30', 'rating2': '20', 'rating3': '10'},
    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,132.90'], ['Annual compensation (tax-free)', '$13,594.80'], ['Next threshold', '5 points away from 60% ($1,435.02/mo)']]},
 ],""",
    """   {'inp': {'rating1': '30', 'rating2': '20', 'rating3': '10'},
    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,132.90'], ['Annual compensation (tax-free)', '$13,594.80'], ['Next threshold', '5 points away from 60% ($1,435.02/mo)']]},
   {'inp': {'rating1': '70', 'spouse': 'yes'},
    'expect': [['Combined disability rating', '70%'], ['Monthly compensation (tax-free)', '$1,961.45'], ['Dependent addition', '$153.00'], ['Annual compensation (tax-free)', '$23,537.40'], ['Monthly compensation, veteran alone', '$1,808.45'], ['Next threshold', '5 points away from 80% ($2,102.15/mo)']]},
   {'inp': {'rating1': '100', 'spouse': 'yes', 'children': '1'},
    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$4,318.99'], ['Dependent addition', '$380.41'], ['Annual compensation (tax-free)', '$51,827.88'], ['Monthly compensation, veteran alone', '$3,938.58'], ['Next threshold', 'Maximum rating reached \\u2014 100% is the highest combined rating.']]},
   {'inp': {'rating1': '50', 'spouse': 'yes', 'children': '2'},
    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,376.90'], ['Dependent addition', '$244.00'], ['Annual compensation (tax-free)', '$16,522.80'], ['Monthly compensation, veteran alone', '$1,132.90'], ['Next threshold', '5 points away from 60% ($1,435.02/mo)']]},
   {'inp': {'rating1': '30', 'spouse': 'yes'},
    'expect': [['Combined disability rating', '30%'], ['Monthly compensation (tax-free)', '$617.47'], ['Dependent addition', '$65.00'], ['Annual compensation (tax-free)', '$7,409.64'], ['Monthly compensation, veteran alone', '$552.47'], ['Next threshold', '5 points away from 40% ($795.84/mo)']]},
   {'inp': {'rating1': '10', 'spouse': 'yes'},
    'expect': [['Combined disability rating', '10%'], ['Monthly compensation (tax-free)', '$180.42'], ['Dependent addition', '$0.00'], ['Annual compensation (tax-free)', '$2,165.04'], ['Monthly compensation, veteran alone', '$180.42'], ['Next threshold', '5 points away from 20% ($356.66/mo)']]},
   {'inp': {'rating1': '70', 'spouse': 'yes', 'spouseAA': 'yes'},
    'expect': [['Combined disability rating', '70%'], ['Monthly compensation (tax-free)', '$2,102.45'], ['Dependent addition', '$294.00'], ['Annual compensation (tax-free)', '$25,229.40'], ['Monthly compensation, veteran alone', '$1,808.45'], ['Next threshold', '5 points away from 80% ($2,102.15/mo)']]},
   {'inp': {'rating1': '90', 'rating2': '30', 'rating3': '10', 'limb3': 'left-leg', 'rating4': '10', 'limb4': 'right-leg'},
    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$3,938.58'], ['Annual compensation (tax-free)', '$47,262.96'], ['Next threshold', 'Maximum rating reached \\u2014 100% is the highest combined rating.']]},
 ],""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P0 edits written')
