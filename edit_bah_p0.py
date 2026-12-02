#!/usr/bin/env python3
"""BAH P0 edit: rate-date selector, 2025 comparison, per-day + difference outputs,
0x variants into copy, H1 -> BAH Calculator 2026. All changes to build_catalog.py
(BAH spec) + keyword-data intro. Run from the project root."""
import re, json, sys

FN = 'build_catalog.py'
src = open(FN).read()

def rep_once(old, new, what):
    global src
    n = src.count(old)
    assert n == 1, f"{what}: anchor found {n}x (want 1): {old[:80]!r}"
    src = src.replace(old, new)
    print(f"OK {what}")

# ---- P0-5: H1 -> BAH Calculator 2026 (spec title + CATS entry) ----
# CATS first: its "{'slug':" prefix is unique; the plain "'slug':" string also matches CATS.
rep_once("{'slug': 'bah-calculator', 'title': 'BAH Calculator',",
         "{'slug': 'bah-calculator', 'title': 'BAH Calculator 2026',", "CATS title")
rep_once("'slug': 'bah-calculator', 'title': 'BAH Calculator',",
         "'slug': 'bah-calculator', 'title': 'BAH Calculator 2026',", "spec title")

# ---- P0-1: add rateDate field before taxRate ----
rep_once("{'id': 'taxRate', 'label': 'Marginal tax rate'",
         "{'id': 'rateDate', 'label': 'Rate date (2026)', 'type': 'date', 'value': ''}, {'id': 'taxRate', 'label': 'Marginal tax rate'",
         "rateDate field")

# ---- Locate the BAH js block ----
i = src.find("'slug': 'bah-calculator'")
j = src.find("'js': r'''", i)
js_start = j + len("'js': r'''")
js_end = src.find("'''", js_start)
js = src[js_start:js_end]

# ---- P0-1: TX270 Jan 1 rate table (27 with-dep + 27 without-dep) ----
GRADES = "var BAH_GRADES = ['E-1','E-2','E-3','E-4','E-5','E-6','E-7','E-8','E-9','W-1','W-2','W-3','W-4','W-5','O-1E','O-2E','O-3E','O-1','O-2','O-3','O-4','O-5','O-6','O-7','O-8','O-9','O-10'];"
assert js.count(GRADES) == 1, "BAH_GRADES anchor"
TX270_OLD = ("var BAH_TX270_OLD = [1458,1458,1458,1458,1554,2214,2238,2247,2298,2235,2244,2256,2325,2448,2241,2250,2343,1635,2205,2253,2484,2676,2694,2712,2712,2712,2712,"
             "1170,1170,1170,1170,1287,1662,1680,1692,1884,1677,1689,1908,2211,2220,1686,1842,2208,1362,1683,1974,2214,2223,2226,2241,2241,2241,2241];"
             " // TX270 rates Jan 1 - May 15, 2026 (before the May 16 increase); first 27 with dependents, next 27 without")
js = js.replace(GRADES, GRADES + "\n" + TX270_OLD)
print("OK TX270_OLD table")

# ---- P0-2: 2025 packed data vars (after BAH_RATES) ----
m = re.search(r"var BAH_RATES = '[^']*';", js)
assert m, "BAH_RATES anchor"
zg25 = open('/tmp/bah25_zipgaps.txt').read()
mi25 = open('/tmp/bah25_mhai.txt').read()
rt25 = open('/tmp/bah25_rates.txt').read()
vars25 = ("\nvar BAH25_ZIPGAPS = '" + zg25 + "';"
          "\nvar BAH25_MHAI = '" + mi25 + "';"
          "\nvar BAH25_RATES = '" + rt25 + "';")
js = js[:m.end()] + vars25 + js[m.end():]
print("OK 2025 data vars (ZIPGAPS %d, MHAI %d, RATES %d chars)" % (len(zg25), len(mi25), len(rt25)))

# ---- P0-2: 2025 decode inside _bahInit (after the 2026 _bahR line) ----
INIT_ANCHOR = "  _bahR = BAH_RATES.split(';').map(function(s){ return s.split(',').map(function(x){ return parseFloat(x); }); });\n}"
assert js.count(INIT_ANCHOR) == 1, "init anchor"
DECODE25 = """  _bahR = BAH_RATES.split(';').map(function(s){ return s.split(',').map(function(x){ return parseFloat(x); }); });
  var zips25 = [], cur25 = parseInt(BAH25_ZIPGAPS.slice(0, 5), 10), i25 = 5;
  zips25.push(('00000' + cur25).slice(-5));
  while (i25 < BAH25_ZIPGAPS.length){
    var ch25 = BAH25_ZIPGAPS[i25];
    if (ch25 === 'z'){ cur25 += 36 + chars.indexOf(BAH25_ZIPGAPS[i25+1]) * 36 + chars.indexOf(BAH25_ZIPGAPS[i25+2]); i25 += 3; }
    else { cur25 += 1 + chars.indexOf(ch25); i25 += 1; }
    zips25.push(('00000' + cur25).slice(-5));
  }
  _bah25Z = zips25;
  _bah25M = [];
  for (var k25 = 0; k25 < BAH25_MHAI.length; k25 += 2){ _bah25M.push(chars.indexOf(BAH25_MHAI[k25]) * 36 + chars.indexOf(BAH25_MHAI[k25+1])); }
  _bah25R = BAH25_RATES.split(';').map(function(s){ return s.split(',').map(function(x){ return parseFloat(x); }); });
}"""
js = js.replace(INIT_ANCHOR, DECODE25)
print("OK 2025 decode in _bahInit")

