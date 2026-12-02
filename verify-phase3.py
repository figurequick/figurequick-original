#!/usr/bin/env python3
"""Independent verification of every formula for the 11 new calculators.
Each section recomputes the expected test values from first principles.
ASCVD coefficients are checked against the guideline's published worked
example (Goff 2013 Table A): 55yo, TC 213, HDL 50, SBP 120 untreated,
non-smoker, non-diabetic -> WW 2.1%, AAW 3.0%, WM 5.3% printed (5.4% from
unrounded inputs), AAM 6.1%. Published sums: WW -29.6767, AAW 86.1677,
WM 60.6995.
"""
import math

print('=== ASCVD pooled cohort (Goff 2013 Table A) ===')
# coefficients: (lnAge, lnAge2, lnTC, lnAge_lnTC, lnHDL, lnAge_lnHDL,
#                lnSBP_untreated, lnSBP_treated, lnAge_lnSBP, smoker,
#                lnAge_smoker, diabetes, mean, S10)
COEF = {
 'white_female': dict(lnAge=-29.799, lnAge2=4.884, lnTC=13.540, lnAge_lnTC=-3.114,
   lnHDL=-13.578, lnAge_lnHDL=3.149, sbp_u=1.957, sbp_t=2.019, lnAge_sbp=0.0,
   smoker=7.574, lnAge_smoker=-1.665, diabetes=0.661, mean=-29.18, s10=0.9665),
 'aa_female': dict(lnAge=17.114, lnAge2=0.0, lnTC=0.940, lnAge_lnTC=0.0,
   lnHDL=-18.920, lnAge_lnHDL=4.475, sbp_u=27.820, sbp_t=29.291, lnAge_sbp=-6.087,
   lnAge_sbp_t=-6.432,
   smoker=0.691, lnAge_smoker=0.0, diabetes=0.874, mean=86.61, s10=0.9533),
 'white_male': dict(lnAge=12.344, lnAge2=0.0, lnTC=11.853, lnAge_lnTC=-2.664,
   lnHDL=-7.990, lnAge_lnHDL=1.769, sbp_u=1.764, sbp_t=1.797, lnAge_sbp=0.0,
   smoker=7.837, lnAge_smoker=-1.795, diabetes=0.658, mean=61.18, s10=0.9144),
 'aa_male': dict(lnAge=2.469, lnAge2=0.0, lnTC=0.302, lnAge_lnTC=0.0,
   lnHDL=-0.307, lnAge_lnHDL=0.0, sbp_u=1.809, sbp_t=1.916, lnAge_sbp=0.0,
   smoker=0.549, lnAge_smoker=0.0, diabetes=0.645, mean=19.54, s10=0.8954),
}

def ascvd(group, age, tc, hdl, sbp, treated, smoker, diabetic):
    c = COEF[group]
    la, ltc, lhdl, lsbp = math.log(age), math.log(tc), math.log(hdl), math.log(sbp)
    s = (c['lnAge']*la + c['lnAge2']*la*la + c['lnTC']*ltc + c['lnAge_lnTC']*la*ltc
         + c['lnHDL']*lhdl + c['lnAge_lnHDL']*la*lhdl
         + (c['sbp_t'] if treated else c['sbp_u'])*lsbp
         + ((c['lnAge_sbp_t'] if treated else c['lnAge_sbp'])*la*lsbp
            if group == 'aa_female' else 0.0)
         + (c['smoker'] + c['lnAge_smoker']*la if smoker else 0.0)
         + (c['diabetes'] if diabetic else 0.0))
    risk = 1 - c['s10'] ** math.exp(s - c['mean'])
    return s, risk * 100

# reference profile
for g, expect_sum, expect_pct in [('white_female', -29.6767, 2.1),
                                   ('aa_female', 86.1677, 3.0),
                                   ('white_male', 60.6995, 5.4),
                                   ('aa_male', None, 6.1)]:
    s, r = ascvd(g, 55, 213, 50, 120, False, False, False)
    print(f'  {g:13} sum={s:9.4f} (published {expect_sum})  risk={r:5.2f}% (published {expect_pct}%)')
# second case: White man 60, TC 200, HDL 45, SBP 140 treated, smoker, diabetic
# (acalculator worked example 5: sum 62.7328, risk 34.48% -> 34.5% High)
s, r = ascvd('white_male', 60, 200, 45, 140, True, True, True)
print(f'  white_male 60yo TC200 HDL45 SBP140 treated smoker diabetic: sum={s:.4f} (published 62.7328) risk={r:.2f}% (published 34.5%)')
s, r = ascvd('aa_female', 60, 200, 45, 140, True, True, True)
print(f'  aa_female same profile: sum={s:.4f} risk={r:.2f}%')

print()
print('=== eGFR CKD-EPI 2021 ===')
def egfr(scr, age, female):
    k = 0.7 if female else 0.9
    a = -0.241 if female else -0.302
    return 142 * min(scr/k, 1)**a * max(scr/k, 1)**-1.200 * 0.9938**age * (1.012 if female else 1)
for scr, age, f, exp in [(1.0, 60, True, 64), (1.0, 50, False, 92), (1.0, 50, True, 69),
                          (1.3, 70, False, 59), (0.7, 35, True, 116), (1.4, 72, False, 53)]:
    print(f'  Scr {scr} age {age} {"F" if f else "M"}: {egfr(scr, age, f):.2f} (published ~{exp})')

