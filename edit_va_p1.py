"""P1 edit for the VA disability audit (items 7-12).
7. Shareable result link (hash + copy button + hash restore; ALLOW_FIELD_WRITE).
8. Dependent tables for parents + schoolchildren (full VA.gov values, verified live Nov 22).
9. Common-combinations table in the guide (tap-a-row loads it).
10. FAQ expansion 6 -> 9 + 70% answer updated with the spouse figure.
11. Methodology override update (dependents + 4.26(d)).
12. Dependent-rate explainer table in the guide.
Plus 5 new test cases (parents / schoolchildren).
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'va-disability-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert 'VA_RATES' in block and 'VA_DEP_SPOUSE' in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:80], block.count(old))
    block = block.replace(old, new)

# --- (8) new dependent fields, after spouseAA ---
rep("""   {'id': 'spouseAA', 'label': 'Spouse needs aid and attendance (A&A)', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes — spouse needs aid and attendance']]},
 ],""",
    """   {'id': 'spouseAA', 'label': 'Spouse needs aid and attendance (A&A)', 'type': 'select', 'value': 'no', 'options': [['no', 'No'], ['yes', 'Yes — spouse needs aid and attendance']]},
   {'id': 'parents', 'label': 'Dependent parents', 'type': 'select', 'value': '0', 'options': [['0', 'No dependent parents'], ['1', '1 dependent parent'], ['2', '2 dependent parents']]},
   {'id': 'schoolchildren', 'label': 'Children 18-22 in school', 'type': 'select', 'value': '0', 'options': [['0', 'No children 18-22 in school'], ['1', '1 child 18-22 in school'], ['2', '2 children 18-22 in school']]},
 ],""")

# --- (8) parent + schoolchild tables, after VA_DEP_SPOUSE_AA ---
rep("var VA_DEP_SPOUSE_AA = {30: 61.00, 40: 81.00, 50: 101.00, 60: 121.00, 70: 141.00, 80: 161.00, 90: 181.00, 100: 201.41};",
    "var VA_DEP_SPOUSE_AA = {30: 61.00, 40: 81.00, 50: 101.00, 60: 121.00, 70: 141.00, 80: 161.00, 90: 181.00, 100: 201.41};\n"
    "var VA_DEP_SPOUSE_1PARENT = {30: 669.47, 40: 952.84, 50: 1329.90, 60: 1671.02, 70: 2084.45, 80: 2417.15, 90: 2717.30, 100: 4334.41};\n"
    "var VA_DEP_SPOUSE_2PARENTS = {30: 721.47, 40: 1022.84, 50: 1417.90, 60: 1776.02, 70: 2207.45, 80: 2557.15, 90: 2875.30, 100: 4510.65};\n"
    "var VA_DEP_1PARENT = {30: 604.47, 40: 865.84, 50: 1220.90, 60: 1540.02, 70: 1931.45, 80: 2242.15, 90: 2520.30, 100: 4114.82};\n"
    "var VA_DEP_2PARENTS = {30: 656.47, 40: 935.84, 50: 1308.90, 60: 1645.02, 70: 2054.45, 80: 2382.15, 90: 2678.30, 100: 4291.06};\n"
    "var VA_DEP_CHILD_SPOUSE_1PARENT = {30: 718.47, 40: 1017.84, 50: 1410.90, 60: 1768.02, 70: 2197.45, 80: 2546.15, 90: 2862.30, 100: 4495.23};\n"
    "var VA_DEP_CHILD_SPOUSE_2PARENTS = {30: 770.47, 40: 1087.84, 50: 1498.90, 60: 1873.02, 70: 2320.45, 80: 2686.15, 90: 3020.30, 100: 4671.47};\n"
    "var VA_DEP_CHILD_1PARENT = {30: 648.47, 40: 923.84, 50: 1293.90, 60: 1628.02, 70: 2033.45, 80: 2359.15, 90: 2652.30, 100: 4261.67};\n"
    "var VA_DEP_CHILD_2PARENTS = {30: 700.47, 40: 993.84, 50: 1381.90, 60: 1733.02, 70: 2156.45, 80: 2499.15, 90: 2810.30, 100: 4437.91};\n"
    "var VA_DEP_SCHOOLCHILD = {30: 105.00, 40: 140.00, 50: 176.00, 60: 211.00, 70: 246.00, 80: 281.00, 90: 317.00, 100: 352.45};")

# --- (8) full dependent-pay lookup, replacing the P0 block ---
rep("""  var hasSpouse = inp.spouse === 'yes';
  var nChild = parseInt(inp.children, 10) || 0;
  var hasAA = hasSpouse && inp.spouseAA === 'yes';
  var hasDeps = hasSpouse || nChild > 0;
  var depMonthly = monthly;
  if (final >= 30) {
    if (hasSpouse && nChild > 0) depMonthly = VA_DEP_SPOUSE_CHILD[final] + (nChild - 1) * VA_DEP_ADD_CHILD[final];
    else if (hasSpouse) depMonthly = VA_DEP_SPOUSE[final];
    else if (nChild > 0) depMonthly = VA_DEP_CHILD[final] + (nChild - 1) * VA_DEP_ADD_CHILD[final];
    if (hasAA) depMonthly += VA_DEP_SPOUSE_AA[final];
  }""",
    """  var hasSpouse = inp.spouse === 'yes';
  var nChild = parseInt(inp.children, 10) || 0;
  var nParents = parseInt(inp.parents, 10) || 0;
  var nSchool = parseInt(inp.schoolchildren, 10) || 0;
  var hasAA = hasSpouse && inp.spouseAA === 'yes';
  var hasDeps = hasSpouse || nChild > 0 || nParents > 0 || nSchool > 0;
  var depMonthly = monthly;
  if (final >= 30) {
    var base = monthly;
    if (nChild > 0) {
      if (hasSpouse && nParents === 1) base = VA_DEP_CHILD_SPOUSE_1PARENT[final];
      else if (hasSpouse && nParents === 2) base = VA_DEP_CHILD_SPOUSE_2PARENTS[final];
      else if (hasSpouse) base = VA_DEP_SPOUSE_CHILD[final];
      else if (nParents === 1) base = VA_DEP_CHILD_1PARENT[final];
      else if (nParents === 2) base = VA_DEP_CHILD_2PARENTS[final];
      else base = VA_DEP_CHILD[final];
      base += (nChild - 1) * VA_DEP_ADD_CHILD[final];
    } else {
      if (hasSpouse && nParents === 1) base = VA_DEP_SPOUSE_1PARENT[final];
      else if (hasSpouse && nParents === 2) base = VA_DEP_SPOUSE_2PARENTS[final];
      else if (hasSpouse) base = VA_DEP_SPOUSE[final];
      else if (nParents === 1) base = VA_DEP_1PARENT[final];
      else if (nParents === 2) base = VA_DEP_2PARENTS[final];
    }
    base += nSchool * VA_DEP_SCHOOLCHILD[final];
    if (hasAA) base += VA_DEP_SPOUSE_AA[final];
    depMonthly = base;
  }""")

# --- (7) _vaHideExtras + _vaApplyHash, before calc() ---
rep("function calc(inp){",
    """function _vaHideExtras(){
  if (typeof document === 'undefined') return;
  var sb = document.getElementById('vaShareBtn'); if (sb) sb.style.display = 'none';
}
function _vaApplyHash(){
  if (typeof document === 'undefined') return;
  var h = window.location.hash;
  if (!h || h.length < 2) return;
  var p = {};
  try { var ps = new URLSearchParams(h.slice(1)); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  var allowed = {
    rating1: ['0','10','20','30','40','50','60','70','80','90','100'],
    rating2: ['0','10','20','30','40','50','60','70','80','90','100'],
    rating3: ['0','10','20','30','40','50','60','70','80','90','100'],
    rating4: ['0','10','20','30','40','50','60','70','80','90','100'],
    limb1: ['none','left-arm','right-arm','left-leg','right-leg'],
    limb2: ['none','left-arm','right-arm','left-leg','right-leg'],
    limb3: ['none','left-arm','right-arm','left-leg','right-leg'],
    limb4: ['none','left-arm','right-arm','left-leg','right-leg'],
    spouse: ['no','yes'], spouseAA: ['no','yes'],
    children: ['0','1','2','3','4'], parents: ['0','1','2'], schoolchildren: ['0','1','2']};
  for (var f in allowed) {
    var v = p[f];
    if (v === undefined) continue;
    if (allowed[f].indexOf(v) === -1) continue;
    var el = document.getElementById(f);
    if (el) el.value = v;
  }
}
function calc(inp){""")

# --- (7) hide extras on the empty-input early return ---
rep("  if (conds.length === 0) return [['Combined disability rating', 'Enter at least one disability rating above.']];",
    "  if (conds.length === 0) { _vaHideExtras(); return [['Combined disability rating', 'Enter at least one disability rating above.']]; }")

# --- (7) replaceState + show the share button, before 'return rows;' ---
rep("""  if (steps.length) rows.push(['How your rating was combined', {table: {headers: ['Step', 'Result'], rows: steps}}]);""",
    """  if (typeof window !== 'undefined' && typeof document !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#rating1=' + inp.rating1 + '&limb1=' + inp.limb1 + '&rating2=' + inp.rating2 + '&limb2=' + inp.limb2 + '&rating3=' + inp.rating3 + '&limb3=' + inp.limb3 + '&rating4=' + inp.rating4 + '&limb4=' + inp.limb4 + '&spouse=' + inp.spouse + '&children=' + inp.children + '&spouseAA=' + inp.spouseAA + '&parents=' + inp.parents + '&schoolchildren=' + inp.schoolchildren;
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
    var _sb = document.getElementById('vaShareBtn');
    if (_sb) _sb.style.display = '';
  }
  if (steps.length) rows.push(['How your rating was combined', {table: {headers: ['Step', 'Result'], rows: steps}}]);""")

# --- (7)+(9) setup block: share button + hash restore + combos click handlers, after calc() ---
rep("""  return rows;
}
''',""",
    """  return rows;
}
// P1-7: shareable result link.
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  var _vaRes = document.getElementById('results');
  if (_vaRes && _vaRes.parentNode) {
    var _vaSb = document.createElement('button');
    _vaSb.id = 'vaShareBtn';
    _vaSb.type = 'button';
    _vaSb.textContent = 'Copy link to this result';
    _vaSb.style.display = 'none';
    _vaSb.style.marginTop = '12px';
    _vaRes.parentNode.insertBefore(_vaSb, _vaRes.nextSibling);
    _vaSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _vaSb.textContent = 'Link copied!'; setTimeout(function(){ _vaSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done, function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _vaApplyHash();
  window.addEventListener('hashchange', function(){ _vaApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
// P1-9: common-combinations table — tap a row to load it.
if (typeof document !== 'undefined') {
  var _vaCt = document.getElementById('vaCombosTable');
  if (_vaCt) {
    var _vaRows = _vaCt.querySelectorAll('tr[data-r1]');
    for (var _i = 0; _i < _vaRows.length; _i++) {
      _vaRows[_i].addEventListener('click', function(){
        var _set = function(id, v){ var el = document.getElementById(id); if (el) el.value = v; };
        _set('rating1', this.getAttribute('data-r1')); _set('limb1', this.getAttribute('data-l1') || 'none');
        _set('rating2', this.getAttribute('data-r2') || '0'); _set('limb2', this.getAttribute('data-l2') || 'none');
        _set('rating3', this.getAttribute('data-r3') || '0'); _set('limb3', this.getAttribute('data-l3') || 'none');
        _set('rating4', this.getAttribute('data-r4') || '0'); _set('limb4', this.getAttribute('data-l4') || 'none');
        var _b = document.getElementById('calcBtn'); if (_b) _b.click();
        var _r = document.getElementById('results'); if (_r) _r.scrollIntoView();
      });
    }
  }
}
''',""")

# --- (12) dependent-rate explainer table, after the dependents paragraph ---
rep("""Dependent parents and children aged 18 to 22 in school also raise the rate — the full tables are on the <a href='https://www.va.gov/disability/compensation-rates/veteran-rates/'>VA.gov compensation rates page</a>.</p>""",
    """Dependent parents and children aged 18 to 22 in school also raise the rate — the full tables are on the <a href='https://www.va.gov/disability/compensation-rates/veteran-rates/'>VA.gov compensation rates page</a>.</p>
<table>
<thead><tr><th>Rating</th><th>Veteran alone</th><th>With spouse</th><th>With spouse + 1 child</th><th>Each extra child under 18</th><th>Spouse Aid &amp; Attendance</th></tr></thead>
<tbody>
<tr><td>30%</td><td>$552.47</td><td>$617.47</td><td>$666.47</td><td>$32.00</td><td>$61.00</td></tr>
<tr><td>40%</td><td>$795.84</td><td>$882.84</td><td>$947.84</td><td>$43.00</td><td>$81.00</td></tr>
<tr><td>50%</td><td>$1,132.90</td><td>$1,241.90</td><td>$1,322.90</td><td>$54.00</td><td>$101.00</td></tr>
<tr><td>60%</td><td>$1,435.02</td><td>$1,566.02</td><td>$1,663.02</td><td>$65.00</td><td>$121.00</td></tr>
<tr><td>70%</td><td>$1,808.45</td><td>$1,961.45</td><td>$2,074.45</td><td>$76.00</td><td>$141.00</td></tr>
<tr><td>80%</td><td>$2,102.15</td><td>$2,277.15</td><td>$2,406.15</td><td>$87.00</td><td>$161.00</td></tr>
<tr><td>90%</td><td>$2,362.30</td><td>$2,559.30</td><td>$2,704.30</td><td>$98.00</td><td>$181.00</td></tr>
<tr><td>100%</td><td>$3,938.58</td><td>$4,158.17</td><td>$4,318.99</td><td>$109.11</td><td>$201.41</td></tr>
</tbody>
</table>""")

# --- (9) common-combinations table, after the worked-example paragraph ---
rep("""With a spouse, the same 70% rating pays $1,961.45 a month.</p>
<p>Your combined rating also sets your housing allowance.""",
    """With a spouse, the same 70% rating pays $1,961.45 a month.</p>
<h2>Common rating combinations</h2>
<p>These are the combinations veterans ask about most. Tap a row to load it into the calculator and see the full breakdown.</p>
<table id="vaCombosTable">
<thead><tr><th>Your ratings</th><th>Combined rating</th><th>Monthly pay (2026, veteran alone)</th></tr></thead>
<tbody>
<tr data-r1="50" data-r2="30" data-r3="0" data-r4="0"><td>50% + 30%</td><td>70%</td><td>$1,808.45</td></tr>
<tr data-r1="40" data-r2="20" data-r3="0" data-r4="0"><td>40% + 20%</td><td>50%</td><td>$1,132.90</td></tr>
<tr data-r1="60" data-r2="40" data-r3="20" data-r4="0"><td>60% + 40% + 20%</td><td>80%</td><td>$2,102.15</td></tr>
<tr data-r1="60" data-r2="20" data-r3="10" data-l3="left-leg" data-r4="10" data-l4="right-leg"><td>60% + 20% + 10% (left knee) + 10% (right knee)</td><td>70%</td><td>$1,808.45</td></tr>
<tr data-r1="90" data-r2="30" data-r3="10" data-r4="10"><td>90% + 30% + 10% + 10%</td><td>100%</td><td>$3,938.58</td></tr>
<tr data-r1="30" data-r2="20" data-r3="10" data-r4="0"><td>30% + 20% + 10%</td><td>50%</td><td>$1,132.90</td></tr>
<tr data-r1="70" data-r2="30" data-r3="0" data-r4="0"><td>70% + 30%</td><td>80%</td><td>$2,102.15</td></tr>
<tr data-r1="20" data-l1="left-leg" data-r2="20" data-l2="right-leg" data-r3="0" data-r4="0"><td>20% (left leg) + 20% (right leg)</td><td>40%</td><td>$795.84</td></tr>
</tbody>
</table>
<p>Your combined rating also sets your housing allowance.""")

# --- (10) 5 new test cases, after the 4.26(d) case ---
rep("""   {'inp': {'rating1': '90', 'rating2': '30', 'rating3': '10', 'limb3': 'left-leg', 'rating4': '10', 'limb4': 'right-leg'},
    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$3,938.58'], ['Annual compensation (tax-free)', '$47,262.96'], ['Next threshold', 'Maximum rating reached \\u2014 100% is the highest combined rating.']]},
 ],""",
    """   {'inp': {'rating1': '90', 'rating2': '30', 'rating3': '10', 'limb3': 'left-leg', 'rating4': '10', 'limb4': 'right-leg'},
    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$3,938.58'], ['Annual compensation (tax-free)', '$47,262.96'], ['Next threshold', 'Maximum rating reached \\u2014 100% is the highest combined rating.']]},
   {'inp': {'rating1': '70', 'spouse': 'yes', 'parents': '1'},
    'expect': [['Combined disability rating', '70%'], ['Monthly compensation (tax-free)', '$2,084.45'], ['Dependent addition', '$276.00'], ['Annual compensation (tax-free)', '$25,013.40'], ['Monthly compensation, veteran alone', '$1,808.45'], ['Next threshold', '5 points away from 80% ($2,102.15/mo)']]},
   {'inp': {'rating1': '60', 'parents': '1'},
    'expect': [['Combined disability rating', '60%'], ['Monthly compensation (tax-free)', '$1,540.02'], ['Dependent addition', '$105.00'], ['Annual compensation (tax-free)', '$18,480.24'], ['Monthly compensation, veteran alone', '$1,435.02'], ['Next threshold', '5 points away from 70% ($1,808.45/mo)']]},
   {'inp': {'rating1': '80', 'spouse': 'yes', 'children': '1', 'schoolchildren': '1'},
    'expect': [['Combined disability rating', '80%'], ['Monthly compensation (tax-free)', '$2,687.15'], ['Dependent addition', '$585.00'], ['Annual compensation (tax-free)', '$32,245.80'], ['Monthly compensation, veteran alone', '$2,102.15'], ['Next threshold', '5 points away from 90% ($2,362.30/mo)']]},
   {'inp': {'rating1': '100', 'spouse': 'yes', 'children': '1', 'parents': '2'},
    'expect': [['Combined disability rating', '100%'], ['Monthly compensation (tax-free)', '$4,671.47'], ['Dependent addition', '$732.89'], ['Annual compensation (tax-free)', '$56,057.64'], ['Monthly compensation, veteran alone', '$3,938.58'], ['Next threshold', 'Maximum rating reached \\u2014 100% is the highest combined rating.']]},
   {'inp': {'rating1': '50', 'schoolchildren': '2'},
    'expect': [['Combined disability rating', '50%'], ['Monthly compensation (tax-free)', '$1,484.90'], ['Dependent addition', '$352.00'], ['Annual compensation (tax-free)', '$17,818.80'], ['Monthly compensation, veteran alone', '$1,132.90'], ['Next threshold', '5 points away from 60% ($1,435.02/mo)']]},
 ],""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P1 build_catalog.py edits written')

# --- (7) ALLOW_FIELD_WRITE entries for the 13 VA fields ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
anchor = "                     ('calorie-deficit-calculator.html', 'pace'), ('calorie-deficit-calculator.html', 'units')"
assert gsrc.count(anchor) == 1
va_entries = (",\n                     ('va-disability-calculator.html', 'rating1'), ('va-disability-calculator.html', 'limb1'),\n"
              "                     ('va-disability-calculator.html', 'rating2'), ('va-disability-calculator.html', 'limb2'),\n"
              "                     ('va-disability-calculator.html', 'rating3'), ('va-disability-calculator.html', 'limb3'),\n"
              "                     ('va-disability-calculator.html', 'rating4'), ('va-disability-calculator.html', 'limb4'),\n"
              "                     ('va-disability-calculator.html', 'spouse'), ('va-disability-calculator.html', 'children'),\n"
              "                     ('va-disability-calculator.html', 'spouseAA'), ('va-disability-calculator.html', 'parents'),\n"
              "                     ('va-disability-calculator.html', 'schoolchildren')")
gsrc = gsrc.replace(anchor, anchor + va_entries)
open(g, 'w').write(gsrc)
print('ALLOW_FIELD_WRITE entries added')

# --- (10) FAQs: update the 70% answer + add 3 ---
kf = 'keyword-data/phase2-batch1.json'
kd = json.load(open(kf))
va = kd['va-disability-calculator']
for q in va['faq']:
    if q['q'] == 'How much does the VA pay at 70% disability in 2026?':
        q['a'] = '$1,808.45 a month for a veteran with no dependents — $21,701.40 a year, tax-free. With a spouse it is $1,961.45 a month; with a spouse and one child under 18 it is $2,074.45 a month.'
va['faq'].append({'q': 'How much does the VA pay with dependents?',
                  'a': 'At 10% and 20%, nothing extra — the rate is the same with or without dependents. At 30% and above, the rate rises: a veteran rated 70% gets $1,808.45 a month alone, $1,961.45 with a spouse, and $2,074.45 with a spouse and one child under 18. Each additional child under 18 adds $76.00 at 70%, and a spouse who needs aid and attendance adds $141.00. Dependent parents raise the rate too.'})
va['faq'].append({'q': 'What is SMC-K?',
                  'a': 'Special Monthly Compensation (SMC-K) pays $139.87 a month for the loss of use of a creative organ or an anatomical loss, on top of the standard compensation. Higher SMC levels pay more for more severe cases. This calculator does not compute SMC — it covers the standard combined rating and monthly compensation only.'})
va['faq'].append({'q': 'When will the 2027 VA disability rates come out?',
                  'a': 'The Social Security Administration announced a 3.6% cost-of-living adjustment for 2027 on October 14, 2026. The VA has not published official 2027 disability rates yet, and this page publishes no 2027 estimates. The 2026 rates run through November 30, 2026, and new rates take effect each December 1.'})
assert len(va['faq']) == 9
json.dump(kd, open(kf, 'w'), indent=2, ensure_ascii=False)
print('FAQs updated (9 total)')

# --- (11) methodology override update (raw text, indent=1 file) ---
mf = 'pillar-sources.json'
msrc = open(mf).read()
old_ov = 'Combined ratings: 38 CFR 4.25; bilateral factor: 38 CFR 4.26. Maintained by Jacob Levy.'
assert msrc.count(old_ov) == 1
new_ov = 'Combined ratings: 38 CFR 4.25; bilateral factor: 38 CFR 4.26, including the 4.26(d) favorable exception. Dependent rates: VA.gov compensation rates, veteran with spouse, children, and parents. Maintained by Jacob Levy.'
msrc = msrc.replace(old_ov, new_ov)
open(mf, 'w').write(msrc)
print('methodology override updated')
