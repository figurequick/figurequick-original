#!/usr/bin/env python3
"""P1 edits for the BAH Calculator (audit seo-audit-bah-calculator-2026-11-22.md).
Run from ~/workspace/feepilot-calcvault.
Edits build_catalog.py (BAH spec + NEXT_STEPS + VA mortgage guide),
pillar-sources.json (BAH methodology override: maintainer + DTMO SHA-256),
and check_inline_scripts.py (guard exception for the BAH hash restore).
All edits assert their anchor is unique before replacing.
"""
import json

ROOT = '/home/hatch/workspace/feepilot-calcvault/'
src = open(ROOT + 'build_catalog.py').read()

def rep_once(old, new, what):
    global src
    n = src.count(old)
    assert n == 1, "%s: anchor found %dx (want 1): %r" % (what, n, old[:90])
    src = src.replace(old, new, 1)
    print('OK', what)

# ---- P1-11: NEXT_STEPS — BAH gains va-mortgage (replaces mortgage-payment);
# va-mortgage gains a curated list headed by bah. ----
rep_once(
    "    'bah-calculator': ['salary-calculator', 'take-home-pay-calculator', 'income-tax-calculator', 'mortgage-payment-calculator'],",
    "    'bah-calculator': ['salary-calculator', 'take-home-pay-calculator', 'income-tax-calculator', 'va-mortgage-calculator'],\n    'va-mortgage-calculator': ['bah-calculator', 'mortgage-payment-calculator', 'house-affordability-calculator', 'down-payment-calculator'],",
    "NEXT_STEPS bah + va-mortgage")

# ---- P1-9: SoftwareApplication + HowTo schema (mortgage precedent) ----
EXTRA_SCHEMA = r"""'extra_schema': [{'\u0040type': 'SoftwareApplication', 'name': 'BAH Calculator 2026', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web browser', 'url': 'https://figurequick.com/bah-calculator.html', 'offers': {'\u0040type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': {'\u0040type': 'Organization', 'name': 'FigureQuick', 'url': 'https://figurequick.com/'}},
   {'\u0040type': 'HowTo', 'name': 'How to look up your BAH rate', 'step': [{'\u0040type': 'HowToStep', 'text': 'Enter your duty-station ZIP code — it is matched to a Military Housing Area in DTMO’s 2026 file.'}, {'\u0040type': 'HowToStep', 'text': 'Select your pay grade and dependency status to pick the rate for your grade in that area.'}, {'\u0040type': 'HowToStep', 'text': 'Read your monthly, annual, and daily BAH, plus the 2025 rate for comparison.'}]}],"""
rep_once("['32', '32%']]}],\n 'js': r'''", EXTRA_SCHEMA + "\n 'js': r'''", "extra_schema SoftwareApplication+HowTo")

