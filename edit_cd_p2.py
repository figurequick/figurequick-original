"""P2 edit for the calorie-deficit rebuild (audit items 14-15).
14. week-by-week timeline chart (SVG, drawn by calc() into #cdChart)
15. metric units toggle (kg/cm) — units field, unit-aware calc(), label
    conversion on toggle, units in the shareable hash.
Also: 1 metric test case. (Items 13/16/17 are verification / Jacob's.)
"""
p = 'build_catalog.py'
src = open(p).read()
lines = src.split('\n')
start = next(i for i, l in enumerate(lines) if "'slug': 'calorie-deficit-calculator'," in l)
end = next(i for i in range(start, len(lines)) if lines[i] == '})')
block = '\n'.join(lines[start - 1:end + 1])
assert "'base'" not in block

def rep(old, new, n=1):
    global block
    assert block.count(old) == n, (old[:70], block.count(old))
    block = block.replace(old, new)

# --- (15) units field, first in the form ---
rep(" 'fields': [\n   {'id': 'sex',",
    " 'fields': [\n   {'id': 'units', 'label': 'Units', 'type': 'select', 'value': 'imperial',\n    'options': [['imperial', 'Imperial (pounds, inches)'], ['metric', 'Metric (kilograms, cm)']]},\n   {'id': 'sex',")

# --- (15) unit-aware calc(): kg/cm + lb/in pairs ---
rep("  var kg = w * 0.45359237, cm = ht * 2.54;",
    "  var units = (inp.units === 'metric') ? 'metric' : 'imperial';\n"
    "  var wLb, htIn, twLb, kg, cm;\n"
    "  if (units === 'metric') { kg = w; cm = ht; wLb = w * 2.20462; htIn = ht / 2.54; twLb = tw * 2.20462; }\n"
    "  else { wLb = w; htIn = ht; twLb = tw; kg = w * 0.45359237; cm = ht * 2.54; }")
rep("  var toLose = w - tw;", "  var toLose = wLb - twLb;")
rep("  var bmiGoal = 703 * tw / (ht * ht);", "  var bmiGoal = 703 * twLb / (htIn * htIn);")
rep("  if (pace > w * 0.01)", "  if (pace > wLb * 0.01)")
rep("  var prot = Math.round(w * 1);", "  var prot = Math.round(wLb * 1);")

# --- (15) units in the shareable hash ---
rep(" + (isNaN(bf) ? '' : '&bodyfat=' + bf);",
    " + '&units=' + units + (isNaN(bf) ? '' : '&bodyfat=' + bf);")

# --- (14) timeline chart, in the document block after the share button is shown ---
rep("""    var _sb = document.getElementById('cdShareBtn');
    if (_sb) _sb.style.display = '';
  }""",
    r"""    var _sb = document.getElementById('cdShareBtn');
    if (_sb) _sb.style.display = '';
    var _ch = document.getElementById('cdChart');
    if (_ch) {
      var _W = Math.max(weeks, 0.5);
      var _pad = Math.max(2, (wLb - twLb) * 0.1);
      var _yTop = wLb + _pad, _yBot = twLb - _pad;
      var _X = function(wk){ return 40 + (wk / _W) * 500; };
      var _Y = function(wt){ return 200 - ((wt - _yBot) / (_yTop - _yBot)) * 180; };
      var _pts = [], _n = Math.min(52, Math.max(2, Math.round(_W)));
      for (var _k = 0; _k <= _n; _k++) {
        var _wk = _W * _k / _n, _wt = wLb - pace * _wk;
        _pts.push(_X(_wk).toFixed(1) + ',' + _Y(_wt).toFixed(1));
      }
      _ch.innerHTML = '<h3>Projected weight</h3>' +
        '<svg viewBox="0 0 560 250" width="100%" role="img" aria-label="Projected weight from ' + h(wLb) + ' lb to ' + h(twLb) + ' lb over ' + weeks.toFixed(1) + ' weeks">' +
        '<line x1="40" y1="200" x2="540" y2="200" stroke="#ccc" stroke-width="1"/>' +
        '<line x1="40" y1="20" x2="40" y2="200" stroke="#ccc" stroke-width="1"/>' +
        '<polyline points="' + _pts.join(' ') + '" fill="none" stroke="#157a13" stroke-width="2.5"/>' +
        '<circle cx="' + _X(0).toFixed(1) + '" cy="' + _Y(wLb).toFixed(1) + '" r="4" fill="#157a13"/>' +
        '<circle cx="' + _X(_W).toFixed(1) + '" cy="' + _Y(twLb).toFixed(1) + '" r="4" fill="#157a13"/>' +
        '<text x="40" y="222" fill="#555" font-size="12">Today</text>' +
        '<text x="540" y="222" fill="#555" font-size="12" text-anchor="end">Week ' + weeks.toFixed(1) + '</text>' +
        '<text x="48" y="' + (_Y(wLb) - 8).toFixed(1) + '" fill="#555" font-size="12">' + h(wLb) + ' lb</text>' +
        '<text x="532" y="' + (_Y(twLb) - 8).toFixed(1) + '" fill="#555" font-size="12" text-anchor="end">' + h(twLb) + ' lb \u2014 ' + dateStr + '</text>' +
        '</svg>';
      _ch.style.display = '';
    }
  }""")

