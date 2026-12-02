#!/usr/bin/env python3
"""Wording fixes — 33 non-count items (Jacob approved P0+P1, 2026-11-25).
Two-phase: verify EVERY anchor count first; apply only if all pass.
Exact-string replacements; any count mismatch aborts with no writes.
Do NOT touch: count strings (P0-1-5, P0-13, P1-1-5, P1-28), P1-16 (PMI),
site/product-hunt.html, site/guide.js, white-label guarantee badges (correct)."""
import sys

BASE = "/home/hatch/workspace/feepilot-calcvault/"
OPS = []  # (item, path, old, new, count)

def op(item, path, old, new, count=1):
    OPS.append((item, path, old, new, count))

APR_DEF = ("APR \\u2014 annual percentage rate \\u2014 is the yearly cost of borrowing, "
           "including the interest rate and most lender fees, expressed as a single "
           "percentage. A lower APR means a cheaper loan at the same amount and term; "
           "the calculator uses the APR you enter as the monthly rate (APR \\u00f7 12).")
# NOTE: APR_DEF uses literal \\u2014 / \\u00f7 escapes because the keyword-data JSON
# files store those as backslash escapes. In this script source they are written
# double-escaped so the file receives the literal backslash sequence.

# ---------- P0-6 / P0-7 / P0-8 / P0-9 / P1-14 : advertise.html ----------
op("P0-6 badge", "site/advertise.html",
   ' <span class="aff-badge">All Calculators + Chrome Extension</span>\n', "", 1)
op("P0-6 text", "site/advertise.html",
   "Sitewide featured placement across <strong>all 242 calculator pages</strong> plus the <strong>FigureQuick Chrome Extension</strong> popup banner.",
   "Sitewide featured placement across <strong>all 242 calculator pages</strong>.", 1)
op("P0-6 bullet", "site/advertise.html",
   ' <li>Featured inside the Chrome Extension toolbar popup</li>\n', "", 1)
op("P0-7", "site/advertise.html",
   ' <li>Included in our automated PDF/Email Calculation Reports</li>\n', "", 1)
op("P0-8", "site/advertise.html",
   ' <li><strong>reporting</strong> \u2014 You get reporting on your sponsored placement.</li>',
   ' <li><strong>live link by email</strong> \u2014 We email you the live link once your placement is up \u2014 contact us for placement details.</li>', 1)
op("P0-9 intro", "site/advertise.html",
   'Featured #1 Sponsored Partner badge across all calculators in <strong>1 Category</strong> of your choice (e.g., Tax &amp; S-Corp, Real Estate, or E-Commerce).',
   'We feature your brand as the #1 Sponsored Partner across one category of your choice (e.g., Tax &amp; S-Corp, Real Estate, or E-Commerce). We place your ad by hand and email you the live link once it is up.', 1)
op("P0-9 bullet", "site/advertise.html",
   ' <li>Pinned #1 in the "Top 3 Recommended Providers" matrix</li>',
   ' <li>Featured as the #1 Sponsored Partner in your chosen category</li>', 1)
op("P1-14", "site/advertise.html",
   "Includes your logo/name, 4.9\u2605 badge, custom offer text &amp; direct dofollow CTA link",
   "Includes your logo/name, your rating badge, custom offer text &amp; direct dofollow CTA link", 1)
op("P0-10 sponsor", "site/advertise.html",
   'title="If the embed isn\'t working on your website, email us and we\'ll refund your first payment."',
   'title="If your sponsored placement isn\'t live as described, email us and we\'ll refund your first payment."', 2)

# ---------- P0-10 / P0-12+P1-15 : build_catalog.py ----------
op("P0-10 modal", "build_catalog.py",
   'title="If the embed isn\'t working on your website, email us and we\'ll refund your first payment."',
   'title="If Pro exports aren\'t working for you, email us and we\'ll refund your first payment."', 2)
op("P0-12 modal", "build_catalog.py",
   "Export unlimited client-ready CSV reports on all 242 calculators. $4.99/mo, cancel anytime.",
   "Export unlimited client-ready CSV reports on the Marketplace Fee Comparison chart, plus unlimited print/PDF report exports on all 242 calculators. $4.99/mo, cancel anytime.", 2)