# ---- P1-8 + P1-7: hash restore / hide helper / setup code (after calc) ----
SETUP_CODE = r"""
// P1-8: shareable result link. The URL hash carries the lookup (zip, grade,
// dep, taxRate, rateDate); opening a link with a hash restores the form and
// calculates, and every successful calculation rewrites the hash so the
// address bar always matches the result shown. Browsers do not send the
// hash to the server.
function _bahApplyHash(){
  if (typeof document === 'undefined' || typeof window === 'undefined' || !window.location) return;
  var h = String(window.location.hash || '');
  if (h.charAt(0) === '#') h = h.slice(1);
  if (!h) return;
  var p = {};
  try { var ps = new URLSearchParams(h); ps.forEach(function(v, k){ p[k] = v; }); } catch(_e){ return; }
  if (p.zip && /^\d{5}$/.test(p.zip)) { var ze = document.getElementById('zip'); if (ze) ze.value = p.zip; }
  if (p.grade && BAH_GRADES.indexOf(p.grade) >= 0) { var ge = document.getElementById('grade'); if (ge) ge.value = p.grade; }
  if (p.dep === 'yes' || p.dep === 'no') { var de = document.getElementById('dep'); if (de) de.value = p.dep; }
  if (p.taxRate && ['10','12','22','24','32'].indexOf(p.taxRate) >= 0) { var te = document.getElementById('taxRate'); if (te) te.value = p.taxRate; }
  if (p.rateDate && /^\d{4}-\d{2}-\d{2}$/.test(p.rateDate)) { var re = document.getElementById('rateDate'); if (re) re.value = p.rateDate; }
}
function _bahHideExtras(){
  if (typeof document === 'undefined') return;
  var hc = document.getElementById('bahHowCalc'); if (hc) { hc.innerHTML = ''; hc.style.display = 'none'; }
  var sb = document.getElementById('bahShareBtn'); if (sb) sb.style.display = 'none';
}
if (typeof document !== 'undefined' && typeof window !== 'undefined') {
  // P1-7: "How this was calculated" block + P1-8 share button, placed after
  // the results. They are filled/shown by calc() on a successful lookup.
  var _bahRes = document.getElementById('results');
  if (_bahRes && _bahRes.parentNode) {
    var _bahHc = document.createElement('div');
    _bahHc.id = 'bahHowCalc';
    _bahHc.style.display = 'none';
    _bahRes.parentNode.insertBefore(_bahHc, _bahRes.nextSibling);
    var _bahSb = document.createElement('button');
    _bahSb.type = 'button';
    _bahSb.id = 'bahShareBtn';
    _bahSb.className = 'calc-btn secondary';
    _bahSb.textContent = 'Copy link to this result';
    _bahSb.style.display = 'none';
    _bahRes.parentNode.insertBefore(_bahSb, _bahHc.nextSibling);
    _bahSb.addEventListener('click', function(){
      var u = window.location.href;
      var done = function(){ _bahSb.textContent = 'Link copied!'; setTimeout(function(){ _bahSb.textContent = 'Copy link to this result'; }, 2000); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(u).then(done).catch(function(){ done(); }); }
      else { var ta = document.createElement('textarea'); ta.value = u; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(_e){} document.body.removeChild(ta); done(); }
    });
  }
  _bahApplyHash();
  window.addEventListener('hashchange', function(){ _bahApplyHash(); var b = document.getElementById('calcBtn'); if (b) b.click(); });
}"""
rep_once("  return rows;\n}\n''',\n 'how': '''<p>Basic Allowance for Housing (BAH)",
         "  return rows;\n}\n" + SETUP_CODE + "\n''',\n 'how': '''<p>Basic Allowance for Housing (BAH)",
         "hash/share/how-calc setup after calc")

# ---- P1-7 + P1-8: calc error paths hide the extras ----
rep_once("if (zip.length !== 5) return [['Monthly BAH', 'Enter a 5-digit duty-station ZIP code.']];",
         "if (zip.length !== 5) { _bahHideExtras(); return [['Monthly BAH', 'Enter a 5-digit duty-station ZIP code.']]; }",
         "calc error path: short ZIP hides extras")
rep_once("if (idx < 0) return [['Monthly BAH', 'That ZIP code is not in the DTMO 2026 file — check the ZIP and try again.']];",
         "if (idx < 0) { _bahHideExtras(); return [['Monthly BAH', 'That ZIP code is not in the DTMO 2026 file — check the ZIP and try again.']]; }",
         "calc error path: ZIP not found hides extras")
rep_once("if (!rates || rates[0] === 0) return [['Monthly BAH', 'No BAH rate for this ZIP code — members stationed here receive the Overseas Housing Allowance (OHA) instead.']];",
         "if (!rates || rates[0] === 0) { _bahHideExtras(); return [['Monthly BAH', 'No BAH rate for this ZIP code — members stationed here receive the Overseas Housing Allowance (OHA) instead.']]; }",
         "calc error path: OHA hides extras")

