// FigureQuick prototype homepage JS: generic calculator + live search.
var FIGUREQUICK_CALCULATORS = [{"t":"Mortgage Calculator","u":"./mortgage-payment-calculator.html","n":"Financial Calculators"},{"t":"Loan Calculator","u":"./loan-calculator.html","n":"Financial Calculators"},{"t":"Auto Loan Calculator","u":"./auto-loan-calculator.html","n":"Financial Calculators"},{"t":"Interest Calculator","u":"./interest-calculator.html","n":"Financial Calculators"},{"t":"Payment Calculator","u":"./payment-calculator.html","n":"Financial Calculators"},{"t":"Retirement Calculator","u":"./retirement-calculator.html","n":"Financial Calculators"},{"t":"Amortization Calculator","u":"./amortization-calculator.html","n":"Financial Calculators"},{"t":"Investment Calculator","u":"./investment-calculator.html","n":"Financial Calculators"},{"t":"Inflation Calculator","u":"./inflation-calculator.html","n":"Financial Calculators"},{"t":"Finance Calculator","u":"./finance-calculator.html","n":"Financial Calculators"},{"t":"Income Tax Calculator","u":"./income-tax-calculator.html","n":"Financial Calculators"},{"t":"Compound Interest Calculator","u":"./compound-interest-calculator.html","n":"Financial Calculators"},{"t":"Salary Calculator","u":"./salary-calculator.html","n":"Financial Calculators"},{"t":"Interest Rate Calculator","u":"./interest-rate-calculator.html","n":"Financial Calculators"},{"t":"Sales Tax Calculator","u":"./sales-tax-calculator.html","n":"Financial Calculators"},{"t":"BMI Calculator","u":"./bmi-calculator.html","n":"Fitness & Health Calculators"},{"t":"Calorie Calculator","u":"./tdee-calorie-calculator.html","n":"Fitness & Health Calculators"},{"t":"Body Fat Calculator","u":"./body-fat-calculator.html","n":"Fitness & Health Calculators"},{"t":"BMR Calculator","u":"./bmr-calculator.html","n":"Fitness & Health Calculators"},{"t":"Ideal Weight Calculator","u":"./ideal-weight-calculator.html","n":"Fitness & Health Calculators"},{"t":"Pace Calculator","u":"./pace-calculator.html","n":"Fitness & Health Calculators"},{"t":"Pregnancy Calculator","u":"./pregnancy-calculator.html","n":"Fitness & Health Calculators"},{"t":"Pregnancy Conception Calculator","u":"./pregnancy-conception-calculator.html","n":"Fitness & Health Calculators"},{"t":"Due Date Calculator","u":"./due-date-calculator.html","n":"Fitness & Health Calculators"},{"t":"Scientific Calculator","u":"./scientific-calculator.html","n":"Math Calculators"},{"t":"Fraction Calculator","u":"./fraction-calculator.html","n":"Math Calculators"},{"t":"Percentage Calculator","u":"./percentage-calculator.html","n":"Math Calculators"},{"t":"Random Number Generator","u":"./random-number-generator.html","n":"Math Calculators"},{"t":"Triangle Calculator","u":"./triangle-calculator.html","n":"Math Calculators"},{"t":"Standard Deviation Calculator","u":"./standard-deviation-calculator.html","n":"Math Calculators"},{"t":"Age Calculator","u":"./age-calculator.html","n":"Other Calculators"},{"t":"Date Calculator","u":"./date-calculator.html","n":"Other Calculators"},{"t":"Time Calculator","u":"./time-calculator.html","n":"Other Calculators"},{"t":"Hours Calculator","u":"./hours-calculator.html","n":"Other Calculators"},{"t":"GPA Calculator","u":"./gpa-calculator.html","n":"Other Calculators"},{"t":"Grade Calculator","u":"./grade-calculator.html","n":"Other Calculators"},{"t":"Height Calculator","u":"./height-calculator.html","n":"Other Calculators"},{"t":"Concrete Calculator","u":"./concrete-calculator.html","n":"Other Calculators"},{"t":"IP Subnet Calculator","u":"./subnet-calculator.html","n":"Other Calculators"},{"t":"Password Generator","u":"./password-generator.html","n":"Other Calculators"},{"t":"Conversion Calculator","u":"./conversion-calculator.html","n":"Other Calculators"},{"t":"Rental Property Cash Flow, Cap Rate & Cash-on-Cash ROI Calculator","u":"./rental-property-roi-calculator.html","n":"Real Estate & Mortgages"},{"t":"Mortgage Refinance Break-Even & Interest Savings Calculator","u":"./mortgage-refinance-calculator.html","n":"Real Estate & Mortgages"},{"t":"House Flipping ARV, 70% Rule & Rehab Profit Calculator","u":"./house-flipping-calculator.html","n":"Real Estate & Mortgages"},{"t":"SBA 7(a) & Small Business Loan Payment Calculator","u":"./sba-business-loan-calculator.html","n":"Small Business Finance"},{"t":"Business Break-Even Point & Target Profit Calculator","u":"./business-breakeven-calculator.html","n":"Small Business Finance"},{"t":"Small Business Valuation Calculator (SDE & EBITDA Multiples)","u":"./business-valuation-calculator.html","n":"Small Business Finance"},{"t":"Stripe Card & Invoice Fee Calculator","u":"./stripe-fee-calculator.html","n":"Small Business Finance"},{"t":"Square POS & Online Processing Fee Calculator","u":"./square-fee-calculator.html","n":"Small Business Finance"},{"t":"Stripe vs PayPal Business Fee Calculator","u":"./stripe-vs-paypal-calculator.html","n":"Small Business Finance"},{"t":"Stripe vs Square Fee Comparison Calculator","u":"./stripe-vs-square-calculator.html","n":"Small Business Finance"},{"t":"International Card & FX Fee Calculator","u":"./international-payment-fee-calculator.html","n":"Small Business Finance"},{"t":"Term Life Insurance Coverage Calculator (DIME Method)","u":"./life-insurance-calculator.html","n":"Insurance"},{"t":"Homeowners Insurance Rebuild Cost & 80% Rule Calculator","u":"./homeowners-insurance-calculator.html","n":"Insurance"},{"t":"Auto & Home Insurance Deductible Break-Even Calculator","u":"./insurance-deductible-calculator.html","n":"Insurance"},{"t":"E-Commerce Break-Even ROAS, CPA & LTV Ad Profit Calculator","u":"./ecommerce-roas-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Shopify Fee & Profit Margin Calculator","u":"./shopify-fee-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Etsy Fee & Profit Margin Calculator","u":"./etsy-fee-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Amazon Referral & Fulfillment Fee Calculator","u":"./amazon-fba-fee-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"eBay Final Value Fee & Profit Calculator","u":"./ebay-fee-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"TikTok Shop Seller Fee Calculator","u":"./tiktok-shop-fee-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Gumroad Fee & Take-Home Calculator","u":"./gumroad-fee-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Lemon Squeezy Fee & Margin Calculator","u":"./lemonsqueezy-fee-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Shopify vs Etsy Fee & Profit Comparison","u":"./shopify-vs-etsy-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Shopify vs Amazon Profit Margin Calculator","u":"./shopify-vs-amazon-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Shopify vs TikTok Shop Margin Comparison","u":"./shopify-vs-tiktok-shop-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Etsy vs eBay Fee & Profit Calculator","u":"./etsy-vs-ebay-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Amazon vs eBay Seller Fee Calculator","u":"./amazon-vs-ebay-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Gumroad vs Lemon Squeezy Fee Calculator","u":"./gumroad-vs-lemonsqueezy-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Gumroad vs Shopify Profit Calculator","u":"./gumroad-vs-shopify-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"E-Commerce Net Profit Margin Calculator","u":"./ecommerce-profit-margin-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"All-in-One Marketplace Fee Comparison","u":"./marketplace-fee-comparison-chart.html","n":"E-Commerce & Seller Tools"},{"t":"Digital Product Fee & Revenue Calculator","u":"./digital-product-profit-calculator.html","n":"E-Commerce & Seller Tools"},{"t":"Freelance Minimum Billable Hourly & Day Rate Calculator","u":"./freelance-hourly-rate-calculator.html","n":"Freelance & Gig Work"},{"t":"1099 Independent Contractor vs W-2 Salary Calculator","u":"./1099-vs-w2-calculator.html","n":"Freelance & Gig Work"},{"t":"Uber, Lyft & DoorDash True Net Hourly Profit & Mileage Calculator","u":"./gig-driver-profit-calculator.html","n":"Freelance & Gig Work"},{"t":"Reverse Client Invoice Fee Calculator","u":"./reverse-invoice-fee-calculator.html","n":"Freelance & Gig Work"},{"t":"PayPal Goods & Services / Invoice Fee Calculator","u":"./paypal-fee-calculator.html","n":"Freelance & Gig Work"},{"t":"PayPal vs Square Invoice Fee Calculator","u":"./paypal-vs-square-calculator.html","n":"Freelance & Gig Work"},{"t":"Roofing Squares, Pitch Multiplier & Shingle Bundle Calculator","u":"./roofing-calculator.html","n":"Construction & Home Improvement"},{"t":"Flooring, LVP & Tile Square Footage + Box Waste Calculator","u":"./flooring-tile-calculator.html","n":"Construction & Home Improvement"},{"t":"LLC vs S-Corp Self-Employment Tax Savings Calculator (2026)","u":"./llc-vs-scorp-tax-calculator.html","n":"Tax & S-Corp Strategy"},{"t":"1099 Self-Employment & Quarterly Estimated Tax Calculator (2026)","u":"./self-employment-tax-calculator.html","n":"Tax & S-Corp Strategy"},{"t":"Short-Term vs Long-Term Capital Gains Tax Calculator (2026)","u":"./capital-gains-tax-calculator.html","n":"Tax & S-Corp Strategy"},{"t":"FIRE Retirement Number, Coast FIRE & 4% Rule Calculator","u":"./fire-retirement-calculator.html","n":"Personal Finance & Retirement"},{"t":"401(k) Retirement Growth & Employer Match Calculator","u":"./401k-calculator.html","n":"Personal Finance & Retirement"},{"t":"Debt Snowball & Avalanche Payoff + Interest Savings Calculator","u":"./debt-payoff-calculator.html","n":"Personal Finance & Retirement"},{"t":"Dividend Reinvestment (DRIP) & Passive Income Calculator","u":"./dividend-drip-calculator.html","n":"Investing & Wealth"},{"t":"Investment CAGR, Rule of 72 & DCA Average-Down Calculator","u":"./cagr-investment-calculator.html","n":"Investing & Wealth"},{"t":"Bodybuilding & Fitness Macro Split Calculator (Per Day & Per Meal)","u":"./macro-calculator.html","n":"Health & Fitness"},{"t":"One-Rep Max (1RM) Bench, Squat & Deadlift Percentage Calculator","u":"./one-rep-max-calculator.html","n":"Health & Fitness"},{"t":"Car Lease vs Buy Total 3-Year Net Cost Calculator","u":"./auto-lease-vs-buy-calculator.html","n":"Auto Loan & Lease"},{"t":"Auto Loan Refinance & Interest Savings Calculator","u":"./auto-refinance-calculator.html","n":"Auto Loan & Lease"}];

