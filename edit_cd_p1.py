"""P1 edit for the calorie-deficit rebuild (audit items 6-12).
6. intake-by-rate + maintenance-by-activity tables (js output)
7. "How this was calculated" block (js, filled on success)
8. shareable result link (hash + copy button, BAH mechanism)
9. SoftwareApplication + HowTo schema (extra_schema)
10. Sources paragraph (how) + methodology override (pillar-sources.json)
11. internal links: TDEE NEXT_STEPS + inline link in TDEE guide; CD NEXT_STEPS
12. FAQ expansion 3 -> 7 (keyword-data) + fix the stale 1,200 floor line in FAQ 2
Also: 9 ALLOW_FIELD_WRITE entries for the hash restore (check_inline_scripts.py).
"""
import json

p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')

# --- locate the calorie-deficit spec block ---
start = next(i for i, l in enumerate(lines) if "'slug': 'calorie-deficit-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert "'base'" not in block, 'spec is still a variant'
assert block.count("'js': r'''") == 1

# --- (9) extra_schema, after the wl_line ---
WL = " 'wl_line': 'Fitness coaches, nutrition sites, and weight-loss blogs embed this calorie deficit calculator on their own site, under their own brand.',"
assert block.count(WL) == 1
EXTRA = r""" 'wl_line': 'Fitness coaches, nutrition sites, and weight-loss blogs embed this calorie deficit calculator on their own site, under their own brand.',
 'extra_schema': [{'\u0040type': 'SoftwareApplication', 'name': 'Calorie Deficit Calculator 2026', 'applicationCategory': 'HealthApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/calorie-deficit-calculator.html', 'offers': {'\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\u0040type': 'HowTo', 'name': 'How to calculate your calorie deficit', 'step': [{'\u0040type': 'HowToStep', 'text': 'Enter your sex, weight, height, age, and activity level \u2014 the calculator works out your resting metabolic rate (BMR) with the Mifflin-St Jeor equation.'}, {'\u0040type': 'HowToStep', 'text': 'Enter a target weight and a weight-loss pace \u2014 the calculator works out your maintenance calories (TDEE) and the daily deficit your pace needs.'}, {'\u0040type': 'HowToStep', 'text': 'Read your daily target calories, the weeks to your goal, and your goal date.'}]}],"""
block = block.replace(WL, EXTRA)
print('extra_schema added')

# --- (6)(7)(8) js: tables + hash + how-calc, before "return out;" ---
TABLES_ANCHOR = """    ['Carbohydrates & Dietary Fats', carb + 'g Carbs / ' + fat + 'g Fat', h(carb * 4 + fat * 9) + ' kcal', 'Workout energy & hormones']]}}]);
  return out;"""
assert block.count(TABLES_ANCHOR) == 1
TABLES_NEW = r"""    ['Carbohydrates & Dietary Fats', carb + 'g Carbs / ' + fat + 'g Fat', h(carb * 4 + fat * 9) + ' kcal', 'Workout energy & hormones']]}}]);
  // P1-6: intake-by-rate + maintenance-by-activity tables.
  var _paces = [0.5, 1, 1.5, 2];
  var _rateRows = [];
  for (var _pi = 0; _pi < _paces.length; _pi++) {
    var _p = _paces[_pi], _d = _p * 500, _t = tdee - _d, _note = '';
    if (_t < floor) { _t = floor; _note = 'Set to the floor'; }
    else if (_t < bmr) { _note = 'Below BMR'; }
    _rateRows.push([_p.toFixed(1) + ' lb/week', h(_d) + ' kcal', h(_t) + ' kcal', _note]);
  }
  out.push(['Daily Target by Pace', {table: {headers: ['Pace', 'Daily deficit', 'Daily target', 'Note'], rows: _rateRows}}]);
  var _acts = [[1.2, 'Sedentary'], [1.375, 'Lightly active'], [1.55, 'Moderately active'], [1.725, 'Very active'], [1.9, 'Athlete / physical labor']];
  var _actRows = [];
  for (var _ai = 0; _ai < _acts.length; _ai++) {
    _actRows.push([_acts[_ai][1], _acts[_ai][0] + 'x', h(bmr * _acts[_ai][0]) + ' kcal']);
  }
  out.push(['Maintenance by Activity Level', {table: {headers: ['Activity level', 'Multiplier', 'Maintenance (TDEE)'], rows: _actRows}}]);
  // P1-8: keep the URL hash in sync with the result shown, so the address
  // bar is always a shareable link to this exact result.
  if (typeof window !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#sex=' + inp.sex + '&weight=' + w + '&height=' + ht + '&age=' + age + '&formula=' + formula + '&activity=' + act + '&targetWeight=' + tw + '&pace=' + pace + (isNaN(bf) ? '' : '&bodyfat=' + bf);
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
  }
  // P1-7: "How this was calculated" — the chain for this result.
  if (typeof document !== 'undefined') {
    var _hc = document.getElementById('cdHowCalc');
    if (_hc) {
      var _pinned = (tdee - deficit) < floor;
      var _s3 = 'Subtracting your ' + h(deficit) + '-calorie daily deficit (' + pace.toFixed(1) + ' lb a week) sets a daily target of ' + h(target) + ' kcal. Losing ' + h(toLose) + ' lb at that pace takes ' + weeks.toFixed(1) + ' weeks, to ' + dateStr + '.';
      if (_pinned) _s3 += ' Your target was set to the ' + h(floor) + '-calorie floor.';
      _hc.innerHTML = '<h3>How this was calculated</h3><ol>' +
        '<li>Your stats give a resting metabolic rate (BMR) of ' + h(bmr) + ' kcal with the ' + formulaName + ' equation.</li>' +
        '<li>Multiplying BMR by your activity factor (' + act + 'x) gives maintenance calories (TDEE) of ' + h(tdee) + ' kcal a day.</li>' +
        '<li>' + _s3 + '</li>' +
        '</ol>';
      _hc.style.display = '';
    }
    var _sb = document.getElementById('cdShareBtn');
    if (_sb) _sb.style.display = '';
  }
  return out;"""
block = block.replace(TABLES_ANCHOR, TABLES_NEW)
print('tables + hash + how-calc added to calc()')

# --- (7)(8) hide extras on the early (failed) returns ---
HIDES = [
    ("    return [['Daily Target Calories', 'Enter your weight, height, and age to see your deficit.']];",
     "    _cdHideExtras();\n    return [['Daily Target Calories', 'Enter your weight, height, and age to see your deficit.']];"),
    ("    return [['Daily Target Calories', 'Enter a target weight below your current weight.']];",
     "    _cdHideExtras();\n    return [['Daily Target Calories', 'Enter a target weight below your current weight.']];"),
    ("      return [['Resting Metabolic Rate (BMR)', 'Enter your body fat % (1-59%) to use Katch-McArdle.']];",
     "      _cdHideExtras();\n      return [['Resting Metabolic Rate (BMR)', 'Enter your body fat % (1-59%) to use Katch-McArdle.']];"),
    ("  if (toLose <= 0) {\n    return [['Maintenance Calories (TDEE)', h(tdee) + ' kcal'],",
     "  if (toLose <= 0) {\n    _cdHideExtras();\n    return [['Maintenance Calories (TDEE)', h(tdee) + ' kcal'],"),
]
for old, new in HIDES:
    assert block.count(old) == 1, (old[:60], block.count(old))
    block = block.replace(old, new)
print('hide-extras calls added (4)')

# --- (8) P1-8 block after calc(), before the js closing ''' ---
CALC_END = "  return out;\n}\n''',"
assert block.count(CALC_END) == 1
P18 = r"""  return out;
}

// P1-8: shareable result link. The URL hash carries the inputs (sex,
// weight, height, age, formula, activity, targetWeight, pace, bodyfat);
// opening a link with a hash restores the form and calculates, and every
// successful calculation rewrites the hash so the address bar always
// matches the result shown. Browsers do not send the hash to the server.
function _cdApplyHash(){
  if (typeof document === 'undefined' || typeof window === 'undefined' || !window.location) return;
  var h = String(window.location.hash || '');
  if (h.charAt(0) === '#') h = h.slice(1);
  if (!h) return;
  var p = {};
  try { var ps = new URLSearchParams(h); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  if (p.sex === '5' || p.sex === '-161') { var se = document.getElementById('sex'); if (se) se.value = p.sex; }
  if (p.weight && !isNaN(parseFloat(p.weight)) && parseFloat(p.weight) > 0) { var we = document.getElementById('weight'); if (we) we.value = p.weight; }
  if (p.height && !isNaN(parseFloat(p.height)) && parseFloat(p.height) > 0) { var he = document.getElementById('height'); if (he) he.value = p.height; }
  if (p.age && !isNaN(parseFloat(p.age)) && parseFloat(p.age) > 0) { var ae = document.getElementById('age'); if (ae) ae.value = p.age; }
  if (p.formula === 'mifflin' || p.formula === 'harris' || p.formula === 'katch') { var fe = document.getElementById('formula'); if (fe) fe.value = p.formula; }
  if (p.bodyfat && !isNaN(parseFloat(p.bodyfat)) && parseFloat(p.bodyfat) > 0 && parseFloat(p.bodyfat) < 60) { var be = document.getElementById('bodyfat'); if (be) be.value = p.bodyfat; }
  if (p.activity && ['1.2','1.375','1.55','1.725','1.9'].indexOf(p.activity) >= 0) { var ce = document.getElementById('activity'); if (ce) ce.value = p.activity; }
  if (p.targetWeight && !isNaN(parseFloat(p.targetWeight)) && parseFloat(p.targetWeight) > 0) { var te = document.getElementById('targetWeight'); if (te) te.value = p.targetWeight; }
  if (p.pace && ['0.5','1','1.5','2'].indexOf(p.pace) >= 0) { var pe = document.getElementById('pace'); if (pe) pe.value = p.pace; }
}
function _cdHideExtras(){
  if (typeof document === 'undefined') return;
  var hc = document.getElementById('cdHowCalc'); if (hc) { hc.innerHTML = ''; hc.style.display = 'none'; }
  var sb = document.getElementById('cdShareBtn'); if (sb) sb.style.display = 'none';
}
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  // P1-7: "How this was calculated" block + P1-8 share button, placed after
  // the results. They are filled/shown by calc() on a successful calculation.
  var _cdRes = document.getElementById('results');
  if (_cdRes && _cdRes.parentNode) {
    var _cdHc = document.createElement('div');
    _cdHc.id = 'cdHowCalc';
    _cdHc.style.display = 'none';
    _cdRes.parentNode.insertBefore(_cdHc, _cdRes.nextSibling);
    var _cdSb = document.createElement('button');
    _cdSb.type = 'button';
    _cdSb.id = 'cdShareBtn';
    _cdSb.className = 'calc-btn secondary';
    _cdSb.textContent = 'Copy link to this result';
    _cdSb.style.display = 'none';
    _cdRes.parentNode.insertBefore(_cdSb, _cdHc.nextSibling);
    _cdSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _cdSb.textContent = 'Link copied!'; setTimeout(function(){ _cdSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done).catch(function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _cdApplyHash();
  window.addEventListener('hashchange', function(){ _cdApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}
''',"""
block = block.replace(CALC_END, P18)
print('P1-8 hash/share block added')

# --- (10) Sources paragraph at the end of the how ---
HOW_END = """<p>Just want your maintenance calories? Use the <a href='/tdee-calorie-calculator'>TDEE calculator</a> \\u2014 it gives your TDEE, BMR, and macros without a weight-loss goal. When you are ready to cut, come back here with a target weight and a pace.</p>
''',"""
assert block.count(HOW_END) == 1
SOURCES = r"""<p>Just want your maintenance calories? Use the <a href='/tdee-calorie-calculator'>TDEE calculator</a> \u2014 it gives your TDEE, BMR, and macros without a weight-loss goal. When you are ready to cut, come back here with a target weight and a pace.</p>

<p>Sources: Mifflin MD, St Jeor ST, et al. "A new predictive equation for resting energy expenditure in healthy individuals." <i>American Journal of Clinical Nutrition</i> 1990;51(2):241\u2013247 (doi:10.1093/ajcn/51.2.241); Mayo Clinic, "Counting calories: Get back to weight-loss basics" (September 5, 2024); Centers for Disease Control and Prevention, "Steps for Losing Weight" (January 17, 2025); Hall KD, Chow CC, "Why is the 3500 kcal per pound weight loss rule wrong?" <i>International Journal of Obesity</i> 2013; Jensen MD et al., 2013 AHA/ACC/TOS guideline for the management of overweight and obesity in adults (Circulation 2014).</p>
''',"""
block = block.replace(HOW_END, SOURCES)
print('Sources paragraph added')

lines[start - 1:end + 1] = block.split('\n')
src = '\n'.join(lines)

# --- (11) NEXT_STEPS: TDEE points to the deficit page; CD gets its own list ---
TDEE_NS = "    'tdee-calorie-calculator': ['bmr-calculator', 'macro-calculator', 'protein-calculator', 'bmi-calculator'],"
assert src.count(TDEE_NS) == 1
src = src.replace(TDEE_NS,
    "    'tdee-calorie-calculator': ['bmr-calculator', 'macro-calculator', 'protein-calculator', 'calorie-deficit-calculator'],\n    'calorie-deficit-calculator': ['tdee-calorie-calculator', 'macro-calculator', 'protein-calculator', 'bmi-calculator'],")
print('NEXT_STEPS updated')

# --- (11) inline link in the TDEE guide ---
TDEE_HOW = "Protein is set first because it protects muscle and keeps you full while cutting.</p>"
assert src.count(TDEE_HOW) == 1
src = src.replace(TDEE_HOW,
    "Protein is set first because it protects muscle and keeps you full while cutting. Losing weight? Use the <a href='/calorie-deficit-calculator'>calorie deficit calculator</a> to turn your TDEE into a daily target and a timeline to your goal weight.</p>")
print('TDEE guide inline link added')

open(p, 'w').write(src)
print('build_catalog.py written')

# --- (10) pillar-sources.json override (raw-text insert, preserves formatting) ---
ps = 'pillar-sources.json'
psrc = open(ps).read()
OV_ANCHOR = ' "overrides": {'
assert psrc.count(OV_ANCHOR) == 1
OV_NEW = r''' "overrides": {
  "calorie-deficit-calculator": "Methodology: uses the Mifflin-St Jeor equation (1990) and the standard activity factors shown in \u2018How it works\u2019 above to work out your maintenance calories (TDEE), then subtracts your chosen deficit (pace \u00d7 500 calories a day) to set your daily target. The daily target never drops below 1,200 calories a day for women or 1,500 for men, and the timeline uses the 3,500-calories-per-pound rule \u2014 real loss slows as maintenance falls, so treat the date as a plan. The result is an estimate for information only \u2014 it is not medical advice. Maintained by Jacob Levy.",'''
psrc = psrc.replace(OV_ANCHOR, OV_NEW)
open(ps, 'w').write(psrc)
import json as _j
_d = _j.loads(open(ps).read())
assert 'calorie-deficit-calculator' in _d['overrides']
print('pillar-sources override added')

# --- guard: ALLOW_FIELD_WRITE entries for the hash restore ---
g = 'check_inline_scripts.py'
gsrc = open(g).read()
GA = "                     ('bah-calculator.html', 'taxRate')}"
assert gsrc.count(GA) == 1
gsrc = gsrc.replace(GA,
    "                     ('bah-calculator.html', 'taxRate'),\n                     ('calorie-deficit-calculator.html', 'sex'), ('calorie-deficit-calculator.html', 'weight'),\n                     ('calorie-deficit-calculator.html', 'height'), ('calorie-deficit-calculator.html', 'age'),\n                     ('calorie-deficit-calculator.html', 'formula'), ('calorie-deficit-calculator.html', 'bodyfat'),\n                     ('calorie-deficit-calculator.html', 'activity'), ('calorie-deficit-calculator.html', 'targetWeight'),\n                     ('calorie-deficit-calculator.html', 'pace')}")
open(g, 'w').write(gsrc)
print('guard exceptions added (9 fields)')

# --- (12) keyword-data: fix FAQ 2 floor line + add 4 FAQs ---
kf = 'keyword-data/health-retire-insurance.json'
kraw = open(kf).read()
kd = json.loads(kraw)
cd = kd['calorie-deficit-calculator']
assert len(cd['faq']) == 3, len(cd['faq'])
old_a = cd['faq'][1]['a']
assert 'The target never drops below 1,200 calories a day on this calculator.' in old_a
cd['faq'][1]['a'] = old_a.replace(
    'The target never drops below 1,200 calories a day on this calculator.',
    'The target never drops below 1,200 calories a day for women or 1,500 for men on this calculator.')
cd['faq'].extend([
    {'q': 'How big a calorie deficit do I need?',
     'a': 'A deficit of 500 to 1,000 calories a day loses about 1 to 2 pounds a week, the gradual pace the CDC recommends because it is more likely to stay off. A 250-calorie deficit loses about half a pound a week. The target never drops below 1,200 calories a day for women or 1,500 for men on this calculator.'},
    {'q': 'Is a 1,000 calorie deficit safe?',
     'a': 'A 1,000-calorie daily deficit is the top of the CDC\u2019s 500\u20131,000 range, and it is safe for most adults only when the daily target stays above the 1,200/1,500 floor and above your resting metabolic rate. If the target would fall below either, this calculator sets it to the floor and shows the fastest safe pace instead. Diets under 800 calories a day need medical monitoring.'},
    {'q': 'How long does it take to lose 20 pounds?',
     'a': 'At 1 pound a week (a 500-calorie daily deficit), 20 pounds takes 20 weeks; at half a pound a week it takes 40 weeks. Real loss slows as you get lighter because your maintenance calories fall, so treat the timeline as a plan. Enter your target weight and pace above to see your own timeline and goal date.'},
    {'q': 'What is the lowest safe calorie intake?',
     'a': 'Do not go below 1,200 calories a day (women) or 1,500 (men) without a health professional\u2019s supervision, per Harvard Health. This calculator enforces those floors and warns when your target would fall below your resting metabolic rate.'},
])
assert len(cd['faq']) == 7
open(kf, 'w').write(json.dumps(kd, indent=2, ensure_ascii=False) + ('\n' if kraw.endswith('\n') else ''))
print('keyword-data: 7 FAQs')