op("P0-12 alert", "build_catalog.py",
   "Export unlimited client-ready CSV reports across all 242 calculators.",
   "Export unlimited client-ready CSV reports on the Marketplace Fee Comparison chart, plus unlimited print/PDF report exports across all 242 calculators.", 2)
op("P0-12 hpFAQ", "build_catalog.py",
   "An optional Pro subscription ($4.99/mo) adds unlimited CSV report exports \u2014 the calculators themselves are free either way.",
   "An optional Pro subscription ($4.99/mo) adds unlimited CSV report exports on the Marketplace Fee Comparison chart, plus unlimited print/PDF report exports \u2014 the calculators themselves are free either way.", 1)
op("P0-12 unlock", "build_catalog.py",
   "alert('Pro Unlocked! You now have unlimited CSV/Report exports across all 242 calculators.');",
   "alert('Pro Unlocked! You now have unlimited CSV exports on the Marketplace Fee Comparison chart, plus unlimited print/PDF report exports across all 242 calculators.');", 2)
op("P0-12 terms", "site/terms-of-service.html",
   "Grants unlimited browser-based CSV table exports across all calculators.",
   "Grants unlimited browser-based CSV table exports on the Marketplace Fee Comparison chart, plus unlimited print/PDF report exports across all calculators.", 1)

# ---------- P0-14 / P0-15 / P0-16 / P1-19 / P1-21 / P1-22 / P1-23 / P1-24 / P1-25 / P1-27 : build_catalog.py ----------
op("P0-14 how", "build_catalog.py", "$116,000 over 15 years", "$104,000 over 15 years", 1)
op("P0-15 a", "build_catalog.py", "reaches about $142,000 in 20 years", "reaches about $145,000 in 20 years", 1)
op("P0-15 b", "build_catalog.py", "ends up closer to $48,000", "ends up closer to $55,000", 1)
op("P0-16 how", "build_catalog.py", "With 6 cycles it is 9 hours back to 21:30", "With 6 cycles it is 9 hours back to 22:00", 1)
op("P1-19", "build_catalog.py",
   "the 1930s were the only deflationary decade, at -1.6%.",
   "the 1930s were the coldest, at -1.6% \\u2014 one of two deflationary decades, with the 1920s at -1.7%.", 1)
op("P1-21 how", "build_catalog.py",
   "a desk job with three workouts a week is lightly active, not very active.",
   "a desk job with one or two workouts a week is lightly active, not very active.", 1)
op("P1-22 how", "build_catalog.py",
   "The <a href='/time-card-calculator'>time card calculator</a> works out one shift's hours and minutes only \u2014 the payslip check, with no pay. For a whole week, use the <a href='/timesheet-calculator'>timesheet calculator</a>.",
   "The <a href='/time-card-calculator'>time card calculator</a> adds up a whole week's shifts in hours and minutes \u2014 the payslip check, with no pay. For the same week with pay and overtime, use the <a href='/timesheet-calculator'>timesheet calculator</a>.", 1)
op("P1-23", "build_catalog.py",
   "drops the payment by about $50 a month but adds roughly $500 of interest.",
   "drops the payment by about $69 a month but adds roughly $500 of interest.", 1)
op("P1-24 how", "build_catalog.py",
   "taxed at ordinary income rates \u2014 12%, 22%, 24%, or 32% on the same total-income scale.",
   "taxed at your ordinary income rate \u2014 10%, 12%, 22%, 24%, 32%, 35%, or 37%, depending on your total income.", 1)
op("P1-25", "build_catalog.py",
   "Use Share Scenario Link at the top of any calculator to copy a link with your exact inputs, or Print / Save PDF, or Email My Results to send the breakdown to yourself.",
   "Use 'Copy link to this result' on any calculator to copy a link with your exact inputs, or Print / Save PDF, or Email My Results to send the breakdown to yourself.", 1)
op("P1-27 how", "build_catalog.py",
   "If you add $5,000 while the asset is down 20%, the new money buys at a discount and your blended cost basis drops \u2014 about 3.3% on a $25,000 position in the example.",
   "If your position is currently worth $25,000 after a 20% drop, adding $5,000 at the lower price cuts your average cost by about 3.3%.", 1)
