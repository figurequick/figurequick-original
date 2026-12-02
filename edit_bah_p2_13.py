#!/usr/bin/env python3
"""P2-13: interactive grade table on the BAH calculator.
- Tapping a row of the 'All pay grades' table sets the grade select and
  recalculates (delegated listener on #results, survives re-renders).
- Label now tells the visitor the rows are tappable.
"""
import re, sys

P = '/home/hatch/workspace/feepilot-calcvault/build_catalog.py'
src = open(P).read()

def rep_once(old, new, label):
    n = src.count(old)
    assert n == 1, f'{label}: anchor found {n}x'
    return src.replace(old, new, 1)

# 1. Label: make the tappable rows discoverable.
src = rep_once(
    "'All pay grades in this area'",
    "'All pay grades in this area (tap a row to use that grade)'",
    'grade table label')

# 2. Delegated click handler, inserted in the setup block before _bahApplyHash().
HANDLER = """  // P2-13: make the grade table interactive — tapping a row sets the
  // pay grade select and recalculates. Delegated on #results because
  // renderOut replaces its innerHTML on every calculation.
  var _bahRes = document.getElementById('results');
  if (_bahRes) {
    _bahRes.addEventListener('click', function(ev){
      var t = ev.target;
      while (t && t !== _bahRes && t.tagName !== 'TR') t = t.parentNode;
      if (!t || t === _bahRes || t.tagName !== 'TR') return;
      var tbl = t.parentNode;
      while (tbl && tbl.tagName !== 'TABLE') tbl = tbl.parentNode;
      if (!tbl) return;
      var th = tbl.querySelector('th');
      if (!th || th.textContent !== 'Pay grade') return;
      var td = t.querySelector('td');
      if (!td) return;
      var g = td.textContent.replace(/^\\s+|\\s+$/g, '');
      if (BAH_GRADES.indexOf(g) < 0) return;
      var ge = document.getElementById('grade');
      if (!ge || ge.value === g) return;
      ge.value = g;
      var cb = document.getElementById('calcBtn');
      if (cb) cb.click();
    });
  }
"""
src = rep_once(
    "  _bahApplyHash();\n  window.addEventListener('hashchange'",
    HANDLER + "  _bahApplyHash();\n  window.addEventListener('hashchange'",
    'grade table click handler')

open(P, 'w').write(src)
print('P2-13 edits OK: label + click handler')