# ---- P1-7 + P1-8: calc success path — hash sync + how-calc + share button ----
SUCCESS_CODE = r"""
  // P1-8: keep the URL hash in sync with the lookup shown, so the address
  // bar is always a shareable link to this exact result.
  if (typeof window !== 'undefined' && window.history && window.history.replaceState) {
    var _hh = '#zip=' + zip + '&grade=' + BAH_GRADES[gi] + '&dep=' + (dep ? 'yes' : 'no') + '&taxRate=' + tr + (rd ? '&rateDate=' + rd : '');
    try { window.history.replaceState(null, '', _hh); } catch(_e){}
  }
  // P1-7: "How this was calculated" — the lookup chain for this result.
  if (typeof document !== 'undefined') {
    var _hc = document.getElementById('bahHowCalc');
    if (_hc) {
      var _s2 = 'Pay grade ' + BAH_GRADES[gi] + ', ' + (dep ? 'with dependents' : 'without dependents') + ', picks the rate for that grade and dependency status in area ' + mha + ': ' + money(mine) + ' a month.';
      if (hasDate) _s2 = 'Rate date ' + fmtDate(parseDate(rd)) + ' selects the TX270 rates in effect on that date — ' + (useOld ? 'the original rates, before the May 16 increase' : 'the current rates, after the May 16 increase') + ' — and ' + _s2.charAt(0).toLowerCase() + _s2.slice(1);
      _hc.innerHTML = '<h3>How this was calculated</h3><ol>' +
        '<li>ZIP code ' + zip + ' is matched to Military Housing Area ' + mha + ' — ' + (BAH_NAMES[mha] || mha) + ' — in DTMO\u2019s 2026 ZIP-to-area file.</li>' +
        '<li>' + _s2 + '</li>' +
        '<li>The annual rate (' + money(mine * 12) + '), the daily rate (' + money(mine / 30) + ', the monthly rate \u00f7 30), and the taxable-equivalent pay (' + money(mine / (1 - tr / 100)) + ' at a ' + tr + '% marginal tax rate) are calculated from that monthly rate.</li>' +
        '</ol>';
      _hc.style.display = '';
    }
    var _sb = document.getElementById('bahShareBtn');
    if (_sb) _sb.style.display = '';
  }"""
rep_once("  rows.push(['All pay grades in this area', {table: {headers: ['Pay grade', 'With dependents', 'Without dependents'], rows: trows}, collapseKeep: [gi, -1], collapseLabel: 'pay grades'}]);\n  return rows;\n}",
         "  rows.push(['All pay grades in this area', {table: {headers: ['Pay grade', 'With dependents', 'Without dependents'], rows: trows}, collapseKeep: [gi, -1], collapseLabel: 'pay grades'}]);" + SUCCESS_CODE + "\n  return rows;\n}",
         "calc success path: hash sync + how-calc + share button")

