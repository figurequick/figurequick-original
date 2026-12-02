// FigureQuick prototype homepage JS: generic calculator + live search.
var FIGUREQUICK_CALCULATORS = [{"t":"Retirement Calculator","u":"./retirement-calculator.html","n":"Financial Calculators","k":"age balance contribution contributions current early enter estimate expected find free grow have investment matter money monthly much out planner planning promise rate result retirement return savings security see social starting why will","p":"retirement calculator retirement planner retirement savings social security retirement retirement planning Use this free retirement calculator to estimate how much your retirement savings will grow from your current savings, monthly contributions, and expected return. Enter your current age,"},{"t":"Compound Interest Calculator","u":"./compound-interest-calculator.html","n":"Financial Calculators","k":"account annual cagr change compound compounding contribution contributions daily enter formula free future grows growth inflation interest land late money monthly most portfolio principal rate regular result return see simple starting taken value why years","p":"compound interest calculator compound daily compound annual growth compound interest formula compound interest vs simple interest Use this free compound interest calculator to see what your money grows to with regular monthly contributions, compounding, and inflation taken into account. Enter your"},{"t":"SIP Calculator","u":"./sip-calculator.html","n":"Financial Calculators","k":"000 account amount annual assume better each enter estimated expected fees free fund gains grow grows guaranteed invested investment lump maturity minimum month monthly much mutual out plan raise return see should sip step sum systematic tax value which will work year years","p":"sip calculator sip investment calculator sip return calculator mutual fund sip calculator step up sip calculator Use this free SIP calculator to work out what a monthly systematic investment plan grows to. Enter your monthly amount, expected annual return, and years \u2014 and an annual step-up if you"},{"t":"401(k) Retirement Growth & Employer Match Calculator","u":"./401k-calculator.html","n":"Financial Calculators","k":"2026 401 401k age balance better catch change compounds contribution employer enter estimator free growth happens have jobs limit match matter much paycheck planner project retirement roth safe salary see should traditional wealth which why will worth","p":"401k calculator 401k estimator 401k planner 401k retirement planner 401k growth Use this free 401k calculator to project your 401k balance at retirement and see how much free wealth your employer match compounds into. Enter your age, salary, contribution, and match to see how much your 401k will be"},{"t":"Mortgage Payoff Calculator","u":"./mortgage-payoff-calculator.html","n":"Financial Calculators","k":"balance date down early enter estimator extra faster find free interest loan make monthly mortgage much new off pay payment payments payoff rate saved saving seconds see shorten show total will","p":"mortgage payoff calculator early pay off mortgage pay down mortgage mortgage pay off faster mortgage extra payment Use this free mortgage payoff calculator to see how extra monthly payments shorten your mortgage. Enter your balance, rate, and extra payment to find your new payoff date and total"},{"t":"Mortgage Calculator","u":"./mortgage-calculator.html","n":"Financial Calculators","k":"","p":""},{"t":"DSCR Calculator","u":"./dscr-calculator.html","n":"Financial Calculators","k":"","p":""},{"t":"BRRRR Method Calculator","u":"./brrrr-calculator.html","n":"Financial Calculators","k":"","p":""},{"t":"Rental Property Cash Flow & Cap Rate Calculator","u":"./rental-cash-flow-calculator.html","n":"Financial Calculators","k":"","p":""},{"t":"SBA 7(a) Business Loan Calculator","u":"./sba-loan-calculator.html","n":"Financial Calculators","k":"","p":""},{"t":"Coast FIRE Calculator","u":"./coast-fire-calculator.html","n":"Financial Calculators","k":"","p":""},{"t":"SWP (Systematic Withdrawal Plan) Calculator","u":"./swp-calculator.html","n":"Financial Calculators","k":"","p":""},{"t":"Profit Margin & Break-Even Calculator","u":"./profit-margin-calculator.html","n":"Financial Calculators","k":"","p":""},{"t":"BMI Calculator","u":"./bmi-calculator.html","n":"Fitness & Health Calculators","k":"adult also bmi body category considered estimate even fall find free glance healthy height high index lean mass range ratio see shows stand there users weight which women","p":"bmi calculator bmi estimate body bmi body index body mass ratio Use this free BMI calculator to find your body mass index from your weight and height and see which weight category you fall into. This body mass index calculator also shows your healthy weight range, so you can see where you stand at"},{"t":"TDEE & Macro Split Calculator","u":"./tdee-macro-calculator.html","n":"Fitness & Health Calculators","k":"","p":""},{"t":"Height Calculator","u":"./height-calculator.html","n":"Other Calculators","k":"adult between centimeters child convert enter estimate feet free height heights inches parents predict predictor result shows weight young","p":"height calculator height in cm height cm to feet height predictor weight for height Use this free height calculator to predict a child's adult height from the parents' heights, estimate it from a young child's height, and convert between feet and inches and centimeters. Enter the heights and this"},{"t":"HELOC Calculator","u":"./heloc-calculator.html","n":"Real Estate & Mortgages","k":"available balance between borrow cltv combined costs credit deductible difference different each enter equity estimate faster free heloc home interest lenders limit line loan maximum monthly mortgage most much off only out pay payment payments phase repayment require see tax value work","p":"heloc calculator heloc payment payment for home equity line of credit heloc estimate heloc loan Use this free HELOC calculator to work out your maximum credit line, available credit, and monthly payments. Enter your home value and mortgage balance to see how much you can borrow with a HELOC and"},{"t":"LCM Calculator","u":"./lcm-calculator.html","n":"Math Calculators","k":"adding also between both common denominator difference divide enter evenly factor find fractions free gcf get greatest lcm least lowest more multiple need number numbers out smallest they three together two used worked","p":"lcm calculator least common multiple least common factor lowest common multiple lcm how to Use this free lcm calculator to find the least common multiple of two numbers. Enter both numbers to get the smallest number they both divide into evenly, worked out from the greatest common factor. The LCM"},{"t":"Personal Loan Calculator","u":"./personal-loan-calculator.html","n":"Financial Calculators","k":"amount bank before borrow cost costs each enter fee fixed free interest loan longer money month monthly much origination out overall payment personal rate repayment save see term total work","p":"personal loan calculator bank rate personal loan personal loan rate personal loan repayment fixed rate personal loan Use this free personal loan calculator to work out the monthly payment, total interest, and total cost of a loan before you borrow. Enter the amount, rate, and term in this personal"}];

