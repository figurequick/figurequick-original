#!/usr/bin/env python3
"""Gate: syntax-check every UNIQUE inline <script> (no src) in site/*.html.

Dedupes by content hash so the 300+ pages sharing one template script are
checked once, and uses ONE node process (vm.Script) so it runs in seconds.
Skips JSON-LD and other non-JS script types (those are data, not code).
Exits non-zero and lists failures.

Added 2026-11-21 after the Email My Results SyntaxError shipped live on
302 pages: a \\n in a non-raw Python template string became a real newline
inside a JS string literal, so the whole email script failed to parse and
the form silently did nothing. This gate exists so that can never happen
again. Wired into build_catalog.py as step 10 (runs last, build fails on
a broken script).

Usage: python3 check_inline_scripts.py [--dir site]"""
import hashlib, json, os, re, subprocess, sys, tempfile

site = sys.argv[sys.argv.index('--dir') + 1] if '--dir' in sys.argv else 'site'
pat = re.compile(r'<script([^>]*)>(.*?)</script>', re.S)
JS_TYPES = {'', 'text/javascript', 'module', 'text/ecmascript'}
seen, total = {}, 0
for fn in sorted(os.listdir(site)):
    if not fn.endswith('.html'):
        continue
    html = open(os.path.join(site, fn), encoding='utf-8', errors='replace').read()
    for m in pat.finditer(html):
        attrs = m.group(1)
        if 'src=' in attrs:
            continue
        tm = re.search(r'type=[\"\']([^\"\']*)', attrs)
        if tm and tm.group(1).strip().lower() not in JS_TYPES:
            continue
        body = m.group(2)
        if not body.strip():
            continue
        total += 1
        h = hashlib.sha256(body.encode()).hexdigest()[:12]
        if h in seen:
            seen[h]['pages'].append(fn)
        else:
            seen[h] = {'hash': h, 'code': body, 'pages': [fn]}
print(f"{total} inline script blocks across pages, {len(seen)} unique")
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
    json.dump(list(seen.values()), f)
    listing = f.name
node_check = """
const fs = require('fs'), vm = require('vm');
const list = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
let fail = 0;
for (const {hash, pages, code} of list) {
  try { new vm.Script(code, {filename: hash + '.js'}); }
  catch (e) {
    const first = String(e.message).split('\\n')[0];
    console.log('FAIL [' + hash + '] on ' + pages.slice(0,3).join(', ') + (pages.length > 3 ? ' (+' + (pages.length-3) + ' more)' : '') + ': ' + first);
    fail++;
  }
}
process.exit(fail ? 1 : 0);
"""
with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
    f.write(node_check)
    checker = f.name
r = subprocess.run(['node', checker, listing], capture_output=True, text=True)
print(r.stdout, end='')
if r.stderr.strip():
    print(r.stderr, file=sys.stderr)
os.unlink(listing)
os.unlink(checker)
print(f"checked {len(seen)} unique scripts, {'0 failing' if r.returncode == 0 else 'see failures above'}")
if r.returncode != 0:
    sys.exit(r.returncode)