op("P1-13 hp-embeds", "site/index.html",
   ' <p style="text-align:center;color:#475569;font-size:0.92rem;margin:6px 0 0;"><strong>1,200+ embeds served</strong>on customer websites.</p>', "", 1)

# ---------- keyword-data/*.json ----------
op("P0-14 FAQ", "keyword-data/cats-financial.json", "$116,000 over 15 years", "$104,000 over 15 years", 2)
op("P0-16 FAQ", "keyword-data/phase2-batch2.json",
   "Six cycles is 9 hours, giving a 21:30 bedtime for the same wake-up time.",
   "Six cycles is 9 hours, giving a 22:00 bedtime for the same wake-up time.", 1)
op("P0-17 a", "keyword-data/cats-fitness-other.json", "71 weekdays and 69 business days", "72 weekdays and 70 business days", 1)
op("P0-17 b", "keyword-data/cats-fitness-other.json", "71 weekdays, and 69 business days", "72 weekdays, and 70 business days", 1)
op("P1-17 intro", "keyword-data/phase2-batch1.json",
   "Enter your gross salary, your federal and state tax rates, and other annual deductions to see your annual and monthly take-home pay \\u2014 before payday arrives.",
   "Enter your gross salary, filing status, pay frequency, state tax rate, and other annual deductions to see your annual and monthly take-home pay \\u2014 before payday arrives.", 1)
op("P1-17 faq1", "keyword-data/phase2-batch1.json",
   "Enter your gross annual salary, your federal and state tax rates, and other annual deductions. The calculator subtracts the taxes and deductions from the salary to show annual and monthly take-home pay.",
   "Enter your gross annual salary, filing status, pay frequency, state tax rate, and other annual deductions. The calculator subtracts the taxes and deductions from the salary to show annual and monthly take-home pay.", 1)
op("P1-17 faq2", "keyword-data/phase2-batch1.json",
   "Total Annual Taxes is your salary times the federal and state tax rates combined.",
   "Total Annual Taxes is your federal income tax (from the 2026 progressive brackets, after the standard deduction) plus Social Security, Medicare, and state income tax. It is the tax part of the deductions, before any other deductions are subtracted.", 1)
op("P1-18", "keyword-data/cats-fitness-other.json", "only about 5% of babies are born on it.", "fewer than 4% of babies are born on it.", 1)
op("P1-20", "keyword-data/phase2-batch3.json",
   "converted amount (EUR), exchange rate (1 USD = ? EUR), and inverse rate (1 EUR = ? USD).",
   "converted amount, the exchange rate, and the inverse rate for the two currencies you picked.", 4)
op("P1-21 FAQ", "keyword-data/cats-fitness-other.json",
   "A desk job with three workouts a week is lightly active (1.375x), not very active.",
   "A desk job with one or two workouts a week is lightly active (1.375x), not very active.", 1)
op("P1-22 FAQ", "keyword-data/cats-fitness-other.json",
   "The time card calculator works out one shift's hours and minutes only \u2014 the payslip check, with no pay. For a whole week, use the timesheet calculator.",
   "The time card calculator adds up a whole week's shifts in hours and minutes \u2014 the payslip check, with no pay. For the same week with pay and overtime, use the timesheet calculator.", 1)
op("P1-24 FAQ", "keyword-data/construction-tax.json",
   "ordinary income rates of 12, 22, 24, or 32 percent.",
   "ordinary income rates of 10, 12, 22, 24, 32, 35, or 37 percent.", 1)
op("P1-27 FAQ", "keyword-data/health-retire-insurance.json",
   "If you add $5,000 while the asset is down 20%, the new money buys at a discount and your blended cost basis drops, about 3.3% on a $25,000 position in the example.",
   "If your position is currently worth $25,000 after a 20% drop, adding $5,000 at the lower price cuts your average cost by about 3.3%.", 1)
# P1-26 APR definition (both pages) — APR_DEF has literal \u2014 / \u00f7 escapes as stored in JSON
op("P1-26 auto", "keyword-data/cats-financial.json",
   "At 7% APR over 60 months the payment is $544.53 a month and the total interest is $5,171.98.",
   APR_DEF, 1)