# ---- P1-6: popular duty station areas table (after the 3-row table) ----
POPULAR_TABLE = """<h2>Popular duty station areas</h2>
<p>The ten largest duty station areas, with the 2026 monthly rate for an E-5 and an O-3 with dependents. Follow a ZIP code to load that area in the calculator above.</p>
<table>
<tr><th>Duty station</th><th>Military Housing Area</th><th>ZIP code</th><th>E-5 with dependents, monthly</th><th>O-3 with dependents, monthly</th></tr>
<tr><td>San Diego, CA</td><td>CA038</td><td><a href='/bah-calculator#zip=92136&amp;grade=E-5&amp;dep=yes'>92136</a></td><td>$3,975.00</td><td>$4,518.00</td></tr>
<tr><td>Norfolk/Portsmouth, VA</td><td>VA298</td><td><a href='/bah-calculator#zip=23511&amp;grade=E-5&amp;dep=yes'>23511</a></td><td>$2,430.00</td><td>$2,694.00</td></tr>
<tr><td>Fort Bragg/Pope, NC</td><td>NC182</td><td><a href='/bah-calculator#zip=28310&amp;grade=E-5&amp;dep=yes'>28310</a></td><td>$1,806.00</td><td>$2,175.00</td></tr>
<tr><td>Fort Campbell, KY</td><td>KY106</td><td><a href='/bah-calculator#zip=42223&amp;grade=E-5&amp;dep=yes'>42223</a></td><td>$1,815.00</td><td>$2,496.00</td></tr>
<tr><td>Fort Hood, TX</td><td>TX286</td><td><a href='/bah-calculator#zip=76544&amp;grade=E-5&amp;dep=yes'>76544</a></td><td>$1,695.00</td><td>$2,340.00</td></tr>
<tr><td>Washington, DC</td><td>DC053</td><td><a href='/bah-calculator#zip=22202&amp;grade=E-5&amp;dep=yes'>22202</a></td><td>$3,132.00</td><td>$4,020.00</td></tr>
<tr><td>Colorado Springs, CO</td><td>CO046</td><td><a href='/bah-calculator#zip=80913&amp;grade=E-5&amp;dep=yes'>80913</a></td><td>$2,358.00</td><td>$2,595.00</td></tr>
<tr><td>Jacksonville, FL</td><td>FL058</td><td><a href='/bah-calculator#zip=32212&amp;grade=E-5&amp;dep=yes'>32212</a></td><td>$2,181.00</td><td>$2,364.00</td></tr>
<tr><td>Honolulu, HI</td><td>HI408</td><td><a href='/bah-calculator#zip=96818&amp;grade=E-5&amp;dep=yes'>96818</a></td><td>$3,663.00</td><td>$4,428.00</td></tr>
<tr><td>Seattle, WA</td><td>WA309</td><td><a href='/bah-calculator#zip=98108&amp;grade=E-5&amp;dep=yes'>98108</a></td><td>$3,135.00</td><td>$4,215.00</td></tr>
</table>"""
rep_once("<tr><td>San Diego, CA (ZIP 92136)</td><td>CA038</td><td>$3,975.00</td><td>$47,700.00</td></tr>\n</table>\n<h2>Worked example: Fort Bragg, 2026</h2>",
         "<tr><td>San Diego, CA (ZIP 92136)</td><td>CA038</td><td>$3,975.00</td><td>$47,700.00</td></tr>\n</table>\n" + POPULAR_TABLE + "\n<h2>Worked example: Fort Bragg, 2026</h2>",
         "popular-areas table")

# ---- P1-10: Sources paragraph gains the 2025 file ----
rep_once("<p>Sources: Defense Travel Management Office, BAH-ASCII-2026.zip (ZIP code to Military Housing Area file and 2026 rate tables);",
         "<p>Sources: Defense Travel Management Office, BAH-ASCII-2026.zip (ZIP code to Military Housing Area file and 2026 rate tables) and BAH-ASCII-2025.zip (2025 rate tables);",
         "Sources paragraph: 2025 file")

# ---- P1-11: BAH guide gains a VA mortgage link (LES section) ----
rep_once("your finance office can confirm which one applies.</p>",
         "your finance office can confirm which one applies. Your BAH is the housing allowance that sets how much home you can afford — the <a href='/va-mortgage-calculator'>VA Mortgage Calculator</a> works out the monthly payment on a VA loan.</p>",
         "BAH guide: VA mortgage link")

# ---- P1-11: VA mortgage guide gains a BAH link ----
rep_once("monthly principal and interest is $2,449.76, with no PMI.</p>''',",
         "monthly principal and interest is $2,449.76, with no PMI.</p>\n<p>Your BAH is the housing allowance that sets how much home you can afford — the <a href='/bah-calculator'>BAH Calculator</a> looks up your 2026 rate by duty-station ZIP code and pay grade.</p>''',",
         "VA mortgage guide: BAH link")