# ---- P0-2: _bah25Find after _bahFind ----
FIND_ANCHOR = """function _bahFind(zip){
  var lo = 0, hi = _bahZ.length - 1;
  while (lo <= hi){
    var mid = (lo + hi) >> 1, v = _bahZ[mid];
    if (v === zip) return mid;
    if (v < zip) lo = mid + 1; else hi = mid - 1;
  }
  return -1;
}"""
assert js.count(FIND_ANCHOR) == 1, "find anchor"
FIND25 = FIND_ANCHOR + """
function _bah25Find(zip){
  var lo = 0, hi = _bah25Z.length - 1;
  while (lo <= hi){
    var mid = (lo + hi) >> 1, v = _bah25Z[mid];
    if (v === zip) return mid;
    if (v < zip) lo = mid + 1; else hi = mid - 1;
  }
  return -1;
}"""
js = js.replace(FIND_ANCHOR, FIND25)
print("OK _bah25Find")

# ---- P0-1: rate-date logic after the OHA check ----
OHA_ANCHOR = "  if (!rates || rates[0] === 0) return [['Monthly BAH', 'No BAH rate for this ZIP code — members stationed here receive the Overseas Housing Allowance (OHA) instead.']];\n"
assert js.count(OHA_ANCHOR) == 1, "OHA anchor"
RATE_DATE = OHA_ANCHOR + """  var rd = String(inp.rateDate || '').slice(0, 10);
  var hasDate = false, useOld = false;
  if (rd && mha === 'TX270'){
    var rp = rd.split('-');
    if (rp.length === 3){
      var ry = parseInt(rp[0], 10), rm = parseInt(rp[1], 10), rday = parseInt(rp[2], 10);
      if (ry === 2026 && rm >= 1 && rm <= 12 && rday >= 1 && rday <= 31){
        hasDate = true;
        if (rm < 5 || (rm === 5 && rday < 16)) useOld = true;
      }
    }
  }
  if (useOld) rates = BAH_TX270_OLD;
"""
js = js.replace(OHA_ANCHOR, RATE_DATE)
print("OK rate-date logic")

# ---- P0-1/P0-2/P0-3: new output rows ----
RATE_OLD_TXT = 'January 1 \u2013 May 15, 2026 \u2014 the original TX270 rates, before the May 16 increase'
RATE_CUR_TXT = 'May 16 \u2013 December 31, 2026 \u2014 the current TX270 rates, after the May 16 increase'
ROWS_ANCHOR = """  var rows = [];
  rows.push(['Military Housing Area', (BAH_NAMES[mha] || mha) + ' (' + mha + ')']);
  rows.push(['Monthly BAH (with dependents)', money(withDep)]);
  rows.push(['Monthly BAH (without dependents)', money(withoutDep)]);
  rows.push(['Annual BAH (with dependents)', money(withDep * 12)]);
  rows.push(['Annual BAH (without dependents)', money(withoutDep * 12)]);
  rows.push(['Taxable-equivalent monthly pay', money(mine / (1 - tr / 100))]);"""