op("P1-26 cc", "keyword-data/phase2-batch1.json",
   "To clear a balance by a chosen date, the monthly payment is PMT = Balance \\u00d7 r / (1 \\u2212 (1 + r)^\\u2212n), where r is the monthly rate (APR divided by 12) and n is the number of months.",
   APR_DEF, 1)
op("P1-26 cc2", "keyword-data/phase2-batch1.json",
   '"q": "What is APR?",\n    "a": "A card balance is paid off month by month: each month interest is added at the monthly rate (APR divided by 12), then your payment comes off."',
   '"q": "What is APR?",\n    "a": "' + APR_DEF + '"', 1)
op("P1-26 mortgage", "keyword-data/cats-financial.json",
   '"q": "How do I calculate my 30-year mortgage rate?",\n    "a": "Enter the home purchase price, down payment, interest rate, loan term, annual property taxes, annual homeowners insurance, and monthly HOA dues, then click Calculate. The calculator shows your total monthly payment, loan principal, and monthly taxes, insurance & HOA. The total lifetime interest is what the loan really costs: a $340,000 loan at 6.25% over 30 years costs about $413,638 in interest alone."',
   '"q": "How do I calculate my 30-year mortgage rate?",\n    "a": "Your mortgage rate comes from your lender \\u2014 enter the rate they quote, along with the home price, down payment, term, taxes, insurance, and HOA dues, and the calculator shows your total monthly payment and total interest. To compare rates, run the same loan at two different rates and compare the monthly payment and total lifetime interest: a $340,000 loan at 6.25% over 30 years costs about $413,638 in interest alone."', 1)
op("P1-26 loan", "keyword-data/cats-financial.json",
   "Enter the loan amount, annual interest rate, and loan term, then click Calculate. The calculator shows your monthly payment. Calculate the monthly payment, total amount paid, and total interest on any loan from the loan amount, interest rate, and term.",
   "Your loan rate comes from your lender \\u2014 enter the rate they quote, along with the loan amount and term, and the calculator shows your monthly payment, total paid, and total interest. To compare rates, run the same loan at two different rates and compare the monthly payment and total interest.", 2)

# ---------- about.html : P1-6 / P1-7 ----------
op("P1-6 toc", "site/about.html",
   '<li><a href="#privacy-speed">3. 60fps Client-Side Engineering</a></li>',
   '<li><a href="#privacy-speed">3. Zero-Server Privacy &amp; Progressive Web App (PWA) Speed</a></li>', 1)
op("P1-6 body", "site/about.html",
   "All calculators execute 100% locally in your browser with zero external API latency, full offline Service Worker support, and instant Dark/Light theme switching.",
   "All calculators execute 100% locally in your browser with zero external API latency and instant Dark/Light theme switching.",
   1)
op("P1-7 re", "site/about.html",
   "PITI + PMI Amortization, Refinance Break-Even, Cap Rate &amp; Cash-on-Cash ROI, Fix &amp; Flip 70% Rule, Rent vs. Buy, HELOC, Home Affordability (28/36 DTI), Down Payment Savings.",
   "PITI + PMI Amortization, Mortgage Refinance, Rental Property ROI, House Flipping, Rent vs. Buy, HELOC, House Affordability (28/36 DTI), Down Payment.", 1)
op("P1-7 sb", "site/about.html",
   "Stripe vs. PayPal vs. Square vs. ACH, SBA 7(a) Loans, Break-Even Units, SaaS LTV:CAC, Working Capital, Equipment Financing, Merchant Cash Advance (Factor Rate to APR).",
   "Marketplace Fee Comparison (Stripe vs. PayPal vs. Square vs. ACH), SBA 7(a) Loans.", 1)
op("P1-7 ins", "site/about.html",
   "DIME Term Life Insurance, Business General Liability + E&amp;O, Rental Landlord DP-3, Auto Deductible Break-Even.",
   "Term Life Insurance.", 1)
