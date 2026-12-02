# Phase 3 — Keyword-gap calculators (2026-11-17)

11 new calculators built from the Keyword Planner export (143 keywords, 23.7M impressions).
Site: 213 → 224 calculators; sitemap 316 → 327 URLs. All tests pass: 2633 PASS / 0 FAIL
(`node test_catalog.js`; was 2533 before). JSON-LD: 328 pages, 646 blocks, 0 errors.

## Pages built (slug — catkey — test cases passed)

- emi-calculator — loans — 2 cases (EMI $396.02 on $20,000 / 7% / 60 mo; $932.13 on $100,000 / 9.5% / 240 mo)
- iban-calculator — loans — 3 cases (GB29 NWBK 6016 1331 9268 19 valid; DE89 3704 0044 0532 0130 00 valid; GB…18 invalid)
- gst-calculator — tax — 3 cases (₹1,000 @ 18% exclusive ₹180.00; inclusive ₹152.54; ₹10,000 @ 28% ₹2,800.00)
- creatinine-clearance-calculator — health — 3 cases (Cockcroft-Gault: 60.8 / 100.0 / 28.3 mL/min)
- sip-calculator — investing — 2 cases (₹5,000/mo @ 12% / 10 yr → ₹1,161,695.38; ₹10,000/mo / 15 yr → ₹5,045,760.00)
- gratuity-calculator — retirement — 3 cases (₹50,000 × 10 yr → ₹288,461.54; ₹150,000 × 30 yr → ₹2,596,153.85, ₹596,153.85 taxable over the ₹20 lakh cap)
- ascvd-risk-calculator — health — 6 cases (2013 ACC/AHA pooled cohort equations; reference profile 55M TC 213 HDL 50 SBP 120 untreated non-smoker non-diabetic → White 5.4%, Black 6.1%, White female 2.1%, Black female 3.0%; high-risk 34.5%; age-35 guard)
- egfr-calculator — health — 4 cases (CKD-EPI 2021 race-free; 60F Scr 1.0 → 64 G2; 50M Scr 1.0 → 92 G1; 70M Scr 1.3 → 59 G3a; 72M Scr 1.4 → 53 G3b)
- stamp-duty-calculator — real-estate — 5 cases (England SDLT from 1 Apr 2025: £300k standard £5,000; £450k first-time £7,500; £300k additional £20,000; £1m standard £43,750; £300k first-time £0)
- nps-calculator — small-business — 3 cases (70/20/10 → 60.0 Excellent; 50/30/20 → 30.0 Good; 30/30/40 → −10.0 Poor)
- timesheet-calculator — freelance — 3 cases (44h @ $25 OT → $1,150.00; same no-OT → $1,100.00; 35h @ $20 → $700.00)

## Wiring

- EMI + IBAN are CATS Financial mains (33 → 35); the 3 health calculators are CATS Fitness & Health (23 → 26).
- GST, SIP, Gratuity, Stamp Duty, NPS, Timesheet are old-niche pages: pre-seeded in site/home.js and hand-listed on their static niche pages.
- FAQs/intros/metas for the 11 new pages live in keyword-data/phase3-keywords.json (the build renders FAQ from keyword-data, not from specs).
- Category counts after adding: Financial 35, Fitness & Health 26, Math 43, Other 23, Tax 6, Investing 11, Retirement 9, Real Estate 13, Small Business 12, Freelance 7, Insurance 3, Construction 8, Auto 10, E-Commerce 18 = 224.

## Verification notes

- ASCVD coefficients verified against the published Goff et al. Table A; all four reference cases reproduce exactly (see verify-phase3.py).
- SDLT bands verified against gov.uk-sourced rates current from 1 Apr 2025 (standard 0/2/5/10/12%; first-time relief to £500k; +5pp additional-property surcharge).
- Gratuity ₹20 lakh tax-free cap verified (Section 10(10); 2018 amendment from ₹10 lakh).
- UK VAT standard rate 20% since 4 January 2011 (used in the VAT FAQ placement).
- NOTE: the parent task's stated counts (Financial 36→38, Tax 8→9, etc.) were +3 inflated vs the live site; the counts above are the measured live values.
- NOTE: the app.js hamburger-nav counts were also +3 inflated on every category; corrected by position to the live values (13, 12, 3, 18, 7, 8, 6, 9, 11, 26, 10).