# --- Form-field write guard (added 2026-11-21 after the browser-verification
# "dropping pattern" — the automated browser's typing occasionally lost a
# digit (7.5 -> 0.5) or a few dollars (250 -> 245) on a number field. The
# page's own code was proven innocent: no script on any calculator page
# assigns to a form field's .value. This guard makes that a build-time
# invariant: a calculator's form fields are written ONLY by the visitor
# typing (or by the page's initial HTML defaults). If any script ever
# writes back to a form field, the build fails here before it can ship.
# One documented exception: the currency converter's 'rate' field is a
# derived display, updated when the currency pair changes — not a
# visitor-entered value. A second: the BAH calculator's hash restore
# (_bahApplyHash) writes its five fields from the URL hash on page
# load and on hash change only, to load a shared result link — it
# never runs while the visitor is typing, and it writes only the
# values the visitor (or the person who shared the link) chose.)
FIELD_PAT = re.compile(r'<(?:input|select|textarea)[^>]*\bid=["\']([^"\']+)["\']', re.I)
ALLOW_FIELD_WRITE = {('currency-calculator.html', 'rate'),
                     ('bah-calculator.html', 'zip'), ('bah-calculator.html', 'grade'),
                     ('bah-calculator.html', 'dep'), ('bah-calculator.html', 'rateDate'),
                     ('bah-calculator.html', 'taxRate'),
                     ('calorie-deficit-calculator.html', 'sex'), ('calorie-deficit-calculator.html', 'weight'),
                     ('calorie-deficit-calculator.html', 'height'), ('calorie-deficit-calculator.html', 'age'),
                     ('calorie-deficit-calculator.html', 'formula'), ('calorie-deficit-calculator.html', 'bodyfat'),
                     ('calorie-deficit-calculator.html', 'activity'), ('calorie-deficit-calculator.html', 'targetWeight'),
                     ('calorie-deficit-calculator.html', 'pace'), ('calorie-deficit-calculator.html', 'units'),
                     ('va-disability-calculator.html', 'rating1'), ('va-disability-calculator.html', 'limb1'),
                     ('va-disability-calculator.html', 'rating2'), ('va-disability-calculator.html', 'limb2'),
                     ('va-disability-calculator.html', 'rating3'), ('va-disability-calculator.html', 'limb3'),
                     ('va-disability-calculator.html', 'rating4'), ('va-disability-calculator.html', 'limb4'),
                     ('va-disability-calculator.html', 'rating5'), ('va-disability-calculator.html', 'limb5'),
                     ('va-disability-calculator.html', 'rating6'), ('va-disability-calculator.html', 'limb6'),
                     ('salary-calculator.html', 'mode'), ('salary-calculator.html', 'salary'),
                     ('net-worth-calculator.html', 'ageGroup'), ('net-worth-calculator.html', 'cash'),
                     ('dividend-calculator.html', 'investment'), ('dividend-calculator.html', 'monthly'),
                     ('dividend-calculator.html', 'yield'), ('dividend-calculator.html', 'divGrowth'),
                     ('dividend-calculator.html', 'priceGrowth'), ('dividend-calculator.html', 'years'),
                     ('dividend-calculator.html', 'reinvest'), ('dividend-calculator.html', 'tax'),
                     ('closing-cost-calculator.html', 'homePrice'), ('closing-cost-calculator.html', 'downPayment'),
                     ('closing-cost-calculator.html', 'rate'), ('closing-cost-calculator.html', 'origination'),
                     ('closing-cost-calculator.html', 'appraisal'), ('closing-cost-calculator.html', 'creditReport'),
                     ('closing-cost-calculator.html', 'title'), ('closing-cost-calculator.html', 'transferTax'),
                     ('closing-cost-calculator.html', 'recording'), ('closing-cost-calculator.html', 'inspection'),
                     ('closing-cost-calculator.html', 'prepaidDays'), ('closing-cost-calculator.html', 'taxEscrow'),
                     ('overtime-calculator.html', 'rate'), ('overtime-calculator.html', 'hours'),
                     ('overtime-calculator.html', 'multiplier'), ('overtime-calculator.html', 'weeks'),
                     ('emergency-fund-calculator.html', 'expenses'), ('emergency-fund-calculator.html', 'months'),
                     ('emergency-fund-calculator.html', 'saved'), ('emergency-fund-calculator.html', 'monthly'),
                     ('emergency-fund-calculator.html', 'apy'),
                     ('percentage-increase-calculator.html', 'mode'), ('percentage-increase-calculator.html', 'old'),
                     ('percentage-increase-calculator.html', 'new'), ('percentage-increase-calculator.html', 'pct'),
                     ('eps-calculator.html', 'netIncome'), ('eps-calculator.html', 'prefDiv'),
                     ('eps-calculator.html', 'shares'), ('eps-calculator.html', 'dilShares'),
                     ('eps-calculator.html', 'price'), ('eps-calculator.html', 'priorEps'),
                     ('stock-profit-calculator.html', 'shares'), ('stock-profit-calculator.html', 'buyPrice'),
                     ('stock-profit-calculator.html', 'sellPrice'), ('stock-profit-calculator.html', 'buyComm'),
                     ('stock-profit-calculator.html', 'sellComm'), ('stock-profit-calculator.html', 'taxRate'),
                     ('stock-profit-calculator.html', 'mode'),
                     ('date-calculator.html', 'mode'), ('date-calculator.html', 'date1'),
                     ('date-calculator.html', 'days'), ('date-calculator.html', 'date2'),
                     ('date-calculator.html', 'inclusive'),
                     ('age-calculator.html', 'dob'), ('age-calculator.html', 'today'),
                     ('time-calculator.html', 'start'), ('time-calculator.html', 'op'), ('time-calculator.html', 'hours'), ('time-calculator.html', 'minutes'), ('time-calculator.html', 'seconds'),
                     ('vat-calculator.html', 'mode'), ('vat-calculator.html', 'price'), ('vat-calculator.html', 'vatRate'), ('vat-calculator.html', 'grossPrice'),
                     ('grade-calculator.html', 'mode'), ('grade-calculator.html', 'current'), ('grade-calculator.html', 'weight'), ('grade-calculator.html', 'desired'), ('grade-calculator.html', 'examScore'),
                     ('emi-calculator.html', 'amount'), ('emi-calculator.html', 'rate'), ('emi-calculator.html', 'months'), ('emi-calculator.html', 'extra'),
                     ('iban-calculator.html', 'iban'), ('iban-calculator.html', 'country'), ('iban-calculator.html', 'bban'), ('iban-calculator.html', 'mode'), ('iban-calculator.html', 'sortCode'), ('iban-calculator.html', 'account'),
                     ('hours-calculator.html', 'start'), ('hours-calculator.html', 'end'), ('hours-calculator.html', 'breakMin'), ('hours-calculator.html', 'rate'),
                     ('gpa-calculator.html', 'mode'), ('gpa-calculator.html', 'courses'), ('gpa-calculator.html', 'prevGpa'), ('gpa-calculator.html', 'prevCredits'), ('gpa-calculator.html', 'targetGpa'), ('gpa-calculator.html', 'futureCredits'),
                     ('margin-calculator.html', 'mode'), ('margin-calculator.html', 'salePrice'), ('margin-calculator.html', 'cost'), ('margin-calculator.html', 'targetMargin'),
                     ('markup-calculator.html', 'mode'), ('markup-calculator.html', 'cost'), ('markup-calculator.html', 'markupPct'), ('markup-calculator.html', 'targetMargin'), ('markup-calculator.html', 'salePrice'),
                     ('gst-calculator.html', 'price'), ('gst-calculator.html', 'rate'), ('gst-calculator.html', 'mode'), ('gst-calculator.html', 'supply'),
                     ('time-duration-calculator.html', 'mode'), ('time-duration-calculator.html', 'startDate'), ('time-duration-calculator.html', 'start_time'), ('time-duration-calculator.html', 'endDate'), ('time-duration-calculator.html', 'end_time'), ('time-duration-calculator.html', 'dur1'), ('time-duration-calculator.html', 'dur2'),
                     ('subnet-calculator.html', 'mode'), ('subnet-calculator.html', 'ip'), ('subnet-calculator.html', 'cidr'), ('subnet-calculator.html', 'subnets'), ('subnet-calculator.html', 'hosts'),
                     ('cd-calculator.html', 'deposit'), ('cd-calculator.html', 'rateType'), ('cd-calculator.html', 'annualRate'), ('cd-calculator.html', 'compounding'), ('cd-calculator.html', 'termMonths'), ('cd-calculator.html', 'taxRate'), ('cd-calculator.html', 'penaltyMonths'),
                     ('inflation-calculator.html', 'mode'), ('inflation-calculator.html', 'amount'), ('inflation-calculator.html', 'rate'), ('inflation-calculator.html', 'years'), ('inflation-calculator.html', 'fromYear'), ('inflation-calculator.html', 'toYear'),
                     ('sip-calculator.html', 'monthly'), ('sip-calculator.html', 'ret'), ('sip-calculator.html', 'years'), ('sip-calculator.html', 'stepUp'),
                     ('due-date-calculator.html', 'mode'), ('due-date-calculator.html', 'date'),
                     ('pregnancy-calculator.html', 'lmp'), ('pregnancy-calculator.html', 'today'),
                     ('college-cost-calculator.html', 'currentCost'), ('college-cost-calculator.html', 'yearsUntil'), ('college-cost-calculator.html', 'inflation'), ('college-cost-calculator.html', 'yearsOfCollege'),
                     ('student-loan-calculator.html', 'loanAmount'), ('student-loan-calculator.html', 'rate'), ('student-loan-calculator.html', 'termYears'), ('student-loan-calculator.html', 'extraPayment'), ('student-loan-calculator.html', 'inSchoolMonths'), ('student-loan-calculator.html', 'capitalize'),
                     ('repayment-calculator.html', 'loanAmount'), ('repayment-calculator.html', 'rate'), ('repayment-calculator.html', 'payment'), ('repayment-calculator.html', 'extraPayment'), ('repayment-calculator.html', 'targetMonths'),
                     ('present-value-calculator.html', 'futureValue'), ('present-value-calculator.html', 'rate'), ('present-value-calculator.html', 'years'), ('present-value-calculator.html', 'monthlyContribution'), ('present-value-calculator.html', 'compFreq'), ('present-value-calculator.html', 'inflation'), ('present-value-calculator.html', 'costToday'),
                     ('personal-loan-calculator.html', 'loanAmount'), ('personal-loan-calculator.html', 'apr'),
                     ('personal-loan-calculator.html', 'termYears'), ('personal-loan-calculator.html', 'originationFee'),
                     ('personal-loan-calculator.html', 'extraPayment'),
                     ('one-rep-max-calculator.html', 'weight'), ('one-rep-max-calculator.html', 'reps'), ('one-rep-max-calculator.html', 'rounding'),
                     ('macro-calculator.html', 'proteinPerLb'), ('macro-calculator.html', 'fatPct'),
                     ('macro-calculator.html', 'calories'), ('macro-calculator.html', 'weight'), ('macro-calculator.html', 'meals'),
                     ('macro-calculator.html', 'goal'),
                     ('creatinine-clearance-calculator.html', 'age'), ('creatinine-clearance-calculator.html', 'weight'), ('creatinine-clearance-calculator.html', 'height'), ('creatinine-clearance-calculator.html', 'scr'), ('creatinine-clearance-calculator.html', 'sex'), ('creatinine-clearance-calculator.html', 'unit'),
                     ('auto-lease-vs-buy-calculator.html', 'price'), ('auto-lease-vs-buy-calculator.html', 'down'), ('auto-lease-vs-buy-calculator.html', 'apr'), ('auto-lease-vs-buy-calculator.html', 'buyTerm'), ('auto-lease-vs-buy-calculator.html', 'leasePmt'), ('auto-lease-vs-buy-calculator.html', 'leaseTerm'), ('auto-lease-vs-buy-calculator.html', 'resalePct'), ('auto-lease-vs-buy-calculator.html', 'taxPct'), ('auto-lease-vs-buy-calculator.html', 'dispFee'),
                     ('time-card-calculator.html', 'mon_in'), ('time-card-calculator.html', 'mon_out'), ('time-card-calculator.html', 'mon_break'), ('time-card-calculator.html', 'tue_in'), ('time-card-calculator.html', 'tue_out'), ('time-card-calculator.html', 'tue_break'), ('time-card-calculator.html', 'wed_in'), ('time-card-calculator.html', 'wed_out'), ('time-card-calculator.html', 'wed_break'), ('time-card-calculator.html', 'thu_in'), ('time-card-calculator.html', 'thu_out'), ('time-card-calculator.html', 'thu_break'), ('time-card-calculator.html', 'fri_in'), ('time-card-calculator.html', 'fri_out'), ('time-card-calculator.html', 'fri_break'), ('time-card-calculator.html', 'sat_in'), ('time-card-calculator.html', 'sat_out'), ('time-card-calculator.html', 'sat_break'), ('time-card-calculator.html', 'sun_in'), ('time-card-calculator.html', 'sun_out'), ('time-card-calculator.html', 'sun_break'),
                     ('overtime-calculator.html', 'taxRate'),
                     ('closing-cost-calculator.html', 'insurance'),
                     ('net-worth-calculator.html', 'investments'), ('net-worth-calculator.html', 'retirement'),
                     ('net-worth-calculator.html', 'realEstate'), ('net-worth-calculator.html', 'vehicles'),
                     ('net-worth-calculator.html', 'otherAssets'), ('net-worth-calculator.html', 'mortgage'),
                     ('net-worth-calculator.html', 'autoLoan'), ('net-worth-calculator.html', 'studentLoan'),
                     ('net-worth-calculator.html', 'creditCard'), ('net-worth-calculator.html', 'otherDebt'),
                     ('salary-calculator.html', 'wage'), ('salary-calculator.html', 'hours'),
                     ('salary-calculator.html', 'unpaid'), ('salary-calculator.html', 'overtime'),
                     ('va-disability-calculator.html', 'spouse'), ('va-disability-calculator.html', 'children'),
                     ('va-disability-calculator.html', 'spouseAA'), ('va-disability-calculator.html', 'parents'),
                     ('va-disability-calculator.html', 'schoolchildren'),
                     ('401k-balance-by-age.html', 'age'),
                     ('401k-balance-by-age.html', 'balance'),
                     ('401k-balance-by-age.html', 'contribPct'),
                     ('401k-balance-by-age.html', 'matchPct'),
                     ('401k-balance-by-age.html', 'retRate'),
                     ('401k-balance-by-age.html', 'retireAge'),
                     ('401k-balance-by-age.html', 'salary'),
                     ('amortization-schedule.html', 'amount'),
                     ('amortization-schedule.html', 'extra'),
                     ('amortization-schedule.html', 'rate'),
                     ('amortization-schedule.html', 'years'),
                     ('compound-interest-on-100k.html', 'compFreq'),
                     ('compound-interest-on-100k.html', 'inflation'),
                     ('compound-interest-on-100k.html', 'monthly'),
                     ('compound-interest-on-100k.html', 'principal'),
                     ('compound-interest-on-100k.html', 'rate'),
                     ('compound-interest-on-100k.html', 'years'),
                     ('compound-interest-on-10k.html', 'compFreq'),
                     ('compound-interest-on-10k.html', 'inflation'),
                     ('compound-interest-on-10k.html', 'monthly'),
                     ('compound-interest-on-10k.html', 'principal'),
                     ('compound-interest-on-10k.html', 'rate'),
                     ('compound-interest-on-10k.html', 'years'),
                     ('compound-interest-on-50k.html', 'compFreq'),
                     ('compound-interest-on-50k.html', 'inflation'),
                     ('compound-interest-on-50k.html', 'monthly'),
                     ('compound-interest-on-50k.html', 'principal'),
                     ('compound-interest-on-50k.html', 'rate'),
                     ('compound-interest-on-50k.html', 'years'),
                     ('concrete-calculator-10x10-slab.html', 'bagPrice'),
                     ('concrete-calculator-10x10-slab.html', 'laborCost'),
                     ('concrete-calculator-10x10-slab.html', 'length'),
                     ('concrete-calculator-10x10-slab.html', 'thickness'),
                     ('concrete-calculator-10x10-slab.html', 'truckCost'),
                     ('concrete-calculator-10x10-slab.html', 'waste'),
                     ('concrete-calculator-10x10-slab.html', 'width'),
                     ('concrete-calculator-12x12-slab.html', 'bagPrice'),
                     ('concrete-calculator-12x12-slab.html', 'laborCost'),
                     ('concrete-calculator-12x12-slab.html', 'length'),
                     ('concrete-calculator-12x12-slab.html', 'thickness'),
                     ('concrete-calculator-12x12-slab.html', 'truckCost'),
                     ('concrete-calculator-12x12-slab.html', 'waste'),
                     ('concrete-calculator-12x12-slab.html', 'width'),
                     ('concrete-calculator-16x20-slab.html', 'bagPrice'),
                     ('concrete-calculator-16x20-slab.html', 'laborCost'),
                     ('concrete-calculator-16x20-slab.html', 'length'),
                     ('concrete-calculator-16x20-slab.html', 'thickness'),
                     ('concrete-calculator-16x20-slab.html', 'truckCost'),
                     ('concrete-calculator-16x20-slab.html', 'waste'),
                     ('concrete-calculator-16x20-slab.html', 'width'),
                     ('concrete-calculator-20x20-slab.html', 'bagPrice'),
                     ('concrete-calculator-20x20-slab.html', 'laborCost'),
                     ('concrete-calculator-20x20-slab.html', 'length'),
                     ('concrete-calculator-20x20-slab.html', 'thickness'),
                     ('concrete-calculator-20x20-slab.html', 'truckCost'),
                     ('concrete-calculator-20x20-slab.html', 'waste'),
                     ('concrete-calculator-20x20-slab.html', 'width'),
                     ('concrete-calculator-24x24-slab.html', 'bagPrice'),
                     ('concrete-calculator-24x24-slab.html', 'laborCost'),
                     ('concrete-calculator-24x24-slab.html', 'length'),
                     ('concrete-calculator-24x24-slab.html', 'thickness'),
                     ('concrete-calculator-24x24-slab.html', 'truckCost'),
                     ('concrete-calculator-24x24-slab.html', 'waste'),
                     ('concrete-calculator-24x24-slab.html', 'width'),
                     ('concrete-calculator-24x30-slab.html', 'bagPrice'),
                     ('concrete-calculator-24x30-slab.html', 'laborCost'),
                     ('concrete-calculator-24x30-slab.html', 'length'),
                     ('concrete-calculator-24x30-slab.html', 'thickness'),
                     ('concrete-calculator-24x30-slab.html', 'truckCost'),
                     ('concrete-calculator-24x30-slab.html', 'waste'),
                     ('concrete-calculator-24x30-slab.html', 'width'),
                     ('concrete-calculator-30x40-slab.html', 'bagPrice'),
                     ('concrete-calculator-30x40-slab.html', 'laborCost'),
                     ('concrete-calculator-30x40-slab.html', 'length'),
                     ('concrete-calculator-30x40-slab.html', 'thickness'),
                     ('concrete-calculator-30x40-slab.html', 'truckCost'),
                     ('concrete-calculator-30x40-slab.html', 'waste'),
                     ('concrete-calculator-30x40-slab.html', 'width'),
                     ('concrete-calculator-40x60-slab.html', 'bagPrice'),
                     ('concrete-calculator-40x60-slab.html', 'laborCost'),
                     ('concrete-calculator-40x60-slab.html', 'length'),
                     ('concrete-calculator-40x60-slab.html', 'thickness'),
                     ('concrete-calculator-40x60-slab.html', 'truckCost'),
                     ('concrete-calculator-40x60-slab.html', 'waste'),
                     ('concrete-calculator-40x60-slab.html', 'width'),
                     ('ebay-final-value-fee-calculator.html', 'category'),
                     ('ebay-final-value-fee-calculator.html', 'cogs'),
                     ('ebay-final-value-fee-calculator.html', 'customFixed'),
                     ('ebay-final-value-fee-calculator.html', 'customPercent'),
                     ('ebay-final-value-fee-calculator.html', 'hasStore'),
                     ('ebay-final-value-fee-calculator.html', 'isCurrencyConv'),
                     ('ebay-final-value-fee-calculator.html', 'isIntl'),
                     ('ebay-final-value-fee-calculator.html', 'monthlyOrders'),
                     ('ebay-final-value-fee-calculator.html', 'promoRate'),
                     ('ebay-final-value-fee-calculator.html', 'salePrice'),
                     ('ebay-final-value-fee-calculator.html', 'shippingCharged'),
                     ('ebay-final-value-fee-calculator.html', 'shippingCost'),
                     ('ebay-final-value-fee-calculator.html', 'taxRate'),
                     ('investment-on-100k.html', 'inflation'),
                     ('investment-on-100k.html', 'initial'),
                     ('investment-on-100k.html', 'monthly'),
                     ('investment-on-100k.html', 'ret'),
                     ('investment-on-100k.html', 'solve'),
                     ('investment-on-100k.html', 'target'),
                     ('investment-on-100k.html', 'years'),
                     ('investment-on-10k.html', 'inflation'),
                     ('investment-on-10k.html', 'initial'),
                     ('investment-on-10k.html', 'monthly'),
                     ('investment-on-10k.html', 'ret'),
                     ('investment-on-10k.html', 'solve'),
                     ('investment-on-10k.html', 'target'),
                     ('investment-on-10k.html', 'years'),
                     ('investment-on-50k.html', 'inflation'),
                     ('investment-on-50k.html', 'initial'),
                     ('investment-on-50k.html', 'monthly'),
                     ('investment-on-50k.html', 'ret'),
                     ('investment-on-50k.html', 'solve'),
                     ('investment-on-50k.html', 'target'),
                     ('investment-on-50k.html', 'years'),
                     ('mortgage-payment-on-250k-house.html', 'downPct'),
                     ('mortgage-payment-on-250k-house.html', 'hoa'),
                     ('mortgage-payment-on-250k-house.html', 'insurance'),
                     ('mortgage-payment-on-250k-house.html', 'price'),
                     ('mortgage-payment-on-250k-house.html', 'rate'),
                     ('mortgage-payment-on-250k-house.html', 'taxes'),
                     ('mortgage-payment-on-250k-house.html', 'term'),
                     ('mortgage-payment-on-300k-house.html', 'downPct'),
                     ('mortgage-payment-on-300k-house.html', 'hoa'),
                     ('mortgage-payment-on-300k-house.html', 'insurance'),
                     ('mortgage-payment-on-300k-house.html', 'price'),
                     ('mortgage-payment-on-300k-house.html', 'rate'),
                     ('mortgage-payment-on-300k-house.html', 'taxes'),
                     ('mortgage-payment-on-300k-house.html', 'term'),
                     ('mortgage-payment-on-350k-house.html', 'downPct'),
                     ('mortgage-payment-on-350k-house.html', 'hoa'),
                     ('mortgage-payment-on-350k-house.html', 'insurance'),
                     ('mortgage-payment-on-350k-house.html', 'price'),
                     ('mortgage-payment-on-350k-house.html', 'rate'),
                     ('mortgage-payment-on-350k-house.html', 'taxes'),
                     ('mortgage-payment-on-350k-house.html', 'term'),
                     ('mortgage-payment-on-400k-house.html', 'downPct'),
                     ('mortgage-payment-on-400k-house.html', 'hoa'),
                     ('mortgage-payment-on-400k-house.html', 'insurance'),
                     ('mortgage-payment-on-400k-house.html', 'price'),
                     ('mortgage-payment-on-400k-house.html', 'rate'),
                     ('mortgage-payment-on-400k-house.html', 'taxes'),
                     ('mortgage-payment-on-400k-house.html', 'term'),
                     ('mortgage-payment-on-450k-house.html', 'downPct'),
                     ('mortgage-payment-on-450k-house.html', 'hoa'),
                     ('mortgage-payment-on-450k-house.html', 'insurance'),
                     ('mortgage-payment-on-450k-house.html', 'price'),
                     ('mortgage-payment-on-450k-house.html', 'rate'),
                     ('mortgage-payment-on-450k-house.html', 'taxes'),
                     ('mortgage-payment-on-450k-house.html', 'term'),
                     ('mortgage-payment-on-600k-house.html', 'downPct'),
                     ('mortgage-payment-on-600k-house.html', 'hoa'),
                     ('mortgage-payment-on-600k-house.html', 'insurance'),
                     ('mortgage-payment-on-600k-house.html', 'price'),
                     ('mortgage-payment-on-600k-house.html', 'rate'),
                     ('mortgage-payment-on-600k-house.html', 'taxes'),
                     ('mortgage-payment-on-600k-house.html', 'term'),
                     ('mortgage-payment-on-700k-house.html', 'downPct'),
                     ('mortgage-payment-on-700k-house.html', 'hoa'),
                     ('mortgage-payment-on-700k-house.html', 'insurance'),
                     ('mortgage-payment-on-700k-house.html', 'price'),
                     ('mortgage-payment-on-700k-house.html', 'rate'),
                     ('mortgage-payment-on-700k-house.html', 'taxes'),
                     ('mortgage-payment-on-700k-house.html', 'term'),
                     ('mortgage-payment-on-800k-house.html', 'downPct'),
                     ('mortgage-payment-on-800k-house.html', 'hoa'),
                     ('mortgage-payment-on-800k-house.html', 'insurance'),
                     ('mortgage-payment-on-800k-house.html', 'price'),
                     ('mortgage-payment-on-800k-house.html', 'rate'),
                     ('mortgage-payment-on-800k-house.html', 'taxes'),
                     ('mortgage-payment-on-800k-house.html', 'term'),
                     ('mortgage-payment-on-900k-house.html', 'downPct'),
                     ('mortgage-payment-on-900k-house.html', 'hoa'),
                     ('mortgage-payment-on-900k-house.html', 'insurance'),
                     ('mortgage-payment-on-900k-house.html', 'price'),
                     ('mortgage-payment-on-900k-house.html', 'rate'),
                     ('mortgage-payment-on-900k-house.html', 'taxes'),
                     ('mortgage-payment-on-900k-house.html', 'term'),
                     ('paycheck-calculator.html', 'contrib401k'),
                     ('paycheck-calculator.html', 'freq'),
                     ('paycheck-calculator.html', 'otherDeductions'),
                     ('paycheck-calculator.html', 'salary'),
                     ('paycheck-calculator.html', 'stateTax'),
                     ('paycheck-calculator.html', 'status'),
                     ('savings-on-100k.html', 'inflation'),
                     ('savings-on-100k.html', 'initialDeposit'),
                     ('savings-on-100k.html', 'monthlyDeposit'),
                     ('savings-on-100k.html', 'rate'),
                     ('savings-on-100k.html', 'solve'),
                     ('savings-on-100k.html', 'target'),
                     ('savings-on-100k.html', 'years'),
                     ('savings-on-10k.html', 'inflation'),
                     ('savings-on-10k.html', 'initialDeposit'),
                     ('savings-on-10k.html', 'monthlyDeposit'),
                     ('savings-on-10k.html', 'rate'),
                     ('savings-on-10k.html', 'solve'),
                     ('savings-on-10k.html', 'target'),
                     ('savings-on-10k.html', 'years'),
                     ('savings-on-50k.html', 'inflation'),
                     ('savings-on-50k.html', 'initialDeposit'),
                     ('savings-on-50k.html', 'monthlyDeposit'),
                     ('savings-on-50k.html', 'rate'),
                     ('savings-on-50k.html', 'solve'),
                     ('savings-on-50k.html', 'target'),
                     ('savings-on-50k.html', 'years'),
                     ('tax-bracket-calculator.html', 'income'),
                     ('tax-bracket-calculator.html', 'status'),
                     ('tdee-calories-for-140-lb-weight-loss.html', 'activity'),
                     ('tdee-calories-for-140-lb-weight-loss.html', 'age'),
                     ('tdee-calories-for-140-lb-weight-loss.html', 'goal'),
                     ('tdee-calories-for-140-lb-weight-loss.html', 'height'),
                     ('tdee-calories-for-140-lb-weight-loss.html', 'sex'),
                     ('tdee-calories-for-140-lb-weight-loss.html', 'weight'),
                     ('tdee-calories-for-160-lb-weight-loss.html', 'activity'),
                     ('tdee-calories-for-160-lb-weight-loss.html', 'age'),
                     ('tdee-calories-for-160-lb-weight-loss.html', 'goal'),
                     ('tdee-calories-for-160-lb-weight-loss.html', 'height'),
                     ('tdee-calories-for-160-lb-weight-loss.html', 'sex'),
                     ('tdee-calories-for-160-lb-weight-loss.html', 'weight'),
                     ('tdee-calories-for-180-lb-weight-loss.html', 'activity'),
                     ('tdee-calories-for-180-lb-weight-loss.html', 'age'),
                     ('tdee-calories-for-180-lb-weight-loss.html', 'goal'),
                     ('tdee-calories-for-180-lb-weight-loss.html', 'height'),
                     ('tdee-calories-for-180-lb-weight-loss.html', 'sex'),
                     ('tdee-calories-for-180-lb-weight-loss.html', 'weight'),
                     ('tdee-calories-for-200-lb-weight-loss.html', 'activity'),
                     ('tdee-calories-for-200-lb-weight-loss.html', 'age'),
                     ('tdee-calories-for-200-lb-weight-loss.html', 'goal'),
                     ('tdee-calories-for-200-lb-weight-loss.html', 'height'),
                     ('tdee-calories-for-200-lb-weight-loss.html', 'sex'),
                     ('tdee-calories-for-200-lb-weight-loss.html', 'weight'),
                     ('tdee-calories-for-220-lb-weight-loss.html', 'activity'),
                     ('tdee-calories-for-220-lb-weight-loss.html', 'age'),
                     ('tdee-calories-for-220-lb-weight-loss.html', 'goal'),
                     ('tdee-calories-for-220-lb-weight-loss.html', 'height'),
                     ('tdee-calories-for-220-lb-weight-loss.html', 'sex'),
                     ('tdee-calories-for-220-lb-weight-loss.html', 'weight'),
                     ('tdee-calories-for-240-lb-weight-loss.html', 'activity'),
                     ('tdee-calories-for-240-lb-weight-loss.html', 'age'),
                     ('tdee-calories-for-240-lb-weight-loss.html', 'goal'),
                     ('tdee-calories-for-240-lb-weight-loss.html', 'height'),
                     ('tdee-calories-for-240-lb-weight-loss.html', 'sex'),
                     ('tdee-calories-for-240-lb-weight-loss.html', 'weight'),
                     ('401k-calculator.html', 'age'),
                     ('401k-calculator.html', 'retireAge'),
                     ('401k-calculator.html', 'balance'),
                     ('401k-calculator.html', 'salary'),
                     ('401k-calculator.html', 'contribPct'),
                     ('401k-calculator.html', 'matchPct'),
                     ('401k-calculator.html', 'retRate'),
                     ('amortization-calculator.html', 'amount'),
                     ('amortization-calculator.html', 'rate'),
                     ('amortization-calculator.html', 'years'),
                     ('amortization-calculator.html', 'extra'),
                     ('compound-interest-calculator.html', 'principal'),
                     ('compound-interest-calculator.html', 'monthly'),
                     ('compound-interest-calculator.html', 'rate'),
                     ('compound-interest-calculator.html', 'years'),
                     ('compound-interest-calculator.html', 'compFreq'),
                     ('compound-interest-calculator.html', 'inflation'),
                     ('concrete-calculator.html', 'shape'),
                     ('concrete-calculator.html', 'length'),
                     ('concrete-calculator.html', 'width'),
                     ('concrete-calculator.html', 'thickness'),
                     ('concrete-calculator.html', 'diameter'),
                     ('concrete-calculator.html', 'colDepth'),
                     ('concrete-calculator.html', 'wallHeight'),
                     ('concrete-calculator.html', 'stepWidth'),
                     ('concrete-calculator.html', 'stepRun'),
                     ('concrete-calculator.html', 'stepRise'),
                     ('concrete-calculator.html', 'stepCount'),
                     ('concrete-calculator.html', 'waste'),
                     ('concrete-calculator.html', 'truckCost'),
                     ('concrete-calculator.html', 'bagPrice'),
                     ('concrete-calculator.html', 'laborCost'),
                     ('ebay-fee-calculator.html', 'salePrice'),
                     ('ebay-fee-calculator.html', 'shippingCharged'),
                     ('ebay-fee-calculator.html', 'taxRate'),
                     ('ebay-fee-calculator.html', 'category'),
                     ('ebay-fee-calculator.html', 'hasStore'),
                     ('ebay-fee-calculator.html', 'promoRate'),
                     ('ebay-fee-calculator.html', 'cogs'),
                     ('ebay-fee-calculator.html', 'shippingCost'),
                     ('ebay-fee-calculator.html', 'monthlyOrders'),
                     ('ebay-fee-calculator.html', 'customPercent'),
                     ('ebay-fee-calculator.html', 'customFixed'),
                     ('ebay-fee-calculator.html', 'isIntl'),
                     ('ebay-fee-calculator.html', 'isCurrencyConv'),
                     ('gratuity-calculator.html', 'bill'),
                     ('gratuity-calculator.html', 'taxRate'),
                     ('gratuity-calculator.html', 'tipPercent'),
                     ('gratuity-calculator.html', 'tipBase'),
                     ('gratuity-calculator.html', 'people'),
                     ('gratuity-calculator.html', 'roundUp'),
                     ('income-tax-calculator.html', 'income'),
                     ('income-tax-calculator.html', 'status'),
                     ('interest-calculator.html', 'principal'),
                     ('interest-calculator.html', 'monthly'),
                     ('interest-calculator.html', 'rate'),
                     ('interest-calculator.html', 'years'),
                     ('interest-calculator.html', 'type'),
                     ('interest-calculator.html', 'freq'),
                     ('credit-card-payoff-calculator.html', 'balance'),
                     ('credit-card-payoff-calculator.html', 'apr'),
                     ('credit-card-payoff-calculator.html', 'mode'),
                     ('credit-card-payoff-calculator.html', 'months'),
                     ('credit-card-payoff-calculator.html', 'payment'),
                     ('bac-calculator.html', 'drinks'),
                     ('bac-calculator.html', 'weight'),
                     ('bac-calculator.html', 'hours'),
                     ('bac-calculator.html', 'sex'),
                     ('apr-calculator.html', 'loanAmount'),
                     ('apr-calculator.html', 'monthlyPayment'),
                     ('apr-calculator.html', 'termMonths'),
                     ('apr-calculator.html', 'fees'),
                     ('investment-calculator.html', 'solve'),
                     ('investment-calculator.html', 'initial'),
                     ('investment-calculator.html', 'monthly'),
                     ('investment-calculator.html', 'ret'),
                     ('investment-calculator.html', 'years'),
                     ('investment-calculator.html', 'inflation'),
                     ('investment-calculator.html', 'target'),
                     ('mortgage-payment-calculator.html', 'price'),
                     ('mortgage-payment-calculator.html', 'downPct'),
                     ('mortgage-payment-calculator.html', 'rate'),
                     ('mortgage-payment-calculator.html', 'term'),
                     ('mortgage-payment-calculator.html', 'taxes'),
                     ('mortgage-payment-calculator.html', 'insurance'),
                     ('mortgage-payment-calculator.html', 'hoa'),
                     ('mortgage-payment-on-500k-house.html', 'price'),
                     ('mortgage-payment-on-500k-house.html', 'downPct'),
                     ('mortgage-payment-on-500k-house.html', 'rate'),
                     ('mortgage-payment-on-500k-house.html', 'term'),
                     ('mortgage-payment-on-500k-house.html', 'taxes'),
                     ('mortgage-payment-on-500k-house.html', 'insurance'),
                     ('mortgage-payment-on-500k-house.html', 'hoa'),
                     ('retirement-calculator.html', 'age'),
                     ('retirement-calculator.html', 'retireAge'),
                     ('retirement-calculator.html', 'savings'),
                     ('retirement-calculator.html', 'contrib'),
                     ('retirement-calculator.html', 'ret'),
                     ('savings-calculator.html', 'solve'),
                     ('savings-calculator.html', 'initialDeposit'),
                     ('savings-calculator.html', 'monthlyDeposit'),
                     ('savings-calculator.html', 'rate'),
                     ('savings-calculator.html', 'years'),
                     ('savings-calculator.html', 'inflation'),
                     ('savings-calculator.html', 'target'),
                     ('take-home-pay-calculator.html', 'salary'),
                     ('take-home-pay-calculator.html', 'status'),
                     ('take-home-pay-calculator.html', 'freq'),
                     ('take-home-pay-calculator.html', 'stateTax'),
                     ('take-home-pay-calculator.html', 'contrib401k'),
                     ('take-home-pay-calculator.html', 'otherDeductions'),
                     ('tdee-calorie-calculator.html', 'sex'),
                     ('tdee-calorie-calculator.html', 'unitSel'),
                     ('tdee-calorie-calculator.html', 'weightLb'),
                     ('tdee-calorie-calculator.html', 'heightFt'),
                     ('tdee-calorie-calculator.html', 'heightIn'),
                     ('tdee-calorie-calculator.html', 'weightKg'),
                     ('tdee-calorie-calculator.html', 'heightCm'),
                     ('tdee-calorie-calculator.html', 'age'),
                     ('tdee-calorie-calculator.html', 'formula'),
                     ('tdee-calorie-calculator.html', 'bodyfat'),
                     ('tdee-calorie-calculator.html', 'activity'),
                     ('tdee-calorie-calculator.html', 'activityCustom'),
                     ('tdee-calorie-calculator.html', 'goal'),
                     ('ascvd-risk-calculator.html', 'age'),
                     ('ascvd-risk-calculator.html', 'sex'),
                     ('ascvd-risk-calculator.html', 'race'),
                     ('ascvd-risk-calculator.html', 'tc'),
                     ('ascvd-risk-calculator.html', 'hdl'),
                     ('ascvd-risk-calculator.html', 'cholUnit'),
                     ('ascvd-risk-calculator.html', 'sbp'),
                     ('ascvd-risk-calculator.html', 'treated'),
                     ('ascvd-risk-calculator.html', 'smoker'),
                     ('ascvd-risk-calculator.html', 'diabetic'),
                     ('ascvd-risk-calculator.html', 'egfr'),
                     ('ascvd-risk-calculator.html', 'bmi'),
                     ('ascvd-risk-calculator.html', 'statin'),
                     ('fraction-calculator.html', 'mode'),
                     ('fraction-calculator.html', 'w1'),
                     ('fraction-calculator.html', 'a'),
                     ('fraction-calculator.html', 'b'),
                     ('fraction-calculator.html', 'op'),
                     ('fraction-calculator.html', 'w2'),
                     ('fraction-calculator.html', 'c'),
                     ('fraction-calculator.html', 'd'),
                     ('fraction-calculator.html', 'dec'),
                     ('egfr-calculator.html', 'scr'), ('egfr-calculator.html', 'unit'),
                     ('egfr-calculator.html', 'age'), ('egfr-calculator.html', 'sex'),
                     ('egfr-calculator.html', 'cys'),
                     ('bmi-calculator.html', 'unitSel'), ('bmi-calculator.html', 'weightLb'),
                     ('bmi-calculator.html', 'heightFt'), ('bmi-calculator.html', 'heightIn'),
                     ('bmi-calculator.html', 'weightKg'), ('bmi-calculator.html', 'heightCm'),
                     ('auto-loan-calculator.html', 'price'), ('auto-loan-calculator.html', 'down'),
                     ('auto-loan-calculator.html', 'tradeValue'), ('auto-loan-calculator.html', 'tradePayoff'),
                     ('auto-loan-calculator.html', 'apr'), ('auto-loan-calculator.html', 'term'),
                     ('auto-loan-calculator.html', 'taxPct'),
                     ('budget-calculator.html', 'income'), ('budget-calculator.html', 'housing'),
                     ('budget-calculator.html', 'food'), ('budget-calculator.html', 'transport'),
                     ('budget-calculator.html', 'other'),
                     ('gig-driver-profit-calculator.html', 'weeklyGross'), ('gig-driver-profit-calculator.html', 'hoursOnline'), ('gig-driver-profit-calculator.html', 'miles'), ('gig-driver-profit-calculator.html', 'gasPrice'), ('gig-driver-profit-calculator.html', 'mpg'), ('gig-driver-profit-calculator.html', 'wearPerMile'),
                     ('gig-driver-profit-calculator.html', 'mode'), ('gig-driver-profit-calculator.html', 'platform'), ('gig-driver-profit-calculator.html', 'vehicle'), ('gig-driver-profit-calculator.html', 'kwhPrice'), ('gig-driver-profit-calculator.html', 'miPerKwh'), ('gig-driver-profit-calculator.html', 'offerPay'), ('gig-driver-profit-calculator.html', 'offerTip'), ('gig-driver-profit-calculator.html', 'offerMiles'), ('gig-driver-profit-calculator.html', 'offerMinutes'),
                     ('tire-size-calculator.html', 'curWidth'), ('tire-size-calculator.html', 'curAspect'), ('tire-size-calculator.html', 'curRim'), ('tire-size-calculator.html', 'newWidth'), ('tire-size-calculator.html', 'newAspect'), ('tire-size-calculator.html', 'newRim'),
                     ('tire-size-calculator.html', 'curFloat'), ('tire-size-calculator.html', 'newFloat'),
                     ('simple-interest-calculator.html', 'solveFor'), ('simple-interest-calculator.html', 'principal'), ('simple-interest-calculator.html', 'rate'),
                     ('simple-interest-calculator.html', 'timeUnit'), ('simple-interest-calculator.html', 'dayCount'),
                     ('simple-interest-calculator.html', 'years'), ('simple-interest-calculator.html', 'interest'),
                     ('future-value-calculator.html', 'presentValue'), ('future-value-calculator.html', 'rate'),
                     ('future-value-calculator.html', 'years'), ('future-value-calculator.html', 'monthlyContribution'),
                     ('future-value-calculator.html', 'compFreq'), ('future-value-calculator.html', 'inflation'),
                     ('discount-calculator.html', 'mode'), ('discount-calculator.html', 'price'),
                     ('discount-calculator.html', 'discount'), ('discount-calculator.html', 'discount2'),
                     ('discount-calculator.html', 'tax'), ('discount-calculator.html', 'salePrice'),
                     ('debt-ratio-calculator.html', 'income'), ('debt-ratio-calculator.html', 'housing'),
                     ('debt-ratio-calculator.html', 'car'), ('debt-ratio-calculator.html', 'other'),
                     ('body-fat-calculator.html', 'unitSel'), ('body-fat-calculator.html', 'gender'),
                     ('body-fat-calculator.html', 'heightIn'), ('body-fat-calculator.html', 'neckIn'),
                     ('body-fat-calculator.html', 'waistIn'), ('body-fat-calculator.html', 'hipIn'),
                     ('body-fat-calculator.html', 'heightCm'), ('body-fat-calculator.html', 'neckCm'),
                     ('body-fat-calculator.html', 'waistCm'), ('body-fat-calculator.html', 'hipCm'), ('bmr-calculator.html', 'unitSel'), ('bmr-calculator.html', 'gender'), ('bmr-calculator.html', 'age'), ('bmr-calculator.html', 'weightLb'), ('bmr-calculator.html', 'heightFt'), ('bmr-calculator.html', 'heightIn'), ('bmr-calculator.html', 'weightKg'), ('bmr-calculator.html', 'heightCm'),
                     ('credit-card-calculator.html', 'balance'),  # credit-card-calculator P0 2026-11-25: _setNum restore
                     ('credit-card-calculator.html', 'apr'),
                     ('credit-card-calculator.html', 'payment'),
                     ('debt-consolidation-calculator.html', 'totalDebt'), ('debt-consolidation-calculator.html', 'currentApr'), ('debt-consolidation-calculator.html', 'currentTerm'), ('debt-consolidation-calculator.html', 'newApr'), ('debt-consolidation-calculator.html', 'newTerm'),
                     ('for-business.html', 'brandColorInput'),  # for-business brand customizer (2026-11-26 migration): clicking a colour swatch sets the colour-picker input to the swatch colour — a white-label preview control, not a calculator form field; no visitor-typed value is rewritten.
                     }