assert js.count(ROWS_ANCHOR) == 1, "rows anchor"
NEW_ROWS = ("  var rows = [];\n"
  "  rows.push(['Military Housing Area', (BAH_NAMES[mha] || mha) + ' (' + mha + ')']);\n"
  "  if (hasDate && useOld) rows.push(['Rate in effect', '" + RATE_OLD_TXT + "']);\n"
  "  if (hasDate && !useOld) rows.push(['Rate in effect', '" + RATE_CUR_TXT + "']);\n"
  "  rows.push(['Monthly BAH (with dependents)', money(withDep)]);\n"
  "  rows.push(['Monthly BAH (without dependents)', money(withoutDep)]);\n"
  "  rows.push(['Annual BAH (with dependents)', money(withDep * 12)]);\n"
  "  rows.push(['Annual BAH (without dependents)', money(withoutDep * 12)]);\n"
  "  rows.push(['Daily BAH (with dependents)', money(withDep / 30)]);\n"
  "  rows.push(['Daily BAH (without dependents)', money(withoutDep / 30)]);\n"
  "  rows.push(['Difference with dependents', money(withDep - withoutDep)]);\n"
  "  var r25 = null;\n"
  "  var idx25 = _bah25Find(zip);\n"
  "  if (idx25 >= 0){\n"
  "    var mi25 = _bah25M[idx25], rates25 = _bah25R[mi25];\n"
  "    if (rates25 && rates25[0] !== 0) r25 = dep ? rates25[gi] : rates25[27 + gi];\n"
  "  }\n"
  "  if (r25 !== null){\n"
  "    var d25 = mine - r25, v25 = money(r25);\n"
  "    if (d25 > 0) v25 += ' (+' + money(d25) + ' in 2026)';\n"
  "    else if (d25 < 0) v25 += ' (-' + money(-d25) + ' in 2026)';\n"
  "    else v25 += ' (unchanged in 2026)';\n"
  "    rows.push(['2025 BAH (monthly)', v25]);\n"
  "  }\n"
  "  rows.push(['Taxable-equivalent monthly pay', money(mine / (1 - tr / 100))]);")
js = js.replace(ROWS_ANCHOR, NEW_ROWS)
print("OK new output rows (Rate in effect, Daily x2, Difference, 2025)")

# Write js back into the source
src = src[:js_start] + js + src[js_end:]

# ---- P0-4: variants into the guide (how) ----
rep_once("and the calculator looks up your exact 2026 rate from the official Defense Travel Management Office file.",
         "and this BAH rate calculator looks up your exact 2026 rate from the official Defense Travel Management Office file.",
         "bah rate calculator in guide intro")
rep_once("ZIP code 28310 (Fort Bragg, North Carolina) falls in the Fort Bragg/Pope Military Housing Area, code NC182.",
         "ZIP code 28310 (Fort Bragg, North Carolina) falls in the Fort Bragg/Pope Military Housing Area, code NC182 \u2014 Army BAH at Fort Bragg follows the same ZIP-to-area lookup as every service.",
         "army bah in Fort Bragg example")
rep_once("your finance office can tell you whether rate protection or a mid-month proration explains the difference.",
         "your finance office can tell you whether rate protection or a mid-month proration explains the difference. Before a PCS move, use this BAH estimator to see what your allowance will be at the gaining station \u2014 enter the gaining station's ZIP code and your grade.",
         "bah estimator in PCS section")
rep_once("This calculator uses the TX270 rates in effect on the date you run it.",
         "Use the rate-date field above \u2014 this BAH calculator 2026 shows the TX270 rates in effect on the date you pick: January 1 \u2013 May 15, 2026 uses the original rates, and May 16 \u2013 December 31, 2026 uses the increased rates. Every other area's 2026 rates did not change during the year, so the date makes no difference there.",
         "bah calculator 2026 + rate-date in Abilene section")