op("P1-7 ec", "site/about.html",
   "10-Platform Side-by-Side Fee Matrix (Shopify, Amazon FBA, Etsy, eBay, TikTok Shop, Walmart, Patreon, Gumroad), plus Break-Even ROAS &amp; Target CPA.",
   "8-Platform Side-by-Side Fee Matrix (Shopify, Amazon FBA, Etsy, eBay, TikTok Shop, Walmart, Patreon, Gumroad).", 1)
op("P1-7 fr", "site/about.html",
   "Freelance Hourly Rate, Upwork vs. Fiverr Net Payout, W-2 Salary vs. 1099 Contractor Rate, Agency Retainer Margin.",
   "Freelance Hourly Rate.", 1)
op("P1-7 tax", "site/about.html",
   "LLC vs. S-Corp FICA Tax Savings, 1099 Self-Employment Tax &amp; Quarterly 1040-ES, Capital Gains Tax, Sales Tax Reverse Gross-Up.",
   "LLC vs. S-Corp FICA Tax Savings, 1099 Self-Employment Tax &amp; Quarterly 1040-ES, Capital Gains Tax, Sales Tax.", 1)
op("P1-7 pf", "site/about.html",
   "FIRE 4% Safe Withdrawal Number, 401(k) Employer Match, Debt Snowball vs. Avalanche, Emergency Fund Runway.",
   "FIRE 4% Safe Withdrawal Number, 401(k) Employer Match, Debt Payoff, Emergency Fund Runway.", 1)
op("P1-7 inv", "site/about.html",
   "Compound Interest &amp; Monthly Contributions, Dividend Reinvestment (DRIP), S&amp;P 500 Real Inflation-Adjusted Return, Rental Property vs. Stock Market.",
   "Compound Interest &amp; Monthly Contributions, Dividend Reinvestment (DRIP).", 1)
op("P1-7 auto", "site/about.html",
   "Auto Loan Payment + Trade-In Equity, Auto Lease Money Factor to APR, EV vs. Gas 5-Year Ownership Cost, Early Car Loan Payoff.",
   "Auto Loan Payment + Trade-In Equity.", 1)

# ---------- terms-of-service.html : P1-8 / P1-9 ----------
op("P1-8 hyd", "site/terms-of-service.html",
   "One-Rep Max (1RM) Calculator, and Hydration Calculator have not been evaluated",
   "One-Rep Max (1RM) Calculator have not been evaluated", 1)
op("P1-8 sp", "site/terms-of-service.html",
   "S&amp;P 500 historical return, ",
   "", 1)
op("P1-9", "site/terms-of-service.html",
   "within <strong>30 calendar days</strong>",
   "within <strong>7 calendar days</strong>", 1)

# ---------- white-label.html : P1-10 / P1-11 / P1-12 / P1-13 ----------
op("P1-10", "site/white-label.html",
   "No FigureQuick branding, no code.",
   "No FigureQuick branding. One line of code \u2014 no developer needed.", 1)
op("P1-11 a", "site/white-label.html",
   'Your visitors see a calculator that looks like part of your site \u2014 under your brand, in your colors.',
   'Your visitors see the calculator with no FigureQuick branding.', 1)
op("P1-11 b", "site/white-label.html",
   ' <li>Your colors</li>\n', "", 1)
op("P1-12 a", "site/white-label.html",
   "Starter and Professional cover 1 website; Agency covers up to 5 websites",
   "Starter and Professional are licensed for 1 website; Agency is licensed for up to 5 websites", 2)
op("P1-12 b", "site/white-label.html",
   "Need calculators on more websites than your plan covers? Starter and Professional cover 1 website each; Agency covers up to 5 websites \u2014 buy an additional plan for more.",
   "Need calculators on more websites than your plan covers? Starter and Professional are licensed for 1 website each; Agency is licensed for up to 5 websites.", 1)
op("P1-13 a", "site/white-label.html",
   "Best value \u2014 most customers choose this plan",
   "Best value", 1)
op("P1-13 b", "site/white-label.html",
   "Most customers are live in under 5 minutes.",
   "Setup takes under 5 minutes.", 1)