print()
print('=== Cockcroft-Gault creatinine clearance ===')
def crcl(age, wt, scr, female):
    v = (140 - age) * wt / (72 * scr)
    return v * 0.85 if female else v
for age, wt, scr, f in [(65, 70, 1.2, False), (65, 70, 1.2, True), (50, 80, 1.0, False), (80, 60, 1.5, True)]:
    print(f'  age {age} wt {wt}kg Scr {scr} {"F" if f else "M"}: {crcl(age, wt, scr, f):.2f} mL/min')

print()
print('=== EMI ===')
def emi(P, annual, n):
    r = annual / 12 / 100
    return P * r * (1 + r)**n / ((1 + r)**n - 1) if r else P / n
for P, rate, n in [(1000000, 9.5, 240), (500000, 8.5, 60), (20000, 7.0, 60)]:
    e = emi(P, rate, n)
    print(f'  P {P} rate {rate}% n {n}mo: EMI {e:.2f} total {e*n:.2f} interest {e*n-P:.2f}')

print()
print('=== SIP ===')
def sip(P, annual, years):
    i = annual / 12 / 100
    n = years * 12
    return P * ((1 + i)**n - 1) / i * (1 + i)
for P, rate, y in [(5000, 12, 10), (10000, 12, 15), (1000, 10, 20)]:
    fv = sip(P, rate, y)
    inv = P * y * 12
    print(f'  {P}/mo {rate}% {y}y: invested {inv:.0f} FV {fv:.2f} gains {fv-inv:.2f}')

print()
print('=== GST (India) ===')
def gst_ex(price, rate): return price * rate / 100, price + price * rate / 100
def gst_in(price, rate): return price * rate / (100 + rate), price - price * rate / (100 + rate)
for p, r in [(1000, 18), (10000, 28), (500, 5)]:
    print(f'  excl {p} @ {r}%: GST {gst_ex(p, r)[0]:.2f} gross {gst_ex(p, r)[1]:.2f}')
    print(f'  incl {p} @ {r}%: GST {gst_in(p, r)[0]:.2f} net {gst_in(p, r)[1]:.2f}')

print()
print('=== Gratuity (15/26) ===')
def grat(sal, yrs): return sal * 15 / 26 * yrs
for sal, yrs in [(50000, 10), (80000, 20), (100000, 30)]:
    g = grat(sal, yrs)
    print(f'  salary {sal} yrs {yrs}: gratuity {g:.2f} tax-free {min(g, 2000000):.2f} taxable {max(0, g-2000000):.2f}')

print()
print('=== SDLT (England, from 1 Apr 2025) ===')
BANDS = [(125000, 0.0), (250000, 0.02), (925000, 0.05), (1500000, 0.10), (float('inf'), 0.12)]
FTB = [(300000, 0.0), (500000, 0.05)]
def sdlt(price, first_time=False, additional=False):
    bands = FTB if (first_time and price <= 500000) else BANDS
    tax, prev = 0.0, 0.0
    rows = []
    for top, rate in bands:
        if price <= prev: break
        portion = min(price, top) - prev
        t = portion * (rate + (0.05 if additional else 0.0))
        rows.append((prev, top, rate + (0.05 if additional else 0.0), portion, t))
        tax += t
        prev = top
    return tax, rows
for price, ft, ad in [(300000, False, False), (500000, False, False), (300000, True, False),
                      (450000, True, False), (500000, True, False), (600000, True, False),
                      (300000, False, True), (1000000, False, False), (2000000, False, False)]:
    t, rows = sdlt(price, ft, ad)
    print(f'  price {price} ftb={ft} addl={ad}: SDLT {t:.2f} eff {t/price*100:.2f}%')

print()
print('=== IBAN mod-97 ===')
def iban_valid(iban):
    s = iban.replace(' ', '').upper()
    rearr = s[4:] + s[:4]
    num = ''
    for ch in rearr:
        num += str(int(ch, 36)) if ch.isalpha() else ch
    return int(num) % 97 == 1, int(num) % 97
def check_digits(cc, bban):
    s = (bban + cc + '00')
    num = ''
    for ch in s:
        num += str(int(ch, 36)) if ch.isalpha() else ch
    return 98 - int(num) % 97
for ib in ['GB29 NWBK 6016 1331 9268 19', 'DE89 3704 0044 0532 0130 00', 'GB29 NWBK 6016 1331 9268 18']:
    print(f'  {ib}: valid={iban_valid(ib)}')
print('  check digits GB + NWBK60161331926819:', check_digits('GB', 'NWBK60161331926819'))
print('  check digits DE + 370400440532013000:', check_digits('DE', '370400440532013000'))

print()
print('=== NPS ===')
def nps(p, pa, d):
    tot = p + pa + d
    return (p/tot - d/tot) * 100 if tot else 0
for p, pa, d in [(70, 20, 10), (50, 30, 20), (30, 30, 40)]:
    print(f'  P{p} Pa{pa} D{d}: NPS {nps(p, pa, d):.1f}')

print()
print('=== Timesheet (OT over 40h at 1.5x) ===')
def ts(hours, rate, ot):
    tot = sum(hours)
    if ot and tot > 40:
        reg, over = 40, tot - 40
    else:
        reg, over = tot, 0
    return tot, reg*rate, over*rate*1.5, reg*rate + over*rate*1.5
h = [8, 8, 8, 8, 8, 4, 0]
print('  44h @ $25 OT:', ts(h, 25, True))
print('  44h @ $25 no OT:', ts(h, 25, False))
print('  35h @ $20 OT:', ts([7,7,7,7,7,0,0], 20, True))