# ---- P0-1/P0-2/P0-3: test cases ----
# Replace the whole BAH 'test' list. Anchor: from "'test': [{" to the closing "}]}," of the spec.
ti = src.find("'test': [", i)
assert ti > 0
# The test list ends at "]}],\n})\n\nSPECS.append({\n 'slug': 'derivative-calculator'"
te = src.find("}],\n})\n\nSPECS.append({\n 'slug': 'derivative-calculator'", ti)
assert te > 0
NEW_TEST = """'test': [{'inp': {'zip': '28310', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22'},
           'expect': [['Military Housing Area', 'FORT BRAGG/POPE, NC (NC182)'], ['Monthly BAH (with dependents)', '$1,806.00'], ['Monthly BAH (without dependents)', '$1,527.00'], ['Annual BAH (with dependents)', '$21,672.00'], ['Annual BAH (without dependents)', '$18,324.00'], ['Daily BAH (with dependents)', '$60.20'], ['Daily BAH (without dependents)', '$50.90'], ['Difference with dependents', '$279.00'], ['2025 BAH (monthly)', '$1,785.00 (+$21.00 in 2026)'], ['Taxable-equivalent monthly pay', '$2,315.38']]},
          {'inp': {'zip': '32542', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22'},
           'expect': [['Military Housing Area', 'EGLIN AFB, FL (FL056)'], ['Monthly BAH (with dependents)', '$2,433.00'], ['Monthly BAH (without dependents)', '$2,157.00'], ['Annual BAH (with dependents)', '$29,196.00'], ['Annual BAH (without dependents)', '$25,884.00'], ['Daily BAH (with dependents)', '$81.10'], ['Daily BAH (without dependents)', '$71.90'], ['Difference with dependents', '$276.00'], ['2025 BAH (monthly)', '$2,289.00 (+$144.00 in 2026)'], ['Taxable-equivalent monthly pay', '$3,119.23']]},
          {'inp': {'zip': '92136', 'grade': 'O-3', 'dep': 'no', 'taxRate': '22'},
           'expect': [['Military Housing Area', 'SAN DIEGO, CA (CA038)'], ['Monthly BAH (with dependents)', '$4,518.00'], ['Monthly BAH (without dependents)', '$4,248.00'], ['Annual BAH (with dependents)', '$54,216.00'], ['Annual BAH (without dependents)', '$50,976.00'], ['Daily BAH (with dependents)', '$150.60'], ['Daily BAH (without dependents)', '$141.60'], ['Difference with dependents', '$270.00'], ['2025 BAH (monthly)', '$4,245.00 (+$3.00 in 2026)'], ['Taxable-equivalent monthly pay', '$5,446.15']]},
          {'inp': {'zip': '79607', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22', 'rateDate': '2026-01-15'},
           'expect': [['Military Housing Area', 'ABILENE/DYESS AFB, TX (TX270)'], ['Rate in effect', '""" + RATE_OLD_TXT + """'], ['Monthly BAH (with dependents)', '$1,554.00'], ['Monthly BAH (without dependents)', '$1,287.00'], ['Annual BAH (with dependents)', '$18,648.00'], ['Annual BAH (without dependents)', '$15,444.00'], ['Daily BAH (with dependents)', '$51.80'], ['Daily BAH (without dependents)', '$42.90'], ['Difference with dependents', '$267.00'], ['2025 BAH (monthly)', '$1,485.00 (+$69.00 in 2026)'], ['Taxable-equivalent monthly pay', '$1,992.31']]},
          {'inp': {'zip': '79607', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22', 'rateDate': '2026-11-22'},
           'expect': [['Military Housing Area', 'ABILENE/DYESS AFB, TX (TX270)'], ['Rate in effect', '""" + RATE_CUR_TXT + """'], ['Monthly BAH (with dependents)', '$1,872.00'], ['Monthly BAH (without dependents)', '$1,545.00'], ['Annual BAH (with dependents)', '$22,464.00'], ['Annual BAH (without dependents)', '$18,540.00'], ['Daily BAH (with dependents)', '$62.40'], ['Daily BAH (without dependents)', '$51.50'], ['Difference with dependents', '$327.00'], ['2025 BAH (monthly)', '$1,485.00 (+$387.00 in 2026)'], ['Taxable-equivalent monthly pay', '$2,400.00']]},
          {'inp': {'zip': '28310', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22', 'rateDate': '2026-01-15'},
           'expect': [['Military Housing Area', 'FORT BRAGG/POPE, NC (NC182)'], ['Monthly BAH (with dependents)', '$1,806.00'], ['Monthly BAH (without dependents)', '$1,527.00'], ['Annual BAH (with dependents)', '$21,672.00'], ['Annual BAH (without dependents)', '$18,324.00'], ['Daily BAH (with dependents)', '$60.20'], ['Daily BAH (without dependents)', '$50.90'], ['Difference with dependents', '$279.00'], ['2025 BAH (monthly)', '$1,785.00 (+$21.00 in 2026)'], ['Taxable-equivalent monthly pay', '$2,315.38']]},
          {'inp': {'zip': '00601', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22'},
           'expect': [['Monthly BAH', 'No BAH rate for this ZIP code — members stationed here receive the Overseas Housing Allowance (OHA) instead.']]},
          {'inp': {'zip': '99999', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22'},
           'expect': [['Monthly BAH', 'That ZIP code is not in the DTMO 2026 file — check the ZIP and try again.']]"""
src = src[:ti] + NEW_TEST + src[te:]
print("OK test cases (8: 5 existing updated + 3 new)")

open(FN, 'w').write(src)
print("WROTE", FN, "new length", len(src))

# ---- P0-4: keyword-data intro (bah calculator 2026) ----
KFN = 'keyword-data/phase4-keywords.json'
d = json.load(open(KFN))
old_intro = d['bah-calculator']['intro']
assert old_intro.startswith('Use this free BAH calculator to look up your 2026 Basic Allowance'), old_intro[:60]
new_intro = old_intro.replace('Use this free BAH calculator to look up your 2026 Basic Allowance for Housing rate',
                              'Use this free BAH calculator 2026 to look up your Basic Allowance for Housing rate', 1)
assert new_intro != old_intro
d['bah-calculator']['intro'] = new_intro
json.dump(d, open(KFN, 'w'), indent=2, ensure_ascii=False)
print("OK keyword-data intro ->", new_intro[:90])
print("ALL EDITS DONE")