function searchCalcs(query, list) {
  var q = (query || '').toLowerCase().trim();
  if (!q) return [];
  var words = q.split(/\s+/);
  return list.filter(function (c) {
    var hay = (c.t + ' ' + c.n).toLowerCase();
    return words.every(function (w) { return hay.indexOf(w) !== -1; });
  }).slice(0, 12);
}

// --- generic 4-function calculator (pure state machine) ---
function calcNew() { return { cur: '0', prev: null, op: null, fresh: true }; }
function calcInput(st, key) {
  if (key === 'C') return calcNew();
  if (key === 'B') {
    if (!st.fresh) { st.cur = st.cur.length > 1 ? st.cur.slice(0, -1) : '0'; }
    return st;
  }
  if (key === 'N') {
    if (st.cur !== '0') st.cur = st.cur.charAt(0) === '-' ? st.cur.slice(1) : '-' + st.cur;
    return st;
  }
  if (key === '%') { st.cur = String(parseFloat(st.cur) / 100); st.fresh = true; return st; }
  if (key === '.') {
    if (st.fresh) { st.cur = '0.'; st.fresh = false; }
    else if (st.cur.indexOf('.') === -1) st.cur += '.';
    return st;
  }
  if (key === '+' || key === '-' || key === '*' || key === '/') {
    if (st.op && !st.fresh) st = calcEquals(st);
    st.prev = parseFloat(st.cur); st.op = key; st.fresh = true;
    return st;
  }
  if (key === '=') return calcEquals(st);
  if (st.fresh) { st.cur = key; st.fresh = false; }
  else if (st.cur.replace(/[-.]/g, '').length < 12) st.cur = (st.cur === '0' ? '' : st.cur) + key;
  return st;
}
function calcEquals(st) {
  if (!st.op || st.prev === null) return st;
  var b = parseFloat(st.cur), r;
  if (st.op === '+') r = st.prev + b;
  else if (st.op === '-') r = st.prev - b;
  else if (st.op === '*') r = st.prev * b;
  else if (st.op === '/') r = b === 0 ? NaN : st.prev / b;
  st.cur = isNaN(r) ? 'Error' : String(Math.round(r * 1e10) / 1e10);
  st.prev = null; st.op = null; st.fresh = true;
  return st;
}

