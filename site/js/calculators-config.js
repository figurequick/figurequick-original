/* ============================================================
   FigureQuick — calculators-config.js
   Single source of truth for the standalone FigureQuick app.
   Design tokens (from the approved SIP template):
   white #FFFFFF canvas, #F8FAFC slate cards, #0F172A text,
   #059669 emerald, #2563EB blue CTAs, Inter / system-ui,
   tabular-nums on all numbers.
   Plain-CSS hiding guarantee: hidden states use the
   "hidden" / "modal-hidden" classes backed by plain CSS in
   modals.js, never the Tailwind CDN alone.
   Node-friendly: window is stubbed when absent, and the
   config is also exported via module.exports when available.
   ============================================================ */
(function (root) {
  'use strict';

  var WINDOW = root.window || root;
  var DOCUMENT = root.document || null;

  /* ---------- formatting helpers ---------- */
  function round(n) { return Math.round(n); }
  function fmt(n) { return '$' + round(n).toLocaleString('en-US'); }
  function fmt2(n) { var v = Math.round(n * 100) / 100; return '$' + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function fmtInt(n) { return Math.round(n).toLocaleString('en-US'); }
  function fmtSigned(n) {
    return (n >= 0 ? '+$' : '-$') + Math.abs(round(n)).toLocaleString('en-US');
  }
  function pct1(n) { return n.toFixed(1) + '%'; }
  function pct2(n) { return n.toFixed(2); }
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function stripTags(s) { return String(s).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim(); }
  function num(v, fallback) { var n = parseFloat(v); return isNaN(n) ? fallback : n; }

  /* ---------- shared math ---------- */
  function monthlyPayment(principal, annualPct, years) {
    var r = (annualPct / 100) / 12;
    var n = years * 12;
    if (r === 0) return principal / n;
    var f = Math.pow(1 + r, n);
    return principal * r * f / (f - 1);
  }
  function sipSeries(monthly, annualPct, years, stepUpPct) {
    var r = (annualPct / 100) / 12;
    var balance = 0, invested = 0, m = monthly;
    var yearly = [];
    for (var y = 0; y < years; y++) {
      for (var mo = 0; mo < 12; mo++) { balance = (balance + m) * (1 + r); invested += m; }
      yearly.push({ year: y + 1, invested: round(invested), value: round(balance) });
      m = m * (1 + stepUpPct / 100);
    }
    return { balance: balance, invested: invested, gain: balance - invested, yearly: yearly };
  }

  /* ---------- SIP ---------- */
  function computeSip(v) {
    var monthly = num(v.monthlyInvestment, 500);
    var annual = num(v.annualReturn, 12);
    var years = Math.max(1, Math.round(num(v.years, 20)));
    var stepUp = num(v.stepUp, 0);
    var r = sipSeries(monthly, annual, years, stepUp);
    var delayed = years > 5 ? sipSeries(monthly, annual, years - 5, stepUp) : null;
    var returnPct = r.invested > 0 ? (r.gain / r.invested) * 100 : 0;
    var gainShare = r.balance > 0 ? (r.gain / r.balance) * 100 : 0;
    var gainMultiple = r.invested > 0 ? r.gain / r.invested : 0;
    var first = r.yearly[0] || { invested: 0, value: 0 };
    var last = r.yearly[r.yearly.length - 1] || { year: 1, invested: 0, value: 0 };
    return {
      hero: fmt(r.balance),
      heroSub: 'after ' + years + ' years of monthly investing',
      cards: [
        { label: 'Total Amount Invested', value: fmt(r.invested), tone: 'default' },
        { label: 'Projected Wealth Gain', value: fmtSigned(r.gain), tone: 'green' },
        { label: 'Total Return Percentage', value: '+' + pct1(returnPct), tone: 'default' }
      ],
      yearly: r.yearly,
      donut: { a: round(r.invested), b: round(r.gain), aLabel: 'Your contributions', bLabel: 'Compound gains' },
      insight: 'Compound interest generates ' + gainShare.toFixed(0) + '% of your final balance — earning ' + gainMultiple.toFixed(2) + 'x your out-of-pocket contributions.',
      chartCaption: 'Year 1: ' + fmt(first.invested) + ' invested · Year ' + last.year + ': ' + fmt(last.value) + ' projected value',
      benchmark: !delayed ? null : { kind: 'cost-of-waiting', fvNow: round(r.balance), fvDelayed: round(delayed.balance), cost: round(r.balance - delayed.balance) }
    };
  }

  var SIP_FAQS = [
    { q: 'What is a SIP and how does it work?', a: 'A Systematic Investment Plan (SIP) is a disciplined way to invest a fixed amount at regular intervals — usually monthly — into a mutual fund or investment portfolio. Each contribution buys units at the prevailing price, so you automatically buy more units when markets are low and fewer when they are high. Over time, your contributions compound: the returns you earn start earning returns of their own. This systematic investment plan calculator turns that habit into a projection: enter the monthly amount, the return, and the years, and it shows the future value.' },
    { q: 'How is the SIP maturity value calculated?', a: 'The future value of a monthly SIP is calculated with the compound-interest formula FV = P × [((1 + i) to the power n − 1) / i] × (1 + i), where P is the monthly investment, i is the monthly return rate (annual rate divided by 12), and n is the total number of monthly contributions. This calculator compounds monthly and assumes each contribution is invested at the start of the month.' },
    { q: 'What is a good expected return rate to assume for a SIP?', a: 'Most long-term equity SIP illustrations use 10% to 12% per year, roughly in line with long-run average stock-market returns. A conservative planner may use 8% to 10%, while an optimistic one may use 12% to 15%. No rate is guaranteed — the calculator shows a projection, not a promise — so it is wise to test your plan at two or three different rates before committing. Use this SIP return calculator at 8%, 10%, and 12% and make sure the plan still works at the lowest rate.' },
    { q: 'Is a SIP better than a lump-sum investment?', a: 'Neither is universally better. A lump sum invested at the start of a rising market can outperform a SIP because the full amount compounds for longer. A SIP wins on discipline and risk management: it spreads your entry across many market levels, removes the need to time the market, and is far easier to sustain from a monthly salary. For most salaried investors, the SIP is the more practical and more consistent choice.' },
    { q: 'Can I increase my SIP amount over time?', a: 'Yes — that is called a step-up SIP. You raise your monthly contribution by a fixed percentage each year, typically 5% to 10%, so your investments grow in step with your income. A 10% annual step-up on a $500 monthly SIP over 20 years at 12% roughly doubles the final portfolio compared with a flat $500 SIP, because the larger later contributions still have many years to compound. As a monthly investment calculator, this page also models the step-up: enter the annual increase and the projection compounds the larger later contributions too.' },
    { q: 'Are SIP returns guaranteed?', a: 'No. SIPs invest in market-linked instruments such as mutual funds, so returns vary with the market and can be negative in some years. The figures on this page are projections based on the return rate you enter, not guarantees. That variability is exactly why a long horizon matters: over 15 to 20 years, the ups and downs tend to smooth out, and the power of compounding has time to work.' }
  ];




  /* ---------- DSCR ---------- */
  function computeDscr(v) {
    var rent = num(v.monthlyRent, 4500);
    var expenses = num(v.operatingExpenses, 1100);
    var debt = num(v.monthlyDebtService, 2500);
    var vacancy = num(v.vacancyRate, 5);
    var effRent = rent * (1 - vacancy / 100);
    var monthlyNOI = effRent - expenses;
    var noi = monthlyNOI * 12;
    var annualDebt = debt * 12;
    var dscr = annualDebt > 0 ? noi / annualDebt : 0;
    var monthlyCF = monthlyNOI - debt;
    var tier = dscr >= 1.25 ? 'Strong — Qualifies' : (dscr >= 1.0 ? 'Marginal — Below Preferred' : 'Does Not Qualify');
    var tone = dscr >= 1.25 ? 'green' : (dscr >= 1.0 ? 'default' : 'red');
    var verdict = dscr >= 1.25
      ? 'DSCR of ' + dscr.toFixed(2) + ' clears the 1.25 level most lenders prefer — the property covers its loan with room to spare.'
      : (dscr >= 1.0
        ? 'DSCR of ' + dscr.toFixed(2) + ' covers the loan, but sits below the 1.25 level many lenders prefer — expect stricter terms or a larger down payment.'
        : 'DSCR of ' + dscr.toFixed(2) + ' is below 1.00 — the property does not cover its debt payments from rent alone.');
    return {
      hero: pct2(dscr),
      heroSub: 'debt service coverage ratio — NOI ' + fmt(noi) + ' per year / annual debt service ' + fmt(annualDebt),
      cards: [
        { label: 'Net Operating Income', value: fmt(noi) + ' / yr', tone: 'default' },
        { label: 'Net Cash Flow', value: fmtSigned(monthlyCF) + ' / mo', tone: monthlyCF >= 0 ? 'green' : 'red' },
        { label: 'Qualification Tier', value: tier, tone: tone }
      ],
      yearly: null,
      donut: null,
      insight: verdict,
      chartCaption: 'DSCR of ' + pct2(dscr) + ' means the property earns $' + dscr.toFixed(2) + ' for every $1.00 of debt payments.',
      benchmark: { kind: 'dscr', value: dscr, tiers: [{ label: 'Negative Cash Flow', max: 1 }, { label: 'Sub-Prime', min: 1, max: 1.2 }, { label: 'Standard Tier', min: 1.2, max: 1.25 }, { label: 'Preferred Rate Tier', min: 1.25 }] }
    };
  }

  var DSCR_FAQS = [
    { q: "What is a good DSCR?", a: "Most lenders look for a DSCR of 1.20 to 1.25 or higher. A DSCR of 1.25 means the property earns 25% more than its debt payments, which gives the lender a comfortable margin. Above 1.25 usually earns the best rates; between 1.00 and 1.20 the property covers its loan but may face stricter terms; below 1.00 it does not cover its loan at all. That 1.25 DSCR requirement is the line most investment lenders draw between standard terms and their best rates." },
    { q: "Can I get a loan with a DSCR below 1.25?", a: "Yes, sometimes. Some lenders approve loans down to a DSCR of 1.00 or even slightly below, usually with a higher rate, a larger down payment, or extra cash reserves. A few specialized DSCR loan programs focus on the property rather than the borrower's income, and they typically require a DSCR of at least 1.00 to 1.10." },
    { q: "What expenses count in NOI?", a: "Operating expenses include property taxes, insurance, maintenance and repairs, property management, utilities paid by the owner, HOA dues, and a vacancy allowance. NOI does not include the mortgage payment, income taxes, depreciation, or capital improvements such as a new roof, which are treated separately." },
    { q: "How can I improve a property's DSCR?", a: "Raise the rent, cut operating expenses, make a larger down payment to shrink the loan, or negotiate a lower purchase price. Of these, a larger down payment is the most reliable, because it directly reduces debt service, while rent increases depend on the market." },
    { q: "Is DSCR the same as debt-to-income ratio?", a: "No. Debt-to-income compares a borrower's personal debts with personal income and is used for primary-residence mortgages. DSCR compares a property's income with its own debt payments and is used for investment and commercial property. DSCR loans often do not require proof of personal income at all." },
    { q: "Does DSCR include taxes and insurance?", a: "Property taxes and insurance are operating expenses, so they reduce NOI and therefore lower DSCR. The mortgage payment itself \u2014 principal and interest \u2014 is the debt service in the denominator. Income taxes are not included in NOI. In short, this is the NOI vs PITIA question: the ratio compares NOI with principal and interest only, while taxes and insurance are already subtracted inside NOI — so the PITIA payment as a whole is covered, just split across the two sides of the ratio." }
  ];

  /* ---------- BRRRR ---------- */
  function computeBrrrr(v) {
    var purchase = num(v.purchasePrice, 180000);
    var rehab = num(v.rehabCost, 45000);
    var arv = num(v.afterRepairValue, 300000);
    var ltv = num(v.refiLtv, 75);
    var rent = num(v.monthlyRent, 2600);
    var expenses = num(v.monthlyExpenses, 1950);
    var totalCost = purchase + rehab;
    var refiLoan = arv * ltv / 100;
    var cashOut = refiLoan - totalCost;
    var cashLeft = totalCost - refiLoan;
    var cfMo = rent - expenses;
    var cfYr = cfMo * 12;
    var coc = cashLeft > 0 ? (cfYr / cashLeft) * 100 : null;
    var cocText = coc === null ? '∞ (100% Cash Out)' : pct1(coc);
    var recoveredPct = totalCost > 0 ? (refiLoan / totalCost) * 100 : 0;
    var yearly = [];
    for (var y = 1; y <= 10; y++) {
      yearly.push({ year: y, invested: round(Math.max(cashLeft, 0)), value: round(Math.max(cashLeft, 0) + cfYr * y) });
    }
    return {
      hero: cashLeft >= 0 ? fmt(cashLeft) : fmtSigned(cashLeft),
      heroSub: 'cash left in the deal after refinancing — ' + recoveredPct.toFixed(0) + '% of your ' + fmt(totalCost) + ' all-in cost recovered',
      cards: [
        { label: 'Refi Cash-Out', value: cashOut >= 0 ? fmt(cashOut) : fmtSigned(cashOut), tone: cashOut >= 0 ? 'green' : 'default' },
        { label: 'Monthly Cash Flow', value: fmtSigned(cfMo) + ' / mo', tone: cfMo >= 0 ? 'green' : 'red' },
        { label: 'Cash-on-Cash Return', value: cocText, tone: 'green' }
      ],
      yearly: yearly,
      donut: { a: round(Math.max(cashLeft, 0)), b: round(refiLoan), aLabel: 'Cash left in deal', bLabel: 'Refinanced loan', centerLabel: 'loan' },
      insight: cashLeft <= 0
        ? 'You recovered 100% of your cash at refinance — the property now pays you ' + fmt(cfMo) + ' a month on none of your own money left in the deal.'
        : 'You recovered ' + fmt(refiLoan) + ' of ' + fmt(totalCost) + ' at refinance, leaving ' + fmt(cashLeft) + ' in the deal and earning ' + pct1(coc) + ' a year on it.',
      chartCaption: 'Year 1: ' + fmt(cfYr) + ' cash flow · Year 10: ' + fmt(cfYr * 10) + ' cumulative cash flow',
      benchmark: null
    };
  }

  var BRRRR_FAQS = [
    { q: "What does BRRRR stand for?", a: "BRRRR stands for Buy, Rehab, Rent, Refinance, Repeat — buy rehab rent refinance repeat, in that order. You buy a distressed property below market value, renovate it, rent it out, refinance it at the new appraised value to pull your cash back out, and repeat the process with the next property. The goal is to build a rental portfolio while recycling the same capital." },
    { q: "How much money do you need to start BRRRR?", a: "You need enough cash \u2014 or a hard-money loan \u2014 to cover the purchase price and the rehab, plus closing costs and a reserve. On the calculator's defaults that is $225,000 all-in. If the refinance returns the full amount, the same cash funds the next deal, so the starting capital matters more than the total portfolio size." },
    { q: "What is a good cash-on-cash return for a BRRRR deal?", a: "Many investors target 15% or higher on the cash left in a deal, since the strategy involves real risk and active work. A deal that leaves $40,000 in and returns $7,200 a year is an 18.0% cash-on-cash return. A deal that leaves $0 in has an infinite return, which is the ideal outcome." },
    { q: "How long does a BRRRR deal take?", a: "Typically six to twelve months from purchase to refinance: one to three months for rehab, a month or two to place a tenant, and then the lender's seasoning period \u2014 often six months of ownership \u2014 before the refinance can close. Hard-money loans and carrying costs run throughout, so the timeline directly affects the profit." },
    { q: "What is the seasoning period?", a: "Seasoning is the minimum time a lender requires you to own a property before refinancing it, usually six to twelve months. Some lenders also require the property to be rented for part of that period. Confirm the seasoning rule with your refinance lender before you buy, because it sets the timeline for getting your cash back." },
    { q: "Can BRRRR work with a low appraisal?", a: "A low appraisal reduces the refinance loan and leaves more of your cash in the deal. The deal can still work if the rent covers the smaller loan with acceptable cash flow \u2014 run the appraised value through the calculator to check. If the cash left in is large and the return is weak, the deal becomes an ordinary buy-and-hold, and you should judge it on that basis." }
  ];

  /* ---------- Rental Cash Flow ---------- */
  function computeRental(v) {
    var price = num(v.purchasePrice, 320000);
    var down = num(v.downPayment, 64000);
    var rent = num(v.monthlyRent, 2800);
    var expenses = num(v.operatingExpenses, 850);
    var pi = num(v.mortgagePI, 1618);
    var loan = price - down;
    var noi = (rent - expenses) * 12;
    var capRate = price > 0 ? (noi / price) * 100 : 0;
    var cfMo = rent - expenses - pi;
    var cfYr = cfMo * 12;
    var coc = down > 0 ? (cfYr / down) * 100 : 0;
    var yearly = [];
    for (var y = 1; y <= 10; y++) {
      yearly.push({ year: y, invested: round(down), value: round(down + cfYr * y) });
    }
    return {
      hero: fmtSigned(cfMo),
      heroSub: 'monthly cash flow after expenses and mortgage — ' + fmt(cfYr) + ' per year on ' + fmt(down) + ' down',
      cards: [
        { label: 'Annual Cash Flow', value: fmtSigned(cfYr), tone: cfYr >= 0 ? 'green' : 'red' },
        { label: 'Cap Rate', value: pct2(capRate) + '%', tone: 'default' },
        { label: 'Cash-on-Cash Return', value: pct2(coc) + '%', tone: coc >= 8 ? 'green' : 'default' }
      ],
      yearly: yearly,
      donut: { a: round(down), b: round(Math.max(loan, 0)), aLabel: 'Down payment', bLabel: 'Mortgage', centerLabel: 'mortgage' },
      insight: 'NOI is ' + fmt(noi) + ' a year, a ' + pct2(capRate) + '% cap rate on the ' + fmt(price) + ' price — the property returns ' + pct2(coc) + '% a year on your ' + fmt(down) + ' down payment.',
      chartCaption: 'Year 1: ' + fmt(down + cfYr) + ' position · Year 10: ' + fmt(down + cfYr * 10) + ' position on ' + fmt(down) + ' invested',
      benchmark: null
    };
  }

  var RENTAL_FAQS = [
    { q: "What is a good cap rate?", a: "Cap rates vary by market, but 5% to 8% is typical for residential rentals in many US markets, with higher rates in lower-priced areas and lower rates in expensive coastal cities. A higher cap rate means more income relative to price, but it can also signal a weaker neighborhood or an older property. Compare cap rates within the same market, not across the country." },
    { q: "What is a good cash-on-cash return?", a: "Many investors target 8% to 12% cash-on-cash return, which beats most passive investments and compensates for the work and risk of landlording. The calculator's defaults produce 6.22%, which is acceptable but below that target \u2014 a lower price, higher rent, or larger down payment would be needed to reach 8%." },
    { q: "How is cash-on-cash return different from cap rate?", a: "Cap rate divides NOI by the purchase price and ignores financing \u2014 it measures the property. Cash-on-cash return divides annual cash flow by the cash you invested and includes the mortgage \u2014 it measures your deal. The same property can have a 7.31% cap rate and a 6.22% cash-on-cash return, as the defaults show." },
    { q: "Should I include closing costs in cash invested?", a: "Yes, for an honest return. Closing costs of 2% to 5% of the price are real cash out of pocket. Adding $9,600 of closing costs to the $64,000 down payment at the defaults lowers the cash-on-cash return from 6.22% to about 5.41%. This calculator uses the down payment alone so the inputs stay simple \u2014 add closing costs mentally when you compare deals." },
    { q: "Does cash flow include taxes?", a: "Not in this calculator. The cash flow shown is before income taxes. Rental income is taxable, but depreciation, mortgage interest, and expenses are deductible, so the after-tax result is often better than the pre-tax cash flow suggests. Talk with a tax professional about your specific situation before counting on the tax benefit." },
    { q: "What if cash flow is negative?", a: "Negative cash flow means you pay each month to own the property. Some investors accept it for a property in a high-appreciation market, but it is a deliberate speculation, not an investment return. Before buying negative cash flow, check how long you can fund the shortfall, what rent increase or refinance would fix it, and what happens if prices stay flat for five years." }
  ];

  /* ---------- SBA Loan ---------- */
  function computeSba(v) {
    var loan = num(v.loanAmount, 500000);
    var rate = num(v.annualRate, 10.5);
    var years = Math.max(1, Math.round(num(v.termYears, 10)));
    var guaranteedShare = loan <= 150000 ? 0.85 : 0.75;
    var guaranteedPortion = loan * guaranteedShare;
    var fee;
    if (years <= 1) {
      fee = guaranteedPortion * 0.0025;
    } else if (v.guaranteeFee !== undefined && v.guaranteeFee !== null && v.guaranteeFee !== '') {
      fee = guaranteedPortion * num(v.guaranteeFee, 3) / 100;
    } else if (loan <= 150000) {
      fee = guaranteedPortion * 0.02;
    } else if (loan <= 700000) {
      fee = guaranteedPortion * 0.03;
    } else {
      fee = Math.min(guaranteedPortion, 1000000) * 0.035 + Math.max(0, guaranteedPortion - 1000000) * 0.0375;
    }
    var monthly = monthlyPayment(loan, rate, years);
    var totalPaid = monthly * years * 12;
    var totalInterest = totalPaid - loan;
    var totalCost = totalInterest + fee;
    var yearly = [];
    var balance = loan;
    var r = (rate / 100) / 12;
    var paid = 0;
    for (var y = 0; y < years; y++) {
      for (var mo = 0; mo < 12; mo++) {
        var interest = balance * r;
        var principal = monthly - interest;
        balance -= principal;
        paid += monthly;
      }
      if (balance < 0) balance = 0;
      yearly.push({ year: y + 1, invested: round(paid), value: round(balance) });
    }
    return {
      hero: fmt(monthly),
      heroSub: 'principal and interest per month on a ' + fmt(loan) + ' loan over ' + years + ' years at ' + rate + '%',
      cards: [
        { label: 'Total Interest', value: fmt(totalInterest), tone: 'default' },
        { label: 'SBA Guarantee Fee', value: fmt(fee), tone: 'default' },
        { label: 'Total Loan Cost', value: fmt(totalCost), tone: 'green' }
      ],
      yearly: yearly,
      donut: { a: round(loan), b: round(totalInterest + fee), aLabel: 'Loan principal', bLabel: 'Interest + fees', centerLabel: 'interest' },
      insight: 'Interest and the guarantee fee add ' + fmt(totalCost) + ' to the ' + fmt(loan) + ' you borrow — about ' + (totalPaid + fee > 0 ? (totalCost / (totalPaid + fee) * 100).toFixed(0) : '0') + '% of everything you repay.',
      chartCaption: 'Year 1: ' + fmt(yearly[0].invested) + ' paid · Year ' + years + ': ' + fmt(0) + ' remaining balance',
      benchmark: null
    };
  }

  var SBA_FAQS = [
    { q: "What is an SBA 7(a) loan?", a: "The SBA 7(a) program is the Small Business Administration's main loan program. The SBA guarantees a portion of a loan made by a bank or other lender, which lets the lender offer larger amounts, longer terms, and lower down payments than a conventional business loan. Loan amounts run up to $5 million, and the funds can be used for working capital, equipment, inventory, real estate, or buying a business. The SBA guaranteed portion 75% 85% rule sets how much of the loan the SBA backs: 85% of loans up to $150,000 and 75% of larger loans." },
    { q: "How much is the SBA guarantee fee?", a: "Under SBA Information Notice 5000-872051 (FY2026) and Notice 5000-881797 (FY2027, effective Oct 1, 2026\u2013Sep 30, 2027), the upfront SBA 7(a) guaranty fee ranges from 2% to 3.75% of the guaranteed portion of the loan (85% guaranteed up to $150,000; 75% guaranteed above $150,000; 0.25% for maturities of 12 months or less). On a $500,000 loan, the 75% guaranteed portion is $375,000, so the 3% fee is $11,250 (2.25% of the gross loan). The upfront guaranty fee is paid separately and is NOT added to the financed amount or amortized into your monthly payment." },
    { q: "What credit score do I need for an SBA loan?", a: "Most SBA lenders look for a personal credit score of at least 650, and the best rates usually go to scores of 700 or higher. The lender also reviews the business's cash flow, collateral, and the owner's experience. A strong business with a weak credit score can still struggle, so check and improve your credit before applying." },
    { q: "How long does it take to get an SBA loan?", a: "Typically 30 to 90 days from a complete application to funding, though some specialized SBA lenders close faster and some banks take longer. The timeline depends on how complete your paperwork is and how quickly the lender's underwriting moves. Start the process well before the money is needed." },
    { q: "Can I use an SBA loan to buy a business?", a: "Yes \u2014 buying an existing business is one of the most common uses of the 7(a) program. The lender will want the business's financial history, a valuation, and a transition plan. The down payment is usually 10% of the purchase price, and the seller may be asked to finance part of the price as well." },
    { q: "What is the difference between SBA 7(a) and SBA 504 loans?", a: "The 7(a) program is flexible \u2014 it covers working capital, equipment, inventory, and real estate, with terms up to 10 years for most uses and 25 years for real estate. The 504 program is specifically for major fixed assets such as commercial real estate and heavy equipment, with long fixed-rate terms and a different structure. For general business funding, 7(a) is usually the right program." },
    { q: "How do I calculate my SBA loan payment?", a: "Enter the loan amount, interest rate, term, and guarantee fee. A $500,000 SBA 7(a) loan at 10.5% over 10 years with a 3% guarantee fee costs $6,747 a month in principal and interest, with $309,610 of total interest and a $11,250 guarantee fee, $320,860 of total loan cost on top of the $500,000 borrowed. That is the SBA business loan payment this calculator produces: principal and interest each month, with the guarantee fee shown separately." }
  ];

  /* ---------- Coast FIRE ---------- */
  function computeCoast(v) {
    var curAge = Math.round(num(v.currentAge, 30));
    var retAge = Math.round(num(v.retirementAge, 60));
    var current = num(v.currentInvested, 120000);
    var spending = num(v.annualSpending, 65000);
    var ret = num(v.annualReturn, 8);
    var swr = num(v.withdrawalRate, 4);
    var years = Math.max(1, retAge - curAge);
    var target = swr > 0 ? spending / (swr / 100) : 0;
    var coast = target / Math.pow(1 + ret / 100, years);
    var diff = current - coast;
    var atRetirement = current * Math.pow(1 + ret / 100, years);
    var yearly = [];
    for (var y = 1; y <= years; y++) {
      yearly.push({ year: y, invested: round(current), value: round(current * Math.pow(1 + ret / 100, y)) });
    }
    return {
      hero: fmt(coast),
      heroSub: 'invested today, growing at ' + ret + '% with no new contributions, reaches your ' + fmt(target) + ' FIRE number by age ' + retAge,
      cards: [
        { label: 'Target FIRE Number', value: fmt(target), tone: 'default' },
        { label: 'Current Invested', value: fmt(current), tone: 'default' },
        { label: diff >= 0 ? 'Surplus — Already Coasting' : 'Gap to Coast FIRE', value: fmtSigned(diff), tone: diff >= 0 ? 'green' : 'red' }
      ],
      yearly: yearly,
      donut: { a: round(current), b: round(Math.max(coast - current, 0)), aLabel: 'Invested today', bLabel: 'Still needed to coast', centerLabel: 'still needed' },
      insight: diff >= 0
        ? 'You are already coasting — your ' + fmt(current) + ' grows to ' + fmt(atRetirement) + ' by age ' + retAge + ' without another dollar contributed.'
        : 'You need ' + fmt(coast) + ' invested today to coast; you have ' + fmt(current) + ', a gap of ' + fmt(-diff) + '. Close it once, and compounding does the rest.',
      chartCaption: 'Age ' + (curAge + 1) + ': ' + fmt(yearly[0].value) + ' · Age ' + retAge + ': ' + fmt(atRetirement) + ' with no new contributions',
      benchmark: { kind: 'swr', nestEgg: round(atRetirement), monthlyIncome: round(atRetirement * 0.04 / 12), targetMonthly: round(spending / 12) }
    };
  }

  var COAST_FAQS = [
    { q: "What is Coast FIRE?", a: "Coast FIRE means you have saved enough that your investments will grow into your full retirement number on their own, with no further contributions. Once you reach your Coast FIRE number, you can stop saving for retirement and let compounding finish the job. You still work and earn, but the retirement plan is already funded." },
    { q: "How is Coast FIRE different from regular FIRE?", a: "Regular FIRE means you have saved the full target \u2014 25 times annual spending \u2014 and can retire now. Coast FIRE means you have saved the smaller amount that will grow into the target by your retirement age. Coast FIRE comes years earlier, but you keep working; regular FIRE is the point where work becomes fully optional." },
    { q: "What is a good safe withdrawal rate?", a: "The classic rule is 4%: withdraw 4% of your portfolio in the first year of retirement, then adjust for inflation each year. At 4%, the target is 25 times annual spending. Some planners now suggest 3.5% for extra safety, which raises the target to about 28.6 times spending. A lower withdrawal rate means a larger target and a larger Coast FIRE number." },
    { q: "Can I really stop contributing once I coast?", a: "Yes, mathematically \u2014 if the return assumption holds and the spending estimate is right. In practice, most people keep contributing something, because markets fall and plans change. Think of coasting as a safety net, not a command: the contributions are optional, but a small ongoing contribution is cheap insurance against a lower-than-expected return. That is the real question behind this page — when can I stop saving for retirement — and the answer is the day your invested balance first reaches your Coast FIRE number." },
    { q: "What return should I assume for Coast FIRE?", a: "Use a conservative figure: 6% to 7% a year for a diversified portfolio is prudent, and 8% is optimistic. The Coast FIRE number is very sensitive to this input \u2014 dropping the assumed return from 8% to 6% raises the age-30 coast number from $161,488 to $282,929 for the same target. Test your plan at two or three rates before deciding you are coasting." },
    { q: "Does Coast FIRE include Social Security?", a: "Not in this calculator. Social Security provides a separate income stream in retirement, which lowers the portfolio target \u2014 if you expect $25,000 a year from Social Security and need $65,000 total, the portfolio only needs to fund $40,000, so the target falls from $1,625,000 to $1,000,000. Enter the spending your portfolio must cover, after Social Security, for the most accurate result." }
  ];

  /* ---------- SWP ---------- */
  function computeSwp(v) {
    var portfolio = num(v.startingPortfolio, 750000);
    var withdrawal = num(v.monthlyWithdrawal, 3500);
    var annual = num(v.annualReturn, 7);
    var years = Math.max(1, Math.round(num(v.durationYears, 25)));
    var r = (annual / 100) / 12;
    var balance = portfolio;
    var withdrawn = 0;
    var depletedMonth = null;
    var yearly = [];
    for (var y = 0; y < years; y++) {
      for (var mo = 0; mo < 12; mo++) {
        if (depletedMonth !== null) break;
        var grown = balance * (1 + r);
        if (grown <= withdrawal) {
          withdrawn += grown;
          balance = 0;
          depletedMonth = y * 12 + mo + 1;
        } else {
          balance = grown - withdrawal;
          withdrawn += withdrawal;
        }
      }
      yearly.push({ year: y + 1, invested: round(withdrawn), value: round(Math.max(balance, 0)) });
    }
    var wdrRate = portfolio > 0 ? (withdrawal * 12 / portfolio) * 100 : 0;
    return {
      hero: fmt(Math.max(balance, 0)),
      heroSub: 'ending portfolio balance after ' + years + ' years of ' + fmt(withdrawal) + ' monthly withdrawals at ' + annual + '% return',
      cards: [
        { label: 'Total Withdrawn', value: fmt(withdrawn), tone: 'default' },
        { label: 'Withdrawal Rate', value: pct1(wdrRate) + ' / yr', tone: wdrRate <= 4 ? 'green' : 'default' },
        { label: 'Monthly Withdrawal', value: fmt(withdrawal), tone: 'default' }
      ],
      yearly: yearly,
      donut: { a: round(withdrawn), b: round(Math.max(balance, 0)), aLabel: 'Total withdrawn', bLabel: 'Ending balance', centerLabel: 'balance' },
      insight: balance >= portfolio
        ? 'Growth outpaced your withdrawals — you took out ' + fmt(withdrawn) + ' over ' + years + ' years and still ended with more than you started.'
        : (balance > 0
          ? 'You withdrew ' + fmt(withdrawn) + ' over ' + years + ' years and kept ' + fmt(balance) + ' of the portfolio intact.'
          : 'At this withdrawal rate the portfolio runs out after ' + Math.floor(depletedMonth / 12) + ' years and ' + (depletedMonth % 12) + ' months — you withdrew ' + fmt(withdrawn) + ' in total. Lower the withdrawal or raise the return assumption.'),
      chartCaption: 'Year 1: ' + fmt(yearly[0].value) + ' balance · Year ' + years + ': ' + fmt(Math.max(balance, 0)) + ' balance after ' + fmt(withdrawn) + ' withdrawn',
      benchmark: null
    };
  }

  var SWP_FAQS = [
    { q: "What is a systematic withdrawal plan?", a: "A Systematic Withdrawal Plan (SWP) is a method of taking regular, planned withdrawals \u2014 usually monthly \u2014 from an investment portfolio, most often in retirement. Instead of selling investments whenever cash is needed, you set a fixed withdrawal amount and the portfolio funds it on a schedule. The plan's job is to make the money last as long as you need it. This systematic withdrawal plan calculator shows the ending balance for the withdrawal, return, and horizon you enter." },
    { q: "How much can I safely withdraw each month?", a: "The classic guideline is 4% of the starting portfolio per year, adjusted for inflation \u2014 $2,500 a month on a $750,000 portfolio. Higher rates can work when returns are strong, as the calculator's defaults show at 5.6%, but they carry more risk. Test your withdrawal at a return one or two points below your assumption before deciding it is safe." },
    { q: "Will my portfolio run out?", a: "It depends on the withdrawal rate versus the return. If the withdrawal rate exceeds the return, the balance falls every year and eventually reaches zero. If the return exceeds the withdrawal rate, the balance grows. This calculator shows the ending balance for your inputs \u2014 if it is zero or negative, the withdrawal is too high for the horizon you entered. In other words, it answers the question every retiree asks — how long will my money last — for your withdrawal rate and return." },
    { q: "What is sequence-of-returns risk?", a: "It is the risk that poor returns arrive early in retirement, when withdrawals are already coming out. A crash in the first few years damages the portfolio far more than the same crash later, because the money sold at low prices never recovers. A conservative withdrawal rate and a cash buffer are the main defenses." },
    { q: "Should withdrawals increase with inflation?", a: "Yes, in real planning. A fixed $3,500 a month loses about half its purchasing power in 23 years at 3% inflation. This calculator uses a fixed withdrawal so the math stays clear \u2014 when you plan, increase the withdrawal by your inflation assumption each year, or equivalently, use a real (after-inflation) return rate." },
    { q: "Is SWP better than an annuity?", a: "Neither is universally better. An annuity guarantees income for life but gives up control of the principal and usually leaves nothing to heirs. An SWP keeps control and flexibility, and the balance can grow, but the income is not guaranteed and the money can run out. Many retirees use both: an annuity for essential expenses and an SWP for the rest." }
  ];

  /* ---------- 401(k) ---------- */
  function compute401k(v) {
    var balance = num(v.currentBalance, 45000);
    var salary = num(v.annualSalary, 95000);
    var contribPct = num(v.contributionRate, 8);
    var matchPct = num(v.employerMatch, 4);
    var years = Math.max(1, Math.round(num(v.years, 25)));
    var annual = num(v.annualReturn, 8.5);
    var r = (annual / 100) / 12;
    var monthlyEmp = salary * contribPct / 100 / 12;
    var monthlyMatch = salary * matchPct / 100 / 12;
    var monthlyTotal = monthlyEmp + monthlyMatch;
    var bal = balance;
    var totalContributed = balance;
    var yearly = [];
    for (var y = 0; y < years; y++) {
      for (var mo = 0; mo < 12; mo++) {
        bal = (bal + monthlyTotal) * (1 + r);
        totalContributed += monthlyTotal;
      }
      yearly.push({ year: y + 1, invested: round(totalContributed), value: round(bal) });
    }
    var empTotal = salary * contribPct / 100 * years;
    var matchTotal = salary * matchPct / 100 * years;
    var growth = bal - totalContributed;
    return {
      hero: fmt(bal),
      heroSub: 'projected 401(k) balance in ' + years + ' years — ' + fmt(monthlyTotal) + ' a month in, including ' + fmt(monthlyMatch) + ' of employer match',
      cards: [
        { label: 'Total Contributed (You + Start + Match)', value: fmt(totalContributed), tone: 'default' },
        { label: 'Free Employer Match Earned', value: fmt(matchTotal), tone: 'green' },
        { label: 'Investment Growth', value: fmtSigned(growth), tone: 'green' }
      ],
      yearly: yearly,
      donut: { a: round(totalContributed), b: round(Math.max(growth, 0)), aLabel: 'Total contributed', bLabel: 'Investment growth', centerLabel: 'growth' },
      insight: 'Your ' + fmt(empTotal) + ' of contributions plus ' + fmt(matchTotal) + ' of free employer match grows by ' + fmt(growth) + ' — the match alone is worth ' + fmt(matchTotal) + ' before any growth on it.',
      chartCaption: 'Year 1: ' + fmt(yearly[0].value) + ' balance · Year ' + years + ': ' + fmt(bal) + ' balance',
      benchmark: { kind: 'swr', nestEgg: round(bal), monthlyIncome: round(bal * 0.04 / 12), targetMonthly: null }
    };
  }

  var K401_FAQS = [
    { q: "How much should I contribute to my 401(k)?", a: "At minimum, contribute enough to capture the full employer match \u2014 that is free money. Financial planners often suggest saving 15% of gross income for retirement, including the match. On a $95,000 salary, 15% is $14,250 a year, or about $1,188 a month including a 4% match. Start with the match, then raise the rate by one point with every raise until you reach your target." },
    { q: "What is an employer match?", a: "An employer match is money your employer adds to your 401(k) based on your contributions. A common formula is a dollar-for-dollar match up to a percentage of salary \u2014 for example, 4% of salary. On a $95,000 salary, a 4% match is $3,800 a year, or $95,000 over 25 years, before any growth on it. The match usually vests over a few years, so check your plan's vesting schedule. This 401k employer match calculator adds that match to your own contributions every month, so the balance shown includes free money plus its growth." },
    { q: "What is the 401(k) contribution limit?", a: "For 2026, the employee contribution limit is $24,500 a year, plus an $8,000 catch-up contribution for workers age 50 and over. The total limit including employer contributions is $72,000. For 2027, the employee limit rises to $25,500 a year, plus an $8,500 catch-up for workers age 50 and over (IRS IR-2026-136). In short, the 2026 401k contribution limit $24,500 figure is the employee deferral ceiling. That 401k catch-up contribution is available from the year you turn 50, and it stacks on top of the $24,500 limit. The limits adjust for inflation most years, so check the current IRS figures when you plan." },
    { q: "When can I withdraw from a 401(k) without penalty?", a: "Generally at age 59 and a half. Withdrawals before that age usually trigger income tax plus a 10% early-withdrawal penalty, with exceptions for disability, certain medical expenses, and separation from service at age 55 or later. Required minimum distributions generally begin at age 73." },
    { q: "Should I choose a traditional or Roth 401(k)?", a: "A traditional 401(k) gives a tax deduction now and taxes withdrawals in retirement; a Roth 401(k) is funded with after-tax dollars and withdrawals in retirement are tax-free. Roth usually wins if you expect your tax rate to be higher in retirement than it is now, and traditional usually wins if you expect it to be lower. Many workers split contributions between the two." },
    { q: "What happens to my 401(k) when I change jobs?", a: "You can leave it with the old employer, roll it into your new employer's plan, or roll it into an IRA. Rolling into an IRA usually gives the widest investment choice and keeps the tax advantages intact. Cashing it out is the worst option: income tax plus a 10% penalty if you are under 59 and a half, and the loss of decades of compounding." }
  ];

  /* ---------- Mortgage Payoff ---------- */
  function computePayoff(v) {
    var balance = num(v.remainingBalance, 340000);
    var rate = num(v.annualRate, 6.5);
    var years = Math.max(1, Math.round(num(v.remainingYears, 27)));
    var extra = num(v.extraPayment, 250);
    var monthly = monthlyPayment(balance, rate, years);
    var totalMonths = years * 12;
    var normalInterest = monthly * totalMonths - balance;
    var r = (rate / 100) / 12;
    var bal = balance;
    var months = 0;
    var interestPaid = 0;
    var paid = 0;
    var yearly = [];
    while (bal > 0 && months < totalMonths * 2) {
      var interest = bal * r;
      var principal = monthly + extra - interest;
      if (principal <= 0) break;
      if (principal > bal) principal = bal;
      bal -= principal;
      interestPaid += interest;
      paid += monthly + extra;
      months++;
      if (months % 12 === 0 || bal <= 0) {
        yearly.push({ year: Math.ceil(months / 12), invested: round(paid), value: round(Math.max(bal, 0)) });
      }
    }
    var saved = normalInterest - interestPaid;
    var shaved = totalMonths - months;
    function durText(m) {
      var yy = Math.floor(m / 12), mm = m % 12;
      return yy + (yy === 1 ? ' year' : ' years') + (mm > 0 ? ' ' + mm + (mm === 1 ? ' month' : ' months') : '');
    }
    return {
      hero: fmt(Math.max(saved, 0)),
      heroSub: 'total interest saved by paying ' + fmt(extra) + ' extra each month on a ' + fmt(balance) + ' balance at ' + rate + '%',
      cards: [
        { label: 'Time Shaved Off', value: durText(Math.max(shaved, 0)) + ' (' + Math.max(shaved, 0) + ' months)', tone: 'green' },
        { label: 'New Payoff Time', value: durText(months), tone: 'default' },
        { label: 'Total Interest (With Extra)', value: fmt(interestPaid), tone: 'default' }
      ],
      yearly: yearly,
      donut: { a: round(balance), b: round(interestPaid), aLabel: 'Principal Paid', bLabel: 'Interest Paid', centerLabel: 'interest' },
      insight: 'Paying ' + fmt(monthly + extra) + ' a month instead of ' + fmt(monthly) + ' clears the loan in ' + durText(months) + ' instead of ' + durText(totalMonths) + ' — ' + durText(Math.max(shaved, 0)) + ' sooner, saving ' + fmt(Math.max(saved, 0)) + ' of interest.',
      chartCaption: 'Year 1: ' + fmt(yearly[0].invested) + ' paid · Final year: ' + fmt(0) + ' remaining balance',
      benchmark: null
    };
  }

  var PAYOFF_FAQS = [
    { q: "Does making extra payments really save money?", a: "Yes. Extra payments go directly to principal, which reduces the balance that future interest is charged on. Even $250 extra a month on a $340,000 loan at 6.5% saves about $98,793 of interest and cuts about 6 years from a 27-year term. Confirm with your lender that extra payments are applied to principal with no prepayment penalty. Those are the early mortgage payoff savings this calculator reports as total interest saved." },
    { q: "Is it better to pay extra on the mortgage or invest the money?", a: "It depends on the rates and your risk tolerance. Extra mortgage payments earn your mortgage rate \u2014 6.5% at the defaults \u2014 guaranteed. Investments may earn more, but with risk and tax. A common approach is to split the money: half to extra principal, half to investments. Clear high-rate debt and build an emergency fund before either." },
    { q: "What is the difference between extra principal and an extra payment?", a: "An extra principal payment reduces the balance immediately and saves interest on every remaining month. A regular extra payment that the servicer holds as a credit toward the next month's bill does not reduce the balance and saves nothing. Always specify that extra money goes to principal, and verify it on the statement." },
    { q: "Do biweekly payments help pay off a mortgage faster?", a: "Yes. Paying half the monthly payment every two weeks results in 26 half-payments a year, which equals 13 monthly payments \u2014 one extra payment per year. On a $340,000 loan at 6.5%, one extra payment a year saves roughly $79,180 of interest and cuts about 4 years and 9 months off the term, with no change to your monthly budget. Either way the goal is the same — pay off mortgage faster without changing what you can afford each month. The biweekly vs extra monthly payment choice comes down to habit: biweekly adds one extra payment a year automatically, while a fixed extra monthly amount lets you pick the exact number." },
    { q: "Will paying off my mortgage early hurt my credit score?", a: "Closing a mortgage can cause a small, temporary dip in a credit score, because the account closes and the mix of credit types changes. The effect is usually minor and short-lived, and the benefit of being debt-free far outweighs it. The score recovers as your other accounts continue in good standing." },
    { q: "Should I pay off my mortgage before retiring?", a: "It depends on the rate and your cash flow. A mortgage at 3% is cheap debt, and investing the money instead often earns more. A mortgage at 6.5% or higher is a different question, and many retirees value the security of entering retirement debt-free. Use this calculator to find the extra payment that clears the loan by your retirement date." },
    { q: "How do I calculate my mortgage payoff?", a: "Enter your remaining balance, interest rate, and years left, then add the extra monthly payment you can afford. The calculator works out the interest saved and the new payoff date. On a $340,000 balance at 6.5% with 27 years left, the normal payment is $2,229 a month and the loan costs $382,159 in interest. Paying $250 extra a month saves $98,793 of interest and clears the loan in 21 years instead of 27, 6 years sooner. Taxes and insurance held in escrow are separate from the loan balance, so they do not change the payoff date. This extra mortgage payment calculator does that math for any extra amount you enter." },
    { q: "How much sooner will I pay off my mortgage with $500 extra a month?", a: "Paying $500 extra a month on a $340,000 balance at 6.5% with 27 years left clears the loan in 17 years 4 months instead of 27, 9 years 8 months sooner, and saves $154,586 of interest. The monthly payment rises from $2,229 to $2,729. Use the calculator to test your own extra amount: every extra dollar goes straight to principal, so any extra payment shortens the loan and cuts the interest." }
  ];

  /* ---------- Profit Margin ---------- */
  function computeProfit(v) {
    var price = num(v.unitPrice, 79);
    var cost = num(v.unitCost, 24);
    var fixed = num(v.fixedOverhead, 4500);
    var units = Math.max(0, Math.round(num(v.monthlyUnits, 300)));
    var gpUnit = price - cost;
    var margin = price > 0 ? (gpUnit / price) * 100 : 0;
    var markup = cost > 0 ? (gpUnit / cost) * 100 : 0;
    var revenue = price * units;
    var totalCost = cost * units;
    var gross = gpUnit * units;
    var net = gross - fixed;
    var beUnits = gpUnit > 0 ? Math.ceil(fixed / gpUnit) : 0;
    var yearly = [];
    for (var y = 1; y <= 5; y++) {
      yearly.push({ year: y, invested: round((totalCost + fixed) * 12 * y), value: round(revenue * 12 * y) });
    }
    return {
      hero: fmtSigned(net),
      heroSub: 'net monthly profit — ' + fmt(gross) + ' gross profit on ' + fmt(revenue) + ' revenue, minus ' + fmt(fixed) + ' fixed overhead',
      cards: [
        { label: 'Gross Margin', value: pct2(margin) + '%', tone: 'default' },
        { label: 'Markup', value: pct2(markup) + '%', tone: 'default' },
        { label: 'Break-Even Units', value: beUnits + ' / mo', tone: 'default' }
      ],
      yearly: yearly,
      donut: { a: round(totalCost), b: round(gross), aLabel: 'Monthly COGS', bLabel: 'Monthly gross profit', centerLabel: 'profit' },
      insight: 'Each unit earns ' + fmt(gpUnit) + ' of gross profit, so ' + beUnits + ' units a month cover the ' + fmt(fixed) + ' overhead — every unit after that is ' + fmt(gpUnit) + ' of net profit.',
      chartCaption: 'Year 1: ' + fmt(revenue * 12) + ' revenue · Year 5: ' + fmt(revenue * 12 * 5) + ' revenue at ' + units + ' units a month',
      benchmark: { kind: 'margin', margin: Math.round(margin * 100) / 100, thresholds: [{ label: 'Thin Margin', max: 30 }, { label: 'Healthy Retail/Ecom', min: 30, max: 50 }, { label: 'High-Margin SaaS/Digital', min: 70 }] }
    };
  }

  var PROFIT_FAQS = [
    { q: "What is the difference between margin and markup?", a: "Gross margin is profit divided by the selling price; markup is profit divided by the cost. On a $79 product that costs $24, the profit is $55, the margin is 69.62%, and the markup is 229.17%. Margin is measured against what the customer pays, markup against what you paid. A 100% markup equals a 50% margin. This gross margin vs markup calculator shows both figures side by side from the same price and cost, so the difference is never a guess." },
    { q: "What is a good profit margin?", a: "It depends on the industry. Retail margins of 30% to 50% are common, software margins of 70% to 90% are normal, and grocery margins of 2% to 5% are typical. Compare your margin with businesses like yours, not with businesses in general \u2014 and remember that a high margin with low volume can earn less than a low margin with high volume." },
    { q: "How do I calculate break-even units?", a: "Divide fixed monthly overhead by gross profit per unit. With $4,500 of overhead and $55 of gross profit per unit, break-even is $4,500 / $55 = 81.82 units, rounded up to 82. Every unit sold beyond break-even adds its full gross profit to net profit. If you would rather solve for price than units, the break-even unit price is the price at which gross profit per unit exactly covers overhead at your expected volume." },
    { q: "Should I raise prices to improve margin?", a: "Usually yes, in small steps \u2014 if volume holds. A $4 increase from $79 to $83 raises net monthly profit from $12,000 to $13,200 at 300 units. But if the increase cuts volume below break-even, it backfires. Test price increases on a small scale, watch volume, and reverse the change if sales fall more than the margin gained." },
    { q: "What costs belong in COGS?", a: "COGS \u2014 cost of goods sold \u2014 includes everything directly tied to producing or acquiring the unit: materials, wholesale cost, manufacturing labor, shipping in, and packaging. It does not include rent, salaries, marketing, or software, which are fixed overhead. Payment processing fees and returns sit in between; count them in COGS if they scale with each sale." },
    { q: "How does volume affect profit?", a: "Above break-even, every additional unit adds its full gross profit to net profit, because fixed costs are already covered. Below break-even, every unit reduces the loss by its gross profit. That is why the break-even point matters more than the margin percentage: volume decides whether the margin turns into money." },
    { q: "How do I calculate my profit selling on eBay?", a: "Subtract what the item cost you from the selling price, then subtract the marketplace fee. On a $79 sale of an item that cost $24, the gross profit is $55 and the margin is 69.62% before fees. Enter the fee in the unit cost field to see the profit after fees. For example, a $10 fee makes the cost $34, the profit $45, and the margin 56.96%. The same math works for any channel — as an ecommerce profit calculator, enter the marketplace fee in the unit cost field and the profit shown is profit after fees." },
    { q: "How do Stripe or PayPal fees affect my profit margin?", a: "Both charge a percentage plus a fixed fee on each sale, so the fee comes straight out of your profit. At 2.9% plus $0.30, a typical card-processing rate, a $79 sale costs $2.59 in fees. Adding that to a $24 unit cost gives a $26.59 cost, $52.41 of profit, and a 66.34% margin instead of 69.62%, and break-even rises from 82 to 86 units a month on $4,500 of overhead." }
  ];

  /* ---------- TDEE & Macro ---------- */
  function computeTdee(v) {
    var lbs = num(v.weightLbs, 175);
    var inches = num(v.heightIn, 70);
    var age = Math.max(15, Math.round(num(v.age, 32)));
    var activity = String(v.activityLevel || 'moderate');
    var goal = String(v.goal || 'fat-loss');
    var sex = String(v.sex || 'male');
    var kg = lbs / 2.20462;
    var cm = inches * 2.54;
    var bmr = 10 * kg + 6.25 * cm - 5 * age + (sex === 'female' ? -161 : 5);
    var factors = { sedentary: 1.2, light: 1.375, moderate: 1.55, active: 1.725, extra: 1.9 };
    var factor = factors[activity] || 1.55;
    var tdee = bmr * factor;
    var adj = { 'fat-loss': 0.8, maintenance: 1.0, 'muscle-gain': 1.1 };
    var splits = { 'fat-loss': [0.35, 0.35, 0.30], maintenance: [0.30, 0.40, 0.30], 'muscle-gain': [0.30, 0.45, 0.25] };
    var goalCals = tdee * (adj[goal] != null ? adj[goal] : 0.8);
    var split = splits[goal] || splits['fat-loss'];
    var protein = goalCals * split[0] / 4;
    var carbs = goalCals * split[1] / 4;
    var fats = goalCals * split[2] / 9;
    var goalLabel = goal === 'fat-loss' ? 'Fat Loss' : (goal === 'muscle-gain' ? 'Muscle Gain' : 'Maintenance');
    return {
      hero: Math.round(goalCals).toLocaleString('en-US') + ' kcal',
      heroSub: 'daily calories for ' + goalLabel + ' — maintenance (TDEE) is ' + Math.round(tdee).toLocaleString('en-US') + ' kcal at a BMR of ' + Math.round(bmr).toLocaleString('en-US') + ' kcal',
      cards: [
        { label: 'Protein', value: Math.round(protein) + ' g', tone: 'default' },
        { label: 'Carbs', value: Math.round(carbs) + ' g', tone: 'default' },
        { label: 'Fats', value: Math.round(fats) + ' g', tone: 'default' }
      ],
      yearly: null,
      donut: null,
      insight: 'Your body burns about ' + Math.round(tdee).toLocaleString('en-US') + ' calories a day at this activity level. The ' + goalLabel + ' target of ' + Math.round(goalCals).toLocaleString('en-US') + ' calories splits into ' + Math.round(protein) + ' g protein, ' + Math.round(carbs) + ' g carbs, and ' + Math.round(fats) + ' g fat.',
      chartCaption: 'BMR ' + Math.round(bmr).toLocaleString('en-US') + ' kcal · TDEE ' + Math.round(tdee).toLocaleString('en-US') + ' kcal · ' + goalLabel + ' target ' + Math.round(goalCals).toLocaleString('en-US') + ' kcal',
      benchmark: { kind: 'calories', maintenance: Math.round(tdee), mildLoss: Math.round(tdee - 250), steadyLoss: Math.round(tdee - 500), leanBulk: Math.round(tdee + 300) }
    };
  }

  var TDEE_FAQS = [
    { q: "What is TDEE?", a: "TDEE \u2014 total daily energy expenditure \u2014 is the total number of calories your body burns in a day, including basal metabolism, activity, exercise, and digestion. It is the maintenance calorie level: eat your TDEE and your weight stays stable, eat below it and you lose weight, eat above it and you gain. This calculator estimates TDEE from the Mifflin-St Jeor equation plus an activity factor. This total daily energy expenditure calculator multiplies your BMR by an activity factor to estimate it, then adjusts for your goal." },
    { q: "What is BMR?", a: "BMR \u2014 basal metabolic rate \u2014 is the calories your body burns at complete rest, just keeping you alive: breathing, circulating blood, and maintaining body temperature. For the defaults \u2014 175 pounds, 70 inches, age 32 \u2014 BMR is 1,750 calories a day, which is about 65% of the 2,713-calorie TDEE. Activity and exercise make up most of the rest." },
    { q: "How many calories should I eat to lose weight?", a: "A 20% deficit below TDEE is a good starting point for most people \u2014 2,170 calories against a 2,713-calorie TDEE at the defaults, which predicts about a pound of fat loss per week. Larger deficits work faster but cost more muscle and are harder to sustain. Track your weight for two to three weeks and adjust by 100 to 200 calories based on the trend. The cutting vs bulking calories difference is the adjustment after TDEE: a cut eats about 20% below it, a bulk about 10% above it." },
    { q: "How much protein do I need?", a: "For fat loss or muscle gain, most evidence supports about 0.8 to 1.1 g per pound of body weight per day, and this calculator targets the higher end \u2014 190 g for a 175-pound person on the fat-loss split. Higher protein preserves muscle in a deficit, supports growth in a surplus, and improves fullness. Spread it across meals rather than eating it all at once." },
    { q: "Are the macro percentages the same for everyone?", a: "No. The splits in this calculator are starting points: fat loss uses 35% protein, 35% carbs, 30% fat; maintenance uses 30% protein, 40% carbs, 30% fat; muscle gain uses 30% protein, 45% carbs, 25% fat. Individual preferences, training style, and how you feel matter \u2014 some people do better with more carbs, others with more fat. Keep protein fixed and adjust the carb-to-fat ratio to what you sustain best. That is why this macro split calculator changes the protein, carb, and fat split with the goal you pick — fat loss, maintenance, or muscle gain." },
    { q: "How accurate is the Mifflin-St Jeor equation?", a: "It is the most accurate widely used equation for the average adult, typically within 10% of measured resting metabolism. It is less accurate for very muscular people and for people with obesity. Treat the result as a starting estimate: follow the target for two to three weeks, track your weight trend, and adjust up or down by 100 to 200 calories based on what actually happens. The Mifflin-St Jeor BMR formula this calculator uses — 10 x weight in kg + 6.25 x height in cm - 5 x age + 5 — is the equation most dietitians use as a starting estimate." }
  ];


  /* ---------- Mortgage (added 2026-11-26 migration) ----------
     Source: site/mortgage-payment-calculator.html spec (P0 page).
     Same formula: P&I via monthlyPayment, PMI 0.65%/yr under 20% down,
     taxes/insurance/HOA added monthly, lifetime interest = P&I x n - principal. */
  function computeMortgage(v) {
    var price = num(v.price, 425000);
    var downPct = num(v.downPct, 20);
    var rate = num(v.rate, 6.25);
    var term = Math.max(1, Math.round(num(v.term, 30)));
    var taxes = num(v.taxes, 5100);
    var insurance = num(v.insurance, 1650);
    var hoa = num(v.hoa, 0);
    var down = price * downPct / 100;
    var principal = Math.max(0, price - down);
    var pi = monthlyPayment(principal, rate, term);
    var pmi = downPct < 20 ? principal * 0.0065 / 12 : 0;
    var taxInsHoa = taxes / 12 + insurance / 12 + hoa + pmi;
    var total = pi + taxInsHoa;
    var interest = Math.max(0, pi * term * 12 - principal);
    var pi15 = monthlyPayment(principal, rate, 15);
    var int15 = Math.max(0, pi15 * 15 * 12 - principal);
    return {
      hero: fmt2(total),
      heroSub: 'a month — ' + fmt2(pi) + ' principal & interest plus ' + fmt2(taxInsHoa) + ' taxes, insurance & HOA',
      cards: [
        { label: 'Monthly Principal & Interest', value: fmt2(pi), tone: 'default' },
        { label: 'Monthly Taxes, Ins & HOA', value: fmt2(taxInsHoa), tone: 'default' },
        { label: 'Total Lifetime Interest', value: fmt2(interest), tone: 'default' }
      ],
      donut: { principal: round(principal), interest: round(interest), centerLabel: 'interest' },
      insight: 'A ' + fmt(price) + ' home with ' + downPct + '% down leaves a ' + fmt2(principal) + ' loan. At ' + rate + '% over ' + term + ' years the total payment is ' + fmt2(total) + ' a month, and the loan costs ' + fmt2(interest) + ' in interest over its life — a 15-year term would save ' + fmt2(interest - int15) + ' of that interest.'
    };
  }

  var MORTGAGE_FAQS = [
    { q: "How is the monthly mortgage payment calculated?", a: "Start with the loan amount: the home price minus the down payment. Divide the annual interest rate by 12 to get the monthly rate, multiply the term in years by 12 to get the number of payments, then apply the formula M = P x r / (1 - (1 + r) to the power of -n), and add monthly taxes, insurance, PMI, and HOA. The payment stays fixed while the split changes — an amortization schedule shows interest heavy early on and principal heavy later, even though the monthly total never moves." },
    { q: "What does PITI stand for?", a: "Principal, Interest, Property taxes, and Homeowners insurance \u2014 the four parts of a standard mortgage payment, often with PMI and HOA dues added on top. This calculator adds all of them, so the total it shows is the number that actually leaves your bank account each month. That is what makes this a PITI mortgage calculator: the payment is built from principal, interest, taxes, and insurance, with PMI and HOA dues added on top." },
    { q: "How much is PMI, and when does it drop off?", a: "If your down payment is under 20%, the lender adds private mortgage insurance, here estimated at 0.65% of the loan amount per year. PMI drops off once you reach 20% equity. On the worked-example $270,000 loan it is $146.25 a month. Putting 20% down avoids PMI entirely." },
    { q: "Is a 15-year mortgage better than a 30-year mortgage?", a: "The 15-year loan costs $821.80 more every month ($3,477.74 vs $2,655.94) but saves $228,895.06 in interest over the life of the loan ($184,742.79 vs $413,637.85). The 30-year term is the right choice when the lower payment is what makes the home affordable; the 15-year term wins when you can afford the higher payment and want the house paid off sooner." },
    { q: "What is the total monthly payment at the defaults?", a: "$2,655.94 a month: $2,093.44 of principal and interest plus $562.50 of taxes, insurance, and HOA, on a $425,000 home with 20% down at 6.25% over 30 years." },
    { q: "What is the monthly payment on a $250,000 mortgage?", a: "At 6.25% over 30 years, the principal and interest payment on a $250,000 loan is $1,539.29 a month. Taxes, insurance, and PMI sit on top of that. Enter your home price, down payment, rate, and annual taxes and insurance above for the full monthly payment, including escrow." },
    { q: "How much does the interest rate change my monthly payment?", a: "A lot. On a $250,000 loan over 30 years, the principal and interest payment is $1,380.51 a month at 5.25%, $1,539.29 at 6.25%, and $1,705.44 at 7.25%. Each point of rate is worth roughly $160 a month on this loan, about $58,000 over 30 years. Enter your rate above to see your exact payment." }
  ];

  /* ---------- Compound Interest (added 2026-11-26 migration) ----------
     Source: site/compound-interest-calculator.html spec (P0 page).
     Same formula: principal compounds at the picked frequency, monthly
     contributions compound monthly; real value = FV / (1 + inflation)^t. */
  function computeCompound(v) {
    var principal = num(v.principal, 25000);
    var monthly = num(v.monthly, 1000);
    var rate = num(v.rate, 9);
    var years = Math.max(1, Math.round(num(v.years, 20)));
    var compFreq = Math.max(1, num(v.compFreq, 12));
    var inflation = num(v.inflation, 2.5);
    var s = rate / 100 / 12, months = years * 12;
    function fvFor(yrs) {
      var m = yrs * 12;
      return principal * Math.pow(1 + rate / 100 / compFreq, compFreq * yrs)
        + (s > 0 ? monthly * ((Math.pow(1 + s, m) - 1) / s) : monthly * m);
    }
    function balAt(yr) { return fvFor(yr); }
    var fv = fvFor(years);
    var contributed = principal + monthly * months;
    var growth = fv - contributed;
    var real = fv / Math.pow(1 + inflation / 100, years);
    var yearly = [];
    for (var y = 1; y <= years; y++) {
      yearly.push({ year: y, invested: round(principal + monthly * 12 * y), value: round(balAt(y)) });
    }
    var fvDelayed = years > 5 ? fvFor(years - 5) : null;
    return {
      hero: fmt2(fv),
      heroSub: 'in ' + years + ' years — ' + fmt2(growth) + ' of it compound interest on ' + fmt2(contributed) + ' contributed',
      cards: [
        { label: 'Total Compound Interest Earned', value: fmt2(growth), tone: 'green' },
        { label: 'Total Principal Contributed', value: fmt2(contributed), tone: 'default' },
        { label: 'Inflation-Adjusted Value', value: fmt2(real), tone: 'default' }
      ],
      yearly: yearly,
      donut: { a: round(contributed), b: round(Math.max(growth, 0)), aLabel: 'Total contributed', bLabel: 'Compound growth', centerLabel: 'growth' },
      insight: 'The nominal balance is only half the story: at ' + inflation + '% inflation, ' + fmt2(fv) + ' in ' + years + ' years buys what about ' + fmt2(real) + ' buys today. That is why the return you enter should be judged against inflation.',
      chartCaption: 'Year 1: ' + fmt2(balAt(1)) + ' balance · Year ' + years + ': ' + fmt2(fv) + ' balance',
      benchmark: fvDelayed === null ? null : { kind: 'cost-of-waiting', cost: round(fv - fvDelayed), fvNow: round(fv), fvDelayed: round(fvDelayed) }
    };
  }

  var COMPOUND_FAQS = [
    { q: "What is compound interest?", a: "Compound interest means your returns earn returns of their own. The future value is FV = P(1 + r/n) to the power (n × t) + PMT x [((1 + r/12) to the power (12t) - 1) / (r/12)], where P is the starting principal, r the annual return, n the compounding frequency, PMT the monthly contribution, and t the years." },
    { q: "What is the future value at the defaults?", a: "$818,115.66 on $265,000.00 of total contributions, so $553,115.66 is compound interest. At 2.5% inflation that balance buys what about $499,272 buys today." },
    { q: "Does compounding daily beat compounding monthly by much?", a: "Barely. On $10,000 at 8% after 10 years, monthly compounding gives $22,196.40 and daily gives $22,253.46 \u2014 a difference of only $57.06. Monthly beats annual by $607.15 on the same $10,000. The jump from annual to monthly matters far more than the jump from monthly to daily. In other words, the daily vs monthly compounding gap is only $57.06 on $10,000 over 10 years — real, but small next to the gap from starting earlier or contributing more." },
    { q: "How long does money take to double?", a: "Divide 72 by the annual return. At 6%, money doubles in about 12 years; at 8%, about 9 years; at 10%, about 7 years. The exact doubling time is ln(2) / ln(1 + r), but the Rule of 72 is close enough to compare rates at a glance." },
    { q: "Why does starting early matter more than contributing more?", a: "On $25,000 plus $1,000 a month at 9%, the first 10 years build about $255,000, but the second 10 years add roughly $563,000 \u2014 most of the growth lands late, when the balance is large. Starting five years earlier is usually worth more than doubling the monthly contribution later. That is the power of compounding over time: the earliest contributions have the longest runway, so they do the most work." },
    { q: "How do I calculate my return on investment?", a: "Divide the total gain by the total amount contributed. On $25,000 plus $1,000 a month at 9% for 20 years, the balance reaches $818,115.66 on $265,000 contributed, a gain of $553,115.66, which is a 208.72% return on investment. After 10 years the same plan reaches $254,798.20 on $145,000 contributed, a $109,798.20 gain. Enter your own numbers above to see your return, and remember the inflation-adjusted figure is what the money will actually buy." }
  ];

  /* ---------- Retirement (added 2026-11-26 migration) ----------
     Source: site/retirement-calculator.html spec (P0 page).
     Same formula: FV = savings x (1+r)^months + contrib x ((1+r)^months - 1)/r,
     r = annual return / 12, months = (retirement age - age) x 12. */
  function computeRetirement(v) {
    var age = Math.round(num(v.age, 30));
    var retireAge = Math.round(num(v.retireAge, 65));
    var savings = num(v.savings, 10000);
    var contrib = num(v.contrib, 500);
    var annual = num(v.ret, 7);
    var years = Math.max(0, retireAge - age);
    var months = years * 12;
    var r = (annual / 100) / 12;
    var growth = Math.pow(1 + r, months);
    var fv = r === 0 ? savings + contrib * months : savings * growth + contrib * (growth - 1) / r;
    var totalContrib = savings + contrib * months;
    var gain = fv - totalContrib;
    var yearly = [];
    for (var y = 1; y <= years; y++) {
      var m2 = y * 12, g2 = Math.pow(1 + r, m2);
      var balY = r === 0 ? savings + contrib * m2 : savings * g2 + contrib * (g2 - 1) / r;
      yearly.push({ year: y, invested: round(savings + contrib * m2), value: round(balY) });
    }
    return {
      hero: fmt2(fv),
      heroSub: 'at age ' + retireAge + ' — ' + fmt2(gain) + ' of investment growth on ' + fmt2(totalContrib) + ' contributed',
      cards: [
        { label: 'Total Contributions', value: fmt2(totalContrib), tone: 'default' },
        { label: 'Investment Growth', value: fmtSigned(gain), tone: 'green' },
        { label: 'Monthly Income (4% Rule)', value: fmt2(fv * 0.04 / 12), tone: 'default' }
      ],
      yearly: yearly,
      donut: { a: round(totalContrib), b: round(Math.max(gain, 0)), aLabel: 'Total contributed', bLabel: 'Investment growth', centerLabel: 'growth' },
      insight: 'A common rule of thumb is the 4% rule: withdraw 4% in the first year of retirement and the money should last about 30 years — so a $60,000 annual income from savings needs roughly a $1,500,000 target.',
      chartCaption: yearly.length ? 'Year 1: ' + fmt2(yearly[0].value) + ' balance · Year ' + years + ': ' + fmt2(fv) + ' balance' : '',
      benchmark: { kind: 'swr', nestEgg: round(fv), monthlyIncome: round(fv * 0.04 / 12), targetMonthly: null }
    };
  }

  var RETIREMENT_FAQS = [
    { q: "How much do I need to retire?", a: "A common rule of thumb is the 4% rule: withdraw 4% of your savings in the first year of retirement, then adjust that amount for inflation each year after, and the money should last about 30 years. That makes your target roughly 25 times the annual income you want from your savings \u2014 $1,500,000 for $60,000 a year. That 25-times-spending target is the 4% rule retirement shorthand: save 25 times what you spend in a year, withdraw 4% in the first year, and adjust for inflation after that." },
    { q: "How is the balance at retirement calculated?", a: "Balance = savings x (1 + r) to the power months + contribution x [((1 + r) to the power months - 1) / r], where r is the monthly return (annual return divided by 12) and months is (retirement age - current age) x 12. The retirement income projection then follows the 4% rule: divide the balance at retirement by 25 for a first-year income estimate." },
    { q: "Does starting early really matter?", a: "Starting at 30 ends with about 2.2 times as much as starting at 40, and about 5.4 times as much as starting at 50 \u2014 on the exact same $500 a month. At the defaults the balance is $1,015,588.82; starting at 40 it would be $462,290.03, and at 50 only $186,970.62." },
    { q: "What does the result leave out?", a: "Taxes, inflation, and employer matching. A balance of $1,015,588.82 in 35 years buys about what $360,923 buys now at 3% inflation. Money in a traditional 401(k) or IRA is taxed when you withdraw it, required minimum distributions begin at age 73 \u2014 or 75 if you were born in 1960 or later \u2014 and Social Security replaces only part of your pre-retirement income." },
    { q: "What if I want to retire well before 65?", a: "The math runs the other way: fewer years to save and more years to fund. The FIRE retirement calculator is built for that plan." }
  ];

  /* ---------- BMI (added 2026-11-26 migration) ----------
     Source: site/bmi-calculator.html spec (P0 page).
     Same formula and validation messages: BMI = kg / m^2, categories
     18.5 / 25 / 30, healthy range 18.5 x m^2 to 24.9 x m^2. */
  function computeBmi(v) {
    var unitSel = v.unitSel || 'us';
    var kg, m;
    if (unitSel === 'metric') {
      var wkg = parseFloat(v.weightKg), hcm = parseFloat(v.heightCm);
      if (!isFinite(wkg) || wkg < 9 || wkg > 680) return { hero: 'Enter a weight between 9 and 680 kilograms', heroSub: 'Check your entries', cards: [] };
      if (!isFinite(hcm) || hcm < 50 || hcm > 250) return { hero: 'Enter a height between 50 and 250 centimeters', heroSub: 'Check your entries', cards: [] };
      kg = wkg; m = hcm / 100;
    } else {
      var wlb = parseFloat(v.weightLb), hft = parseFloat(v.heightFt), hin = parseFloat(v.heightIn);
      if (!isFinite(wlb) || wlb < 20 || wlb > 1500) return { hero: 'Enter a weight between 20 and 1,500 pounds', heroSub: 'Check your entries', cards: [] };
      if (!isFinite(hft) || hft < 2 || hft > 8) return { hero: 'Enter a height between 2 and 8 feet', heroSub: 'Check your entries', cards: [] };
      if (!isFinite(hin) || hin < 0 || hin > 11) return { hero: 'Enter a height between 0 and 11 inches', heroSub: 'Check your entries', cards: [] };
      kg = wlb * 0.45359237; m = (hft * 12 + hin) * 0.0254;
    }
    var bmi = kg / (m * m);
    var cat = bmi < 18.5 ? 'Underweight' : bmi < 25 ? 'Normal weight' : bmi < 30 ? 'Overweight' : 'Obese';
    var loKg = 18.5 * m * m, hiKg = 24.9 * m * m;
    var range = loKg.toFixed(1) + ' – ' + hiKg.toFixed(1) + ' kg';
    if (unitSel !== 'metric') range += ' (' + (loKg * 2.20462).toFixed(1) + ' – ' + (hiKg * 2.20462).toFixed(1) + ' lb)';
    var bmiStr = (Math.round(bmi * 100) / 100).toFixed(2);
    return {
      hero: bmiStr,
      heroSub: 'Body Mass Index — ' + cat,
      cards: [
        { label: 'Weight Category', value: cat, tone: 'default' },
        { label: 'Healthy Weight Range', value: range, tone: 'default' }
      ],
      insight: 'BMI is a screening tool, not a verdict on one person\u2019s health. Because it only uses weight and height, it cannot tell muscle apart from fat, so pair the result with a waist measurement and how you actually feel and move.'
    };
  }

  var BMI_FAQS = [
    { q: "What is BMI?", a: "Body Mass Index is weight divided by height squared: BMI = kg / m\u00b2. It is a quick screening tool, not a diagnosis. This body mass index calculator does that division for you in US or metric units and shows which category the result falls into." },
    { q: "What are the BMI categories?", a: "A BMI under 18.5 is considered underweight, 18.5 to 24.9 is the healthy range, 25 to 29.9 is overweight, and 30 or above is obese. Those four bands are the adult BMI chart used worldwide: underweight below 18.5, healthy 18.5 to 24.9, overweight 25 to 29.9, and obese at 30 or above." },
    { q: "Why can BMI mislead?", a: "BMI does not measure body fat directly, so it can mislead for very muscular people, older adults, and children. Athletes with a lot of muscle can have a high BMI while being lean. For a fuller picture, combine BMI with waist size and body fat percentage." },
    { q: "What is a healthy weight for my height?", a: "At 5 feet 9 inches, the healthy weight range is 56.8 to 76.5 kg (125.3 to 168.6 lb). At 5 feet 10 inches it is 58.5 to 78.7 kg (128.9 to 173.5 lb). That table is the healthy weight range by height the calculator shows: the weights that keep BMI between 18.5 and 24.9 for your height." }
  ];

  var ENTRIES = {};

  /* ---------- Personal Loan (added 2026-12-01 migration) ----------
     Source: site/personal-loan-calculator.html legacy page.
     Same formula: PMT via monthlyPayment, month-by-month amortization
     with extra payments to principal; true APR solves the present
     value of the n monthly payments against the net proceeds
     (loan minus origination fee) by bisection. */
  var PERSONAL_LOAN_FAQS = [
    { q: "How does this personal loan calculator work out my monthly payment?", a: "Enter the loan amount, the annual interest rate, and the term in years. The calculator uses PMT = Loan x r / (1 - (1 + r)^-n), where r is the monthly rate and n is the number of payments." },
    { q: "Does a longer loan term save money?", a: "No. A longer term lowers the monthly payment but raises the total interest, because the balance is charged interest for more months. A $15,000 loan at 9% costs about twice the interest over 10 years as over 5." },
    { q: "What is Total Interest on a personal loan?", a: "Total Interest is the monthly payment times the number of months, minus the amount borrowed. It is the full cost of borrowing on top of the loan itself." },
    { q: "What is an origination fee on a personal loan?", a: "An origination fee is a one-off charge the lender takes out of the loan when it is paid out — a 5% fee on a $15,000 loan is $750, so $14,250 reaches your account. The fee raises the true APR: at 9% over 5 years the true APR is 11.22% with a 5% fee, against 9% with no fee." },
    { q: "How much is the monthly payment on a personal loan?", a: "It depends on the amount, the rate, and the term. A $15,000 loan at 9% over 5 years costs $311.38 a month, with $3,682.52 of total interest and $18,682.52 paid overall. Enter your own amount, rate, and term above to see your payment. A shorter term raises the payment but cuts the total interest." },
    { q: "How much does a personal loan cost in total?", a: "The total cost is the payment times the number of months. A $15,000 loan at 9% costs $3,682.52 in interest over 5 years ($18,682.52 paid overall) but $7,801.64 over 10 years ($22,801.64 overall). Stretching from 5 years to 10 cuts the payment from $311.38 to $190.01 a month, but adds $4,119.12 of interest, so take the shortest term whose payment fits your budget." }
  ];
  function computePersonalLoan(v) {
    var loan = num(v.loanAmount, 15000);
    var annualRate = num(v.annualRate, 9);
    var termYears = Math.max(1, Math.round(num(v.termYears, 5)));
    var feePct = num(v.originationFee, 0);
    var extra = num(v.extraPayment, 0);
    var monthly = monthlyPayment(loan, annualRate, termYears);
    var r = (annualRate / 100) / 12;
    var n = termYears * 12;
    var bal = loan;
    var totalPaid = 0;
    var totalInterest = 0;
    var months = 0;
    var yearly = [];
    while (bal > 0 && months < n * 2) {
      var interest = bal * r;
      var payment = Math.min(monthly + extra, bal + interest);
      var principal = payment - interest;
      if (principal <= 0) break;
      bal -= principal;
      if (bal < 0.01) bal = 0; /* sub-cent float residue is paid off */
      totalPaid += payment;
      totalInterest += interest;
      months++;
      if (months % 12 === 0 || bal <= 0) {
        yearly.push({ year: Math.ceil(months / 12), invested: round(totalPaid), value: round(Math.max(bal, 0)) });
      }
    }
    totalInterest = totalPaid - loan;
    var netProceeds = loan * (1 - feePct / 100);
    var trueApr = annualRate;
    if (netProceeds > 0 && netProceeds < loan) {
      var pv = function (rr) { return rr === 0 ? monthly * n : monthly * (1 - Math.pow(1 + rr, -n)) / rr; };
      var lo = 0, hi = 0.05, guard = 0;
      while (pv(hi) > netProceeds && guard < 100) { hi *= 2; guard++; }
      for (var i = 0; i < 200; i++) {
        var mid = (lo + hi) / 2;
        if (pv(mid) > netProceeds) lo = mid; else hi = mid;
      }
      trueApr = ((lo + hi) / 2) * 12 * 100;
    }
    return {
      hero: fmt2(monthly),
      heroSub: 'a month — ' + fmt(loan) + ' at ' + annualRate + '% over ' + termYears + ' years, ' + fmt2(totalInterest) + ' total interest',
      cards: [
        { label: 'Total Interest', value: fmt2(totalInterest), tone: 'default' },
        { label: 'Total Paid', value: fmt2(totalPaid), tone: 'default' },
        { label: 'True APR', value: trueApr.toFixed(2) + '%', tone: 'green' }
      ],
      yearly: yearly,
      donut: { a: round(loan), b: round(totalInterest), aLabel: 'Loan principal', bLabel: 'Total interest', centerLabel: 'interest' },
      insight: 'A ' + fmt(loan) + ' personal loan at ' + annualRate + '% over ' + termYears + ' years costs ' + fmt2(monthly) + ' a month and ' + fmt2(totalInterest) + ' in total interest (' + fmt2(totalPaid) + ' total repaid).',
      chartCaption: 'Year 1: ' + fmt(yearly[0].value) + ' balance · Final year: $0 remaining balance'
    };
  }

  /* ---------- HELOC (added 2026-12-01 migration) ----------
     Source: site/heloc-calculator.html legacy page.
     Max line = home value x max CLTV minus mortgage balance;
     interest-only draw payment and P&I repayment payment. */
  var HELOC_FAQS = [
    { q: "How does this HELOC calculator work out my credit limit?", a: "Multiply your home value by the maximum combined loan-to-value percentage, then subtract your current mortgage balance. The calculator shows the maximum credit line and the credit left after your planned draw." },
    { q: "What is the interest-only payment on a HELOC?", a: "During the draw period you usually pay interest only on the amount you drew. The calculator shows that payment as the draw amount times the rate divided by 12." },
    { q: "How is the HELOC repayment payment different?", a: "Once the repayment period starts, the drawn balance is paid back like a normal loan, so the payment includes principal as well as interest. The calculator shows both payments so you can plan for the jump." },
    { q: "Can I use a HELOC to pay off my mortgage faster?", a: "Yes. You draw from the credit line and put the lump sum toward your mortgage principal, which cuts the interest the mortgage charges. On a $500,000 home with a $300,000 mortgage at an 80% limit, the credit line is $100,000. Drawing $50,000 at 8.5% costs $354.17 a month interest-only during the draw period, then $433.91 a month over 20 years once repayment starts, so the plan only works if that repayment payment fits your budget, and the rate is usually variable." },
    { q: "What is the difference between a HELOC and a home equity loan?", a: "A HELOC is a revolving line of credit you draw from as needed during a draw period, usually at a variable rate, so you only pay interest on the amount you have actually borrowed. A home equity loan gives you a single lump sum up front at a fixed rate, repaid in equal monthly payments of principal and interest over a set term. Choose a HELOC when you need flexible access to funds over time, and a home equity loan when you want one fixed amount with predictable payments." },
    { q: "What combined loan-to-value (CLTV) limit do most HELOC lenders require?", a: "Most HELOC lenders cap combined loan-to-value at 80% to 85%, meaning your mortgage balance plus the HELOC credit line cannot exceed 80% to 85% of your home's value. Your equity is the home's value minus what you still owe on the mortgage, so a larger equity cushion usually qualifies you for a bigger credit line and a lower rate. This calculator uses the maximum CLTV you enter to work out your credit limit as home value times max CLTV minus your current mortgage balance." },
    { q: "Are HELOC interest payments tax-deductible?", a: "Under IRS Publication 936, HELOC interest is generally deductible only when the borrowed funds are used to buy, build, or substantially improve the home that secures the loan. Interest on money used for other purposes, such as paying off credit cards or funding a holiday, is generally not deductible. This is general information only, not tax advice, so check your own situation with a qualified tax professional before claiming a deduction." }
  ];
  function computeHeloc(v) {
    var homeValue = num(v.homeValue, 500000);
    var mortgageBalance = num(v.mortgageBalance, 300000);
    var maxCltv = num(v.maxCltv, 80);
    var drawAmount = num(v.drawAmount, 50000);
    var annualRate = num(v.annualRate, 8.5);
    var repaymentYears = Math.max(1, Math.round(num(v.repaymentYears, 20)));
    var maxLine = Math.max(0, homeValue * (maxCltv / 100) - mortgageBalance);
    var availCredit = maxLine - drawAmount;
    var ioMonthly = drawAmount * ((annualRate / 100) / 12);
    var repayMonthly = monthlyPayment(drawAmount, annualRate, repaymentYears);
    return {
      hero: fmt2(maxLine),
      heroSub: 'available credit after draw: ' + fmt2(availCredit) + ' on a ' + fmt(homeValue) + ' home at ' + maxCltv + '% max CLTV',
      cards: [
        { label: 'Available After Draw', value: fmt2(availCredit), tone: availCredit >= 0 ? 'green' : 'red' },
        { label: 'Interest-Only (Draw)', value: fmt2(ioMonthly) + '/mo', tone: 'default' },
        { label: 'Repayment (' + repaymentYears + ' Yrs)', value: fmt2(repayMonthly) + '/mo', tone: 'default' }
      ],
      insight: 'At ' + maxCltv + '% max CLTV on a ' + fmt(homeValue) + ' home with a ' + fmt(mortgageBalance) + ' mortgage, your maximum HELOC line is ' + fmt2(maxLine) + '. Drawing ' + fmt(drawAmount) + ' at ' + annualRate + '% costs ' + fmt2(ioMonthly) + '/mo interest-only during the draw period and ' + fmt2(repayMonthly) + '/mo over ' + repaymentYears + ' years in repayment.'
    };
  }

  /* ---------- LCM (added 2026-12-01 migration) ----------
     Source: site/lcm-calculator.html legacy page.
     Euclidean GCD across the list; LCM = (a / gcd(a, b)) * b. */
  var LCM_FAQS = [
    { q: "How do I find the LCM of two numbers?", a: "Enter both numbers and the lcm calculator finds the smallest number that both divide into evenly, using the formula LCM equals the product of the numbers divided by their GCF." },
    { q: "What is the LCM used for?", a: "The LCM gives the common denominator when adding fractions with different denominators. It also tells you when two repeating events will next fall on the same day." },
    { q: "What is the difference between LCM and GCF?", a: "The LCM, or Least Common Multiple, is the smallest number that two numbers both divide into evenly, while the GCF, or Greatest Common Factor, is the largest number that divides both of them evenly. For 4 and 6, the LCM is 12 and the GCF is 2. The two are linked by the formula LCM(a, b) = (a x b) / GCF(a, b), so finding one lets you work out the other." },
    { q: "How do you find the LCM of three or more numbers?", a: "Find the LCM of the first two numbers, then take the LCM of that result with the third number, and repeat for any further numbers. For example, LCM(4, 6) is 12, and LCM(12, 8) is 24, so LCM(4, 6, 8) = 24. The calculator handles two numbers at a time, so work through them in pairs to cover three or more." }
  ];
  function computeLcm(v) {
    var raw = String(v.numbers || '12, 18');
    var nums = raw.split(',').map(function (s) { return parseInt(String(s).trim(), 10); }).filter(function (n) { return isFinite(n) && n >= 1; });
    if (nums.length < 2) nums = [12, 18];
    var gcd = function (a, b) { while (b !== 0) { var t = b; b = a % b; a = t; } return a; };
    var gcfVal = nums.reduce(function (a, b) { return gcd(a, b); });
    var lcmVal = nums.reduce(function (a, b) { return (a / gcd(a, b)) * b; });
    return {
      hero: fmtInt(lcmVal),
      heroSub: 'smallest positive integer divisible by ' + nums.join(', '),
      cards: [
        { label: 'Greatest Common Factor (GCF)', value: fmtInt(gcfVal), tone: 'default' },
        { label: 'Numbers Evaluated', value: String(nums.length), tone: 'default' },
        { label: 'Input Set', value: nums.join(', '), tone: 'default' }
      ],
      insight: 'The LCM of ' + nums.join(', ') + ' is ' + fmtInt(lcmVal) + ' and their GCF is ' + fmtInt(gcfVal) + '.'
    };
  }

  /* ---------- Height (added 2026-12-01 migration) ----------
     Source: site/height-calculator.html legacy page.
     Mid-parental formula: average the parents' heights in inches,
     then +2.5 in for a boy, -2.5 in for a girl. */
  var HEIGHT_FAQS = [
    { q: "How does the height calculator predict a child's adult height from the parents' heights?", a: "Enter the child's gender and the mother's and father's heights in feet and inches, then click Calculate. The calculator uses the parents' heights to predict the child's adult height." },
    { q: "Can I estimate adult height from a young child's height?", a: "Yes. For a boy, double the height he reaches at age 2; for a girl, double the height she reaches at 18 months. Enter the height at that age and the calculator doubles it." },
    { q: "How do I convert feet and inches to centimeters?", a: "Use the Height Converter on this page: enter feet and inches, or centimeters, and click Convert to see the same height in the other unit." },
    { q: "How accurate are child height predictions?", a: "Child height predictions are estimates, not guarantees. The mid-parental method usually lands within about 2 inches of the child's eventual adult height, which is useful for a general sense of how tall a child may grow but not precise enough to predict an exact height. Accuracy depends on how typical the child's growth pattern is: children who follow their growth percentile steadily are easier to predict than children with early or late puberty, illness, or nutritional shortfalls. More detailed methods that use current height, weight, and bone age can narrow the range, but no method predicts height exactly, so every prediction comes with a range of a few inches either way." }
  ];
  function computeHeight(v) {
    var unitSel = String(v.unitSel || 'us');
    var sex = String(v.sex || 'boy');
    var motherFt = num(v.motherFt, 5);
    var motherIn = num(v.motherIn, 2);
    var fatherFt = num(v.fatherFt, 5);
    var fatherIn = num(v.fatherIn, 10);
    var motherCm = num(v.motherCm, 157);
    var fatherCm = num(v.fatherCm, 178);
    var mIn, fIn;
    if (unitSel === 'metric') { mIn = motherCm / 2.54; fIn = fatherCm / 2.54; }
    else { mIn = motherFt * 12 + motherIn; fIn = fatherFt * 12 + fatherIn; }
    var predIn = ((fIn + mIn) / 2) + (sex === 'girl' ? -2.5 : 2.5);
    var predCm = predIn * 2.54;
    var predFt = Math.floor(predIn / 12);
    var predRemIn = (predIn % 12).toFixed(1);
    return {
      hero: unitSel === 'metric' ? predCm.toFixed(1) + ' cm' : (predFt + "' " + predRemIn + '"'),
      heroSub: unitSel === 'metric' ? ('approx. ' + predFt + "' " + predRemIn + '" (' + (sex === 'girl' ? 'girl' : 'boy') + ' mid-parental estimate)') : ('approx. ' + predCm.toFixed(1) + ' cm (' + (sex === 'girl' ? 'girl' : 'boy') + ' mid-parental estimate)'),
      cards: [
        { label: 'Mid-Parental Average', value: (((mIn + fIn) / 2) * 2.54).toFixed(1) + ' cm', tone: 'default' },
        { label: 'Typical ±2 in Range', value: (predIn - 2).toFixed(1) + '" – ' + (predIn + 2).toFixed(1) + '"', tone: 'default' },
        { label: 'Model', value: 'Mid-Parental (±2.5")', tone: 'default' }
      ],
      insight: 'Using the mid-parental formula, a ' + (sex === 'girl' ? 'girl' : 'boy') + ' with parents at ' + mIn.toFixed(1) + '" and ' + fIn.toFixed(1) + '" has a predicted adult height of ' + predFt + "' " + predRemIn + '" (' + predCm.toFixed(1) + ' cm), with a typical range of ' + (predIn - 2).toFixed(1) + '" to ' + (predIn + 2).toFixed(1) + '".'
    };
  }

  /* ---------- entries ---------- */
  ENTRIES['sip-calculator'] = {
    slug: "sip-calculator",
    title: "SIP Calculator (Systematic Investment Plan)",
    seoTitle: "SIP Calculator — Monthly Investment Returns | FigureQuick",
    metaDescription: "Estimate your future portfolio value from monthly SIP investments. Compare total invested vs. compound gains with interactive sliders and year-by-year charts.",
    subtitle: "Estimate your future portfolio growth and compound returns in seconds.",
    category: "investing",
    isProfessionalIntent: true,
    directoryCategories: ["investing"],
    heroLabel: "Projected Portfolio Value",
    defaults: {"monthlyInvestment": 500, "annualReturn": 12, "years": 20, "stepUp": 0},
    inputs: [
      { 'id': "monthlyInvestment", 'label': "Monthly Investment Amount", 'min': 100, 'max': 100000, 'step': 50, 'value': 500, 'unit': "$", 'hint': "How much you invest every month." },
      { 'id': "annualReturn", 'label': "Expected Annual Return Rate", 'min': 1, 'max': 30, 'step': 0.5, 'value': 12, 'unit': "%", 'hint': "Long-run equity illustrations commonly use 10% to 12% per year." },
      { 'id': "years", 'label': "Investment Time Period", 'min': 1, 'max': 40, 'step': 1, 'value': 20, 'unit': "years", 'hint': "Longer horizons let compounding do more of the work." },
      { 'id': "stepUp", 'label': "Annual Step-Up", 'value': 0, 'unit': "%", 'hint': "Raise your monthly contribution by this percentage every year.", 'type': "select", 'options': [0, 5, 10, 15] }
    ],
    compute: computeSip,
    guideKey: 'sip-calculator',
    faqs: SIP_FAQS,
    affiliate: "Top Brokerages",
    presets: [{"label": "$250/mo Starter (20 Yrs)", "values": {"monthlyInvestment": 250, "annualReturn": 12, "years": 20, "stepUp": 0}}, {"label": "$500/mo Wealth Builder (20 Yrs)", "values": {"monthlyInvestment": 500, "annualReturn": 12, "years": 20, "stepUp": 0}}, {"label": "$1,000/mo + 10% Step-Up (25 Yrs)", "values": {"monthlyInvestment": 1000, "annualReturn": 12, "years": 25, "stepUp": 10}}],
    relatedSlugs: ["coast-fire-calculator", "swp-calculator", "401k-calculator", "dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator", "mortgage-payoff-calculator", "mortgage-calculator"]
  };

  ENTRIES['dscr-calculator'] = {
    slug: "dscr-calculator",
    title: "DSCR Calculator (Debt Service Coverage Ratio)",
    seoTitle: "DSCR Calculator — Rental Debt Service Ratio | FigureQuick",
    metaDescription: "Calculate rental property DSCR, monthly NOI, and cash flow instantly. Compare 1.25x lender thresholds, vacancy impact, and debt service ratios for free.",
    subtitle: "Check whether a rental property covers its mortgage \u2014 the ratio every investment lender looks at first.",
    category: "real-estate",
    isProfessionalIntent: true,
    directoryCategories: ["real-estate", "investing"],
    heroLabel: "Debt Service Coverage Ratio",
    defaults: {"monthlyRent": 4500, "operatingExpenses": 1100, "monthlyDebtService": 2500, "vacancyRate": 5},
    inputs: [
      { 'id': "monthlyRent", 'label': "Monthly Gross Rent", 'min': 500, 'max': 50000, 'step': 50, 'value': 4500, 'unit': "$", 'hint': "Gross rent collected each month before vacancy." },
      { 'id': "operatingExpenses", 'label': "Monthly Operating Expenses", 'min': 0, 'max': 20000, 'step': 25, 'value': 1100, 'unit': "$", 'hint': "Taxes, insurance, maintenance, management, and reserves." },
      { 'id': "monthlyDebtService", 'label': "Monthly Debt Service", 'min': 100, 'max': 30000, 'step': 25, 'value': 2500, 'unit': "$", 'hint': "Principal and interest on the property loan each month." },
      { 'id': "vacancyRate", 'label': "Vacancy Rate", 'min': 0, 'max': 25, 'step': 0.5, 'value': 5, 'unit': "%", 'hint': "Share of rent lost to vacancy \u2014 5% to 8% is a typical allowance." }
    ],
    compute: computeDscr,
    guideKey: 'dscr-calculator',
    faqs: DSCR_FAQS,
    affiliate: "DSCR & Investment Property Lenders",
    presets: [{"label": "1.35x Strong Cash Flow", "values": {"monthlyRent": 4711, "operatingExpenses": 1100, "monthlyDebtService": 2500, "vacancyRate": 5}}, {"label": "1.20x Standard Lender Min", "values": {"monthlyRent": 4316, "operatingExpenses": 1100, "monthlyDebtService": 2500, "vacancyRate": 5}}, {"label": "0.95x Negative Cash Flow", "values": {"monthlyRent": 3658, "operatingExpenses": 1100, "monthlyDebtService": 2500, "vacancyRate": 5}}],
    relatedSlugs: ["brrrr-calculator", "rental-cash-flow-calculator", "mortgage-payoff-calculator", "sip-calculator", "coast-fire-calculator", "swp-calculator", "401k-calculator", "sba-loan-calculator"]
  };

  ENTRIES['brrrr-calculator'] = {
    slug: "brrrr-calculator",
    chartLegend: ["Cash left in deal", "Cumulative cash flow"],
    title: "BRRRR Method Calculator (Buy, Rehab, Rent, Refinance, Repeat)",
    seoTitle: "BRRRR Calculator — ARV, Refinance & Cash Flow | FigureQuick",
    metaDescription: "Calculate BRRRR purchase, rehab, ARV, 75% LTV refinance proceeds, cash left in the deal, and cash-on-cash return instantly in your browser.",
    subtitle: "See how much cash a buy-rehab-rent-refinance deal returns \u2014 and what stays in the deal.",
    category: "real-estate",
    isProfessionalIntent: true,
    directoryCategories: ["real-estate", "investing"],
    heroLabel: "Cash Left in Deal",
    defaults: {"purchasePrice": 180000, "rehabCost": 45000, "afterRepairValue": 300000, "refiLtv": 75, "monthlyRent": 2600, "monthlyExpenses": 1950},
    inputs: [
      { 'id': "purchasePrice", 'label': "Purchase Price", 'min': 25000, 'max': 2000000, 'step': 5000, 'value': 180000, 'unit': "$", 'hint': "What you pay for the distressed property." },
      { 'id': "rehabCost", 'label': "Rehab Cost", 'min': 0, 'max': 500000, 'step': 1000, 'value': 45000, 'unit': "$", 'hint': "Total renovation budget, including a contingency." },
      { 'id': "afterRepairValue", 'label': "After-Repair Value (ARV)", 'min': 50000, 'max': 3000000, 'step': 5000, 'value': 300000, 'unit': "$", 'hint': "Appraised value after renovation, from sold comparables." },
      { 'id': "refiLtv", 'label': "Refinance LTV", 'min': 50, 'max': 85, 'step': 1, 'value': 75, 'unit': "%", 'hint': "Loan-to-value the refinance lender offers on the ARV." },
      { 'id': "monthlyRent", 'label': "Monthly Rent", 'min': 500, 'max': 20000, 'step': 50, 'value': 2600, 'unit': "$", 'hint': "Market rent once the property is leased." },
      { 'id': "monthlyExpenses", 'label': "Monthly Expenses + Refi P&I", 'min': 0, 'max': 15000, 'step': 25, 'value': 1950, 'unit': "$", 'hint': "Operating expenses plus the new refinance principal and interest." }
    ],
    compute: computeBrrrr,
    guideKey: 'brrrr-calculator',
    faqs: BRRRR_FAQS,
    affiliate: "Hard Money & Rehab Bridge Lenders",
    presets: [{"label": "$180k Distressed Rehab", "values": {"purchasePrice": 180000, "rehabCost": 45000, "afterRepairValue": 300000, "refiLtv": 75, "monthlyRent": 2600, "monthlyExpenses": 1950}}, {"label": "$250k Cosmetic Flip-to-Hold", "values": {"purchasePrice": 250000, "rehabCost": 25000, "afterRepairValue": 320000, "refiLtv": 75, "monthlyRent": 2800, "monthlyExpenses": 2000}}, {"label": "$400k Duplex BRRRR", "values": {"purchasePrice": 400000, "rehabCost": 60000, "afterRepairValue": 550000, "refiLtv": 75, "monthlyRent": 4200, "monthlyExpenses": 2900}}],
    relatedSlugs: ["dscr-calculator", "rental-cash-flow-calculator", "mortgage-payoff-calculator", "sip-calculator", "coast-fire-calculator", "swp-calculator", "401k-calculator", "heloc-calculator"]
  };

  ENTRIES['rental-cash-flow-calculator'] = {
    slug: "rental-cash-flow-calculator",
    chartLegend: ["Down payment", "Cumulative cash flow"],
    title: "Rental Property Cash Flow & Cap Rate Calculator",
    seoTitle: "Rental Property Cash Flow & Cap Rate Calculator | FigureQuick",
    metaDescription: "Estimate monthly rental cash flow, net operating income (NOI), cap rate, and cash-on-cash return after vacancy, property management, taxes, and maintenance.",
    subtitle: "See what a rental really earns each month \u2014 cash flow, cap rate, and cash-on-cash return.",
    category: "real-estate",
    isProfessionalIntent: true,
    directoryCategories: ["real-estate", "investing"],
    heroLabel: "Monthly Cash Flow",
    defaults: {"purchasePrice": 320000, "downPayment": 64000, "monthlyRent": 2800, "operatingExpenses": 850, "mortgagePI": 1618},
    inputs: [
      { 'id': "purchasePrice", 'label': "Purchase Price", 'min': 50000, 'max': 3000000, 'step': 5000, 'value': 320000, 'unit': "$", 'hint': "The price you pay for the property." },
      { 'id': "downPayment", 'label': "Down Payment", 'min': 0, 'max': 1000000, 'step': 1000, 'value': 64000, 'unit': "$", 'hint': "Cash you put in \u2014 20% is typical for investment property." },
      { 'id': "monthlyRent", 'label': "Monthly Rent", 'min': 500, 'max': 30000, 'step': 50, 'value': 2800, 'unit': "$", 'hint': "Rent the property actually collects each month." },
      { 'id': "operatingExpenses", 'label': "Monthly Operating Expenses", 'min': 0, 'max': 15000, 'step': 25, 'value': 850, 'unit': "$", 'hint': "Taxes, insurance, maintenance, management, and vacancy." },
      { 'id': "mortgagePI", 'label': "Monthly Mortgage P&I", 'min': 0, 'max': 20000, 'step': 10, 'value': 1618, 'unit': "$", 'hint': "Principal and interest on the loan each month." }
    ],
    compute: computeRental,
    guideKey: 'rental-cash-flow-calculator',
    faqs: RENTAL_FAQS,
    affiliate: "Landlord Banking & Property Management Software",
    presets: [{"label": "$250k Single-Family", "values": {"purchasePrice": 250000, "downPayment": 50000, "monthlyRent": 2200, "operatingExpenses": 650, "mortgagePI": 1265}}, {"label": "$450k Duplex", "values": {"purchasePrice": 450000, "downPayment": 90000, "monthlyRent": 3800, "operatingExpenses": 1100, "mortgagePI": 2275}}, {"label": "$750k 4-Plex", "values": {"purchasePrice": 750000, "downPayment": 150000, "monthlyRent": 6200, "operatingExpenses": 1800, "mortgagePI": 3792}}],
    relatedSlugs: ["dscr-calculator", "brrrr-calculator", "mortgage-payoff-calculator", "heloc-calculator", "coast-fire-calculator", "swp-calculator", "401k-calculator", "sba-loan-calculator"]
  };

  ENTRIES['sba-loan-calculator'] = {
    slug: "sba-loan-calculator",
    chartLegend: ["Amount paid", "Remaining balance"],
    chartMode: 'payoff',
    title: "SBA 7(a) Loan Payment & Guaranty Fee Calculator",
    seoTitle: "SBA 7(a) Loan Calculator — Payment & FY2027 Fees | FigureQuick",
    metaDescription: "Calculate your SBA 7(a) monthly payment, total interest, and upfront SBA guaranty fee using current fee tiers (2% to 3.75% of the guaranteed portion).",
    subtitle: "Price an SBA 7(a) loan \u2014 monthly payment, total interest, and the guarantee fee included.",
    category: "business",
    isProfessionalIntent: true,
    directoryCategories: ["business"],
    heroLabel: "Monthly Principal & Interest",
    defaults: {"loanAmount": 500000, "annualRate": 10.5, "termYears": 10, "guaranteeFee": 3},
    inputs: [
      { 'id': "loanAmount", 'label': "Loan Amount", 'min': 25000, 'max': 5000000, 'step': 5000, 'value': 500000, 'unit': "$", 'hint': "How much the business borrows \u2014 up to $5 million on 7(a)." },
      { 'id': "annualRate", 'label': "Interest Rate", 'min': 1, 'max': 20, 'step': 0.25, 'value': 10.5, 'unit': "%", 'hint': "The annual rate on the loan." },
      { 'id': "termYears", 'label': "Loan Term", 'min': 1, 'max': 25, 'step': 1, 'value': 10, 'unit': "years", 'hint': "Up to 10 years for working capital, 25 for real estate." },
      { 'id': "guaranteeFee", 'label': "SBA Guarantee Fee", 'min': 0, 'max': 5, 'step': 0.01, 'value': 3, 'unit': "%", 'hint': "Typically 2% to 3.75% of the guaranteed portion." }
    ],
    compute: computeSba,
    guideKey: 'sba-loan-calculator',
    faqs: SBA_FAQS,
    affiliate: "Small Business & SBA Lending Marketplace",
    presets: [{"label": "$250k Working Capital (10 Yrs)", "values": {"loanAmount": 250000, "annualRate": 10.5, "termYears": 10, "guaranteeFee": 3}}, {"label": "$500k Business Acquisition (10 Yrs)", "values": {"loanAmount": 500000, "annualRate": 10.5, "termYears": 10, "guaranteeFee": 3}}, {"label": "$1.5M Commercial Real Estate (25 Yrs)", "values": {"loanAmount": 1500000, "annualRate": 10.5, "termYears": 25, "guaranteeFee": 3.53}}],
    relatedSlugs: ["profit-margin-calculator", "dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator", "mortgage-payoff-calculator", "sip-calculator", "coast-fire-calculator", "swp-calculator"]
  };

  ENTRIES['coast-fire-calculator'] = {
    slug: "coast-fire-calculator",
    title: "Coast FIRE Calculator",
    seoTitle: "Coast FIRE Calculator — Find Your Coast Number | FigureQuick",
    metaDescription: "Calculate your Coast FIRE number and the exact age you can stop saving for retirement while compound growth carries your portfolio to financial independence.",
    subtitle: "Find the amount you need invested today so compounding alone carries you to retirement.",
    category: "investing",
    isProfessionalIntent: true,
    directoryCategories: ["investing"],
    heroLabel: "Coast FIRE Number",
    defaults: {"currentAge": 30, "retirementAge": 60, "currentInvested": 120000, "annualSpending": 65000, "annualReturn": 8, "withdrawalRate": 4},
    inputs: [
      { 'id': "currentAge", 'label': "Current Age", 'min': 18, 'max': 70, 'step': 1, 'value': 30, 'unit': "years", 'hint': "Your age today." },
      { 'id': "retirementAge", 'label': "Retirement Age", 'min': 40, 'max': 75, 'step': 1, 'value': 60, 'unit': "years", 'hint': "The age you plan to stop working." },
      { 'id': "currentInvested", 'label': "Current Amount Invested", 'min': 0, 'max': 5000000, 'step': 1000, 'value': 120000, 'unit': "$", 'hint': "Liquid investments \u2014 brokerage, 401(k), IRA \u2014 not home equity." },
      { 'id': "annualSpending", 'label': "Annual Retirement Spending", 'min': 10000, 'max': 500000, 'step': 1000, 'value': 65000, 'unit': "$", 'hint': "What you expect to spend each year in retirement." },
      { 'id': "annualReturn", 'label': "Expected Annual Return", 'min': 1, 'max': 15, 'step': 0.5, 'value': 8, 'unit': "%", 'hint': "Plan conservatively \u2014 6% to 7% is prudent." },
      { 'id': "withdrawalRate", 'label': "Safe Withdrawal Rate", 'min': 2, 'max': 6, 'step': 0.25, 'value': 4, 'unit': "%", 'hint': "The classic rule is 4% a year." }
    ],
    compute: computeCoast,
    guideKey: 'coast-fire-calculator',
    faqs: COAST_FAQS,
    affiliate: "Low-Fee Index Brokerage & Automated IRA",
    presets: [{"label": "Age 25 Aggressive ($50k Saved)", "values": {"currentAge": 25, "retirementAge": 60, "currentInvested": 50000, "annualSpending": 65000, "annualReturn": 8, "withdrawalRate": 4}}, {"label": "Age 30 Balanced ($120k Saved)", "values": {"currentAge": 30, "retirementAge": 60, "currentInvested": 120000, "annualSpending": 65000, "annualReturn": 8, "withdrawalRate": 4}}, {"label": "Age 40 Catch-Up ($250k Saved)", "values": {"currentAge": 40, "retirementAge": 60, "currentInvested": 250000, "annualSpending": 65000, "annualReturn": 8, "withdrawalRate": 4}}],
    relatedSlugs: ["sip-calculator", "swp-calculator", "401k-calculator", "dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator", "mortgage-payoff-calculator", "sba-loan-calculator"]
  };

  ENTRIES['swp-calculator'] = {
    slug: "swp-calculator",
    chartLegend: ["Total withdrawn", "Ending balance"],
    title: "SWP Calculator (Systematic Withdrawal Plan)",
    seoTitle: "SWP Calculator — Systematic Withdrawal Plan | FigureQuick",
    metaDescription: "Plan monthly retirement withdrawals with our SWP calculator. See how long your portfolio lasts, remaining balance over time, and 4% rule sustainable income.",
    subtitle: "See how long your portfolio lasts \u2014 and how much it grows \u2014 withdrawing a fixed amount monthly.",
    category: "investing",
    isProfessionalIntent: true,
    directoryCategories: ["investing"],
    heroLabel: "Ending Portfolio Balance",
    defaults: {"startingPortfolio": 750000, "monthlyWithdrawal": 3500, "annualReturn": 7, "durationYears": 25},
    inputs: [
      { 'id': "startingPortfolio", 'label': "Starting Portfolio Value", 'min': 10000, 'max': 10000000, 'step': 5000, 'value': 750000, 'unit': "$", 'hint': "The portfolio balance when withdrawals begin." },
      { 'id': "monthlyWithdrawal", 'label': "Monthly Withdrawal", 'min': 100, 'max': 50000, 'step': 50, 'value': 3500, 'unit': "$", 'hint': "The fixed amount you take out each month." },
      { 'id': "annualReturn", 'label': "Expected Annual Return", 'min': 0, 'max': 15, 'step': 0.5, 'value': 7, 'unit': "%", 'hint': "The average return the remaining balance earns." },
      { 'id': "durationYears", 'label': "Withdrawal Duration", 'min': 1, 'max': 40, 'step': 1, 'value': 25, 'unit': "years", 'hint': "How many years the withdrawals run." }
    ],
    compute: computeSwp,
    guideKey: 'swp-calculator',
    faqs: SWP_FAQS,
    affiliate: "Wealth Management & Retirement Income Platforms",
    presets: [{"label": "$500k Portfolio ($2,500/mo)", "values": {"startingPortfolio": 500000, "monthlyWithdrawal": 2500, "annualReturn": 7, "durationYears": 25}}, {"label": "$750k Portfolio ($3,500/mo)", "values": {"startingPortfolio": 750000, "monthlyWithdrawal": 3500, "annualReturn": 7, "durationYears": 25}}, {"label": "$1.5M Portfolio ($6,000/mo)", "values": {"startingPortfolio": 1500000, "monthlyWithdrawal": 6000, "annualReturn": 7, "durationYears": 25}}],
    relatedSlugs: ["sip-calculator", "coast-fire-calculator", "401k-calculator", "dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator", "mortgage-payoff-calculator", "profit-margin-calculator"]
  };

  ENTRIES['401k-calculator'] = {
    slug: "401k-calculator",
    title: "401(k) Retirement & Employer Match Calculator (2026)",
    seoTitle: "401(k) Calculator — 2026 Limits & Employer Match | FigureQuick",
    metaDescription: "Project your 401(k) balance at retirement with employer match, 2026 IRS deferral limits ($24,500 + catch-up), compound growth, and 4% rule monthly income.",
    subtitle: "Project your 401(k) balance \u2014 contributions, free employer match, and compound growth.",
    category: "investing",
    isProfessionalIntent: true,
    directoryCategories: ["investing"],
    heroLabel: "Projected 401(k) Balance",
    defaults: {"currentBalance": 45000, "annualSalary": 95000, "contributionRate": 8, "employerMatch": 4, "years": 25, "annualReturn": 8.5},
    inputs: [
      { 'id': "currentBalance", 'label': "Current 401(k) Balance", 'min': 0, 'max': 3000000, 'step': 1000, 'value': 45000, 'unit': "$", 'hint': "What you have saved in the 401(k) so far." },
      { 'id': "annualSalary", 'label': "Annual Salary", 'min': 20000, 'max': 1000000, 'step': 1000, 'value': 95000, 'unit': "$", 'hint': "Your gross annual pay." },
      { 'id': "contributionRate", 'label': "Your Contribution Rate", 'min': 0, 'max': 30, 'step': 0.5, 'value': 8, 'unit': "%", 'hint': "Share of salary you contribute \u2014 at least the match, always." },
      { 'id': "employerMatch", 'label': "Employer Match", 'min': 0, 'max': 15, 'step': 0.5, 'value': 4, 'unit': "%", 'hint': "Share of salary your employer matches." },
      { 'id': "years", 'label': "Years Until Retirement", 'min': 1, 'max': 45, 'step': 1, 'value': 25, 'unit': "years", 'hint': "How long the money keeps growing." },
      { 'id': "annualReturn", 'label': "Expected Annual Return", 'min': 1, 'max': 15, 'step': 0.5, 'value': 8.5, 'unit': "%", 'hint': "A diversified portfolio has historically averaged 7% to 8% a year." }
    ],
    compute: compute401k,
    guideKey: '401k-calculator',
    faqs: K401_FAQS,
    affiliate: "Top IRA Rollover & Retirement Accounts",
    presets: [{"label": "$65k Salary + 3% Match", "values": {"currentBalance": 45000, "annualSalary": 65000, "contributionRate": 8, "employerMatch": 3, "years": 25, "annualReturn": 8.5}}, {"label": "$95k Salary + 4% Match", "values": {"currentBalance": 45000, "annualSalary": 95000, "contributionRate": 8, "employerMatch": 4, "years": 25, "annualReturn": 8.5}}, {"label": "$150k Max Contribution", "values": {"currentBalance": 45000, "annualSalary": 150000, "contributionRate": 16.3, "employerMatch": 4, "years": 25, "annualReturn": 8.5}}],
    relatedSlugs: ["sip-calculator", "coast-fire-calculator", "swp-calculator", "dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator", "mortgage-payoff-calculator", "sba-loan-calculator"]
  };

  ENTRIES['mortgage-payoff-calculator'] = {
    slug: "mortgage-payoff-calculator",
    chartLegend: ["Principal Paid", "Interest Paid"],
    chartMode: 'payoff',
    title: "Mortgage Payoff & Extra Payment Calculator",
    seoTitle: "Mortgage Payoff Calculator — Extra Payment Savings | FigureQuick",
    metaDescription: "See how extra monthly payments or biweekly schedules cut mortgage interest and shave years off your loan. Free, private amortization payoff calculator.",
    subtitle: "See how much interest extra payments save \u2014 and how many years they cut off your mortgage.",
    category: "real-estate",
    isProfessionalIntent: true,
    directoryCategories: ["real-estate"],
    heroLabel: "Total Interest Saved",
    defaults: {"remainingBalance": 340000, "annualRate": 6.5, "remainingYears": 27, "extraPayment": 250},
    inputs: [
      { 'id': "remainingBalance", 'label': "Remaining Mortgage Balance", 'min': 10000, 'max': 2000000, 'step': 5000, 'value': 340000, 'unit': "$", 'hint': "What you still owe on the mortgage." },
      { 'id': "annualRate", 'label': "Interest Rate", 'min': 1, 'max': 15, 'step': 0.125, 'value': 6.5, 'unit': "%", 'hint': "The annual rate on the loan." },
      { 'id': "remainingYears", 'label': "Remaining Term", 'min': 1, 'max': 30, 'step': 1, 'value': 27, 'unit': "years", 'hint': "Years left until the loan is paid off at the normal payment." },
      { 'id': "extraPayment", 'label': "Extra Monthly Payment", 'min': 0, 'max': 5000, 'step': 25, 'value': 250, 'unit': "$", 'hint': "Extra principal you pay each month on top of the normal payment." }
    ],
    compute: computePayoff,
    guideKey: 'mortgage-payoff-calculator',
    faqs: PAYOFF_FAQS,
    affiliate: "Mortgage Refinance & HELOC Rate Comparison",
    presets: [{"label": "+$200/mo Extra Principal", "values": {"remainingBalance": 340000, "annualRate": 6.5, "remainingYears": 27, "extraPayment": 200}}, {"label": "+$500/mo Aggressive Payoff", "values": {"remainingBalance": 340000, "annualRate": 6.5, "remainingYears": 27, "extraPayment": 500}}, {"label": "1 Extra Payment Per Year", "values": {"remainingBalance": 340000, "annualRate": 6.5, "remainingYears": 27, "extraPayment": 185.74}}],
    relatedSlugs: ["dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator", "mortgage-calculator", "personal-loan-calculator", "swp-calculator", "401k-calculator", "sba-loan-calculator"]
  };

  ENTRIES['profit-margin-calculator'] = {
    slug: "profit-margin-calculator",
    chartLegend: ["Total cost", "Total revenue"],
    title: "Profit Margin & Markup Calculator",
    seoTitle: "Profit Margin Calculator — Margin, Markup & Net | FigureQuick",
    metaDescription: "Calculate gross profit margin, markup percentage, net profit, and break-even units in seconds. Built for ecommerce sellers, agencies, and small businesses.",
    subtitle: "Price with confidence \u2014 gross margin, markup, net profit, and break-even units in seconds.",
    category: "business",
    isProfessionalIntent: true,
    directoryCategories: ["business"],
    heroLabel: "Net Monthly Profit",
    defaults: {"unitPrice": 79, "unitCost": 24, "fixedOverhead": 4500, "monthlyUnits": 300},
    inputs: [
      { 'id': "unitPrice", 'label': "Unit Selling Price", 'min': 1, 'max': 10000, 'step': 1, 'value': 79, 'unit': "$", 'hint': "What the customer pays per unit." },
      { 'id': "unitCost", 'label': "Unit Cost (COGS)", 'min': 0.5, 'max': 5000, 'step': 0.5, 'value': 24, 'unit': "$", 'hint': "What each unit costs you \u2014 materials, wholesale, shipping in." },
      { 'id': "fixedOverhead", 'label': "Fixed Monthly Overhead", 'min': 0, 'max': 500000, 'step': 100, 'value': 4500, 'unit': "$", 'hint': "Rent, salaries, software \u2014 costs that do not change with volume." },
      { 'id': "monthlyUnits", 'label': "Monthly Units Sold", 'min': 1, 'max': 100000, 'step': 10, 'value': 300, 'unit': "units", 'hint': "How many units you sell in a typical month." }
    ],
    compute: computeProfit,
    guideKey: 'profit-margin-calculator',
    faqs: PROFIT_FAQS,
    affiliate: "Business Accounting & Ecommerce Finance Tools",
    presets: [{"label": "Ecommerce Product ($79 Price)", "values": {"unitPrice": 79, "unitCost": 24, "fixedOverhead": 4500, "monthlyUnits": 300}}, {"label": "SaaS Subscription ($49/mo)", "values": {"unitPrice": 49, "unitCost": 5, "fixedOverhead": 8000, "monthlyUnits": 500}}, {"label": "Service Agency ($2,500 Retainer)", "values": {"unitPrice": 2500, "unitCost": 900, "fixedOverhead": 12000, "monthlyUnits": 12}}],
    relatedSlugs: ["sba-loan-calculator", "dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator", "mortgage-payoff-calculator", "sip-calculator", "coast-fire-calculator", "swp-calculator"]
  };

  ENTRIES['tdee-macro-calculator'] = {
    slug: "tdee-macro-calculator",
    title: "TDEE & Macronutrient Calculator (Mifflin-St Jeor)",
    seoTitle: "TDEE & Macro Calculator — Daily Calories & Split | FigureQuick",
    metaDescription: "Calculate your Total Daily Energy Expenditure (TDEE), BMR, and exact daily grams of protein, carbs, and fat for fat loss, maintenance, or lean muscle gain.",
    subtitle: "Find your daily calories and your protein, carb, and fat targets for your goal.",
    category: "fitness",
    isProfessionalIntent: true,
    directoryCategories: ["fitness"],
    heroLabel: "Daily Calories",
    defaults: {"weightLbs": 175, "heightIn": 70, "age": 32, "sex": "male", "activityLevel": "moderate", "goal": "fat-loss"},
    inputs: [
      { 'id': "sex", 'label': "Sex", 'value': "male", 'unit': "", 'hint': "Mifflin-St Jeor adds 5 for men and subtracts 161 for women.", 'type': "select", 'options': [["male", "Male"], ["female", "Female"]] },
      { 'id': "weightLbs", 'label': "Weight", 'min': 80, 'max': 400, 'step': 1, 'value': 175, 'unit': "lbs", 'hint': "Your current body weight in pounds." },
      { 'id': "heightIn", 'label': "Height", 'min': 48, 'max': 84, 'step': 1, 'value': 70, 'unit': "in", 'hint': "Your height in inches, without shoes." },
      { 'id': "age", 'label': "Age", 'min': 15, 'max': 90, 'step': 1, 'value': 32, 'unit': "years", 'hint': "Your age in years." },
      { 'id': "activityLevel", 'label': "Activity Level", 'value': "moderate", 'unit': "", 'hint': "Be honest \u2014 overstating activity is the most common error.", 'type': "select", 'options': [["sedentary", "Sedentary \u2014 little or no exercise"], ["light", "Lightly Active \u2014 1\u20133 days/week"], ["moderate", "Moderately Active \u2014 3\u20135 days/week"], ["active", "Very Active \u2014 6\u20137 days/week"], ["extra", "Extra Active \u2014 physical job + training"]] },
      { 'id': "goal", 'label': "Goal", 'value': "fat-loss", 'unit': "", 'hint': "Fat loss cuts 20% below maintenance; muscle gain adds 10%.", 'type': "select", 'options': [["fat-loss", "Fat Loss \u2014 20% deficit"], ["maintenance", "Maintenance \u2014 eat at TDEE"], ["muscle-gain", "Muscle Gain \u2014 10% surplus"]] }
    ],
    compute: computeTdee,
    guideKey: 'tdee-macro-calculator',
    quickAnswer: "TDEE (Total Daily Energy Expenditure) multiplies your Mifflin-St Jeor BMR (10×kg + 6.25×cm − 5×age + 5 for men, or −161 for women) by your activity factor. For a 32-year-old, 175 lb, 5'10\" moderately active man, BMR is 1,750, TDEE is 2,713 kcal/day, and a 20% fat-loss target is 2,170 kcal/day.",
    faqs: TDEE_FAQS,
    affiliate: "Personalized Meal Planning & Macro Coaching",
    presets: [{"label": "Fat Loss (-20% Deficit)", "values": {"sex": "male", "weightLbs": 175, "heightIn": 70, "age": 32, "activityLevel": "moderate", "goal": "fat-loss"}}, {"label": "Lean Maintenance", "values": {"sex": "male", "weightLbs": 175, "heightIn": 70, "age": 32, "activityLevel": "moderate", "goal": "maintenance"}}, {"label": "Muscle Gain (+10% Surplus)", "values": {"sex": "male", "weightLbs": 175, "heightIn": 70, "age": 32, "activityLevel": "moderate", "goal": "muscle-gain"}}],
    relatedSlugs: ["bmi-calculator", "height-calculator", "coast-fire-calculator", "swp-calculator", "401k-calculator", "dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator"]
  };


  ENTRIES['mortgage-calculator'] = {
    slug: "mortgage-calculator",
    title: "Mortgage Payment Calculator (PITI + PMI & HOA)",
    seoTitle: "Mortgage Calculator — P&I, Taxes, Insurance & PMI | FigureQuick",
    metaDescription: "Calculate monthly mortgage payments with principal, interest, property taxes, insurance, PMI, and HOA fees. Compare 15- vs 30-year terms privately.",
    subtitle: "Calculate exact monthly mortgage principal & interest (P&I), property taxes, home insurance, HOA dues, PMI cutoff, and lifetime interest.",
    category: "real-estate",
    isProfessionalIntent: true,
    directoryCategories: ["real-estate"],
    heroLabel: "Total Monthly Payment",
    defaults: {"price": 425000, "downPct": 20, "rate": 6.25, "term": 30, "taxes": 5100, "insurance": 1650, "hoa": 0},
    inputs: [
      { 'id': "price", 'label': "Home Price", 'min': 50000, 'max': 2000000, 'step': 5000, 'value': 425000, 'unit': "$", 'hint': "The purchase price of the home." },
      { 'id': "downPct", 'label': "Down Payment", 'min': 0, 'max': 100, 'step': 1, 'value': 20, 'unit': "%", 'hint': "Share of the price paid up front — 20% avoids PMI." },
      { 'id': "rate", 'label': "Interest Rate", 'min': 1, 'max': 15, 'step': 0.125, 'value': 6.25, 'unit': "%", 'hint': "The annual rate on the loan." },
      { 'id': "term", 'label': "Loan Term", 'value': 30, 'unit': "", 'hint': "15-year terms nearly halve lifetime interest but raise the monthly payment.", 'type': "select", 'options': [[30, "30-Year Fixed"], [20, "20-Year Fixed"], [15, "15-Year Fixed"], [10, "10-Year Fixed"]] },
      { 'id': "taxes", 'label': "Annual Property Taxes", 'min': 0, 'max': 30000, 'step': 100, 'value': 5100, 'unit': "$", 'hint': "Yearly property taxes, collected monthly into escrow." },
      { 'id': "insurance", 'label': "Annual Homeowners Insurance", 'min': 0, 'max': 10000, 'step': 50, 'value': 1650, 'unit': "$", 'hint': "Yearly homeowners insurance, collected monthly into escrow." },
      { 'id': "hoa", 'label': "Monthly HOA Dues", 'min': 0, 'max': 2000, 'step': 10, 'value': 0, 'unit': "$", 'hint': "Monthly homeowners association dues, if any." }
    ],
    compute: computeMortgage,
    guideKey: 'mortgage-calculator',
    faqs: MORTGAGE_FAQS,
    affiliate: "Mortgage Refinance & HELOC Rate Comparison",
    presets: [{"label": "$425k Home, 20% Down (30 Yrs)", "values": {"price": 425000, "downPct": 20, "rate": 6.25, "term": 30, "taxes": 5100, "insurance": 1650, "hoa": 0}}, {"label": "15-Year Term (Same Home)", "values": {"price": 425000, "downPct": 20, "rate": 6.25, "term": 15, "taxes": 5100, "insurance": 1650, "hoa": 0}}, {"label": "$300k Home, 10% Down (30 Yrs)", "values": {"price": 300000, "downPct": 10, "rate": 6.5, "term": 30, "taxes": 3600, "insurance": 1200, "hoa": 0}}],
    relatedSlugs: ["mortgage-payoff-calculator", "dscr-calculator", "rental-cash-flow-calculator", "brrrr-calculator", "sip-calculator", "coast-fire-calculator", "personal-loan-calculator", "401k-calculator"]
  };

  ENTRIES['compound-interest-calculator'] = {
    slug: "compound-interest-calculator",
    title: "Compound Interest Calculator",
    seoTitle: "Compound Interest Calculator — Monthly Growth | FigureQuick",
    metaDescription: "Calculate how compound interest grows your savings with initial deposit, monthly contributions, compounding frequency, and year-by-year growth breakdowns.",
    subtitle: "Calculate future portfolio value with monthly contributions, daily/monthly compounding, and inflation-adjusted real purchasing power.",
    category: "investing",
    isProfessionalIntent: true,
    directoryCategories: ["investing"],
    heroLabel: "Future Portfolio Value",
    defaults: {"principal": 25000, "monthly": 1000, "rate": 9, "years": 20, "compFreq": 12, "inflation": 2.5},
    inputs: [
      { 'id': "principal", 'label': "Starting Principal", 'min': 0, 'max': 5000000, 'step': 1000, 'value': 25000, 'unit': "$", 'hint': "The lump sum you start with." },
      { 'id': "monthly", 'label': "Monthly Contribution", 'min': 0, 'max': 100000, 'step': 50, 'value': 1000, 'unit': "$", 'hint': "What you add every month." },
      { 'id': "rate", 'label': "Annual Return Rate", 'min': 0, 'max': 30, 'step': 0.25, 'value': 9, 'unit': "%", 'hint': "The average annual return — try one point lower and higher to see the range." },
      { 'id': "years", 'label': "Investment Time Period", 'min': 1, 'max': 40, 'step': 1, 'value': 20, 'unit': "years", 'hint': "Longer horizons let compounding do more of the work." },
      { 'id': "compFreq", 'label': "Compounding Frequency", 'value': 12, 'unit': "", 'hint': "How often interest is added to the balance.", 'type': "select", 'options': [[12, "Monthly (12x/yr)"], [365, "Daily (365x/yr)"], [1, "Annually (1x/yr)"]] },
      { 'id': "inflation", 'label': "Expected Annual Inflation", 'min': 0, 'max': 10, 'step': 0.25, 'value': 2.5, 'unit': "%", 'hint': "Used for the inflation-adjusted value — what the money will actually buy." }
    ],
    compute: computeCompound,
    guideKey: 'compound-interest-calculator',
    faqs: COMPOUND_FAQS,
    affiliate: "Top Brokerages",
    presets: [{"label": "$25k + $1,000/mo (20 Yrs)", "values": {"principal": 25000, "monthly": 1000, "rate": 9, "years": 20, "compFreq": 12, "inflation": 2.5}}, {"label": "$50k + $1,500/mo Daily (15 Yrs)", "values": {"principal": 50000, "monthly": 1500, "rate": 8.5, "years": 15, "compFreq": 365, "inflation": 2.5}}, {"label": "$10k + $200/mo (10 Yrs)", "values": {"principal": 10000, "monthly": 200, "rate": 8, "years": 10, "compFreq": 12, "inflation": 3}}],
    relatedSlugs: ["sip-calculator", "401k-calculator", "coast-fire-calculator", "swp-calculator", "retirement-calculator", "mortgage-payoff-calculator", "tdee-macro-calculator", "lcm-calculator"]
  };

  ENTRIES['retirement-calculator'] = {
    slug: "retirement-calculator",
    title: "Retirement Savings & Income Calculator",
    seoTitle: "Retirement Calculator — Nest Egg & 4% Income | FigureQuick",
    metaDescription: "Estimate how much you need to retire comfortably. Model current savings, monthly contributions, expected return, and safe 4% withdrawal income at retirement.",
    subtitle: "Estimate how much your retirement savings will grow from your current savings, monthly contributions, and expected return.",
    category: "investing",
    isProfessionalIntent: true,
    directoryCategories: ["investing"],
    heroLabel: "Balance at Retirement",
    defaults: {"age": 30, "retireAge": 65, "savings": 10000, "contrib": 500, "ret": 7},
    inputs: [
      { 'id': "age", 'label': "Current Age", 'min': 18, 'max': 70, 'step': 1, 'value': 30, 'unit': "years", 'hint': "Your age today." },
      { 'id': "retireAge", 'label': "Retirement Age", 'min': 40, 'max': 75, 'step': 1, 'value': 65, 'unit': "years", 'hint': "The age you plan to stop working." },
      { 'id': "savings", 'label': "Current Savings", 'min': 0, 'max': 5000000, 'step': 1000, 'value': 10000, 'unit': "$", 'hint': "What you have saved for retirement so far." },
      { 'id': "contrib", 'label': "Monthly Contribution", 'min': 0, 'max': 20000, 'step': 50, 'value': 500, 'unit': "$", 'hint': "What you add every month." },
      { 'id': "ret", 'label': "Expected Annual Return", 'min': 0, 'max': 15, 'step': 0.25, 'value': 7, 'unit': "%", 'hint': "Run the numbers at a lower return too and see whether your plan still holds up." }
    ],
    compute: computeRetirement,
    guideKey: 'retirement-calculator',
    faqs: RETIREMENT_FAQS,
    affiliate: "Top IRA Rollover & Retirement Accounts",
    presets: [{"label": "Age 30 Starter ($10k Saved)", "values": {"age": 30, "retireAge": 65, "savings": 10000, "contrib": 500, "ret": 7}}, {"label": "Age 40, $50k Saved + $800/mo", "values": {"age": 40, "retireAge": 65, "savings": 50000, "contrib": 800, "ret": 6}}, {"label": "Age 50 Catch-Up ($10k Saved)", "values": {"age": 50, "retireAge": 65, "savings": 10000, "contrib": 500, "ret": 7}}],
    relatedSlugs: ["401k-calculator", "sip-calculator", "coast-fire-calculator", "swp-calculator", "compound-interest-calculator", "mortgage-payoff-calculator", "lcm-calculator", "bmi-calculator"]
  };

  ENTRIES['bmi-calculator'] = {
    slug: "bmi-calculator",
    title: "BMI Calculator (Body Mass Index)",
    seoTitle: "BMI Calculator — Body Mass Index & Weight Range | FigureQuick",
    metaDescription: "Calculate your Body Mass Index (BMI) in seconds using US or metric units. View your exact BMI category and healthy weight range for your height.",
    subtitle: "Calculate your Body Mass Index (BMI) from your weight and height and see which weight category you fall into.",
    category: "fitness",
    isProfessionalIntent: true,
    directoryCategories: ["fitness"],
    heroLabel: "Your BMI",
    defaults: {"unitSel": "us", "weightLb": 154, "heightFt": 5, "heightIn": 9, "weightKg": 70, "heightCm": 175},
    inputs: [
      { 'id': "unitSel", 'label': "Units", 'value': "us", 'unit': "", 'hint': "US uses pounds, feet, and inches; metric uses kilograms and centimeters.", 'type': "select", 'options': [["us", "US — pounds, feet & inches"], ["metric", "Metric — kilograms & centimeters"]] },
      { 'id': "weightLb", 'label': "Weight (lb)", 'min': 20, 'max': 1500, 'step': 1, 'value': 154, 'unit': "lbs", 'hint': "Your weight in pounds (US units)." },
      { 'id': "heightFt", 'label': "Height (feet)", 'min': 2, 'max': 8, 'step': 1, 'value': 5, 'unit': "ft", 'hint': "Your height in whole feet (US units)." },
      { 'id': "heightIn", 'label': "Height (inches)", 'min': 0, 'max': 11, 'step': 1, 'value': 9, 'unit': "in", 'hint': "Extra inches above the whole feet (US units)." },
      { 'id': "weightKg", 'label': "Weight (kg)", 'min': 9, 'max': 680, 'step': 1, 'value': 70, 'unit': "kg", 'hint': "Your weight in kilograms (metric units)." },
      { 'id': "heightCm", 'label': "Height (cm)", 'min': 50, 'max': 250, 'step': 1, 'value': 175, 'unit': "cm", 'hint': "Your height in centimeters (metric units)." }
    ],
    compute: computeBmi,
    guideKey: 'bmi-calculator',
    faqs: BMI_FAQS,
    affiliate: "Personalized Meal Planning & Macro Coaching",
    presets: [{"label": "US — 154 lb, 5 ft 9 in", "values": {"unitSel": "us", "weightLb": 154, "heightFt": 5, "heightIn": 9, "weightKg": 70, "heightCm": 175}}, {"label": "Metric — 70 kg, 175 cm", "values": {"unitSel": "metric", "weightLb": 154, "heightFt": 5, "heightIn": 9, "weightKg": 70, "heightCm": 175}}, {"label": "US — 180 lb, 5 ft 10 in", "values": {"unitSel": "us", "weightLb": 180, "heightFt": 5, "heightIn": 10, "weightKg": 70, "heightCm": 175}}],
    relatedSlugs: ["tdee-macro-calculator", "sip-calculator", "coast-fire-calculator", "height-calculator", "401k-calculator", "retirement-calculator", "compound-interest-calculator", "mortgage-payoff-calculator"]
  };

  /* Legacy winners migrated to full registry entries 2026-12-01
     (legacy-to-flagship migration step 2): these pages are now
     built by build_catalog.py (PAGE_TEMPLATE) and load this config
     as their calculator, like the other flagship entries. */
  ENTRIES['personal-loan-calculator'] = {
    slug: "personal-loan-calculator",
    chartLegend: ["Principal Paid", "Interest Paid"],
    chartMode: 'payoff',
    title: "Personal Loan Calculator",
    seoTitle: "Personal Loan Calculator — Payment & True APR | FigureQuick",
    metaDescription: "Calculate your personal loan monthly payment, total interest, and true APR after origination fees. Compare 2-, 3-, 5-, and 7-year loan terms instantly.",
    subtitle: "Calculate your exact monthly payment, total interest cost, and payoff schedule for any personal loan.",
    category: "real-estate",
    isProfessionalIntent: true,
    directoryCategories: ["real-estate"],
    heroLabel: "Monthly Payment",
    defaults: {"loanAmount": 15000, "annualRate": 9, "termYears": 5, "originationFee": 0, "extraPayment": 0},
    inputs: [
      { 'id': "loanAmount", 'label': "Loan Amount", 'min': 1000, 'max': 100000, 'step': 500, 'value': 15000, 'unit': "$" },
      { 'id': "annualRate", 'label': "Annual Interest Rate", 'min': 1, 'max': 36, 'step': 0.1, 'value': 9, 'unit': "%" },
      { 'id': "termYears", 'label': "Loan Term", 'min': 1, 'max': 10, 'step': 1, 'value': 5, 'unit': "years" },
      { 'id': "originationFee", 'label': "Origination Fee", 'min': 0, 'max': 10, 'step': 0.5, 'value': 0, 'unit': "%" },
      { 'id': "extraPayment", 'label': "Extra Payment Each Month", 'min': 0, 'max': 2000, 'step': 10, 'value': 0, 'unit': "$" }
    ],
    compute: computePersonalLoan,
    guideKey: 'personal-loan-calculator',
    faqs: PERSONAL_LOAN_FAQS,
    presets: [{"label": "$15k @ 9% (5 Yrs)", "values": {"loanAmount": 15000, "annualRate": 9, "termYears": 5, "originationFee": 0, "extraPayment": 0}}, {"label": "$15k + $100/mo Extra", "values": {"loanAmount": 15000, "annualRate": 9, "termYears": 5, "originationFee": 0, "extraPayment": 100}}, {"label": "$25k Debt Consolidation (3 Yrs)", "values": {"loanAmount": 25000, "annualRate": 11.9, "termYears": 3, "originationFee": 3, "extraPayment": 0}}],
    relatedSlugs: ["mortgage-calculator", "heloc-calculator", "mortgage-payoff-calculator", "dscr-calculator", "sip-calculator", "coast-fire-calculator", "401k-calculator", "sba-loan-calculator"]
  };

  ENTRIES['heloc-calculator'] = {
    slug: "heloc-calculator",
    title: "HELOC Calculator",
    seoTitle: "HELOC Calculator — Credit Limit & Draw Pay | FigureQuick",
    metaDescription: "See how much home equity you can borrow with a HELOC (80%-85% CLTV), interest-only draw period payments, and full principal-and-interest repayment costs.",
    subtitle: "Estimate your home equity credit line borrowing limit, draw-period interest, and repayment phase payments.",
    category: "real-estate",
    isProfessionalIntent: true,
    directoryCategories: ["real-estate"],
    heroLabel: "Maximum HELOC Credit Line",
    defaults: {"homeValue": 500000, "mortgageBalance": 300000, "maxCltv": 80, "drawAmount": 50000, "annualRate": 8.5, "repaymentYears": 20},
    inputs: [
      { 'id': "homeValue", 'label': "Current Home Value", 'min': 50000, 'max': 5000000, 'step': 5000, 'value': 500000, 'unit': "$" },
      { 'id': "mortgageBalance", 'label': "Current Mortgage Balance", 'min': 0, 'max': 5000000, 'step': 5000, 'value': 300000, 'unit': "$" },
      { 'id': "maxCltv", 'label': "Maximum Combined LTV", 'min': 50, 'max': 100, 'step': 1, 'value': 80, 'unit': "%" },
      { 'id': "drawAmount", 'label': "Amount You Plan to Draw", 'min': 0, 'max': 1000000, 'step': 1000, 'value': 50000, 'unit': "$" },
      { 'id': "annualRate", 'label': "HELOC Interest Rate", 'min': 1, 'max': 20, 'step': 0.1, 'value': 8.5, 'unit': "%" },
      { 'id': "repaymentYears", 'label': "Repayment Period", 'min': 1, 'max': 30, 'step': 1, 'value': 20, 'unit': "years" }
    ],
    compute: computeHeloc,
    guideKey: 'heloc-calculator',
    faqs: HELOC_FAQS,
    presets: [{"label": "$500k Home / $50k Draw (80% CLTV)", "values": {"homeValue": 500000, "mortgageBalance": 300000, "maxCltv": 80, "drawAmount": 50000, "annualRate": 8.5, "repaymentYears": 20}}, {"label": "$350k Home / $40k Draw (85% CLTV)", "values": {"homeValue": 350000, "mortgageBalance": 200000, "maxCltv": 85, "drawAmount": 40000, "annualRate": 7.5, "repaymentYears": 15}}, {"label": "$650k Home / $100k Draw (80% CLTV)", "values": {"homeValue": 650000, "mortgageBalance": 350000, "maxCltv": 80, "drawAmount": 100000, "annualRate": 8, "repaymentYears": 20}}],
    relatedSlugs: ["mortgage-calculator", "personal-loan-calculator", "mortgage-payoff-calculator", "dscr-calculator", "rental-cash-flow-calculator", "sip-calculator", "coast-fire-calculator", "401k-calculator"]
  };

  ENTRIES['lcm-calculator'] = {
    slug: "lcm-calculator",
    title: "LCM Calculator",
    seoTitle: "LCM Calculator — Least Common Multiple Steps | FigureQuick",
    metaDescription: "Find the Least Common Multiple (LCM) of two or more numbers instantly with clear prime factorization and GCD step-by-step explanations.",
    subtitle: "Find the least common multiple (LCM) and greatest common factor (GCF) for any set of numbers instantly.",
    category: "investing",
    isProfessionalIntent: false,
    directoryCategories: ["investing"],
    heroLabel: "Least Common Multiple (LCM)",
    defaults: {"numbers": "12, 18"},
    inputs: [
      { 'id': "numbers", 'label': "Numbers (comma-separated)", 'value': "12, 18", 'unit': "", 'placeholder': "12, 18, 24", 'hint': "Enter two or more positive integers separated by commas (e.g. 12, 18 or 12, 18, 24).", 'type': "text" }
    ],
    compute: computeLcm,
    guideKey: 'lcm-calculator',
    faqs: LCM_FAQS,
    presets: [{"label": "12 and 18 (LCM 36)", "values": {"numbers": "12, 18"}}, {"label": "4, 6 and 8 (LCM 24)", "values": {"numbers": "4, 6, 8"}}, {"label": "7 and 5 (LCM 35)", "values": {"numbers": "7, 5"}}],
    relatedSlugs: ["compound-interest-calculator", "sip-calculator", "retirement-calculator", "401k-calculator", "mortgage-payoff-calculator", "height-calculator", "bmi-calculator", "tdee-macro-calculator"]
  };

  ENTRIES['height-calculator'] = {
    slug: "height-calculator",
    title: "Height Calculator",
    seoTitle: "Child Height Calculator & Feet to CM Converter | FigureQuick",
    metaDescription: "Predict a child's adult height using the mid-parental formula and convert heights between feet, inches, and centimeters instantly.",
    subtitle: "Convert heights between feet/inches and centimeters or project a child's estimated adult height.",
    category: "fitness",
    isProfessionalIntent: false,
    directoryCategories: ["fitness"],
    heroLabel: "Predicted Adult Height",
    defaults: {"unitSel": "us", "sex": "boy", "motherFt": 5, "motherIn": 2, "fatherFt": 5, "fatherIn": 10, "motherCm": 157, "fatherCm": 178},
    inputs: [
      { 'id': "unitSel", 'label': "Units", 'value': "us", 'unit': "", 'type': "select", 'options': [["us", "US — feet & inches"], ["metric", "Metric — centimeters"]] },
      { 'id': "sex", 'label': "Child's sex", 'value': "boy", 'unit': "", 'type': "select", 'options': [["boy", "Boy"], ["girl", "Girl"]] },
      { 'id': "motherFt", 'label': "Mother's height (feet)", 'min': 4, 'max': 7, 'step': 1, 'value': 5, 'unit': "ft" },
      { 'id': "motherIn", 'label': "Mother's height (inches)", 'min': 0, 'max': 11, 'step': 1, 'value': 2, 'unit': "in" },
      { 'id': "fatherFt", 'label': "Father's height (feet)", 'min': 4, 'max': 7, 'step': 1, 'value': 5, 'unit': "ft" },
      { 'id': "fatherIn", 'label': "Father's height (inches)", 'min': 0, 'max': 11, 'step': 1, 'value': 10, 'unit': "in" },
      { 'id': "motherCm", 'label': "Mother's height (cm)", 'min': 120, 'max': 220, 'step': 1, 'value': 157, 'unit': "cm" },
      { 'id': "fatherCm", 'label': "Father's height (cm)", 'min': 120, 'max': 220, 'step': 1, 'value': 178, 'unit': "cm" }
    ],
    compute: computeHeight,
    guideKey: 'height-calculator',
    faqs: HEIGHT_FAQS,
    presets: [{"label": "Boy — Mom 5'2\", Dad 5'10\"", "values": {"unitSel": "us", "sex": "boy", "motherFt": 5, "motherIn": 2, "fatherFt": 5, "fatherIn": 10, "motherCm": 157, "fatherCm": 178}}, {"label": "Girl — Mom 5'4\", Dad 5'9\"", "values": {"unitSel": "us", "sex": "girl", "motherFt": 5, "motherIn": 4, "fatherFt": 5, "fatherIn": 9, "motherCm": 163, "fatherCm": 175}}, {"label": "Metric — Mom 165cm, Dad 180cm", "values": {"unitSel": "metric", "sex": "boy", "motherFt": 5, "motherIn": 2, "fatherFt": 5, "fatherIn": 10, "motherCm": 165, "fatherCm": 180}}],
    relatedSlugs: ["bmi-calculator", "tdee-macro-calculator", "lcm-calculator", "compound-interest-calculator", "sip-calculator", "retirement-calculator", "coast-fire-calculator", "swp-calculator"]
  };

  /* ---------- registry API ---------- */
  var ORDER = ['sip-calculator', 'dscr-calculator', 'brrrr-calculator', 'rental-cash-flow-calculator', 'sba-loan-calculator', 'coast-fire-calculator', 'swp-calculator', '401k-calculator', 'mortgage-payoff-calculator', 'profit-margin-calculator', 'tdee-macro-calculator', 'mortgage-calculator', 'compound-interest-calculator', 'retirement-calculator', 'bmi-calculator', 'personal-loan-calculator', 'heloc-calculator', 'lcm-calculator', 'height-calculator'];

  function list() { return ORDER.map(function (s) { return ENTRIES[s]; }); }
  function get(slug) { return ENTRIES[slug] || null; }

  /* Insert ONE JSON-LD script tag into <head> for a calculator
     (FAQPage only). Idempotent: re-running for the same slug
     replaces the previous tag. (2026-12-01: the app schema node
     was removed — invalid without a rating, and there are no
     real ratings yet.) */
  function injectSchema(slug) {
    var entry = get(slug);
    if (!entry || !DOCUMENT || !DOCUMENT.head) return false;
    var url = 'https://figurequick.com/' + slug + '.html';
    var faq = {
      '@context': 'https://schema.org',
      '@type': 'FAQPage',
      mainEntity: entry.faqs.map(function (f) {
        return { '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: stripTags(f.a) } };
      })
    };
    var existing = DOCUMENT.head.querySelectorAll('script[data-fq-schema="' + slug + '"]');
    for (var i = 0; i < existing.length; i++) { existing[i].parentNode.removeChild(existing[i]); }
    [faq].forEach(function (data) {
      var tag = DOCUMENT.createElement('script');
      tag.type = 'application/ld+json';
      tag.setAttribute('data-fq-schema', slug);
      tag.textContent = JSON.stringify(data, null, 2);
      DOCUMENT.head.appendChild(tag);
    });
    return true;
  }

  /* ---------- SVG chart generators (same style as the template) ---------- */
  function buildGrowthChart(yearly, opts) {
    opts = opts || {};
    if (!yearly || !yearly.length) return '';
    var W = opts.width || 640, H = opts.height || 260;
    var padL = 46, padB = 26, padT = 12, padR = 10;
    /* Payoff mode: single declining remaining-balance curve (mortgage payoff,
       SBA loan). The stacked growth rendering reads as an investment curve for
       these calculators because cumulative paid keeps rising while the balance
       falls; plotting the balance alone shows it declining to zero. */
    if (opts.mode === 'payoff') {
      var series = yearly;
      var startValue = Number(opts.startValue);
      if (isFinite(startValue) && startValue > 0) {
        series = [{ year: 0, invested: 0, value: startValue }].concat(yearly);
      }
      var pMaxV = 1;
      series.forEach(function (d) { if (d.value > pMaxV) pMaxV = d.value; });
      var px = function (i) { return padL + (i / Math.max(series.length - 1, 1)) * (W - padL - padR); };
      var py = function (v) { return H - padB - (v / pMaxV) * (H - padB - padT); };
      var pPts = series.map(function (d, i) { return px(i).toFixed(1) + ',' + py(d.value).toFixed(1); });
      var pArea = 'M' + padL + ',' + (H - padB) + ' L' + pPts.join(' L') + ' L' + px(series.length - 1).toFixed(1) + ',' + (H - padB) + ' Z';
      var pGrid = '';
      for (var pg = 0; pg <= 4; pg++) {
        var pgv = pMaxV * pg / 4, pgy = py(pgv);
        pGrid += '<line x1="' + padL + '" y1="' + pgy.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + pgy.toFixed(1) + '" stroke="#e2e8f0" stroke-width="1"/>'
          + '<text x="' + (padL - 6) + '" y="' + (pgy + 4).toFixed(1) + '" text-anchor="end" font-size="10" fill="#94a3b8">$' + (pgv >= 1000000 ? (pgv / 1000000).toFixed(1) + 'M' : Math.round(pgv / 1000) + 'k') + '</text>';
      }
      var pLabels = '';
      var pStep = series.length > 10 ? Math.ceil(series.length / 5) : 1;
      series.forEach(function (d, i) {
        if (i % pStep === 0 || i === series.length - 1) {
          pLabels += '<text x="' + px(i).toFixed(1) + '" y="' + (H - 8) + '" text-anchor="middle" font-size="10" fill="#94a3b8">' + (d.year === 0 ? 'Start' : 'Yr ' + d.year) + '</text>';
        }
      });
      return '<svg viewBox="0 0 ' + W + ' ' + H + '" class="w-full h-auto" role="img" aria-label="Remaining balance declining to zero by year">'
        + pGrid
        + '<path d="' + pArea + '" fill="#059669" fill-opacity="0.85"/>'
        + pLabels + '</svg>';
    }
    var maxV = 1;
    yearly.forEach(function (d) { if (d.value > maxV) maxV = d.value; if (d.invested > maxV) maxV = d.invested; });
    function x(i) { return padL + (i / Math.max(yearly.length - 1, 1)) * (W - padL - padR); }
    function y(v) { return H - padB - (v / maxV) * (H - padB - padT); }
    function areaPath(key) {
      var pts = yearly.map(function (d, i) { return x(i).toFixed(1) + ',' + y(d[key]).toFixed(1); });
      return 'M' + padL + ',' + (H - padB) + ' L' + pts.join(' L') + ' L' + x(yearly.length - 1).toFixed(1) + ',' + (H - padB) + ' Z';
    }
    var grid = '';
    for (var g = 0; g <= 4; g++) {
      var gv = maxV * g / 4, gy = y(gv);
      grid += '<line x1="' + padL + '" y1="' + gy.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + gy.toFixed(1) + '" stroke="#e2e8f0" stroke-width="1"/>'
        + '<text x="' + (padL - 6) + '" y="' + (gy + 4).toFixed(1) + '" text-anchor="end" font-size="10" fill="#94a3b8">$' + (gv >= 1000000 ? (gv / 1000000).toFixed(1) + 'M' : Math.round(gv / 1000) + 'k') + '</text>';
    }
    var xlabels = '';
    var step = yearly.length > 10 ? Math.ceil(yearly.length / 5) : 1;
    yearly.forEach(function (d, i) {
      if (i % step === 0 || i === yearly.length - 1) {
        xlabels += '<text x="' + x(i).toFixed(1) + '" y="' + (H - 8) + '" text-anchor="middle" font-size="10" fill="#94a3b8">Yr ' + d.year + '</text>';
      }
    });
    var ariaLabels = opts.labels;
    var ariaText = ariaLabels
      ? 'Stacked growth chart of ' + String(ariaLabels[0]).toLowerCase() + ' versus ' + String(ariaLabels[1]).toLowerCase() + ' by year'
      : 'Stacked growth chart of invested principal versus compound gains by year';
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" class="w-full h-auto" role="img" aria-label="' + esc(ariaText) + '">'
      + grid
      + '<path d="' + areaPath('value') + '" fill="#059669" fill-opacity="0.85"/>'
      + '<path d="' + areaPath('invested') + '" fill="#2563eb" fill-opacity="0.9"/>'
      + xlabels + '</svg>';
  }

  function buildDonut(a, b, labels, centerLabel) {
    labels = labels || {};
    var aLabel = labels.a || labels[0] || 'First part';
    var bLabel = labels.b || labels[1] || 'Second part';
    var centerWord = centerLabel || labels.centerLabel || 'gains';
    var total = (a + b) || 1;
    var aPct = a / total * 100, bPct = b / total * 100;
    var C = 2 * Math.PI * 54;
    var aLen = C * a / total;
    return '<svg width="160" height="160" viewBox="0 0 160 160" role="img" aria-label="Breakdown: ' + aPct.toFixed(1) + '% ' + esc(aLabel) + ', ' + bPct.toFixed(1) + '% ' + esc(bLabel) + '">'
      + '<circle cx="80" cy="80" r="54" fill="none" stroke="#e2e8f0" stroke-width="22"/>'
      + '<circle cx="80" cy="80" r="54" fill="none" stroke="#059669" stroke-width="22" stroke-dasharray="' + (C * b / total).toFixed(1) + ' ' + C.toFixed(1) + '" transform="rotate(-90 80 80)"/>'
      + '<circle cx="80" cy="80" r="54" fill="none" stroke="#2563eb" stroke-width="22" stroke-dasharray="' + aLen.toFixed(1) + ' ' + C.toFixed(1) + '" stroke-dashoffset="' + (-C * b / total).toFixed(1) + '" transform="rotate(-90 80 80)"/>'
      + '<text x="80" y="76" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">' + bPct.toFixed(1) + '%</text>'
      + '<text x="80" y="94" text-anchor="middle" font-size="10" fill="#64748b">' + esc(centerWord) + '</text></svg>';
  }

  /* ---------- public surface ---------- */
  var API = {
    entries: ENTRIES,
    order: ORDER,
    list: list,
    get: get,
    injectSchema: injectSchema,
    buildGrowthChart: buildGrowthChart,
    buildDonut: buildDonut,
    formatUSD: fmt,
    formatSignedUSD: fmtSigned
  };
  ORDER.forEach(function (s) { API[s] = ENTRIES[s]; });
  WINDOW.FIGUREQUICK_CALCULATORS = API;
  if (typeof module !== 'undefined' && module.exports) { module.exports = API; }
})(typeof window !== 'undefined' ? window : (typeof globalThis !== 'undefined' ? globalThis : {}));