# ---- New test cases: two popular areas (Norfolk E-5, Honolulu O-3) ----
NEW_TESTS = """          {'inp': {'zip': '23511', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22'},
           'expect': [['Military Housing Area', 'NORFOLK/PORTSMOUTH, VA (VA298)'], ['Monthly BAH (with dependents)', '$2,430.00'], ['Monthly BAH (without dependents)', '$1,908.00'], ['Annual BAH (with dependents)', '$29,160.00'], ['Annual BAH (without dependents)', '$22,896.00'], ['Daily BAH (with dependents)', '$81.00'], ['Daily BAH (without dependents)', '$63.60'], ['Difference with dependents', '$522.00'], ['2025 BAH (monthly)', '$2,325.00 (+$105.00 in 2026)'], ['Taxable-equivalent monthly pay', '$3,115.38']]},
          {'inp': {'zip': '96818', 'grade': 'O-3', 'dep': 'no', 'taxRate': '22'},
           'expect': [['Military Housing Area', 'HONOLULU COUNTY, HI (HI408)'], ['Monthly BAH (with dependents)', '$4,428.00'], ['Monthly BAH (without dependents)', '$3,819.00'], ['Annual BAH (with dependents)', '$53,136.00'], ['Annual BAH (without dependents)', '$45,828.00'], ['Daily BAH (with dependents)', '$147.60'], ['Daily BAH (without dependents)', '$127.30'], ['Difference with dependents', '$609.00'], ['2025 BAH (monthly)', '$3,654.00 (+$165.00 in 2026)'], ['Taxable-equivalent monthly pay', '$4,896.15']]},
"""
rep_once("          {'inp': {'zip': '00601', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22'},",
         NEW_TESTS + "          {'inp': {'zip': '00601', 'grade': 'E-5', 'dep': 'yes', 'taxRate': '22'},",
         "new test cases (Norfolk, Honolulu)")

open(ROOT + 'build_catalog.py', 'w').write(src)
print('WROTE build_catalog.py new length', len(src))

# ---- P1-10: methodology override — maintainer + DTMO SHA-256 fingerprints ----
ps_path = ROOT + 'pillar-sources.json'
ps = json.load(open(ps_path))
old_ov = ps['overrides']['bah-calculator']
assert old_ov.endswith('Rates verified against the DTMO file November 22, 2026.'), 'BAH override ending changed: %r' % old_ov[-80:]
new_ov = old_ov + " Maintained by Jacob Levy. DTMO archive fingerprints (SHA-256): BAH-ASCII-2026.zip 5446fed831e125c23cc6a407dcde4cae541f108e90ac852aaadeec0aa11e515f; BAH-ASCII-2025.zip 32d18c4220e88d3721a3519dada57ef95b605538369ce07aaa90d9e32efe758a."
ps['overrides']['bah-calculator'] = new_ov
json.dump(ps, open(ps_path, 'w'), indent=2, ensure_ascii=False)
print('OK methodology override (maintainer + SHA-256)')

# ---- Guard exception: BAH hash restore writes the 5 form fields on load /
# hash change only (opening a shared result link), never while typing. ----
guard_path = ROOT + 'check_inline_scripts.py'
g = open(guard_path).read()
old_allow = "ALLOW_FIELD_WRITE = {('currency-calculator.html', 'rate')}"
assert g.count(old_allow) == 1, 'guard allow-list anchor found %dx' % g.count(old_allow)
new_allow = ("ALLOW_FIELD_WRITE = {('currency-calculator.html', 'rate'),\n"
             "                     ('bah-calculator.html', 'zip'), ('bah-calculator.html', 'grade'),\n"
             "                     ('bah-calculator.html', 'dep'), ('bah-calculator.html', 'rateDate'),\n"
             "                     ('bah-calculator.html', 'taxRate')}")
g = g.replace(old_allow, new_allow, 1)
old_comment = ("# One documented exception: the currency converter's 'rate' field is a\n"
               "# derived display, updated when the currency pair changes — not a\n"
               "# visitor-entered value.)")
assert g.count(old_comment) == 1, 'guard comment anchor found %dx' % g.count(old_comment)
new_comment = ("# One documented exception: the currency converter's 'rate' field is a\n"
               "# derived display, updated when the currency pair changes — not a\n"
               "# visitor-entered value. A second: the BAH calculator's hash restore\n"
               "# (_bahApplyHash) writes its five fields from the URL hash on page\n"
               "# load and on hash change only, to load a shared result link — it\n"
               "# never runs while the visitor is typing, and it writes only the\n"
               "# values the visitor (or the person who shared the link) chose.)")
g = g.replace(old_comment, new_comment, 1)
open(guard_path, 'w').write(g)
print('OK guard exception (BAH hash restore, 5 fields)')
print('ALL P1 EDITS DONE')