// Viberank A: task-phrase search. The haystack is title + category + the
// 'k' keyword words the builder writes per entry (unique words from the
// calculator's keyword-data primary term, variants, intro, and FAQ
// questions), so "monthly mortgage payment" or "calculate my bmi" match
// even though those words are not in the title. Common words are dropped
// from the query first ("how much house can i afford" -> much/house/
// afford); if nothing is left, the full query is used. `category` is an
// optional exact category name (the homepage filter); entries without 'k'
// (older cached home.js) still match on title + category.
var SEARCH_STOPWORDS = {how:1, do:1, does:1, can:1, could:1, i:1, my:1, me:1,
  what:1, is:1, the:1, a:1, an:1, to:1, for:1, of:1, should:1, would:1,
  please:1, calculate:1, calculator:1, calculators:1};
function searchCalcs(query, list, category) {
  var q = (query || '').toLowerCase().trim();
  if (!q) return [];
  var words = q.split(/\s+/).filter(function (w) { return !SEARCH_STOPWORDS[w]; });
  if (!words.length) words = q.split(/\s+/);
  var scored = [];
  list.forEach(function (c, idx) {
    if (category && c.n !== category) return;
    var hay = (c.t + ' ' + c.n + ' ' + (c.k || '')).toLowerCase();
    if (!words.every(function (w) { return hay.indexOf(w) !== -1; })) return;
    // Rank by the longest run of consecutive query words found (in order)
    // as a phrase in the title + phrase text ('p': variants + intro + FAQ
    // questions): "mortgage payoff" prefers the calculator whose intro
    // literally says "mortgage payoff" over one that merely mentions
    // "car" somewhere in its text. Ties keep catalog order.
    var pv = (c.t + ' ' + (c.p || '')).toLowerCase();
    var best = 0;
    for (var i = 0; i < words.length; i++) {
      for (var j = words.length; j > i; j--) {
        if (pv.indexOf(words.slice(i, j).join(' ')) !== -1) { if (j - i > best) best = j - i; break; }
      }
    }
    // Secondary: query words in the title itself, so a bare "loan" still
    // prefers Loan Calculator over a page that merely mentions loans.
    // Whole-word match here (not substring): "vat" must not beat VAT
    // Calculator just because "derivative" contains "vat".
    var titleWords = c.t.toLowerCase().split(/[^a-z0-9]+/);
    var titleHits = words.filter(function (w) { return titleWords.indexOf(w) !== -1; }).length;
    scored.push({ c: c, s: best, t: titleHits, i: idx });
  });
  scored.sort(function (a, b) { return (b.s - a.s) || (b.t - a.t) || (a.i - b.i); });
  return scored.slice(0, 12).map(function (x) { return x.c; });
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
    var catSel = document.getElementById('homeSearchCat');
    var hideTimer = null;  // blur hides the box after 150ms so result clicks land; cleared on refocus / example clicks
    // Category narrowing (Viberank A): options come from the categories
    // actually in the search index, in first-appearance order.
    if (catSel) {
      // Options are hardcoded in the HTML; only populate if none are present
      // (prevents duplicates when the template already lists all categories).
      if (catSel.options.length <= 1) {
        var seenCats = {};
        FIGUREQUICK_CALCULATORS.forEach(function (c) {
          if (!seenCats[c.n]) {
            seenCats[c.n] = true;
            var opt = document.createElement('option');
            opt.value = c.n; opt.textContent = c.n;
            catSel.appendChild(opt);
          }
        });
      }
      catSel.addEventListener('change', function () { renderSearch(); input.focus(); });
    }
    function esc(s) { return String(s).replace(/</g, '&lt;'); }
    function resultLink(c) {
      return '<a href="' + c.u + '">' + c.t + ' <span style="color:#666;font-size:13px">&mdash; ' + c.n + '</span></a>';
    }
    // Empty state (Viberank A): on focus with an empty box, show a hint
    // with clickable task-phrase examples plus a few starting points.
    function emptyState() {
      box.className = 'search-results open';
      box.innerHTML = '<div class="search-hint">Try a task, not just a name &mdash; e.g. '
        + '<a href="#" data-q="monthly mortgage payment">monthly mortgage payment</a>, '
        + '<a href="#" data-q="calculate my bmi">calculate my bmi</a>, or '
        + '<a href="#" data-q="mortgage payoff">mortgage payoff</a>.</div>'
        + '<div class="search-start">Start with: '
        + '<a href="./mortgage-calculator.html">Mortgage Calculator</a> &middot; '
        + '<a href="./bmi-calculator.html">BMI Calculator</a> &middot; '
        + '<a href="./sip-calculator.html">SIP Calculator</a> &middot; '
        + '<a href="./dscr-calculator.html">DSCR Calculator</a> &middot; '
        + '<a href="./compound-interest-calculator.html">Compound Interest Calculator</a></div>';
    }
    function renderSearch() {
      var cat = catSel ? catSel.value : '';
      if (!input.value.trim()) { emptyState(); return; }
      var res = searchCalcs(input.value, FIGUREQUICK_CALCULATORS, cat);
      if (!res.length) {
        box.className = 'search-results open';
        box.innerHTML = '<div class="none">No calculators found for &ldquo;' + esc(input.value) + '&rdquo;'
          + (cat ? ' in ' + esc(cat) : '') + '. Try fewer words, or clear the category filter.</div>';
        return;
      }
      box.className = 'search-results open';
      box.innerHTML = res.map(resultLink).join('');
    }
    if (input && box) {
      input.addEventListener('input', renderSearch);
      input.addEventListener('focus', function () { if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; } if (!input.value.trim()) emptyState(); });
      input.addEventListener('blur', function () { hideTimer = setTimeout(function () { box.className = 'search-results'; box.innerHTML = ''; }, 150); });
      // Clicking a task-phrase example fills the box and runs the search.
      box.addEventListener('click', function (e) {
        var t = e.target && e.target.getAttribute ? e.target.getAttribute('data-q') : null;
        if (t) { e.preventDefault(); if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; } input.value = t; renderSearch(); input.focus(); }
      });
      input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') {
          var res = searchCalcs(input.value, FIGUREQUICK_CALCULATORS, catSel ? catSel.value : '');
          if (res.length) window.location.href = res[0].u;
        }
      });
      // Support ?q= deep links (e.g. from the WebSite SearchAction in the
      // homepage JSON-LD): pre-fill the search box and run the search on
      // page load. Reuses the input handler above; no visible UI change.
      var qParam = new URLSearchParams(window.location.search).get('q');
      if (qParam) { input.value = qParam; input.dispatchEvent(new Event('input')); }
    }
    // Progressive disclosure (Viberank B): category pages show the first 15
    // calculators; this button reveals the rest (already in the HTML).
    document.querySelectorAll('.show-all-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var list = document.getElementById('nicheList') || document.querySelector('.niche-list');
        if (!list) return;
        var expanded = list.classList.toggle('expanded');
        btn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
        btn.textContent = expanded ? 'Show fewer calculators' : btn.getAttribute('data-label');
      });
    });
  });
}
if (typeof module !== 'undefined') { module.exports = { searchCalcs: searchCalcs, calcNew: calcNew, calcInput: calcInput, calcEquals: calcEquals, FIGUREQUICK_CALCULATORS: FIGUREQUICK_CALCULATORS }; }

// GA4 tracking for the homepage + all-calculators page (loaded with defer, so the DOM is parsed):
// share buttons push result_shared + share_network; the white-label promo button pushes whitelabel_cta_click.
// (Calculator pages wire the same events in their inline template script; the chart page wires them in app.js.)
(function(){function push(ev,net){try{window.dataLayer=window.dataLayer||[];var o={event:ev};if(net){o.share_network=net;}window.dataLayer.push(o);}catch(_){}}function notify(p){try{var b=JSON.stringify(p);if(navigator.sendBeacon){navigator.sendBeacon('/.netlify/functions/notify-engagement',b);}else if(window.fetch){fetch('/.netlify/functions/notify-engagement',{method:'POST',headers:{'Content-Type':'application/json'},body:b,keepalive:true}).catch(function(){});}}catch(_){}}
document.querySelectorAll('[data-share]').forEach(function(a){a.addEventListener('click',function(){push('result_shared',a.getAttribute('data-share'));notify({event:'share',slug:'index',network:a.getAttribute('data-share'),pageTitle:document.title});});});
document.querySelectorAll('[data-wl-cta]').forEach(function(a){a.addEventListener('click',function(){push('whitelabel_cta_click');});});})();