# ================= index-based surgeries =================
def surgery_thankyou(text):
    start = text.index(' <div class="card">\n <h2>FigureQuick Pro \u2014 $4.99/mo</h2>')
    end = text.index(' <div class="card">\n <h2>Didn&apos;t get your email?</h2>')
    assert start < end, "thank-you: card order wrong"
    span = text[start:end]
    assert "Your sponsorship is confirmed." in span, "thank-you: sponsorship line not in span"
    assert span.count('<div class="card">') == 3, "thank-you: expected 3 cards in span"
    neutral = (' <div class="card">\n'
               ' <h2>Your purchase is confirmed</h2>\n'
               ' <p>Your unlock code or white-label key is on its way to your inbox \u2014 usually within a few minutes. '
               'If you bought a sponsorship, we place your ad and email you the live link once it is up.</p>\n'
               ' </div>\n\n')
    return text[:start] + neutral + text[end:]

def surgery_wl_testimonials(text):
    s = text.index(' <h2 style="font-size:1.4rem;margin:0 0 10px;">What beta users say</h2>')
    e = text.index(' <h2 style="font-size:1.4rem;margin:0 0 10px;">Live on your website in 4 steps</h2>')
    assert s < e, "white-label: testimonial order wrong"
    assert text.count("What beta users say") == 1 and text.count("Live on your website in 4 steps") == 1
    assert "1,200+ embeds served" in text[s:e], "white-label: embeds line not in span"
    for _name in ("Marcus", "Dana", "Chris", "Rob", "Priya"):
        assert _name in text[s:e], f"white-label: testimonial {_name} not in span"
    return text[:s] + text[e:]

def surgery_p1_29(text):
    old = ("    for cat in CATS:\n"
           "        for c in cat['calcs']:\n"
           "            if c['slug'] in spec_by_slug:\n"
           "                spec = spec_by_slug[c['slug']]\n"
           "                html = render_calc_page(spec, more=cat['calcs'],\n"
           "                                      catkey=SLUG_TO_CATKEY.get(c['slug'], 'ecommerce'))\n")
    assert text.count(old) == 1, "P1-29: CATS loop anchor count != 1"
    new = ("    for cat in CATS:\n"
           "        for c in cat['calcs']:\n"
           "            if c['slug'] in spec_by_slug:\n"
           "                spec = spec_by_slug[c['slug']]\n"
           "                more = cat['calcs']\n"
           "                if c['slug'] == 'mortgage-payment-calculator':\n"
           "                    more = [s for s in SPECS if s.get('catpage') == 'real-estate-calculators.html']\n"
           "                html = render_calc_page(spec, more=more,\n"
           "                                      catkey=SLUG_TO_CATKEY.get(c['slug'], 'ecommerce'))\n")
    return text.replace(old, new, 1)

SURGERIES = [("P0-11 thank-you", "site/thank-you.html", surgery_thankyou),
             ("P1-13 testimonials", "site/white-label.html", surgery_wl_testimonials),
             ("P1-29 loop", "build_catalog.py", surgery_p1_29)]

def main():
    cache = {}
    def load(p):
        if p not in cache:
            cache[p] = open(BASE + p, encoding="utf-8").read()
        return cache[p]
    # ---- PHASE 1: verify every anchor ----
    fails = []
    for item, path, old, new, count in OPS:
        got = load(path).count(old)
        if got != count:
            fails.append(f"{item} {path}: expected {count}, got {got} for {old[:70]!r}")
    for item, path, fn in SURGERIES:
        try:
            fn(load(path))
        except Exception as e:
            fails.append(f"{item} {path}: surgery anchor failed: {e}")
    if fails:
        print("ANCHOR FAILURES — nothing written:")
        for f in fails:
            print("  " + f)
        sys.exit(1)
    print(f"Phase 1 OK: {len(OPS)} replacements + {len(SURGERIES)} surgeries verified.")
    # ---- PHASE 2: apply ----
    for item, path, old, new, count in OPS:
        cache[path] = cache[path].replace(old, new, count)
    for item, path, fn in SURGERIES:
        cache[path] = fn(cache[path])
    for path, text in cache.items():
        open(BASE + path, "w", encoding="utf-8").write(text)
    print(f"Phase 2 OK: wrote {len(cache)} files: {sorted(cache)}")

if __name__ == "__main__":
    main()