if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', function () {
    var st = calcNew();
    var disp = document.getElementById('genDisplay');
    function show() { if (disp) disp.textContent = st.cur; }
    document.querySelectorAll('.gen-keys button').forEach(function (btn) {
      btn.addEventListener('click', function () { st = calcInput(st, btn.getAttribute('data-k')); show(); });
    });
    document.addEventListener('keydown', function (e) {
      if (document.activeElement && document.activeElement.id === 'homeSearch') return;
      var map = {'0':'0','1':'1','2':'2','3':'3','4':'4','5':'5','6':'6','7':'7','8':'8','9':'9','.':'.','+':'+','-':'-','*':'*','/':'/','Enter':'=','=':'=','Escape':'C','Backspace':'B','%':'%'};
      if (map[e.key] !== undefined) { e.preventDefault(); st = calcInput(st, map[e.key]); show(); }
    });
    show();
    var input = document.getElementById('homeSearch');
    var box = document.getElementById('searchResults');
    if (input && box) {
      input.addEventListener('input', function () {
        var res = searchCalcs(input.value, FIGUREQUICK_CALCULATORS);
        if (!input.value.trim()) { box.className = 'search-results'; box.innerHTML = ''; return; }
        if (!res.length) { box.className = 'search-results open'; box.innerHTML = '<div class="none">No calculators found for &ldquo;' + input.value.replace(/</g,'&lt;') + '&rdquo;</div>'; return; }
        box.className = 'search-results open';
        box.innerHTML = res.map(function (c) {
          return '<a href="' + c.u + '">' + c.t + ' <span style="color:#666;font-size:13px">&mdash; ' + c.n + '</span></a>';
        }).join('');
      });
      input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') {
          var res = searchCalcs(input.value, FIGUREQUICK_CALCULATORS);
          if (res.length) window.location.href = res[0].u;
        }
      });
    }
  });
}
if (typeof module !== 'undefined') { module.exports = { searchCalcs: searchCalcs, calcNew: calcNew, calcInput: calcInput, calcEquals: calcEquals, FIGUREQUICK_CALCULATORS: FIGUREQUICK_CALCULATORS }; }