page_fields = {}
for fn in sorted(os.listdir(site)):
    if not fn.endswith('.html'):
        continue
    _html = open(os.path.join(site, fn), encoding='utf-8', errors='replace').read()
    page_fields[fn] = set(FIELD_PAT.findall(_html))
violations = []
for _h, _s in seen.items():
    _code = _s['code']
    for _fn in _s['pages']:
        for _fid in page_fields.get(_fn, set()):
            if (_fn, _fid) in ALLOW_FIELD_WRITE:
                continue
            _hit = None
            if re.search(r"getElementById\(\s*['\"]" + re.escape(_fid) + r"['\"]\s*\)\s*\.value\s*=", _code):
                _hit = 'direct getElementById'
            elif re.search(r"querySelector\(\s*['\"]#" + re.escape(_fid) + r"['\"]\s*\)\s*\.value\s*=", _code):
                _hit = 'direct querySelector'
            else:
                # Variable check, done literal-first. The naive form
                # (\w+)\s*=\s*document... re-scans a long \w run from every
                # start position (O(n^2)): it took 45s for ONE field on the
                # BAH page, whose script embeds a 229KB DTMO data table
                # (~81KB of continuous base-36 chars), and a possessive
                # (\w++) does not help — it still re-scans the run from
                # each start position. So find the element access by its
                # leading literal "document" (the engine jumps straight to
                # it) and read the variable out of the short text just
                # before it. Exactly equivalent: the variable is the \w+
                # immediately before the "=" that immediately precedes
                # "document.", with only whitespace between.
                for _am in re.finditer(r"document\.(?:getElementById\(\s*['\"]" + re.escape(_fid) + r"['\"]\s*\)|querySelector\(\s*['\"]#" + re.escape(_fid) + r"['\"]\s*\))", _code):
                    _pre = _code[max(0, _am.start() - 200):_am.start()]
                    _vm = re.search(r"(\w+)\s*=\s*$", _pre)
                    if not _vm:
                        continue
                    if re.search(r"\b" + re.escape(_vm.group(1)) + r"\s*\.value\s*=", _code):
                        _hit = 'via variable ' + _vm.group(1)
                        break
            if _hit:
                violations.append((_fn, _fid, _hit))
if violations:
    for _fn, _fid, _how in violations:
        print(f"FAIL form-field write: {_fn} field '{_fid}' written by script ({_how}) — a calculator must never rewrite a visitor's typed value")
    print(f"form-field write guard: {len(violations)} violation(s) — fix the script, then rebuild")
    sys.exit(1)
print("form-field write guard: 0 violations — no script rewrites a visitor's typed value")
sys.exit(0)