# --- (14) hide the chart with the other extras ---
rep("""  var sb = document.getElementById('cdShareBtn'); if (sb) sb.style.display = 'none';
}""",
    """  var sb = document.getElementById('cdShareBtn'); if (sb) sb.style.display = 'none';
  var ch = document.getElementById('cdChart'); if (ch) { ch.innerHTML = ''; ch.style.display = 'none'; }
}""")

# --- (15) _cdLabels helper, before _cdApplyHash ---
rep("function _cdApplyHash(){",
    r"""function _cdLabels(metric){
  if (typeof document === 'undefined') return;
  var wL = document.querySelector('label[for="weight"]');
  var hL = document.querySelector('label[for="height"]');
  var tL = document.querySelector('label[for="targetWeight"]');
  if (metric) {
    if (wL) wL.textContent = 'Current Body Weight (kg)';
    if (hL) hL.textContent = 'Height in Centimeters';
    if (tL) tL.textContent = 'Target Weight (kg)';
  } else {
    if (wL) wL.textContent = 'Current Body Weight (lbs)';
    if (hL) hL.textContent = "Height in Total Inches (e.g. 5'10\" = 70)";
    if (tL) tL.textContent = 'Target Weight (lbs)';
  }
}
function _cdApplyHash(){""")

# --- (15) restore units first in _cdApplyHash, and set the labels ---
rep("  try { var ps = new URLSearchParams(h); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }",
    "  try { var ps = new URLSearchParams(h); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }\n"
    "  if (p.units === 'metric' || p.units === 'imperial') { var ue = document.getElementById('units'); if (ue) ue.value = p.units; _cdLabels(p.units === 'metric'); }")

# --- (14) create the #cdChart div + (15) the units toggle listener, in the setup block ---
rep("""    });
  }
  _cdApplyHash();""",
    """    });
    var _cdCh = document.createElement('div');
    _cdCh.id = 'cdChart';
    _cdCh.style.display = 'none';
    _cdRes.parentNode.insertBefore(_cdCh, _cdSb.nextSibling);
  }
  // P2-15: metric toggle — convert the weight/height/target values and labels.
  var _unitsEl = document.getElementById('units');
  if (_unitsEl) {
    _unitsEl.addEventListener('change', function(){
      var _u = _unitsEl.value;
      var _wEl = document.getElementById('weight'), _hEl = document.getElementById('height'), _tEl = document.getElementById('targetWeight');
      if (_u === 'metric') {
        if (_wEl && !isNaN(parseFloat(_wEl.value))) _wEl.value = (parseFloat(_wEl.value) * 0.45359237).toFixed(1);
        if (_hEl && !isNaN(parseFloat(_hEl.value))) _hEl.value = (parseFloat(_hEl.value) * 2.54).toFixed(1);
        if (_tEl && !isNaN(parseFloat(_tEl.value))) _tEl.value = (parseFloat(_tEl.value) * 0.45359237).toFixed(1);
      } else {
        if (_wEl && !isNaN(parseFloat(_wEl.value))) _wEl.value = Math.round(parseFloat(_wEl.value) * 2.20462);
        if (_hEl && !isNaN(parseFloat(_hEl.value))) _hEl.value = Math.round(parseFloat(_hEl.value) / 2.54);
        if (_tEl && !isNaN(parseFloat(_tEl.value))) _tEl.value = Math.round(parseFloat(_tEl.value) * 2.20462);
      }
      _cdLabels(_u === 'metric');
      var _cb = document.getElementById('calcBtn'); if (_cb) _cb.click();
    });
  }
  _cdApplyHash();""")

# --- (15) metric test case, after the target>=current case ---
rep(r"""               ['Daily Target Calories', 'Your target weight is at or above your current weight \u2014 eat at maintenance (2,748 kcal/day) to hold steady.']]},
 ],""",
    r"""               ['Daily Target Calories', 'Your target weight is at or above your current weight \u2014 eat at maintenance (2,748 kcal/day) to hold steady.']]},
   {'inp': {'sex': 5, 'weight': 80, 'height': 180, 'age': 30, 'activity': 1.55, 'targetWeight': 70, 'pace': 1, 'formula': 'mifflin', 'units': 'metric'},
    'expect': [['Maintenance Calories (TDEE)', '2,759 kcal'], ['Resting Metabolic Rate (BMR)', '1,780 kcal'],
               ['Required Daily Deficit', '500 kcal'], ['Daily Target Calories', '2,259 kcal'],
               ['Weeks to Goal', '22.0 weeks'], ['Recommended Daily Macros', '176g P / 243g C']]},
 ],""")

lines[start - 1:end + 1] = block.split('\n')
open(p, 'w').write('\n'.join(lines))
print('P2 edits written')
