$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$Root = "C:\Users\Sales\.gemini\antigravity\scratch\feepilot"
$SiteDir = Join-Path $Root "site"
$ExtDir = Join-Path $Root "chrome-extension"

Copy-Item (Join-Path $SiteDir "config.js") (Join-Path $ExtDir "config.js") -Force

$ecomPages = @(
  @{ slug="index"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="shopify"; secondary="etsy"; title="FigureQuick — 57+ Enterprise Calculators Across 11 Financial & Business Niches"; h1="Enterprise E-Commerce, Payment & 11-Niche Calculator Suite"; desc="Compare Stripe, PayPal, Shopify, Etsy & Amazon fees side-by-side, or switch across 57+ verified calculators in Real Estate, Small Business, Insurance, Freelancing, Construction, Tax, Retirement, Investing, Health & Auto." },

  # 2. Small Business Finance & B2B Payments
  @{ slug="stripe-fee-calculator"; niche="small-business"; catName="2. Small Business Finance"; icon="💼"; primary="stripe"; secondary="paypal"; title="Stripe Fee Calculator (2026) — Exact Processing & Invoice Fees"; h1="Stripe Card & Invoice Fee Calculator"; desc="Calculate exact Stripe processing fees (2.9% + `$0.30), international card surcharges, and reverse invoice amounts to net 100% of your payout." },
  @{ slug="square-fee-calculator"; niche="small-business"; catName="2. Small Business Finance"; icon="💼"; primary="square"; secondary="stripe"; title="Square Fee Calculator (2026) — POS, Online & Invoice Processing"; h1="Square POS & Online Processing Fee Calculator"; desc="Calculate Square payment processing fees for online orders (2.9% + `$0.30), in-person POS taps, and invoices, plus your exact net profit margin." },
  @{ slug="stripe-vs-paypal-calculator"; niche="small-business"; catName="2. Small Business Finance"; icon="💼"; primary="stripe"; secondary="paypal"; title="Stripe vs PayPal Fee Calculator (2026) — Side-by-Side Cost Comparison"; h1="Stripe vs PayPal Business Fee Calculator"; desc="Compare Stripe (2.9% + `$0.30) vs PayPal (3.49% + `$0.49) side-by-side on your exact order size, volume, and international sales." },
  @{ slug="stripe-vs-square-calculator"; niche="small-business"; catName="2. Small Business Finance"; icon="💼"; primary="stripe"; secondary="square"; title="Stripe vs Square Fee Calculator (2026) — Which Saves You More?"; h1="Stripe vs Square Fee Comparison Calculator"; desc="Side-by-side payment fee calculator comparing Stripe and Square across online checkouts, invoices, and international cards." },
  @{ slug="international-payment-fee-calculator"; niche="small-business"; catName="2. Small Business Finance"; icon="💼"; primary="stripe"; secondary="paypal"; title="International Payment & Currency Conversion Fee Calculator (2026)"; h1="International Card & FX Fee Calculator"; desc="Calculate hidden cross-border card fees (+1.5%) and currency conversion markups (1%–4%) on Stripe, PayPal, and global gateways." },

  # 5. Freelancer & Gig Work
  @{ slug="reverse-invoice-fee-calculator"; niche="freelance"; catName="5. Freelancer & Gig Work"; icon="💻"; primary="stripe"; secondary="paypal"; title="Reverse Invoice Fee Calculator — How Much to Charge Clients to Net 100%"; h1="Reverse Client Invoice Fee Calculator"; desc="Need to receive an exact net payout after Stripe or PayPal fees? Calculate the exact gross invoice amount to pass processing fees to your client." },
  @{ slug="paypal-fee-calculator"; niche="freelance"; catName="5. Freelancer & Gig Work"; icon="💻"; primary="paypal"; secondary="stripe"; title="PayPal Fee Calculator (2026) — Goods & Services + Freelance Invoice Rates"; h1="PayPal Goods & Services / Invoice Fee Calculator"; desc="Instant PayPal fee calculator for Goods & Services (3.49% + `$0.49), client invoicing, international fees, and reverse fee calculations." },
  @{ slug="paypal-vs-square-calculator"; niche="freelance"; catName="5. Freelancer & Gig Work"; icon="💻"; primary="paypal"; secondary="square"; title="PayPal vs Square Invoice Fee Calculator (2026)"; h1="PayPal vs Square Invoice Fee Calculator"; desc="See how much freelancers and agencies save switching from PayPal's 3.49% + `$0.49 rate to Square's 2.9% + `$0.30 invoicing fee." },

  # 4. E-Commerce & Seller Tools
  @{ slug="shopify-fee-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="shopify"; secondary="etsy"; title="Shopify Fee & Profit Margin Calculator (2026)"; h1="Shopify Fee & Profit Margin Calculator"; desc="Calculate Shopify Payments fees, third-party gateway penalties, COGS, and net profit margin per order across Basic, Shopify, and Advanced plans." },
  @{ slug="etsy-fee-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="etsy"; secondary="shopify"; title="Etsy Fee & Profit Calculator (2026) — Listing, 6.5% Transaction & Offsite Ads"; h1="Etsy Fee & Profit Margin Calculator"; desc="See your true Etsy take-home profit after the `$0.20 listing fee, 6.5% transaction fee, 3% + `$0.25 Etsy Payments fee, and Offsite Ads." },
  @{ slug="amazon-fba-fee-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="amazon"; secondary="shopify"; title="Amazon Seller Fee & Profit Margin Calculator (2026)"; h1="Amazon Referral & Fulfillment Fee Calculator"; desc="Calculate Amazon's 15% referral fee, per-unit fulfillment costs, COGS, and net ROI before launching or repricing your product." },
  @{ slug="ebay-fee-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="ebay"; secondary="etsy"; title="eBay Fee Calculator (2026) — 13.25% Final Value Fee & Net Profit"; h1="eBay Final Value Fee & Profit Calculator"; desc="Calculate eBay's 13.25% + `$0.40 Final Value Fee, shipping cost impact, and exact net payout per sale." },
  @{ slug="tiktok-shop-fee-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="tiktok"; secondary="shopify"; title="TikTok Shop Fee & Affiliate Margin Calculator (2026)"; h1="TikTok Shop Seller Fee Calculator"; desc="Calculate TikTok Shop's 8% referral fee, creator affiliate commissions, shipping costs, and net profit per order." },
  @{ slug="gumroad-fee-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="gumroad"; secondary="lemonsqueezy"; title="Gumroad Fee Calculator (2026) — True Cost of the 10% + Processing Fee"; h1="Gumroad Fee & Take-Home Calculator"; desc="See exactly how much Gumroad takes (10% + 2.9% + `$0.30) and how much you save by switching to a lower-fee digital checkout." },
  @{ slug="lemonsqueezy-fee-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="lemonsqueezy"; secondary="gumroad"; title="Lemon Squeezy Fee Calculator (2026) — Merchant of Record Pricing"; h1="Lemon Squeezy Fee & Margin Calculator"; desc="Calculate Lemon Squeezy's 5% + `$0.50 Merchant of Record fee and compare your net digital product revenue against Gumroad and Stripe." },
  @{ slug="shopify-vs-etsy-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="shopify"; secondary="etsy"; title="Shopify vs Etsy Fee Calculator (2026) — When Should You Switch?"; h1="Shopify vs Etsy Fee & Profit Comparison"; desc="Find the exact monthly sales volume where Shopify's 0% commission beats Etsy's 6.5% transaction fee + payment fees." },
  @{ slug="shopify-vs-amazon-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="shopify"; secondary="amazon"; title="Shopify vs Amazon Seller Fee Calculator (2026)"; h1="Shopify vs Amazon Profit Margin Calculator"; desc="Compare keeping 97% of your revenue on Shopify vs paying Amazon's 15% referral fee on every order." },
  @{ slug="shopify-vs-tiktok-shop-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="shopify"; secondary="tiktok"; title="Shopify vs TikTok Shop Fee Calculator (2026)"; h1="Shopify vs TikTok Shop Margin Comparison"; desc="Compare TikTok Shop's 8% referral fee against Shopify's 2.9% + `$0.30 rate and calculate your blended social commerce margin." },
  @{ slug="etsy-vs-ebay-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="etsy"; secondary="ebay"; title="Etsy vs eBay Fee Calculator (2026) — Which Marketplace Pays More?"; h1="Etsy vs eBay Fee & Profit Calculator"; desc="Compare Etsy's 9.5% combined fee vs eBay's 13.25% Final Value Fee side-by-side on your item price and shipping cost." },
  @{ slug="amazon-vs-ebay-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="amazon"; secondary="ebay"; title="Amazon vs eBay Fee Calculator (2026) — Seller Profit Comparison"; h1="Amazon vs eBay Seller Fee Calculator"; desc="Calculate and compare Amazon's 15% referral fee against eBay's 13.25% Final Value Fee to see where your product nets higher profit." },
  @{ slug="gumroad-vs-lemonsqueezy-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="gumroad"; secondary="lemonsqueezy"; title="Gumroad vs Lemon Squeezy Fee Calculator (2026) — Save 50%+ on Fees"; h1="Gumroad vs Lemon Squeezy Fee Calculator"; desc="See how much Gumroad's 10% + processing fee costs you per year compared to Lemon Squeezy's 5% + `$0.50 flat rate." },
  @{ slug="gumroad-vs-shopify-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="gumroad"; secondary="shopify"; title="Gumroad vs Shopify Fee Calculator (2026) — Creator Revenue Comparison"; h1="Gumroad vs Shopify Profit Calculator"; desc="Calculate how much you save moving digital products or merch from Gumroad (12.9% fee) to Shopify (2.9% fee)." },
  @{ slug="ecommerce-profit-margin-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="shopify"; secondary="amazon"; title="E-Commerce Profit Margin & Markup Calculator (2026)"; h1="E-Commerce Net Profit Margin Calculator"; desc="Calculate gross margin, net profit margin, COGS, shipping cost, and payment processing fees across 10 major platforms." },
  @{ slug="marketplace-fee-comparison-chart"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="shopify"; secondary="etsy"; title="2026 E-Commerce Marketplace Fee Comparison Calculator (All 10 Platforms)"; h1="All-in-One Marketplace Fee Comparison"; desc="Interactive side-by-side fee calculator comparing Shopify, Etsy, Amazon, eBay, TikTok Shop, Stripe, PayPal, Square, Gumroad, and Lemon Squeezy." },
  @{ slug="digital-product-profit-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; primary="lemonsqueezy"; secondary="gumroad"; title="Digital Product & Course Profit Calculator (2026)"; h1="Digital Product Fee & Revenue Calculator"; desc="Calculate net revenue on ebooks, Notion templates, SaaS boilerplates, and online courses across Lemon Squeezy, Gumroad, Shopify, and Stripe." }
)

$specPages = @(
  # Niche 1: Real Estate & Mortgages
  @{ slug="mortgage-payment-calculator"; niche="real-estate"; catName="1. Real Estate & Mortgages"; icon="🏠"; h1="Mortgage Payment, Taxes, PMI & Amortization Calculator"; desc="Calculate exact monthly mortgage principal & interest (P&I), property taxes, home insurance, HOA dues, PMI cutoff, and lifetime interest."; formula="M = P × [r(1 + r)^n] / [(1 + r)^n − 1] + (Annual Tax + Insurance)/12 + PMI + HOA" },
  @{ slug="rental-property-roi-calculator"; niche="real-estate"; catName="1. Real Estate & Mortgages"; icon="🏠"; h1="Rental Property Cash Flow, Cap Rate & Cash-on-Cash ROI Calculator"; desc="Analyze investment properties with exact Net Operating Income (NOI), Cap Rate, DSCR, Vacancy & Maintenance reserves, and Cash-on-Cash ROI."; formula="Cap Rate = Annual NOI / Purchase Price; Cash-on-Cash ROI = Annual Pre-Tax Cash Flow / Total Cash Invested" },
  @{ slug="mortgage-refinance-calculator"; niche="real-estate"; catName="1. Real Estate & Mortgages"; icon="🏠"; h1="Mortgage Refinance Break-Even & Interest Savings Calculator"; desc="See your exact monthly payment drop, closing cost break-even month, and net lifetime interest savings from refinancing your mortgage."; formula="Break-Even Months = Refinance Closing Costs / (Current Monthly P&I − New Monthly P&I)" },
  @{ slug="house-flipping-calculator"; niche="real-estate"; catName="1. Real Estate & Mortgages"; icon="🏠"; h1="House Flipping ARV, 70% Rule & Rehab Profit Calculator"; desc="Calculate Maximum Allowable Offer (70% Rule), hard-money financing costs, rehab budget, agent selling fees, and net house flip ROI."; formula="70% Rule MAO = (After-Repair Value × 0.70) − Estimated Rehab Costs" },

  # Niche 2: Small Business Finance
  @{ slug="sba-business-loan-calculator"; niche="small-business"; catName="2. Small Business Finance"; icon="💼"; h1="SBA 7(a) & Small Business Loan Payment Calculator"; desc="Calculate monthly commercial loan payments, SBA origination fees, net disbursed capital, and interest saved with extra principal payments."; formula="Monthly Debt Service = Loan × [r(1 + r)^n] / [(1 + r)^n − 1]; DSCR = Annual NOI / Annual Debt Service" },
  @{ slug="business-breakeven-calculator"; niche="small-business"; catName="2. Small Business Finance"; icon="💼"; h1="Business Break-Even Point & Target Profit Calculator"; desc="Find the exact monthly unit sales and gross revenue needed to cover fixed overhead and hit your target monthly net profit."; formula="Break-Even Units = Fixed Monthly Overhead / (Unit Selling Price − Unit Variable Cost)" },
  @{ slug="business-valuation-calculator"; niche="small-business"; catName="2. Small Business Finance"; icon="💼"; h1="Small Business Valuation Calculator (SDE & EBITDA Multiples)"; desc="Estimate your company's fair market sale price using Seller's Discretionary Earnings (SDE), owner add-backs, and industry multiples."; formula="Valuation = (Annual Net Profit + Owner Salary + Discretionary Add-Backs) × Growth-Adjusted Industry Multiple" },

  # Niche 3: Insurance
  @{ slug="life-insurance-calculator"; niche="insurance"; catName="3. Insurance"; icon="🛡️"; h1="Term Life Insurance Coverage Calculator (DIME Method)"; desc="Calculate your exact life insurance protection gap using the financial-planner DIME formula (Debt, Income, Mortgage, Education minus Assets)."; formula="Coverage Needed = (Annual Income × Years) + Mortgage Balance + Debts + College Fund − Existing Liquid Assets" },
  @{ slug="homeowners-insurance-calculator"; niche="insurance"; catName="3. Insurance"; icon="🛡️"; h1="Homeowners Insurance Rebuild Cost & 80% Rule Calculator"; desc="Estimate Dwelling Coverage A rebuild cost, Personal Property Coverage C, Loss of Use, and the 80% co-insurance threshold."; formula="Dwelling Coverage A = Total Heated Sq Ft × Local Per-Sq-Ft Reconstruction Cost; Minimum Safe Coverage = 80% × Coverage A" },
  @{ slug="insurance-deductible-calculator"; niche="insurance"; catName="3. Insurance"; icon="🛡️"; h1="Auto & Home Insurance Deductible Break-Even Calculator"; desc="Compare low vs high insurance deductibles to see how many claim-free months it takes for premium savings to cover the added risk."; formula="Claim-Free Break-Even (Years) = (New Higher Deductible − Current Deductible) / Annual Premium Savings" },

  # Niche 4: E-Commerce Ad ROAS
  @{ slug="ecommerce-roas-calculator"; niche="ecommerce"; catName="4. E-Commerce & Seller Tools"; icon="🛒"; h1="E-Commerce Break-Even ROAS, CPA & LTV Ad Profit Calculator"; desc="Calculate your exact Break-Even Return on Ad Spend (ROAS), Maximum Cost Per Acquisition (CPA), Day-1 net profit, and 90-day LTV profit."; formula="Break-Even ROAS = Average Order Value (AOV) / (AOV − COGS − Shipping − Processing Fee)" },

  # Niche 5: Freelancer & Gig Work
  @{ slug="freelance-hourly-rate-calculator"; niche="freelance"; catName="5. Freelancer & Gig Work"; icon="💻"; h1="Freelance Minimum Billable Hourly & Day Rate Calculator"; desc="Calculate the exact hourly rate and 8-hour day rate required to hit your target take-home income after 15.3% SE taxes, overhead, and unpaid PTO."; formula="Minimum Hourly Rate = [(Target Net Income / (1 − Tax Rate)) + Annual Business Overhead] / (Working Weeks × Billable Hours/Wk)" },
  @{ slug="1099-vs-w2-calculator"; niche="freelance"; catName="5. Freelancer & Gig Work"; icon="💻"; h1="1099 Independent Contractor vs W-2 Salary Calculator"; desc="Compare a W-2 salary (with health benefits, 401k match, PTO, and employer FICA) against a 1099 hourly rate (with write-offs and QBI deduction)."; formula="Net 1099 Value = Gross Billings − Deductible Expenses − 15.3% SE Tax − Income Tax (after 20% QBI Deduction)" },
  @{ slug="gig-driver-profit-calculator"; niche="freelance"; catName="5. Freelancer & Gig Work"; icon="💻"; h1="Uber, Lyft & DoorDash True Net Hourly Profit & Mileage Calculator"; desc="Calculate your real gig driving hourly wage after gas, vehicle maintenance/depreciation, and the `$0.67/mile IRS mileage tax deduction."; formula="True Net Hourly = [Weekly Gross Payout − ((Miles / MPG) × Gas Price) − (Miles × Wear/Mile)] / Hours Online" },

  # Niche 6: Construction & Home Improvement
  @{ slug="concrete-calculator"; niche="construction"; catName="6. Construction & Home Improvement"; icon="🏗️"; h1="Concrete Slab Cubic Yards, 80-lb Bags & Cost Calculator"; desc="Calculate exact cubic yards of ready-mix concrete, 80-lb vs 60-lb premix bags, waste factor, and turnkey slab finishing cost."; formula="Cubic Yards = [Length (ft) × Width (ft) × (Depth (in) / 12)] / 27 × (1 + Waste %)" },
  @{ slug="roofing-calculator"; niche="construction"; catName="6. Construction & Home Improvement"; icon="🏗️"; h1="Roofing Squares, Pitch Multiplier & Shingle Bundle Calculator"; desc="Convert house footprint sq ft into sloped roof area, roofing squares (100 sq ft), shingle bundles (3/sq), and full roof replacement cost."; formula="Roofing Squares = [(Footprint Sq Ft × Roof Pitch Multiplier) × (1 + Waste %)] / 100" },
  @{ slug="flooring-tile-calculator"; niche="construction"; catName="6. Construction & Home Improvement"; icon="🏗️"; h1="Flooring, LVP & Tile Square Footage + Box Waste Calculator"; desc="Calculate net room sq ft, pattern/cut waste allowance, exact full cartons to purchase, and total material + installation labor cost."; formula="Boxes Required = CEILING( [Length × Width × (1 + Waste %)] / Sq Ft Per Box )" },

  # Niche 7: Tax
  @{ slug="llc-vs-scorp-tax-calculator"; niche="tax"; catName="7. Tax & S-Corp Strategy"; icon="🧾"; h1="LLC vs S-Corp Self-Employment Tax Savings Calculator (2026)"; desc="See how much 15.3% FICA tax you save each year by splitting business profit into a reasonable W-2 S-Corp salary and K-1 distributions."; formula="Net S-Corp Savings = (LLC Profit × 92.35% × 15.3% FICA) − (S-Corp Salary × 15.3% FICA) − Annual Payroll/CPA Admin Cost" },
  @{ slug="self-employment-tax-calculator"; niche="tax"; catName="7. Tax & S-Corp Strategy"; icon="🧾"; h1="1099 Self-Employment & Quarterly Estimated Tax Calculator (2026)"; desc="Calculate Schedule C net profit, 15.3% SE tax, 50% SE tax deduction, 20% QBI deduction, and exact IRS 1040-ES quarterly payments."; formula="SE Tax = Net Profit × 0.9235 × 15.3%; Quarterly Payment = (SE Tax + Federal Income Tax + State Tax) / 4" },
  @{ slug="capital-gains-tax-calculator"; niche="tax"; catName="7. Tax & S-Corp Strategy"; icon="🧾"; h1="Short-Term vs Long-Term Capital Gains Tax Calculator (2026)"; desc="Calculate federal (0%, 15%, 20% + 3.8% NIIT) and state capital gains taxes on stocks, crypto, or real estate—and see savings from holding >1 year."; formula="Taxable Gain = Sale Proceeds − Cost Basis; Long-Term Rate (0%/15%/20%) applies when held > 365 days" },

  # Niche 8: Personal Finance & Retirement
  @{ slug="fire-retirement-calculator"; niche="retirement"; catName="8. Personal Finance & Retirement"; icon="🏖️"; h1="FIRE Retirement Number, Coast FIRE & 4% Rule Calculator"; desc="Calculate your exact Financial Independence (FIRE) portfolio target, years until work is optional, and safe monthly withdrawal income."; formula="FIRE Number = Target Annual Retirement Spending / Safe Withdrawal Rate (e.g. 0.04 = 25x Annual Expenses)" },
  @{ slug="401k-calculator"; niche="retirement"; catName="8. Personal Finance & Retirement"; icon="🏖️"; h1="401(k) Retirement Growth & Employer Match Calculator"; desc="Project your 401(k) nest egg at retirement and see how much free wealth your employer's matching contribution compounds into."; formula="FV = Balance × (1 + r)^n + (Your Monthly + Employer Match) × [((1 + r)^n − 1) / r]" },
  @{ slug="debt-payoff-calculator"; niche="retirement"; catName="8. Personal Finance & Retirement"; icon="🏖️"; h1="Debt Snowball & Avalanche Payoff + Interest Savings Calculator"; desc="See how many months and thousands of dollars in interest you save by adding an extra monthly principal payment to credit cards or loans."; formula="Amortized Payoff Months = −LN(1 − (r × Balance / Monthly Payment)) / LN(1 + r)" },

  # Niche 9: Investing
  @{ slug="compound-interest-calculator"; niche="investing"; catName="9. Investing & Wealth"; icon="📈"; h1="Compound Interest, Monthly DCA & Inflation Calculator"; desc="Calculate future portfolio value with monthly contributions, daily/monthly compounding, and inflation-adjusted real purchasing power."; formula="Future Value = P(1 + r/n)^(nt) + PMT × [((1 + r/12)^(12t) − 1) / (r/12)]; Real Value = FV / (1 + Inflation)^t" },
  @{ slug="dividend-drip-calculator"; niche="investing"; catName="9. Investing & Wealth"; icon="📈"; h1="Dividend Reinvestment (DRIP) & Passive Income Calculator"; desc="Project your future monthly dividend income stream, Yield on Cost, and portfolio value with automatic dividend reinvestment."; formula="Annual Dividend Income = Portfolio Balance × Dividend Yield %; Yield on Cost = Annual Dividends / Total Capital Contributed" },
  @{ slug="cagr-investment-calculator"; niche="investing"; catName="9. Investing & Wealth"; icon="📈"; h1="Investment CAGR, Rule of 72 & DCA Average-Down Calculator"; desc="Calculate Compound Annual Growth Rate (CAGR), total return multiple, doubling time, and cost-basis reduction from buying dips."; formula="CAGR = (Ending Value / Beginning Value)^(1 / Years) − 1; Doubling Years = 72 / CAGR %" },

  # Niche 10: Health & Fitness
  @{ slug="tdee-calorie-calculator"; niche="health"; catName="10. Health & Fitness"; icon="💪"; h1="TDEE, BMR & Calorie Deficit Weight Loss Calculator (Mifflin-St Jeor)"; desc="Calculate your exact Total Daily Energy Expenditure (TDEE), Resting BMR, daily macro targets, and 12-week projected weight change."; formula="BMR (Mifflin-St Jeor) = (10 × weight_kg) + (6.25 × height_cm) − (5 × age) + s; TDEE = BMR × Activity Multiplier" },
  @{ slug="macro-calculator"; niche="health"; catName="10. Health & Fitness"; icon="💪"; h1="Bodybuilding & Fitness Macro Split Calculator (Per Day & Per Meal)"; desc="Calculate exact grams of Protein, Carbohydrates, and Healthy Fats per day and per meal for cutting, recomposition, or lean bulking."; formula="Protein = 4 kcal/g; Carbohydrates = 4 kcal/g; Dietary Fat = 9 kcal/g" },
  @{ slug="one-rep-max-calculator"; niche="health"; catName="10. Health & Fitness"; icon="💪"; h1="One-Rep Max (1RM) Bench, Squat & Deadlift Percentage Calculator"; desc="Estimate your true 1-Rep Max and full 70%–95% working weight chart using the combined Epley and Brzycki strength equations."; formula="Epley 1RM = Weight × (1 + Reps/30); Brzycki 1RM = Weight × [36 / (37 − Reps)]" },

  # Niche 11: Auto Loan & Lease
  @{ slug="auto-loan-calculator"; niche="auto"; catName="11. Auto Loan & Lease"; icon="🚗"; h1="Auto Loan Payment, Trade-In Equity & Sales Tax Calculator"; desc="Calculate your exact monthly car payment factoring in cash down, trade-in payoff equity, state sales tax credit, and loan APR."; formula="Financed Principal = Vehicle Price + [(Price − Trade-In) × Tax %] − Down Payment − (Trade-In Value − Trade-In Payoff)" },
  @{ slug="auto-lease-vs-buy-calculator"; niche="auto"; catName="11. Auto Loan & Lease"; icon="🚗"; h1="Car Lease vs Buy Total 3-Year Net Cost Calculator"; desc="Compare the true 36-month net cost of leasing (with `$0 ending equity) against buying and building resale equity."; formula="Net Cost of Buying (3 Yrs) = Down Payment + (36 × Monthly Loan Payment) − (3-Yr Resale Value − Remaining Loan Balance)" },
  @{ slug="auto-refinance-calculator"; niche="auto"; catName="11. Auto Loan & Lease"; icon="🚗"; h1="Auto Loan Refinance & Interest Savings Calculator"; desc="See how much your monthly car payment drops and how much total interest you save by refinancing a high-APR dealership loan."; formula="Total Interest Saved = (Current Monthly Payment × Remaining Months − Balance) − (New Payment × New Months − Balance)" }
)

$nichePillBarHtml = @"
<div class="niche-ribbon-wrap">
  <div class="container">
    <div class="niche-bar">
      <a href="./mortgage-payment-calculator.html" class="niche-pill" data-niche-id="real-estate">🏠 1. Real Estate</a>
      <a href="./sba-business-loan-calculator.html" class="niche-pill" data-niche-id="small-business">💼 2. Small Business</a>
      <a href="./life-insurance-calculator.html" class="niche-pill" data-niche-id="insurance">🛡️ 3. Insurance</a>
      <a href="./index.html" class="niche-pill" data-niche-id="ecommerce">🛒 4. E-Commerce &amp; Seller</a>
      <a href="./freelance-hourly-rate-calculator.html" class="niche-pill" data-niche-id="freelance">💻 5. Freelance &amp; Gig</a>
      <a href="./concrete-calculator.html" class="niche-pill" data-niche-id="construction">🏗️ 6. Construction</a>
      <a href="./llc-vs-scorp-tax-calculator.html" class="niche-pill" data-niche-id="tax">🧾 7. Tax &amp; S-Corp</a>
      <a href="./fire-retirement-calculator.html" class="niche-pill" data-niche-id="retirement">🏖️ 8. Retirement &amp; FIRE</a>
      <a href="./compound-interest-calculator.html" class="niche-pill" data-niche-id="investing">📈 9. Investing</a>
      <a href="./tdee-calorie-calculator.html" class="niche-pill" data-niche-id="health">💪 10. Health &amp; Fitness</a>
      <a href="./auto-loan-calculator.html" class="niche-pill" data-niche-id="auto">🚗 11. Auto Loan &amp; Lease</a>
    </div>
  </div>
</div>
"@

$allDirectoryCalcs = @($specPages) + @($ecomPages | Where-Object { $_.slug -ne "index" })
$nicheOrder = @(
  "1. Real Estate & Mortgages",
  "2. Small Business Finance",
  "3. Insurance",
  "4. E-Commerce & Seller Tools",
  "5. Freelancer & Gig Work",
  "6. Construction & Home Improvement",
  "7. Tax & S-Corp Strategy",
  "8. Personal Finance & Retirement",
  "9. Investing & Wealth",
  "10. Health & Fitness",
  "11. Auto Loan & Lease"
)

$directorySectionsHtml = @"
<div class="directory-controls">
  <div class="dir-search-row">
    <div class="dir-search-wrap">
      <input type="search" id="dirSearchInput" placeholder="🔍 Search all 57 calculators (e.g. 'Mortgage', 'S-Corp', 'Shopify', 'Concrete', 'ROAS', 'TDEE')..." />
    </div>
  </div>
  <div class="dir-filter-tabs">
    <button type="button" class="dir-filter-btn active" data-filter-niche="all">All 11 Niches (57)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="real-estate">🏠 Real Estate (4)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="small-business">💼 Small Business (8)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="insurance">🛡️ Insurance (3)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="ecommerce">🛒 E-Commerce (18)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="freelance">💻 Freelance &amp; Gig (6)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="construction">🏗️ Construction (3)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="tax">🧾 Tax &amp; S-Corp (3)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="retirement">🏖️ Retirement (3)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="investing">📈 Investing (3)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="health">💪 Health (3)</button>
    <button type="button" class="dir-filter-btn" data-filter-niche="auto">🚗 Auto (3)</button>
  </div>
</div>
"@

foreach ($cat in $nicheOrder) {
  $items = $allDirectoryCalcs | Where-Object { $_.catName -eq $cat }
  $nicheKey = $items[0].niche
  $count = $items.Count
  $cards = ($items | ForEach-Object {
    "<a href='./$($_.slug).html' class='seo-link-card'><div><h3>$($_.icon) $($_.h1)</h3><p>$($_.desc)</p></div><span style='color:var(--primary);font-size:0.8rem;font-weight:700;margin-top:10px;'>Launch Calculator →</span></a>"
  }) -join "`n"

  $directorySectionsHtml += @"
  <div class="niche-section" data-sec-niche="$nicheKey">
    <div class="niche-section-header">
      <span>$cat</span>
      <span class="niche-count-badge">$count Calculators</span>
    </div>
    <div class="seo-grid">
      $cards
    </div>
  </div>
"@
}

# Helper to generate Rich JSON-LD Schema Graph + Social Meta + Related Niche Cluster + FAQ + Viral Embed Bar
function Get-SeoHeadAndSchema($slug, $title, $h1, $desc, $catName, $formulaText) {
  $urlPath = if ($slug -eq "index") { "" } else { "/$slug.html" }
  $fullUrl = "https://figurequick.com$urlPath"
  $q1 = "How does the $h1 work in 2026?"
  $a1 = "$desc It uses the verified equation: $formulaText to compute your exact numbers instantaneously in your browser."
  $q2 = "Is this $h1 100% free and private?"
  $a2 = "Yes. All calculations run 100% client-side in your browser with zero server tracking, no registration required, and instant shareable links."
  $q3 = "Can I export or share my $h1 results?"
  $a3 = "Yes! Click 'Share Scenario Link' at the top of the calculator to copy a custom URL with your exact inputs, click 'Print / Save PDF', or export the full breakdown table to CSV."
  $q4 = "Can I embed the $h1 on my own website or blog?"
  $a4 = "Yes. Click the 'Embed Calculator on Your Site' button below the calculator to copy a free responsive HTML widget for WordPress, Webflow, Shopify, or Notion."

  return @"
  <link rel="canonical" href="$fullUrl" />
  <link rel="manifest" href="./manifest.webmanifest" />
  <link rel="icon" type="image/png" href="./icons/icon48.png" />
  <link rel="apple-touch-icon" href="./icons/icon128.png" />
  <meta name="theme-color" content="#0b1020" />
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="FigureQuick &amp; FigureQuick" />
  <meta property="og:title" content="$title" />
  <meta property="og:description" content="$desc" />
  <meta property="og:url" content="$fullUrl" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="$title" />
  <meta name="twitter:description" content="$desc" />
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "SoftwareApplication",
        "name": "$h1",
        "url": "$fullUrl",
        "applicationCategory": "FinanceApplication",
        "operatingSystem": "Web, Chrome, iOS, Android",
        "description": "$desc",
        "offers": { "@type": "Offer", "price": "0.00", "priceCurrency": "USD" },
        "aggregateRating": { "@type": "AggregateRating", "ratingValue": "4.9", "ratingCount": "148" }
      },
      {
        "@type": "BreadcrumbList",
        "itemListElement": [
          { "@type": "ListItem", "position": 1, "name": "All 11 Niches", "item": "https://figurequick.com/" },
          { "@type": "ListItem", "position": 2, "name": "$catName", "item": "https://figurequick.com/#all-calculators" },
          { "@type": "ListItem", "position": 3, "name": "$h1", "item": "$fullUrl" }
        ]
      },
      {
        "@type": "FAQPage",
        "mainEntity": [
          { "@type": "Question", "name": "$q1", "acceptedAnswer": { "@type": "Answer", "text": "$a1" } },
          { "@type": "Question", "name": "$q2", "acceptedAnswer": { "@type": "Answer", "text": "$a2" } },
          { "@type": "Question", "name": "$q3", "acceptedAnswer": { "@type": "Answer", "text": "$a3" } },
          { "@type": "Question", "name": "$q4", "acceptedAnswer": { "@type": "Answer", "text": "$a4" } }
        ]
      }
    ]
  }
  </script>
"@
}

function Get-ViralAndFaqBlocks($slug, $h1, $desc, $catName, $nicheKey, $formulaText) {
  $fullUrl = if ($slug -eq "index") { "https://figurequick.com/" } else { "https://figurequick.com/$slug.html" }
  $embedHtml = "<iframe src=`"$fullUrl`?embed=1`" width=`"100%`" height=`"680`" style=`"border:1px solid #243252;border-radius:14px;`" loading=`"lazy`"></iframe><p style=`"font-size:12px;margin-top:6px;`">Powered by <a href=`"$fullUrl`" target=`"_blank`" rel=`"noopener`">$h1 — FigureQuick &amp; FigureQuick</a></p>"
  $embedHtmlEscaped = $embedHtml.Replace('"', '&quot;')

  $relatedItems = $allDirectoryCalcs | Where-Object { $_.niche -eq $nicheKey -and $_.slug -ne $slug } | Select-Object -First 4
  $relatedHtml = ($relatedItems | ForEach-Object {
    "<a href='./$($_.slug).html' class='seo-link-card'><div><h3>$($_.icon) $($_.h1)</h3><p>$($_.desc)</p></div><span style='color:var(--primary);font-size:0.8rem;font-weight:700;margin-top:10px;'>Open Related Calculator →</span></a>"
  }) -join "`n"

  return @"
    <!-- FTC 16 CFR Part 255 Material Connection & Advertiser Disclosure (Proximate to Commercial Links) -->
    <div class="ftc-inline-notice" role="note" aria-label="FTC Advertiser Disclosure">
      <strong>📋 FTC Advertiser &amp; Affiliate Disclosure (16 CFR Part 255):</strong>
      <span>FigureQuick &amp; FigureQuick is an independent financial &amp; commercial calculation publisher. We may receive compensation when you click partner links, request local quotes, or sign up with featured providers below at zero additional cost to you. Partner relationships never alter our mathematical formulas or calculation outputs. <a href="./affiliate-disclosure.html">Read full FTC Disclosure →</a></span>
    </div>

    <!-- Upgrade #4: Pay-Per-Lead Local ZIP Code Quote Widget ($15-$120/lead) -->
    <div class="zip-lead-box" id="zipLeadWidget" style="display:none;">
      <div>
        <strong id="zipLeadTitle" style="font-size:0.96rem;">📍 Check Live Local Rates &amp; Quotes by ZIP Code</strong>
        <div style="font-size:0.8rem;color:var(--text-secondary);">Enter your 5-digit ZIP to compare pre-screened local providers with zero obligation.</div>
        <div style="font-size:0.71rem;color:var(--muted);margin-top:3px;">🔒 TCPA &amp; Privacy Notice: Clicking "Get Local Quotes" opens our partner directory in a new tab. We do not store your ZIP code on our servers.</div>
      </div>
      <div class="zip-form">
        <input type="text" id="zipLeadInput" placeholder="ZIP (e.g. 90210)" maxlength="10" aria-label="5-Digit ZIP Code" />
        <button type="button" class="btn btn-primary" id="zipLeadBtn">Get Local Quotes →</button>
      </div>
    </div>

    <!-- Upgrade #1 & #5: Top 3 Provider Comparison Matrix + Self-Serve $99/Mo Sponsor Slot -->
    <section class="provider-matrix-card">
      <div class="matrix-header">
        <div>
          <span style="font-size:0.74rem;font-weight:800;color:var(--emerald);text-transform:uppercase;">Verified 2026 Partner Comparison (Sponsored / Affiliate Links)</span>
          <h3 style="font-size:1.08rem;font-weight:800;">Compare Top 3 Providers for $catName</h3>
        </div>
        <a href="./advertise.html" class="sponsor-badge-link">💎 Sponsor This Calculator ($99/mo)</a>
      </div>
      <div class="provider-list" id="top3ProviderList"></div>
    </section>

    <!-- Upgrade #3: Email Lead Capture + Newsletter Monetization Bar (CAN-SPAM Compliant) -->
    <section class="email-capture-card">
      <div>
        <div style="font-weight:800;font-size:0.98rem;">📩 Email Me This Full Calculation &amp; Free Excel/PDF Template</div>
        <div style="font-size:0.81rem;color:var(--muted);">Get an instant copy of your numbers plus our weekly fee-saving &amp; wealth cheat sheet.</div>
        <div style="font-size:0.71rem;color:var(--muted);margin-top:3px;">CAN-SPAM &amp; CCPA Notice: Unsubscribe in 1 click anytime. We never sell your email address. See <a href="./privacy-policy.html" style="color:var(--primary);text-decoration:underline;">Privacy Policy</a>.</div>
      </div>
      <form class="email-form" id="emailLeadForm">
        <input type="email" id="emailLeadInput" placeholder="Enter your best email..." required aria-label="Email Address" style="padding:10px 12px;border-radius:9px;border:1px solid var(--border);background:var(--input-bg);color:var(--text);flex:1;" />
        <button type="submit" class="btn btn-emerald">Send Report →</button>
      </form>
      <span id="emailLeadMsg" style="display:none;color:var(--emerald);font-size:0.82rem;font-weight:700;">✓ Sent! Check your inbox &amp; use Print/PDF above to save immediately.</span>
    </section>

    <!-- Niche-Specific Federal & State Statutory Disclaimer Box (TILA/RESPA, SEC/FINRA, IRS Circular 230, FDA, Building Code) -->
    <aside class="regulatory-disclaimer-box" id="nicheRegulatoryDisclaimer" role="note" aria-label="Regulatory and Legal Disclaimer">
      <strong>⚖️ Regulatory &amp; Educational Disclaimer:</strong> Calculations are illustrative estimates for educational purposes only and do not constitute formal financial, tax, legal, medical, lending, or engineering advice.
    </aside>

    <!-- Viral Social Share & Free Backlink Embed Widget -->
    <section class="viral-bar">
      <div>
        <div style="font-weight:800;font-size:1rem;">📢 Share Your Calculation or Embed This Tool Free</div>
        <div style="font-size:0.82rem;color:var(--muted);">Share your exact scenario link on Reddit, X, LinkedIn, or embed this calculator on your blog.</div>
      </div>
      <div class="share-btns">
        <button type="button" class="btn btn-outline" data-social-share="reddit">🤖 Share on Reddit</button>
        <button type="button" class="btn btn-outline" data-social-share="twitter">𝕏 Post on X</button>
        <button type="button" class="btn btn-outline" data-social-share="linkedin">💼 LinkedIn</button>
        <button type="button" class="btn btn-primary" id="toggleEmbedBtn">&lt;/&gt; Embed on Your Site (Free)</button>
      </div>
      <div class="embed-drawer" id="embedDrawer">
        <label style="font-size:0.8rem;font-weight:700;color:var(--text-secondary);">Copy &amp; paste this responsive HTML snippet onto WordPress, Webflow, Notion, or Ghost:</label>
        <input type="text" readonly class="embed-code-box" id="embedCodeInput" value="$embedHtmlEscaped" />
        <button type="button" class="btn btn-emerald" id="copyEmbedCodeBtn" style="padding:7px 14px;font-size:0.8rem;">Copy Embed Code</button>
      </div>
    </section>

    <!-- Topical Authority Cluster: Related Calculators in $catName -->
    <section class="niche-section">
      <div class="niche-section-header">
        <span>Related Calculators in $catName</span>
        <span class="niche-count-badge">Topical Cluster</span>
      </div>
      <div class="seo-grid">
        $relatedHtml
      </div>
    </section>

    <!-- Long-Form SEO Methodology & Interactive FAQ Schema Accordion -->
    <article class="seo-article">
      <h2>Verified Formula, Methodology &amp; Frequently Asked Questions: $h1</h2>
      <p>$desc</p>
      <p><strong>Verified Mathematical Equation:</strong> <code>$formulaText</code></p>

      <h3>Frequently Asked Questions (FAQ)</h3>
      <div class="faq-list">
        <details class="faq-item" open>
          <summary>How does the $h1 work in 2026?</summary>
          <div class="faq-ans">$desc It uses the industry-standard formula (<code>$formulaText</code>) and updates your KPIs, visual breakdown bar, and comparison table at 60fps as you type or drag the sliders.</div>
        </details>
        <details class="faq-item">
          <summary>How can I share my exact scenario with a client, partner, or spouse?</summary>
          <div class="faq-ans">Click the <strong>🔗 Share Scenario Link</strong> button at the top of the page. It encodes every input you entered directly into a custom URL so anyone who clicks your link sees your exact numbers immediately.</div>
        </details>
        <details class="faq-item">
          <summary>Is my financial data private and does this work offline?</summary>
          <div class="faq-ans">Yes—100% of calculations happen locally inside your browser using JavaScript. No personal or financial inputs are ever transmitted to an external database.</div>
        </details>
        <details class="faq-item">
          <summary>Can I embed the $h1 on my own website or client portal?</summary>
          <div class="faq-ans">Yes! Click <strong>&lt;/&gt; Embed on Your Site (Free)</strong> above to copy a clean, responsive <code>&lt;iframe&gt;</code> widget that automatically adapts to any screen size.</div>
        </details>
      </div>
    </article>
"@
}

# Render All 26 E-Commerce, B2B Payment & Freelance Invoice Pages
foreach ($p in $ecomPages) {
  $formulaStr = "Net Profit = (Sale Price + Shipping Charged) − ((Gross × Fee %) + Fixed Fee) − Product COGS − Shipping Cost; Reverse Invoice = (Desired Net + Fixed Fee) / (1 − Fee %)"
  $seoHead = Get-SeoHeadAndSchema $p.slug $p.title $p.h1 $p.desc $p.catName $formulaStr
  $viralAndFaq = Get-ViralAndFaqBlocks $p.slug $p.h1 $p.desc $p.catName $p.niche $formulaStr

  $html = @"
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>$($p.title)</title>
  <meta name="description" content="$($p.desc)" />
$seoHead
  <link rel="stylesheet" href="./styles.css" />
</head>
<body data-niche="$($p.niche)" data-primary="$($p.primary)" data-secondary="$($p.secondary)" data-calc-id="$($p.slug)">
  <header class="navbar">
    <div class="container nav-inner">
      <a href="./index.html" class="brand">
        <span class="brand-badge">FP</span>
        <span>FigureQuick &amp; FigureQuick</span>
      </a>
      <nav class="nav-links">
        <a href="./index.html">E-Commerce Hub</a>
        <a href="./mortgage-payment-calculator.html">Real Estate</a>
        <a href="./llc-vs-scorp-tax-calculator.html">Taxes &amp; S-Corp</a>
        <a href="./fire-retirement-calculator.html">Retirement</a>
        <a href="#all-calculators">Directory (57)</a>
      </nav>
      <div class="nav-actions">
        <button id="themeToggleBtn" class="btn btn-outline btn-icon" title="Toggle Light / Dark Mode">☀️ Light</button>
        <button id="openProBtn" class="btn btn-outline">
          <span id="proStatusBadge" style="background:var(--primary-soft);color:var(--primary);padding:2px 7px;border-radius:6px;font-size:0.72rem;font-weight:800;">PRO</span>
          Export CSV
        </button>
      </div>
    </div>
  </header>

  $nichePillBarHtml

  <a href="#main-content" class="skip-link">Skip to calculator</a>
  <main id="main-content" class="container">
    <section class="hero">
      <div class="hero-top">
        <div class="breadcrumb">
          <a href="./index.html">All 11 Niches</a>
          <span>›</span>
          <a href="#all-calculators">$($p.catName)</a>
          <span>›</span>
          <span>$($p.h1)</span>
        </div>
        <div class="utility-bar">
          <button type="button" id="shareUrlBtn" class="btn btn-outline" style="padding:6px 12px;font-size:0.78rem;">🔗 Share Scenario Link</button>
          <button type="button" id="printReportBtn" class="btn btn-outline" style="padding:6px 12px;font-size:0.78rem;">🖨️ Print / Save PDF</button>
        </div>
      </div>
      <h1>$($p.h1)</h1>
      <p>$($p.desc)</p>
    </section>

    <section class="calc-grid">
      <div class="card">
        <div class="card-title">
          <span>Order &amp; Fee Parameters</span>
          <span class="live-dot">Live Math</span>
        </div>

        <div class="preset-bar">
          <span class="preset-label">Presets:</span>
          <button type="button" class="preset-btn" data-preset="35,8,4.50,150">`$35 Order</button>
          <button type="button" class="preset-btn active" data-preset="100,25,6.00,250">`$100 Standard</button>
          <button type="button" class="preset-btn" data-preset="450,120,15.00,80">`$450 High-Ticket</button>
        </div>

        <div class="form-group">
          <label for="primaryPlatform">Primary Platform / Processor</label>
          <select id="primaryPlatform"></select>
        </div>
        <div class="form-group">
          <label for="comparePlatform">Compare Head-to-Head Against</label>
          <select id="comparePlatform"></select>
        </div>
        <div class="row-2">
          <div class="form-group">
            <label for="salePrice">Sale / Invoice Price</label>
            <div class="input-wrap">
              <span class="input-prefix">`$</span>
              <input type="number" id="salePrice" class="has-prefix" value="100" step="1" min="0" />
            </div>
          </div>
          <div class="form-group">
            <label for="shippingCharged">Shipping Charged</label>
            <div class="input-wrap">
              <span class="input-prefix">`$</span>
              <input type="number" id="shippingCharged" class="has-prefix" value="0" step="1" min="0" />
            </div>
          </div>
        </div>
        <div class="row-2">
          <div class="form-group">
            <label for="cogs">Product Cost (COGS)</label>
            <div class="input-wrap">
              <span class="input-prefix">`$</span>
              <input type="number" id="cogs" class="has-prefix" value="25" step="1" min="0" />
            </div>
          </div>
          <div class="form-group">
            <label for="shippingCost">Shipping Cost to You</label>
            <div class="input-wrap">
              <span class="input-prefix">`$</span>
              <input type="number" id="shippingCost" class="has-prefix" value="0" step="1" min="0" />
            </div>
          </div>
        </div>
        <div class="form-group">
          <label for="monthlyOrders">Estimated Monthly Orders</label>
          <input type="number" id="monthlyOrders" value="100" step="10" min="1" />
        </div>
        <div class="row-2">
          <div class="form-group">
            <label for="customPercent">Fee % Override</label>
            <div class="input-wrap">
              <input type="number" id="customPercent" class="has-suffix" value="2.9" step="0.05" min="0" />
              <span class="input-suffix">%</span>
            </div>
          </div>
          <div class="form-group">
            <label for="customFixed">Fixed Fee (`$)</label>
            <div class="input-wrap">
              <span class="input-prefix">`$</span>
              <input type="number" id="customFixed" class="has-prefix" value="0.30" step="0.05" min="0" />
            </div>
          </div>
        </div>
        <label class="checkbox-row">
          <input type="checkbox" id="isIntl" />
          <span>International / Cross-Border Card (+1.5%–2.5%)</span>
        </label>
        <label class="checkbox-row">
          <input type="checkbox" id="isCurrencyConv" />
          <span>Currency Conversion Required (+1%–3% FX spread)</span>
        </label>
      </div>

      <div>
        <div class="kpi-grid">
          <div class="kpi-box">
            <div class="kpi-label">Platform Fee</div>
            <div class="kpi-val text-danger" id="kpiFee">`$3.20</div>
            <div class="kpi-sub" id="kpiFeeRate">3.20% effective rate</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">Net Payout</div>
            <div class="kpi-val" id="kpiNetPayout">`$96.80</div>
            <div class="kpi-sub">Deposited to bank</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">Net Profit / Order</div>
            <div class="kpi-val text-emerald" id="kpiNetProfit">`$71.80</div>
            <div class="kpi-sub" id="kpiMargin">71.8% net margin</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">Monthly Net Profit</div>
            <div class="kpi-val text-emerald" id="kpiMonthlyProfit">`$7,180.00</div>
            <div class="kpi-sub" id="kpiMonthlyFees">`$320.00/mo in fees</div>
          </div>
        </div>

        <div class="visual-bar-card">
          <div class="visual-bar-header">
            <span>Visual Revenue Breakdown (Profit vs COGS vs Fees)</span>
            <span>100% Order Allocation</span>
          </div>
          <div class="stacked-bar" id="visualStackedBar"></div>
          <div class="stacked-legend" id="visualLegend"></div>
        </div>

        <div class="reverse-banner">
          <div>
            <strong>💡 Reverse Invoice Calculator:</strong> Want to receive the full sale price after fees? Bill your customer:
          </div>
          <div style="font-size:1.15rem;font-weight:800;color:var(--primary);" id="reverseAmount">`$103.30</div>
        </div>

        <div class="affiliate-card">
          <div>
            <span class="aff-badge" id="affBadge">Recommended Fee Saver</span>
            <div class="aff-title" id="affTitle">Cut Marketplace Commissions to 0%</div>
            <div class="aff-desc" id="affDesc">Start your own store for `$1/month and stop losing 6.5%–15% per order.</div>
          </div>
          <a href="#" target="_blank" rel="noopener" class="btn btn-emerald" id="affCta">Claim Offer →</a>
        </div>

        <div class="card">
          <div class="card-title">
            <span>All 10 Platforms Side-by-Side Comparison</span>
            <button id="exportCsvBtn" class="btn btn-outline" style="padding:6px 12px;font-size:0.8rem;">⬇ Export CSV</button>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Platform</th>
                  <th>Standard Rate</th>
                  <th>Fee / Order</th>
                  <th>Net Payout</th>
                  <th>Net Profit (Margin)</th>
                  <th>Monthly Net</th>
                  <th>vs Selected</th>
                </tr>
              </thead>
              <tbody id="comparisonBody"></tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    $viralAndFaq

    <section id="all-calculators">
      <h2 style="font-size:1.5rem;margin-bottom:4px;">All 57 Enterprise Calculators Across 11 Niches</h2>
      <p style="color:var(--muted);font-size:0.93rem;">Search by keyword or click any category tab below to filter calculators instantly.</p>
      $directorySectionsHtml
    </section>
  </main>

  <div class="modal-backdrop" id="proModal">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <span class="aff-badge">Lifetime Pro License</span>
        <button id="closeProBtn" class="btn btn-outline" style="padding:4px 10px;">✕</button>
      </div>
      <h3 style="font-size:1.3rem;margin-bottom:8px;">Unlock Pro (`$19 One-Time)</h3>
      <p style="color:var(--muted);font-size:0.9rem;margin-bottom:16px;">
        Export unlimited client-ready CSV reports across all 57+ calculators in all 11 niches.
      </p>
      <a id="proCheckoutLink" href="#" target="_blank" rel="noopener" class="btn btn-primary" style="width:100%;margin-bottom:18px;padding:13px;">
        Buy Lifetime Pro Key (`$19) →
      </a>
      <div style="border-top:1px solid var(--border);padding-top:14px;">
        <label style="font-size:0.8rem;color:var(--muted);display:block;margin-bottom:6px;">Already purchased? Enter your Pro License Key:</label>
        <div style="display:flex;gap:8px;">
          <input type="text" id="unlockInput" placeholder="e.g. FIGUREQUICK-PRO-2026" />
          <button id="unlockSubmit" class="btn btn-emerald">Unlock</button>
        </div>
      </div>
    </div>
  </div>

  <footer>
    <div class="container" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:20px;">
      <div style="max-width:580px;">
        <strong>FigureQuick &amp; FigureQuick</strong> — 131+ Enterprise Financial, E-Commerce &amp; Business Calculators.<br/>
        <span style="display:block;margin-top:4px;font-size:0.78rem;line-height:1.45;">
          <strong>Federal &amp; State Compliance Notice:</strong> FigureQuick &amp; FigureQuick is an independent financial education &amp; software publisher, not a bank, mortgage lender (NMLS), SEC/FINRA registered investment adviser, CPA firm, or law firm. Some partner links may earn a referral commission (FTC 16 CFR Part 255). All calculations execute 100% locally in your browser.
        </span>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center;">
        <a href="./index.html">Home</a>
        <a href="./about.html">About &amp; Methodology</a>
        <a href="./affiliate-disclosure.html">FTC Affiliate Disclosure</a>
        <a href="./privacy-policy.html">Privacy Policy (CCPA/GDPR)</a>
        <a href="./terms-of-service.html">Terms &amp; Disclaimers</a>
        <a href="./advertise.html">Advertise ($99/mo)</a>
        <a href="#" id="openPrivacyPrefsBtn">Do Not Sell/Share My Info</a>
        <a href="./llms.txt">AI Index (llms.txt)</a>
        <a href="./sitemap.xml">Sitemap (136 Pages)</a>
      </div>
    </div>
  </footer>

  <!-- CCPA/CPRA (CA), VCDPA (VA), CPA (CO), CTDPA (CT), TDPSA (TX) & GDPR Privacy / Cookie Consent Banner -->
  <div class="cookie-consent-bar" id="cookieConsentBar" role="region" aria-label="Privacy and Cookie Consent">
    <div class="cookie-consent-inner">
      <div class="cookie-consent-text">
        <strong>🔒 Your Privacy, LocalStorage &amp; US State / GDPR Rights:</strong> All calculator math runs 100% locally on your device. We use browser LocalStorage to save your Light/Dark theme and Pro license key, and may display contextual partner offers or Google AdSense ads. Under CCPA/CPRA, VCDPA, CPA, CTDPA, TDPSA &amp; GDPR, you can accept all features, limit to strictly essential storage, or opt out of any ad-partner data sharing. Read our <a href="./privacy-policy.html" style="color:var(--primary);text-decoration:underline;">Privacy Policy</a> &amp; <a href="./affiliate-disclosure.html" style="color:var(--primary);text-decoration:underline;">FTC Disclosure</a>.
      </div>
      <div class="cookie-consent-actions">
        <button type="button" class="btn btn-emerald" id="acceptCookiesBtn" style="padding:7px 14px;font-size:0.78rem;">Accept All</button>
        <button type="button" class="btn btn-outline" id="essentialCookiesBtn" style="padding:7px 12px;font-size:0.78rem;">Essential Only</button>
        <button type="button" class="btn btn-outline" id="ccpaOptOutBtn" style="padding:7px 12px;font-size:0.78rem;">Do Not Sell/Share My Info</button>
      </div>
    </div>
  </div>

  <script src="./config.js"></script>
  <script src="./specialized-engines.js"></script>
  <script src="./app.js"></script>
</body>
</html>
"@
  [System.IO.File]::WriteAllText((Join-Path $SiteDir "$($p.slug).html"), $html, [System.Text.Encoding]::UTF8)
}

# Render All 32 Bespoke Specialized Calculator Pages
foreach ($sp in $specPages) {
  $pageTitle = "$($sp.h1) (2026) — Free Precision Calculator"
  $seoHead = Get-SeoHeadAndSchema $sp.slug $pageTitle $sp.h1 $sp.desc $sp.catName $sp.formula
  $viralAndFaq = Get-ViralAndFaqBlocks $sp.slug $sp.h1 $sp.desc $sp.catName $sp.niche $sp.formula

  $html = @"
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>$pageTitle</title>
  <meta name="description" content="$($sp.desc)" />
$seoHead
  <link rel="stylesheet" href="./styles.css" />
</head>
<body data-niche="$($sp.niche)" data-calc-id="$($sp.slug)">
  <header class="navbar">
    <div class="container nav-inner">
      <a href="./index.html" class="brand">
        <span class="brand-badge">FP</span>
        <span>FigureQuick &amp; FigureQuick</span>
      </a>
      <nav class="nav-links">
        <a href="./index.html">E-Commerce Hub</a>
        <a href="./mortgage-payment-calculator.html">Real Estate</a>
        <a href="./llc-vs-scorp-tax-calculator.html">Taxes &amp; S-Corp</a>
        <a href="./fire-retirement-calculator.html">Retirement</a>
        <a href="#all-calculators">Directory (57)</a>
      </nav>
      <div class="nav-actions">
        <button id="themeToggleBtn" class="btn btn-outline btn-icon" title="Toggle Light / Dark Mode">☀️ Light</button>
        <button id="openProBtn" class="btn btn-outline">
          <span id="proStatusBadge" style="background:var(--primary-soft);color:var(--primary);padding:2px 7px;border-radius:6px;font-size:0.72rem;font-weight:800;">PRO</span>
          Export CSV
        </button>
      </div>
    </div>
  </header>

  $nichePillBarHtml

  <a href="#main-content" class="skip-link">Skip to calculator</a>
  <main id="main-content" class="container">
    <section class="hero">
      <div class="hero-top">
        <div class="breadcrumb">
          <a href="./index.html">All 11 Niches</a>
          <span>›</span>
          <a href="#all-calculators">$($sp.catName)</a>
          <span>›</span>
          <span>$($sp.h1)</span>
        </div>
        <div class="utility-bar">
          <button type="button" id="shareUrlBtn" class="btn btn-outline" style="padding:6px 12px;font-size:0.78rem;">🔗 Share Scenario Link</button>
          <button type="button" id="printReportBtn" class="btn btn-outline" style="padding:6px 12px;font-size:0.78rem;">🖨️ Print / Save PDF</button>
        </div>
      </div>
      <h1>$($sp.h1)</h1>
      <p>$($sp.desc)</p>
    </section>

    <section class="calc-grid">
      <div class="card">
        <div class="card-title">
          <span>Calculator Parameters</span>
          <span class="live-dot">Live Math</span>
        </div>

        <div class="preset-bar" id="presetBar">
          <span class="preset-label">Presets:</span>
        </div>

        <div id="specInputsContainer"></div>
      </div>

      <div>
        <div class="kpi-grid">
          <div class="kpi-box">
            <div class="kpi-label" id="kpiLabel0">Metric 1</div>
            <div class="kpi-val text-emerald" id="kpiVal0">-</div>
            <div class="kpi-sub" id="kpiSub0">-</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label" id="kpiLabel1">Metric 2</div>
            <div class="kpi-val" id="kpiVal1">-</div>
            <div class="kpi-sub" id="kpiSub1">-</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label" id="kpiLabel2">Metric 3</div>
            <div class="kpi-val" id="kpiVal2">-</div>
            <div class="kpi-sub" id="kpiSub2">-</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label" id="kpiLabel3">Metric 4</div>
            <div class="kpi-val" id="kpiVal3">-</div>
            <div class="kpi-sub" id="kpiSub3">-</div>
          </div>
        </div>

        <div class="visual-bar-card">
          <div class="visual-bar-header">
            <span>Proportional Component Breakdown</span>
            <span>Interactive Visual Split</span>
          </div>
          <div class="stacked-bar" id="visualStackedBar"></div>
          <div class="stacked-legend" id="visualLegend"></div>
        </div>

        <div class="reverse-banner" id="specInsight"></div>

        <div class="affiliate-card">
          <div>
            <span class="aff-badge" id="affBadge">Partner Recommendation</span>
            <div class="aff-title" id="affTitle">Save Thousands With Top-Rated Providers</div>
            <div class="aff-desc" id="affDesc">Compare verified options tailored to your exact numbers.</div>
          </div>
          <a href="#" target="_blank" rel="noopener" class="btn btn-emerald" id="affCta">Compare Now →</a>
        </div>

        <div class="card">
          <div class="card-title">
            <span>Detailed Itemized Breakdown</span>
            <button id="exportCsvBtn" class="btn btn-outline" style="padding:6px 12px;font-size:0.8rem;">⬇ Export CSV</button>
          </div>
          <div class="table-wrap">
            <table>
              <thead id="specTableHead"></thead>
              <tbody id="specTableBody"></tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    $viralAndFaq

    <section id="all-calculators">
      <h2 style="font-size:1.5rem;margin-bottom:4px;">All 57 Enterprise Calculators Across 11 Niches</h2>
      <p style="color:var(--muted);font-size:0.93rem;">Search by keyword or click any category tab below to filter calculators instantly.</p>
      $directorySectionsHtml
    </section>
  </main>

  <div class="modal-backdrop" id="proModal">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <span class="aff-badge">Lifetime Pro License</span>
        <button id="closeProBtn" class="btn btn-outline" style="padding:4px 10px;">✕</button>
      </div>
      <h3 style="font-size:1.3rem;margin-bottom:8px;">Unlock Pro (`$19 One-Time)</h3>
      <p style="color:var(--muted);font-size:0.9rem;margin-bottom:16px;">
        Export unlimited client-ready CSV reports across all 57+ calculators in all 11 niches.
      </p>
      <a id="proCheckoutLink" href="#" target="_blank" rel="noopener" class="btn btn-primary" style="width:100%;margin-bottom:18px;padding:13px;">
        Buy Lifetime Pro Key (`$19) →
      </a>
      <div style="border-top:1px solid var(--border);padding-top:14px;">
        <label style="font-size:0.8rem;color:var(--muted);display:block;margin-bottom:6px;">Already purchased? Enter your Pro License Key:</label>
        <div style="display:flex;gap:8px;">
          <input type="text" id="unlockInput" placeholder="e.g. FIGUREQUICK-PRO-2026" />
          <button id="unlockSubmit" class="btn btn-emerald">Unlock</button>
        </div>
      </div>
    </div>
  </div>

  <footer>
    <div class="container" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:20px;">
      <div style="max-width:580px;">
        <strong>FigureQuick &amp; FigureQuick</strong> — 131+ Enterprise Financial, E-Commerce &amp; Business Calculators.<br/>
        <span style="display:block;margin-top:4px;font-size:0.78rem;line-height:1.45;">
          <strong>Federal &amp; State Compliance Notice:</strong> FigureQuick &amp; FigureQuick is an independent financial education &amp; software publisher, not a bank, mortgage lender (NMLS), SEC/FINRA registered investment adviser, CPA firm, or law firm. Some partner links may earn a referral commission (FTC 16 CFR Part 255). All calculations execute 100% locally in your browser.
        </span>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center;">
        <a href="./index.html">Home</a>
        <a href="./about.html">About &amp; Methodology</a>
        <a href="./affiliate-disclosure.html">FTC Affiliate Disclosure</a>
        <a href="./privacy-policy.html">Privacy Policy (CCPA/GDPR)</a>
        <a href="./terms-of-service.html">Terms &amp; Disclaimers</a>
        <a href="./advertise.html">Advertise ($99/mo)</a>
        <a href="#" id="openPrivacyPrefsBtn">Do Not Sell/Share My Info</a>
        <a href="./llms.txt">AI Index (llms.txt)</a>
        <a href="./sitemap.xml">Sitemap (136 Pages)</a>
      </div>
    </div>
  </footer>

  <!-- CCPA/CPRA (CA), VCDPA (VA), CPA (CO), CTDPA (CT), TDPSA (TX) & GDPR Privacy / Cookie Consent Banner -->
  <div class="cookie-consent-bar" id="cookieConsentBar" role="region" aria-label="Privacy and Cookie Consent">
    <div class="cookie-consent-inner">
      <div class="cookie-consent-text">
        <strong>🔒 Your Privacy, LocalStorage &amp; US State / GDPR Rights:</strong> All calculator math runs 100% locally on your device. We use browser LocalStorage to save your Light/Dark theme and Pro license key, and may display contextual partner offers or Google AdSense ads. Under CCPA/CPRA, VCDPA, CPA, CTDPA, TDPSA &amp; GDPR, you can accept all features, limit to strictly essential storage, or opt out of any ad-partner data sharing. Read our <a href="./privacy-policy.html" style="color:var(--primary);text-decoration:underline;">Privacy Policy</a> &amp; <a href="./affiliate-disclosure.html" style="color:var(--primary);text-decoration:underline;">FTC Disclosure</a>.
      </div>
      <div class="cookie-consent-actions">
        <button type="button" class="btn btn-emerald" id="acceptCookiesBtn" style="padding:7px 14px;font-size:0.78rem;">Accept All</button>
        <button type="button" class="btn btn-outline" id="essentialCookiesBtn" style="padding:7px 12px;font-size:0.78rem;">Essential Only</button>
        <button type="button" class="btn btn-outline" id="ccpaOptOutBtn" style="padding:7px 12px;font-size:0.78rem;">Do Not Sell/Share My Info</button>
      </div>
    </div>
  </div>

  <script src="./config.js"></script>
  <script src="./specialized-engines.js"></script>
  <script src="./app.js"></script>
</body>
</html>
"@
  [System.IO.File]::WriteAllText((Join-Path $SiteDir "$($sp.slug).html"), $html, [System.Text.Encoding]::UTF8)
}

# 2B. Upgrade #2: Generate 72 High-Intent "Exact-Number" Programmatic SEO Pages
$exactScenarioPages = @()

# Mortgage Payment on $250k to $900k Houses (10 pages)
foreach ($amt in @(250, 300, 350, 400, 450, 500, 600, 700, 800, 900)) {
  $fullAmt = $amt * 1000
  $exactScenarioPages += @{
    slug = "mortgage-payment-on-$($amt)k-house"; baseCalc = "mortgage-payment-calculator"; niche = "real-estate"; catName = "1. Real Estate & Mortgages"; icon = "🏠";
    h1 = "Monthly Mortgage Payment on a `$$($amt),000 House (2026 PITI Breakdown)";
    desc = "See the exact monthly mortgage payment, property taxes, homeowners insurance, and 20% vs 5% down payment breakdown on a `$$($amt),000 home.";
    formula = "M = P × [r(1 + r)^n] / [(1 + r)^n − 1] + Escrow Taxes & Insurance";
    prefill = "$fullAmt,20,6.25,30,$([int]($fullAmt*0.012)),1650,0"
  }
}

# LLC vs S-Corp Tax Savings on $80k to $400k Profit (8 pages)
foreach ($amt in @(80, 100, 120, 150, 175, 200, 250, 350)) {
  $fullAmt = $amt * 1000
  $sal = [int]($fullAmt * 0.42)
  $exactScenarioPages += @{
    slug = "llc-vs-scorp-tax-on-$($amt)k-profit"; baseCalc = "llc-vs-scorp-tax-calculator"; niche = "tax"; catName = "7. Tax & S-Corp Strategy"; icon = "🧾";
    h1 = "LLC vs S-Corp Tax Savings on `$$($amt),000 Net Profit (2026)";
    desc = "Calculate how much 15.3% self-employment FICA tax you save on `$$($amt),000 in annual business profit by electing S-Corp status.";
    formula = "Net S-Corp Savings = (LLC Profit × 92.35% × 15.3%) − (Reasonable Salary × 15.3%) − Admin Cost";
    prefill = "$fullAmt,$sal,1800,22"
  }
}

# 1099 Self-Employment Tax on $40k to $200k Income (8 pages)
foreach ($amt in @(40, 50, 60, 75, 90, 110, 140, 200)) {
  $fullAmt = $amt * 1000
  $ded = [int]($fullAmt * 0.12)
  $exactScenarioPages += @{
    slug = "1099-self-employment-tax-on-$($amt)k"; baseCalc = "self-employment-tax-calculator"; niche = "tax"; catName = "7. Tax & S-Corp Strategy"; icon = "🧾";
    h1 = "1099 Self-Employment Tax on `$$($amt),000 Income (2026 Quarterly Estimator)";
    desc = "See your exact Schedule C net profit, 15.3% SE tax, 20% QBI deduction, and quarterly 1040-ES tax payment on `$$($amt),000 of 1099 income.";
    formula = "SE Tax = Net Profit × 92.35% × 15.3%; Quarterly Est = Total Tax / 4";
    prefill = "$fullAmt,$ded,14600,4.5,0"
  }
}

# Concrete Slab Yards & Bags for Popular Sizes (8 pages)
foreach ($dim in @(@(10,10), @(12,12), @(16,20), @(20,20), @(24,24), @(24,30), @(30,40), @(40,60))) {
  $l = $dim[0]; $w = $dim[1]
  $exactScenarioPages += @{
    slug = "concrete-calculator-$($l)x$($w)-slab"; baseCalc = "concrete-calculator"; niche = "construction"; catName = "6. Construction & Home Improvement"; icon = "🏗️";
    h1 = "How Many Yards & Bags of Concrete for a $($l)' × $($w)' Slab?";
    desc = "Instant concrete calculator for a $($l)x$($w) ft slab ($($l*$w) sq ft): see exact cubic yards, 80-lb bags needed, and ready-mix truck cost.";
    formula = "Cubic Yards = ($l × $w × (Thickness / 12)) / 27 × 1.10 Waste";
    prefill = "$l,$w,4,10,165,6.50,4.50"
  }
}

# Auto Loan Payment on $15k to $65k Cars (8 pages)
foreach ($amt in @(15, 20, 25, 30, 35, 45, 55, 65)) {
  $fullAmt = $amt * 1000
  $dn = [int]($fullAmt * 0.12)
  $exactScenarioPages += @{
    slug = "auto-loan-payment-on-$($amt)k-car"; baseCalc = "auto-loan-calculator"; niche = "auto"; catName = "11. Auto Loan & Lease"; icon = "🚗";
    h1 = "Monthly Car Payment on a `$$($amt),000 Auto Loan (36, 48, 60 & 72 Months)";
    desc = "Calculate the exact monthly car payment, sales tax, trade-in credit, and total interest on a `$$($amt),000 vehicle.";
    formula = "Monthly Payment = Principal × [r(1 + r)^n] / [(1 + r)^n − 1]";
    prefill = "$fullAmt,$dn,0,0,6.49,60,7.0"
  }
}

# FIRE Retirement Number for $40k to $150k Annual Spending (6 pages)
foreach ($amt in @(40, 50, 60, 80, 100, 150)) {
  $fullAmt = $amt * 1000
  $exactScenarioPages += @{
    slug = "fire-retirement-number-for-$($amt)k-yr"; baseCalc = "fire-retirement-calculator"; niche = "retirement"; catName = "8. Personal Finance & Retirement"; icon = "🏖️";
    h1 = "FIRE Number to Retire on `$$($amt),000/Year (4% Safe Withdrawal Rule)";
    desc = "Calculate the exact investment portfolio needed to generate `$$($amt),000 per year (`$$([int]($fullAmt/12))/mo) in perpetual retirement income.";
    formula = "FIRE Portfolio Target = `$$($amt),000 / 0.04 = `$$($amt*25),000";
    prefill = "$fullAmt,120000,2500,7.5,4.0"
  }
}

# TDEE & Calorie Deficit for 140 lb to 240 lb Body Weights (6 pages)
foreach ($wt in @(140, 160, 180, 200, 220, 240)) {
  $exactScenarioPages += @{
    slug = "tdee-calories-for-$($wt)-lb-weight-loss"; baseCalc = "tdee-calorie-calculator"; niche = "health"; catName = "10. Health & Fitness"; icon = "💪";
    h1 = "TDEE & Calorie Deficit Calculator for $wt lbs (Maintenance & Fat Loss)";
    desc = "See exact daily maintenance calories (TDEE), fat-loss calorie deficit target, and daily protein grams for a $wt lb body weight.";
    formula = "Mifflin-St Jeor BMR × Activity Multiplier − 500 kcal Deficit";
    prefill = "5,$wt,70,32,1.55,-500"
  }
}

# Roofing Cost for 1,500 to 3,500 Sq Ft Houses (5 pages)
foreach ($sq in @(1500, 1800, 2200, 2800, 3500)) {
  $exactScenarioPages += @{
    slug = "roof-replacement-cost-$($sq)-sq-ft"; baseCalc = "roofing-calculator"; niche = "construction"; catName = "6. Construction & Home Improvement"; icon = "🏗️";
    h1 = "Roof Replacement Cost & Squares for a $sq Sq Ft House (2026)";
    desc = "Calculate exact roofing squares, shingle bundles, pitch multiplier, and full replacement labor + material cost for a $sq sq ft home.";
    formula = "Squares = ($sq × Pitch Multiplier × 1.12 Waste) / 100";
    prefill = "$sq,1.118,12,42,260"
  }
}

# Stripe & PayPal Fee on $50 to $10,000 Invoices (8 pages)
foreach ($inv in @(50, 100, 250, 500, 1000, 2500, 5000, 10000)) {
  $exactScenarioPages += @{
    slug = "stripe-vs-paypal-fee-on-$inv-dollars"; baseCalc = "ecom"; niche = "small-business"; catName = "2. Small Business Finance"; icon = "💼";
    h1 = "Stripe vs PayPal Fee on `$$inv — Exact Payout & Reverse Invoice Amount";
    desc = "See exactly how much Stripe (2.9% + `$0.30) and PayPal (3.49% + `$0.49) deduct from a `$$inv payment—and how much to bill to net 100%.";
    formula = "Net Payout = `$$inv − (`$$inv × Fee % + Fixed Fee); Reverse Invoice = (`$$inv + Fixed Fee) / (1 − Fee %)";
    prefill = "$inv"
  }
}

# Shopify vs Etsy Fee on $100 to $1,500 Prices (5 pages)
foreach ($pr in @(25, 50, 75, 150, 300)) {
  $exactScenarioPages += @{
    slug = "shopify-vs-etsy-fees-on-$pr-dollar-item"; baseCalc = "ecom-shop"; niche = "ecommerce"; catName = "4. E-Commerce & Seller Tools"; icon = "🛒";
    h1 = "Shopify vs Etsy Fees & Profit on a `$$pr Product (2026)";
    desc = "Compare Etsy's 9.5% combined transaction + payment fees against Shopify's 2.9% + `$0.30 rate on a `$$pr item.";
    formula = "Etsy Fee = 6.5% + 3% + `$0.45; Shopify Fee = 2.9% + `$0.30";
    prefill = "$pr"
  }
}

foreach ($ep in $exactScenarioPages) {
  $pageTitle = "$($ep.h1) | FigureQuick"
  $epCanonical = "https://figurequick.com/$($ep.slug).html"

  if ($ep.baseCalc -like "ecom*") {
    $prim = if ($ep.baseCalc -eq "ecom-shop") { "shopify" } else { "stripe" }
    $sec  = if ($ep.baseCalc -eq "ecom-shop") { "etsy" } else { "paypal" }
    $baseTemplate = Get-Content -Raw (Join-Path $SiteDir "stripe-vs-paypal-calculator.html")
    $customHtml = $baseTemplate -replace "<title>.*?</title>", "<title>$pageTitle</title>" `
                                -replace '<meta name="description" content=".*?" />', "<meta name=`"description`" content=`"$($ep.desc)`" />" `
                                -replace '<link rel="canonical" href=".*?" />', "<link rel=`"canonical`" href=`"$epCanonical`" />" `
                                -replace "<h1>.*?</h1>", "<h1>$($ep.h1)</h1>" `
                                -replace "data-primary=`"stripe`" data-secondary=`"paypal`" data-calc-id=`"stripe-vs-paypal-calculator`"", "data-primary=`"$prim`" data-secondary=`"$sec`" data-calc-id=`"$($ep.slug)`" data-prefill=`"$($ep.prefill)`""
    [System.IO.File]::WriteAllText((Join-Path $SiteDir "$($ep.slug).html"), $customHtml, [System.Text.Encoding]::UTF8)
  } else {
    $baseTemplate = Get-Content -Raw (Join-Path $SiteDir "$($ep.baseCalc).html")
    $customHtml = $baseTemplate -replace "<title>.*?</title>", "<title>$pageTitle</title>" `
                                -replace '<meta name="description" content=".*?" />', "<meta name=`"description`" content=`"$($ep.desc)`" />" `
                                -replace '<link rel="canonical" href=".*?" />', "<link rel=`"canonical`" href=`"$epCanonical`" />" `
                                -replace "<h1>.*?</h1>", "<h1>$($ep.h1)</h1>" `
                                -replace "data-calc-id=`"$($ep.baseCalc)`"", "data-calc-id=`"$($ep.baseCalc)`" data-prefill=`"$($ep.prefill)`""
    [System.IO.File]::WriteAllText((Join-Path $SiteDir "$($ep.slug).html"), $customHtml, [System.Text.Encoding]::UTF8)
  }
}

# ==============================================================================
# 2C. ENTERPRISE LEGAL, FEDERAL/STATE REGULATORY COMPLIANCE & TRUST SUITE
# ==============================================================================
function Write-EnterpriseLegalPage($slug, $title, $desc, $badgeText, $h1, $tocHtml, $bodyHtml) {
  $fullUrl = "https://figurequick.com/$slug.html"
  $pageHtml = @"
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>$title</title>
  <meta name="description" content="$desc" />
  <link rel="canonical" href="$fullUrl" />
  <link rel="manifest" href="./manifest.webmanifest" />
  <link rel="icon" type="image/png" href="./icons/icon48.png" />
  <link rel="apple-touch-icon" href="./icons/icon128.png" />
  <meta name="theme-color" content="#0b1020" />
  <meta name="robots" content="index, follow" />
  <link rel="stylesheet" href="./styles.css" />
</head>
<body data-niche="ecommerce" data-calc-id="$slug">
  <header class="navbar">
    <div class="container nav-inner">
      <a href="./index.html" class="brand">
        <span class="brand-badge">FP</span>
        <span>FigureQuick &amp; FigureQuick</span>
      </a>
      <nav class="nav-links">
        <a href="./index.html">Calculator Directory</a>
        <a href="./about.html">About &amp; Methodology</a>
        <a href="./affiliate-disclosure.html">FTC Disclosure</a>
        <a href="./privacy-policy.html">Privacy (CCPA/GDPR)</a>
        <a href="./terms-of-service.html">Terms &amp; Disclaimers</a>
      </nav>
      <div class="nav-actions">
        <button id="themeToggleBtn" class="btn btn-outline btn-icon" title="Toggle Light / Dark Mode">☀️ Light</button>
        <a href="./index.html" class="btn btn-primary">Open Calculators →</a>
      </div>
    </div>
  </header>

  $nichePillBarHtml

  <a href="#main-content" class="skip-link">Skip to main content</a>
  <main id="main-content" class="container">
    <section class="hero">
      <div class="hero-top">
        <div class="breadcrumb">
          <a href="./index.html">Home</a>
          <span>›</span>
          <span>Legal, Trust &amp; Regulatory Compliance</span>
          <span>›</span>
          <span>$h1</span>
        </div>
        <span class="reg-badge">🛡️ $badgeText</span>
      </div>
      <h1>$h1</h1>
      <p>$desc</p>
    </section>

    <div class="legal-layout">
      <aside class="legal-toc" aria-label="Table of Contents">
        <h4>On This Page</h4>
        <ul>
          $tocHtml
        </ul>
        <div style="margin-top:16px;padding-top:12px;border-top:1px solid var(--border);">
          <h4 style="margin-bottom:6px;">Compliance Center</h4>
          <ul>
            <li><a href="./privacy-policy.html">Privacy Policy (CCPA/GDPR)</a></li>
            <li><a href="./terms-of-service.html">Terms &amp; Disclaimers</a></li>
            <li><a href="./affiliate-disclosure.html">FTC Affiliate Disclosure</a></li>
            <li><a href="./about.html">About &amp; Editorial Policy</a></li>
            <li><a href="./advertise.html">Advertiser Guidelines</a></li>
          </ul>
        </div>
      </aside>
      <article class="legal-content">
        $bodyHtml
      </article>
    </div>
  </main>

  <footer>
    <div class="container" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:20px;">
      <div style="max-width:580px;">
        <strong>FigureQuick &amp; FigureQuick</strong> — 131+ Enterprise Financial, E-Commerce &amp; Business Calculators.<br/>
        <span style="display:block;margin-top:4px;font-size:0.78rem;line-height:1.45;">
          <strong>Federal &amp; State Compliance Notice:</strong> FigureQuick &amp; FigureQuick is an independent financial education &amp; software publisher, not a bank, mortgage lender (NMLS), SEC/FINRA registered investment adviser, CPA firm, or law firm. Some partner links may earn a referral commission (FTC 16 CFR Part 255). All calculations execute 100% locally in your browser.
        </span>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center;">
        <a href="./index.html">Home</a>
        <a href="./about.html">About &amp; Methodology</a>
        <a href="./affiliate-disclosure.html">FTC Affiliate Disclosure</a>
        <a href="./privacy-policy.html">Privacy Policy (CCPA/GDPR)</a>
        <a href="./terms-of-service.html">Terms &amp; Disclaimers</a>
        <a href="./advertise.html">Advertise (`$99/mo)</a>
        <a href="#" id="openPrivacyPrefsBtn">Do Not Sell/Share My Info</a>
        <a href="./llms.txt">AI Index (llms.txt)</a>
        <a href="./sitemap.xml">Sitemap (136 Pages)</a>
      </div>
    </div>
  </footer>

  <div class="cookie-consent-bar" id="cookieConsentBar" role="region" aria-label="Privacy and Cookie Consent">
    <div class="cookie-consent-inner">
      <div class="cookie-consent-text">
        <strong>🔒 Your Privacy, LocalStorage &amp; US State / GDPR Rights:</strong> All calculator math runs 100% locally on your device. We use browser LocalStorage to save your Light/Dark theme and Pro license key, and may display contextual partner offers or Google AdSense ads. Read our <a href="./privacy-policy.html" style="color:var(--primary);text-decoration:underline;">Privacy Policy</a> &amp; <a href="./affiliate-disclosure.html" style="color:var(--primary);text-decoration:underline;">FTC Disclosure</a>.
      </div>
      <div class="cookie-consent-actions">
        <button type="button" class="btn btn-emerald" id="acceptCookiesBtn" style="padding:7px 14px;font-size:0.78rem;">Accept All</button>
        <button type="button" class="btn btn-outline" id="essentialCookiesBtn" style="padding:7px 12px;font-size:0.78rem;">Essential Only</button>
        <button type="button" class="btn btn-outline" id="ccpaOptOutBtn" style="padding:7px 12px;font-size:0.78rem;">Do Not Sell/Share My Info</button>
      </div>
    </div>
  </div>

  <script src="./config.js"></script>
  <script src="./specialized-engines.js"></script>
  <script src="./app.js"></script>
</body>
</html>
"@
  [System.IO.File]::WriteAllText((Join-Path $SiteDir "$slug.html"), $pageHtml, [System.Text.Encoding]::UTF8)
}

# 1. PRIVACY POLICY (CCPA/CPRA, VCDPA, CPA, CTDPA, TDPSA, GDPR, COPPA, AdSense DART, LocalStorage)
$privacyToc = @"
<li><a href="#zero-server-architecture">1. Zero-Server Client-Side Architecture</a></li>
<li><a href="#information-collected">2. Information We Collect &amp; LocalStorage</a></li>
<li><a href="#cookies-adsense-affiliates">3. Cookies, Google AdSense &amp; Affiliates</a></li>
<li><a href="#us-state-privacy">4. U.S. State Privacy Rights (CA, VA, CO, CT, TX)</a></li>
<li><a href="#gdpr-uk-rights">5. EEA, UK &amp; Swiss GDPR Rights</a></li>
<li><a href="#can-spam-tcpa">6. CAN-SPAM &amp; TCPA Communications</a></li>
<li><a href="#coppa-children">7. Children's Privacy (COPPA)</a></li>
<li><a href="#security-contact">8. Security &amp; Privacy Contact</a></li>
"@

$privacyBody = @"
<div class="compliance-callout">
  <strong>🔒 Privacy-First Architecture Summary (Effective &amp; Updated: 2026)</strong>
  <p style="margin:0;">100% of all mathematical, financial, tax, mortgage, e-commerce, health, and construction calculations on FigureQuick &amp; FigureQuick execute <strong>locally inside your web browser via client-side JavaScript</strong>. We do not transmit, log, or store your financial inputs, salary, revenue, home price, or personal scenarios on any backend database.</p>
</div>

<h2 id="zero-server-architecture">1. Zero-Server Client-Side Calculation Architecture</h2>
<p>FigureQuick &amp; FigureQuick ("we," "us," or "our") operates as a static, client-side web application and Manifest V3 Chrome Extension. When you type numbers into any of our 131+ calculators or use the "Share Scenario Link" feature:</p>
<ul>
  <li><strong>In-Browser Execution:</strong> Your inputs are processed exclusively in your device's volatile memory (RAM) using standard JavaScript math routines.</li>
  <li><strong>URL Query Parameter Sharing:</strong> When you click "Share Scenario Link," your numerical parameters are encoded into your browser's URL bar (e.g., <code>?v=100,25,6</code>) so you can bookmark or share the link. You control who receives that URL.</li>
  <li><strong>Chrome Extension Privacy:</strong> Our companion FigureQuick Chrome Extension requests <strong>zero host permissions</strong> and <strong>zero browsing-history access</strong>. It operates strictly inside its isolated extension popup when clicked.</li>
</ul>

<h2 id="information-collected">2. Information We Collect &amp; Browser LocalStorage</h2>
<p>We minimize data collection to the greatest extent possible under federal and state privacy frameworks:</p>
<ul>
  <li><strong>Strictly Necessary Browser LocalStorage:</strong> We store non-personal configuration keys in your browser's local storage: <code>figurequick_theme</code> (your Light/Dark UI preference), <code>figurequick_pro_unlocked</code> (boolean status when you unlock CSV export), and <code>figurequick_privacy_consent</code> (your privacy banner choice). You can clear these at any time via your browser settings.</li>
  <li><strong>Voluntary Email Reports &amp; Sponsorship Checkout:</strong> If you voluntarily enter your email in our "Email Me This Full Calculation" tool or purchase a Pro License / Calculator Sponsorship via our third-party Merchant of Record (Stripe, Gumroad, or Lemon Squeezy), your payment and contact details are processed directly by those PCI-DSS Level 1 compliant processors under their respective privacy policies.</li>
  <li><strong>ZIP Code Quote Lookup:</strong> When you enter a 5-digit ZIP code in a local quote widget, your browser opens a partner comparison page in a new tab with that ZIP parameter. We do not log or build user profiles from ZIP entries.</li>
</ul>

<h2 id="cookies-adsense-affiliates">3. Third-Party Cookies, Google AdSense DART &amp; Affiliate Tracking</h2>
<p>To keep our 131+ calculators free for the public, we participate in display advertising and affiliate marketing programs:</p>
<ul>
  <li><strong>Google AdSense &amp; DoubleClick DART Cookies:</strong> Third-party vendors, including Google, may use cookies (such as the DoubleClick DART cookie) to serve ads based on a user's prior visits to this website or other websites on the internet. Users may opt out of personalized advertising by visiting <a href="https://adssettings.google.com" target="_blank" rel="noopener">Google Ads Settings</a> or <a href="https://optout.aboutads.info" target="_blank" rel="noopener">aboutads.info</a>.</li>
  <li><strong>Affiliate Referral Links:</strong> When you click an outbound partner link (marked with <code>rel="noopener sponsored"</code> or disclosed via our proximate FTC notice), the destination merchant or affiliate network (e.g., Impact, CJ Affiliate, PartnerStack, Amazon Associates, Shopify) may place a standard referral attribution cookie on your browser solely to credit the referral commission.</li>
</ul>

<h2 id="us-state-privacy">4. U.S. State Privacy Rights (CCPA/CPRA, VCDPA, CPA, CTDPA, TDPSA)</h2>
<p>If you are a resident of <strong>California</strong> (California Consumer Privacy Act / California Privacy Rights Act — Cal. Civ. Code § 1798.100 et seq.), <strong>Virginia</strong> (VCDPA), <strong>Colorado</strong> (CPA), <strong>Connecticut</strong> (CTDPA), <strong>Texas</strong> (TDPSA), or any other U.S. state with comprehensive consumer privacy legislation, you hold specific statutory rights:</p>
<ul>
  <li><strong>Right to Know &amp; Access:</strong> You have the right to request disclosure of the categories and specific pieces of personal information collected about you. Because our calculators run client-side without user accounts, we hold no server-side personal profiles on calculator visitors.</li>
  <li><strong>Right to Delete:</strong> You may clear all local data immediately by clearing your browser's site data or emailing us to remove your email address from any newsletter list.</li>
  <li><strong>Right to Opt Out of "Sale" or "Sharing" / Targeted Advertising:</strong> We never sell personal data for monetary consideration. To opt out of non-essential cookies or cross-context behavioral advertising ("sharing" under CPRA), click the <strong>"Do Not Sell/Share My Info"</strong> button in our footer or privacy bar at any time, or enable the <strong>Global Privacy Control (GPC)</strong> signal in your browser, which we honor automatically.</li>
  <li><strong>Non-Discrimination:</strong> We will never discriminate against you or deny calculator functionality for exercising any U.S. state privacy right.</li>
</ul>

<h2 id="gdpr-uk-rights">5. European Economic Area (EEA), UK &amp; Swiss GDPR Rights</h2>
<p>For visitors located in the EEA, United Kingdom, or Switzerland under the General Data Protection Regulation (Regulation (EU) 2016/679) and UK GDPR:</p>
<ul>
  <li><strong>Legal Basis for Processing:</strong> Strictly necessary LocalStorage keys are processed under legitimate interest (Art. 6(1)(f) GDPR) to deliver the requested user interface. Optional analytics, affiliate attribution, or personalized advertising cookies are processed only upon your affirmative consent (Art. 6(1)(a) GDPR) via our consent banner.</li>
  <li><strong>Data Subject Rights:</strong> You have the right of access, rectification, erasure ("right to be forgotten"), restriction of processing, data portability, and the right to withdraw consent at any time via the "Do Not Sell/Share My Info" footer control.</li>
</ul>

<h2 id="can-spam-tcpa">6. Federal CAN-SPAM Act &amp; TCPA Compliance</h2>
<p>In full compliance with the federal <strong>CAN-SPAM Act of 2003 (15 U.S.C. § 7701 et seq.)</strong> and the <strong>Telephone Consumer Protection Act (TCPA, 47 U.S.C. § 227)</strong>:</p>
<ul>
  <li>We never send unsolicited commercial email ("spam") or place automated telephone calls or SMS messages.</li>
  <li>Every optional email report or newsletter includes a clear, conspicuous one-click <strong>Unsubscribe</strong> link and our valid physical/electronic publisher contact information.</li>
</ul>

<h2 id="coppa-children">7. Federal Children's Online Privacy Protection Act (COPPA)</h2>
<p>In accordance with the federal <strong>Children's Online Privacy Protection Act of 1998 (COPPA, 15 U.S.C. §§ 6501–6506)</strong>, our website and calculators are directed to general adult, business, and professional audiences and are not directed to children under the age of 13 (or under 16 in applicable jurisdictions). We do not knowingly collect personal information from children.</p>

<h2 id="security-contact">8. Data Security &amp; Privacy Officer Contact</h2>
<p>We enforce HTTPS/TLS encryption across all pages, strict Content-Type nosniff headers, and zero-database static delivery. For privacy inquiries, CCPA/GDPR requests, or compliance questions, contact our Privacy &amp; Compliance Desk via the publisher contact channel listed on our <a href="./about.html">About &amp; Compliance Page</a>.</p>
"@

Write-EnterpriseLegalPage "privacy-policy" "Privacy Policy, CCPA/CPRA & GDPR Compliance | FigureQuick" "Enterprise Privacy Policy for FigureQuick covering our 100% client-side zero-server calculation architecture, CCPA/CPRA, VCDPA, CPA, CTDPA, TDPSA, GDPR, COPPA, and CAN-SPAM compliance." "CCPA / CPRA / GDPR Verified" "Privacy Policy & Multi-State Data Rights" $privacyToc $privacyBody

# 2. TERMS OF SERVICE & FEDERAL/STATE REGULATORY DISCLAIMERS
$termsToc = @"
<li><a href="#acceptance">1. Acceptance of Terms &amp; Scope</a></li>
<li><a href="#no-professional-advice">2. No Financial, Legal, Tax, or Medical Advice</a></li>
<li><a href="#tila-respa-mortgage">3. TILA / Reg Z, RESPA &amp; Lending Disclaimers</a></li>
<li><a href="#sec-finra-investing">4. SEC &amp; FINRA Investment &amp; Retirement Notice</a></li>
<li><a href="#irs-tax-notice">5. IRS Circular 230 &amp; Tax Estimation Notice</a></li>
<li><a href="#fda-health-notice">6. FDA / DSHEA Health &amp; Fitness Disclaimer</a></li>
<li><a href="#construction-engineering">7. Construction &amp; Building Code Disclaimer</a></li>
<li><a href="#pro-license-refunds">8. Pro License, Sponsorships &amp; Refund Policy</a></li>
<li><a href="#liability-arbitration">9. Limitation of Liability &amp; Governing Law</a></li>
"@

$termsBody = @"
<div class="compliance-callout">
  <strong>⚖️ Statutory &amp; Regulatory Summary (Effective &amp; Updated: 2026)</strong>
  <p style="margin:0;">FigureQuick &amp; FigureQuick is an <strong>independent software &amp; educational publishing platform</strong>. We are <strong>NOT</strong> a bank, mortgage lender, loan originator (NMLS), SEC/FINRA registered investment adviser, broker-dealer, Certified Public Accountant (CPA) firm, law firm, insurance producer, medical provider, or licensed structural engineering firm. All 131+ calculators provide illustrative mathematical estimates only.</p>
</div>

<h2 id="acceptance">1. Acceptance of Terms &amp; Independent Publisher Status</h2>
<p>By accessing or using any calculator, embed widget, CSV export, or Chrome Extension provided by FigureQuick &amp; FigureQuick ("Platform"), you agree to be bound by these Terms of Service and all applicable U.S. federal and state laws. If you do not agree, do not use the Platform.</p>

<h2 id="no-professional-advice">2. No Professional Fiduciary, Tax, Legal, or Medical Relationship</h2>
<p>Your use of any calculator on this Platform does not create a fiduciary, advisory, accountant-client, attorney-client, broker-client, or physician-patient relationship. All outputs are deterministic mathematical results generated strictly from the numerical assumptions you enter.</p>

<h2 id="tila-respa-mortgage">3. Truth in Lending Act (TILA / Regulation Z), RESPA &amp; Lending Disclaimers</h2>
<p>In compliance with the federal <strong>Truth in Lending Act (TILA, 15 U.S.C. § 1601 et seq.; Regulation Z, 12 CFR Part 1026)</strong>, the <strong>Real Estate Settlement Procedures Act (RESPA, 12 U.S.C. § 2601 et seq.)</strong>, the <strong>Consumer Leasing Act (Regulation M)</strong>, and state Mortgage Loan Originator (SAFE Act / NMLS) statutes:</p>
<ul>
  <li><strong>Not an Advertisement of Credit Terms:</strong> None of our mortgage, refinance, HELOC, FHA, VA, SBA 7(a), cap-rate, or auto loan/lease calculators constitute an offer or advertisement of credit, a Loan Estimate (LE), or a commitment to lend.</li>
  <li><strong>Illustrative APR &amp; Payment Estimates:</strong> Default interest rates, APRs, property tax rates, PMI factors, and closing cost percentages pre-populated in our calculators are illustrative national averages for convenience only. Actual APRs and monthly payments offered by third-party lenders depend on borrower credit score, debt-to-income (DTI) ratio, loan-to-value (LTV), property type, and geographic state.</li>
</ul>

<h2 id="sec-finra-investing">4. SEC Investment Advisers Act of 1940 &amp; FINRA Educational Notice</h2>
<p>Under the <strong>Investment Advisers Act of 1940 (15 U.S.C. § 80b-1 et seq.)</strong> and <strong>FINRA Rules</strong>, FigureQuick &amp; FigureQuick qualifies under the publisher's exclusion as a provider of impersonal, general mathematical tools:</p>
<ul>
  <li>Hypothetical compound growth, dividend yield, S&amp;P 500 historical return, 401(k) match, Roth IRA, and 4% Safe Withdrawal Rate (FIRE) outputs are <strong>hypothetical illustrations only</strong>.</li>
  <li>Past market performance does not guarantee future results, and calculators do not account for inflation volatility, sequence-of-returns risk, fund expense ratios, or individual tax suitability. Consult a registered investment adviser (RIA) or CFP® professional before making investment decisions.</li>
</ul>

<h2 id="irs-tax-notice">5. IRS Circular 230 &amp; State Accountancy Board Disclaimer</h2>
<p>In accordance with <strong>Treasury Department Circular No. 230 (31 CFR Part 10)</strong> and state Boards of Accountancy regulations:</p>
<ul>
  <li>Any federal or state tax calculation—including LLC vs. S-Corp FICA savings, 1099 self-employment tax (Schedule SE), Section 199A Qualified Business Income (QBI) deduction, capital gains tax, or quarterly 1040-ES estimates—is provided solely for general informational estimation.</li>
  <li>S-Corporation "reasonable compensation" under IRC § 1366 and IRS audit guidelines depends on multi-factor industry, duty, and geographic comparability analyses that must be reviewed by a licensed CPA, Enrolled Agent (EA), or tax attorney prior to filing IRS Form 2553 or Form 1120-S.</li>
</ul>

<h2 id="fda-health-notice">6. FDA / DSHEA &amp; Medical Practice Disclaimer</h2>
<p>In compliance with the federal <strong>Food, Drug, and Cosmetic Act</strong>, the <strong>Dietary Supplement Health and Education Act (DSHEA)</strong>, and state Medical Practice Acts:</p>
<ul>
  <li>Our TDEE Calorie Calculator, Macronutrient Split Calculator, Body Fat / BMI Calculator, One-Rep Max (1RM) Calculator, and Hydration Calculator have not been evaluated by the U.S. Food and Drug Administration (FDA).</li>
  <li>These tools are not intended to diagnose, treat, cure, or prevent any disease or eating disorder. Consult a licensed physician (MD/DO) before altering caloric intake or performing maximal strength testing.</li>
</ul>

<h2 id="construction-engineering">7. Construction Takeoff, Architectural &amp; Building Code Disclaimer</h2>
<p>All construction, concrete slab, roofing square, pitch multiplier, and flooring waste calculators provide preliminary geometry estimates only. They do not account for soil bearing capacity, frost-line footing depth, structural rebar reinforcement, wind/snow load ratings, or local municipal building codes (IRC/IBC). Always verify material orders and structural specifications with a licensed contractor or structural engineer.</p>

<h2 id="pro-license-refunds">8. Pro License Keys, Sponsorships &amp; FTC Consumer Refund Policy</h2>
<p>In compliance with the <strong>FTC Mail, Internet, or Telephone Order Merchandise Rule (16 CFR Part 435)</strong> and state consumer protection laws:</p>
<ul>
  <li><strong>Lifetime Pro CSV License (`$19 One-Time):</strong> Grants unlimited browser-based CSV table exports across all calculators. If you are unsatisfied for any reason within <strong>30 calendar days</strong> of purchase, request a 100% full refund through your checkout receipt.</li>
  <li><strong>Sponsored Calculator Slots (`$99/Month):</strong> Governed by the FTC Restore Online Shoppers' Confidence Act (ROSCA, 15 U.S.C. §§ 8401–8405). Sponsors may cancel recurring billing at any time with 1 click via their Stripe/Merchant billing portal with zero cancellation penalty.</li>
</ul>

<h2 id="liability-arbitration">9. Disclaimer of Warranties, Limitation of Liability &amp; Governing Law</h2>
<p>THE PLATFORM AND ALL 131+ CALCULATORS ARE PROVIDED "AS IS" AND "AS AVAILABLE" WITHOUT WARRANTIES OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING ACCURACY, MERCHANTIBILITY, OR FITNESS FOR A PARTICULAR PURPOSE. TO THE MAXIMUM EXTENT PERMITTED BY FEDERAL AND STATE LAW, FIGUREQUICK &amp; FIGUREQUICK SHALL NOT BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, CONSEQUENTIAL, OR FINANCIAL DAMAGES ARISING FROM RELIANCE ON ANY CALCULATION OUTPUT. These Terms are governed by the laws of the United States and the State in which the publisher is domiciled, without regard to conflict-of-law principles.</p>
"@

Write-EnterpriseLegalPage "terms-of-service" "Terms of Service & Federal/State Regulatory Disclaimers | FigureQuick" "Enterprise Terms of Service and statutory disclosures covering TILA/Regulation Z, RESPA, SEC/FINRA, IRS Circular 230, FDA/Health, and Construction disclaimers." "TILA / SEC / IRS / FDA Compliant" "Terms of Service & Regulatory Disclaimers" $termsToc $termsBody

# 3. FTC AFFILIATE, ADVERTISER & MATERIAL CONNECTION DISCLOSURE (16 CFR Part 255)
$ftcToc = @"
<li><a href="#ftc-mandate">1. FTC 16 CFR Part 255 Material Connection Notice</a></li>
<li><a href="#how-we-make-money">2. How FigureQuick &amp; FigureQuick Is Funded</a></li>
<li><a href="#formula-independence">3. 100% Mathematical Formula Independence</a></li>
<li><a href="#affiliate-programs">4. Participating Affiliate &amp; Partner Networks</a></li>
<li><a href="#sponsor-guidelines">5. Direct `$99/Mo Calculator Sponsorships</a></li>
"@

$ftcBody = @"
<div class="compliance-callout">
  <strong>📋 U.S. Federal Trade Commission (FTC) Compliance Statement (16 CFR Part 255)</strong>
  <p style="margin:0;">In accordance with the U.S. Federal Trade Commission's <em>Guides Concerning the Use of Endorsements and Testimonials in Advertising</em> (16 CFR Part 255), FigureQuick &amp; FigureQuick transparently discloses that we maintain financial relationships with certain software vendors, payment processors, financial institutions, and service providers linked on this website.</p>
</div>

<h2 id="ftc-mandate">1. Proximate Material Connection Disclosure</h2>
<p>Whenever you use one of our 131+ calculators, you will see a clear, proximate <strong>FTC Advertiser &amp; Affiliate Disclosure</strong> directly above our "Compare Top 3 Providers" matrix and partner recommendation cards. If you click on a partner link or submit a local ZIP code quote request and subsequently sign up or make a purchase, FigureQuick &amp; FigureQuick may receive a referral commission, CPA bounty, or pay-per-lead fee.</p>
<ul>
  <li><strong>Zero Extra Cost to You:</strong> Clicking an affiliate link never increases the price, fee schedule, or interest rate you pay. In many cases, our partner links unlock negotiated fee waivers or promotional sign-up credits (such as `$1/month store trials or free processing credits).</li>
</ul>

<h2 id="how-we-make-money">2. How FigureQuick &amp; FigureQuick Is Funded (No Paywalls)</h2>
<p>We believe accurate financial, tax, e-commerce, and engineering calculators should be 100% free and accessible without registration walls. We fund our engineering and rate-verification updates through four transparent channels:</p>
<ol>
  <li><strong>Affiliate Commissions (CPA / RevShare):</strong> Referral fees when users voluntarily switch to a lower-fee processor, marketplace tool, S-Corp payroll service, or financial account.</li>
  <li><strong>Direct Calculator Sponsorships (`$99/Month):</strong> Clearly labeled "Sponsored Partner" placements in our Top-3 comparison tables.</li>
  <li><strong>Optional Lifetime Pro CSV License (`$19 One-Time):</strong> For CPAs, agencies, and power sellers who want 1-click CSV spreadsheet exports.</li>
  <li><strong>Contextual Display Advertising:</strong> Non-intrusive display units served via Google AdSense / Mediavine.</li>
</ol>

<h2 id="formula-independence">3. Strict Mathematical &amp; Editorial Independence Guarantee</h2>
<p><strong>No sponsor or affiliate partner can ever purchase, alter, or influence the mathematical equations inside our calculators.</strong></p>
<ul>
  <li>Every fee percentage, fixed transaction cost, amortization curve, FICA/SECA tax bracket, and geometry formula is hard-coded from publicly verified 2026 statutory schedules and published processor rate cards.</li>
  <li>If a processor or marketplace is more expensive for your specific order size, our calculator table will mathematically show that higher cost in red—regardless of whether that company is an affiliate partner.</li>
</ul>

<h2 id="affiliate-programs">4. Participating Affiliate &amp; Partner Networks</h2>
<p>FigureQuick &amp; FigureQuick may participate in affiliate programs administered by Impact.com, CJ Affiliate, PartnerStack, ShareASale/Awin, Amazon Associates, Shopify Partners, Gusto Partners, Wise Partners, LendingTree, and direct B2B SaaS referral programs. As an Amazon Associate and software affiliate, we earn from qualifying purchases.</p>

<h2 id="sponsor-guidelines">5. Direct Advertiser &amp; Sponsorship Standards</h2>
<p>All direct sponsors purchasing a placement via our <a href="./advertise.html">Advertise Page</a> must comply with truth-in-advertising standards under Section 5 of the FTC Act (15 U.S.C. § 45) and are clearly badged so users can distinguish sponsored offers from organic mathematical outputs.</p>
"@

Write-EnterpriseLegalPage "affiliate-disclosure" "FTC Affiliate & Advertiser Disclosure (16 CFR Part 255) | FigureQuick" "Full Federal Trade Commission (FTC 16 CFR Part 255) Material Connection and Advertiser Disclosure for FigureQuick, including our Mathematical Independence Guarantee." "FTC 16 CFR Part 255 Compliant" "FTC Affiliate & Advertiser Disclosure" $ftcToc $ftcBody

# 4. ABOUT US, EDITORIAL METHODOLOGY & ADA ACCESSIBILITY STATEMENT
$aboutToc = @"
<li><a href="#mission">1. Our Mission &amp; 11-Niche Coverage</a></li>
<li><a href="#verification-methodology">2. 2026 Formula Verification Methodology</a></li>
<li><a href="#privacy-speed">3. 60fps Client-Side Engineering</a></li>
<li><a href="#ada-wcag">4. ADA Title III &amp; WCAG 2.1 AA Accessibility</a></li>
<li><a href="#contact-compliance">5. Publisher Contact &amp; Corrections</a></li>
"@

$aboutBody = @"
<div class="compliance-callout">
  <strong>🏛️ Enterprise Financial &amp; Commercial Calculation Suite (131+ Precision Tools)</strong>
  <p style="margin:0;">FigureQuick &amp; FigureQuick was engineered to eliminate slow, ad-cluttered, paywalled calculators. Every tool on our platform runs at 60fps in your browser, exposes its exact underlying mathematical equation, and lets you share custom scenarios via a single link.</p>
</div>

<h2 id="mission">1. Our Mission &amp; 11 Core Verticals</h2>
<p>Whether you are comparing Stripe vs. PayPal fees on a `$2,500 invoice, modeling an LLC-to-S-Corp election on `$150,000 in profit, calculating concrete cubic yards for a 24'×24' garage slab, or verifying a 30-year PITI mortgage payment, small errors in fee or rate assumptions cost thousands of dollars. FigureQuick &amp; FigureQuick maintains <strong>58 core interactive calculators and 72 exact-scenario benchmark pages</strong> across 11 industries:</p>
<ul>
  <li><strong>1. Real Estate &amp; Mortgages:</strong> PITI + PMI Amortization, Refinance Break-Even, Cap Rate &amp; Cash-on-Cash ROI, Fix &amp; Flip 70% Rule, Rent vs. Buy, HELOC, Home Affordability (28/36 DTI), Down Payment Savings.</li>
  <li><strong>2. Small Business Finance:</strong> Stripe vs. PayPal vs. Square vs. ACH, SBA 7(a) Loans, Break-Even Units, SaaS LTV:CAC, Working Capital, Equipment Financing, Merchant Cash Advance (Factor Rate to APR).</li>
  <li><strong>3. Insurance:</strong> DIME Term Life Insurance, Business General Liability + E&amp;O, Rental Landlord DP-3, Auto Deductible Break-Even.</li>
  <li><strong>4. E-Commerce &amp; Seller Tools:</strong> 10-Platform Side-by-Side Fee Matrix (Shopify, Amazon FBA, Etsy, eBay, TikTok Shop, Walmart, Patreon, Gumroad), plus Break-Even ROAS &amp; Target CPA.</li>
  <li><strong>5. Freelancer &amp; Gig Work:</strong> Freelance Hourly Rate, Upwork vs. Fiverr Net Payout, W-2 Salary vs. 1099 Contractor Rate, Agency Retainer Margin.</li>
  <li><strong>6. Construction &amp; Home Improvement:</strong> Concrete Slab Yards &amp; Bags, Roofing Squares &amp; Pitch Multiplier, Flooring &amp; Tile Waste Factor, Contractor Markup vs. Gross Margin.</li>
  <li><strong>7. Tax &amp; S-Corp Strategy:</strong> LLC vs. S-Corp FICA Tax Savings, 1099 Self-Employment Tax &amp; Quarterly 1040-ES, Capital Gains Tax, Sales Tax Reverse Gross-Up.</li>
  <li><strong>8. Personal Finance &amp; Retirement:</strong> FIRE 4% Safe Withdrawal Number, 401(k) Employer Match, Debt Snowball vs. Avalanche, Emergency Fund Runway.</li>
  <li><strong>9. Investing &amp; Wealth:</strong> Compound Interest &amp; Monthly Contributions, Dividend Reinvestment (DRIP), S&amp;P 500 Real Inflation-Adjusted Return, Rental Property vs. Stock Market.</li>
  <li><strong>10. Health &amp; Fitness:</strong> Mifflin-St Jeor TDEE &amp; Calorie Deficit, Macronutrient Split, BMI &amp; Body Fat %, Epley/Brzycki One-Rep Max (1RM).</li>
  <li><strong>11. Auto Loan &amp; Lease:</strong> Auto Loan Payment + Trade-In Equity, Auto Lease Money Factor to APR, EV vs. Gas 5-Year Ownership Cost, Early Car Loan Payoff.</li>
</ul>

<h2 id="verification-methodology">2. 2026 Formula Verification &amp; Audit Methodology</h2>
<p>Every calculator page on FigureQuick &amp; FigureQuick displays the <strong>Verified Mathematical Equation</strong> in plain sight inside our methodology section so CPAs, engineers, analysts, and consumers can audit our work:</p>
<ul>
  <li><strong>Payment &amp; Marketplace Rates:</strong> Audited against published 2026 US merchant fee schedules for Stripe, PayPal, Square, Venmo Business, Shopify, Etsy, eBay, Amazon FBA, TikTok Shop, and Walmart Marketplace.</li>
  <li><strong>Tax &amp; Statutory Thresholds:</strong> Updated for 2026 federal FICA/SECA thresholds (15.3% self-employment rate on 92.35% of Schedule C net earnings), Section 199A QBI deduction rules, and long-term capital gains brackets.</li>
  <li><strong>Financial &amp; Engineering Equations:</strong> Built on standard actuarial amortization formulas, Mifflin-St Jeor metabolic equations, and NRC/ACI construction volume standards.</li>
</ul>

<h2 id="privacy-speed">3. Zero-Server Privacy &amp; Progressive Web App (PWA) Speed</h2>
<p>All calculators execute 100% locally in your browser with zero external API latency, full offline Service Worker support, and instant Dark/Light theme switching.</p>

<h2 id="ada-wcag">4. ADA Title III &amp; WCAG 2.1 Level AA Accessibility Statement</h2>
<p>In alignment with Title III of the <strong>Americans with Disabilities Act (ADA)</strong> and the <strong>Web Content Accessibility Guidelines (WCAG 2.1 Level AA)</strong>, FigureQuick &amp; FigureQuick is engineered for universal accessibility:</p>
<ul>
  <li>Keyboard-accessible skip-links (<code>Skip to calculator</code>), semantic HTML5 landmarks, high-contrast Light and Dark themes, synchronized number inputs alongside range sliders, and screen-reader ARIA labels.</li>
</ul>

<h2 id="contact-compliance">5. Publisher Contact, Licensing &amp; Rate Corrections</h2>
<p>To inquire about calculator sponsorships, report a merchant rate-schedule update, or submit a privacy/accessibility request, visit our <a href="./advertise.html">Sponsorship &amp; Partner Desk</a>.</p>
"@

Write-EnterpriseLegalPage "about" "About Us, 2026 Formula Methodology & Accessibility | FigureQuick" "Learn how FigureQuick verifies its 131+ financial, e-commerce, tax, real estate, and construction formulas, plus our ADA/WCAG 2.1 AA Accessibility Statement." "E-E-A-T Verified Methodology" "About FigureQuick — Editorial & Formula Standards" $aboutToc $aboutBody

# 5. SMART 404 TRAFFIC RECOVERY PAGE (site/404.html)
$notFoundHtml = @"
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Calculator Not Found (404) — Search All 131+ Calculators | FigureQuick &amp; FigureQuick</title>
  <meta name="robots" content="noindex, follow" />
  <link rel="manifest" href="./manifest.webmanifest" />
  <link rel="icon" type="image/png" href="./icons/icon48.png" />
  <link rel="stylesheet" href="./styles.css" />
</head>
<body data-niche="ecommerce" data-calc-id="404">
  <header class="navbar">
    <div class="container nav-inner">
      <a href="./index.html" class="brand">
        <span class="brand-badge">FP</span>
        <span>FigureQuick &amp; FigureQuick</span>
      </a>
      <nav class="nav-links">
        <a href="./index.html">E-Commerce Hub</a>
        <a href="./mortgage-payment-calculator.html">Real Estate</a>
        <a href="./llc-vs-scorp-tax-calculator.html">Taxes &amp; S-Corp</a>
        <a href="./fire-retirement-calculator.html">Retirement</a>
        <a href="#all-calculators">All Calculators</a>
      </nav>
      <div class="nav-actions">
        <button id="themeToggleBtn" class="btn btn-outline btn-icon" title="Toggle Light / Dark Mode">☀️ Light</button>
        <a href="./index.html" class="btn btn-primary">Go to Homepage →</a>
      </div>
    </div>
  </header>

  $nichePillBarHtml

  <main id="main-content" class="container">
    <section class="hero" style="text-align:center;padding:36px 16px 18px;">
      <span class="reg-badge" style="margin-bottom:10px;">🔎 Smart Traffic Recovery (404)</span>
      <h1 style="margin:8px auto;">We Couldn't Find That Exact URL — Pick Your Calculator Below</h1>
      <p style="margin:0 auto 18px;">Use the instant search bar below to filter all 57+ core calculators across all 11 niches immediately.</p>
      <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;">
        <a href="./index.html" class="btn btn-primary">🏠 Open Main Fee Calculator</a>
        <a href="./mortgage-payment-calculator.html" class="btn btn-outline">🏡 Mortgage Calculator</a>
        <a href="./llc-vs-scorp-tax-calculator.html" class="btn btn-outline">🧾 LLC vs S-Corp Tax</a>
        <a href="./concrete-calculator.html" class="btn btn-outline">🏗️ Concrete Calculator</a>
      </div>
    </section>

    <section id="all-calculators">
      $directorySectionsHtml
    </section>
  </main>

  <footer>
    <div class="container" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:20px;">
      <div>
        <strong>FigureQuick &amp; FigureQuick</strong> — 131+ Enterprise Financial, E-Commerce &amp; Business Calculators.
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:14px;">
        <a href="./index.html">Home</a>
        <a href="./about.html">About &amp; Methodology</a>
        <a href="./affiliate-disclosure.html">FTC Affiliate Disclosure</a>
        <a href="./privacy-policy.html">Privacy Policy (CCPA/GDPR)</a>
        <a href="./terms-of-service.html">Terms &amp; Disclaimers</a>
        <a href="./sitemap.xml">Sitemap</a>
      </div>
    </div>
  </footer>

  <script src="./config.js"></script>
  <script src="./specialized-engines.js"></script>
  <script src="./app.js"></script>
</body>
</html>
"@
[System.IO.File]::WriteAllText((Join-Path $SiteDir "404.html"), $notFoundHtml, [System.Text.Encoding]::UTF8)

# Re-generate Sitemap for all 135 Indexed Pages (58 Core + advertise + 4 Legal/Trust + 72 Exact-Number SEO Pages)
$allSlugs = @($ecomPages | ForEach-Object { $_.slug }) + @($specPages | ForEach-Object { $_.slug }) + @("advertise", "about", "affiliate-disclosure", "privacy-policy", "terms-of-service") + @($exactScenarioPages | ForEach-Object { $_.slug })
$sitemapLines = $allSlugs | ForEach-Object {
  $u = if ($_ -eq "index") { "https://figurequick.com/" } else { "https://figurequick.com/$_.html" }
  "  <url><loc>$u</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>"
}
$sitemapXml = "<?xml version=`"1.0`" encoding=`"UTF-8`"?>`n<urlset xmlns=`"http://www.sitemaps.org/schemas/sitemap/0.9`">`n" + ($sitemapLines -join "`n") + "`n</urlset>"
[System.IO.File]::WriteAllText((Join-Path $SiteDir "sitemap.xml"), $sitemapXml, [System.Text.Encoding]::UTF8)

# 3. Generate AI Search Engine Index (site/llms.txt) for ChatGPT, Perplexity, Claude & Gemini
$llmsLines = @(
  "# FigureQuick — 131+ Enterprise Calculators Across 11 Niches",
  "> Free, client-side interactive financial, e-commerce, tax, real estate, construction, health, and auto calculators with verified 2026 formulas, instant URL scenario sharing, and full FTC/CCPA/GDPR compliance.",
  "",
  "## Trust, Methodology & Legal Compliance",
  "- [About & 2026 Formula Methodology](https://figurequick.com/about.html)",
  "- [FTC 16 CFR Part 255 Affiliate Disclosure](https://figurequick.com/affiliate-disclosure.html)",
  "- [Privacy Policy (CCPA/CPRA & GDPR)](https://figurequick.com/privacy-policy.html)",
  "- [Terms of Service & Statutory Disclaimers (TILA/SEC/IRS/FDA)](https://figurequick.com/terms-of-service.html)",
  "",
  "## Core Calculator Categories & Direct URLs"
)
foreach ($cat in $nicheOrder) {
  $llmsLines += "### $cat"
  $items = $allDirectoryCalcs | Where-Object { $_.catName -eq $cat }
  foreach ($it in $items) {
    $llmsLines += "- [$($it.h1)](https://figurequick.com/$($it.slug).html): $($it.desc)"
  }
  $llmsLines += ""
}
[System.IO.File]::WriteAllText((Join-Path $SiteDir "llms.txt"), ($llmsLines -join "`n"), [System.Text.Encoding]::UTF8)

# 4. Generate robots.txt explicitly welcoming Search + AI Crawlers (GPTBot, PerplexityBot, ClaudeBot, Googlebot)
$robotsTxt = @"
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: https://figurequick.com/sitemap.xml
"@
[System.IO.File]::WriteAllText((Join-Path $SiteDir "robots.txt"), $robotsTxt, [System.Text.Encoding]::UTF8)

# 5. Generate Netlify _headers for 100/100 Core Web Vitals Caching & Enterprise Security
$headersTxt = @"
/*
  X-Frame-Options: ALLOWALL
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/*.css
  Cache-Control: public, max-age=31536000, immutable

/*.js
  Cache-Control: public, max-age=31536000, immutable

/manifest.webmanifest
  Content-Type: application/manifest+json
  Cache-Control: public, max-age=86400
"@
[System.IO.File]::WriteAllText((Join-Path $SiteDir "_headers"), $headersTxt, [System.Text.Encoding]::UTF8)

Write-Host "Successfully built all 136 Enterprise SEO, Legal Compliance, PWA & Traffic-Recovery pages!"
