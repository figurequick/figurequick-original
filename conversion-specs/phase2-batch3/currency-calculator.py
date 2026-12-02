SPEC = {
 'slug': 'currency-calculator',
 'title': 'Currency Calculator',
 'desc': 'Convert any amount between 20 major currencies with live exchange rates, or type in your rate. See the converted amount, the rate used, and the inverse rate.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Convert money between 20 major currencies using live exchange rates, or type your own rate.',
 'fields': [
   {'id': 'amount', 'label': 'Amount', 'value': '100'},
   {'id': 'from', 'label': 'From currency', 'type': 'select', 'value': 'USD', 'options': [['USD', 'USD — US Dollar'], ['EUR', 'EUR — Euro'], ['GBP', 'GBP — British Pound'], ['JPY', 'JPY — Japanese Yen'], ['CAD', 'CAD — Canadian Dollar'], ['AUD', 'AUD — Australian Dollar'], ['CHF', 'CHF — Swiss Franc'], ['CNY', 'CNY — Chinese Yuan'], ['INR', 'INR — Indian Rupee'], ['MXN', 'MXN — Mexican Peso'], ['BRL', 'BRL — Brazilian Real'], ['KRW', 'KRW — South Korean Won'], ['SEK', 'SEK — Swedish Krona'], ['NOK', 'NOK — Norwegian Krone'], ['NZD', 'NZD — New Zealand Dollar'], ['SGD', 'SGD — Singapore Dollar'], ['HKD', 'HKD — Hong Kong Dollar'], ['ZAR', 'ZAR — South African Rand'], ['AED', 'AED — UAE Dirham'], ['THB', 'THB — Thai Baht']]},
   {'id': 'to', 'label': 'To currency', 'type': 'select', 'value': 'EUR', 'options': [['USD', 'USD — US Dollar'], ['EUR', 'EUR — Euro'], ['GBP', 'GBP — British Pound'], ['JPY', 'JPY — Japanese Yen'], ['CAD', 'CAD — Canadian Dollar'], ['AUD', 'AUD — Australian Dollar'], ['CHF', 'CHF — Swiss Franc'], ['CNY', 'CNY — Chinese Yuan'], ['INR', 'INR — Indian Rupee'], ['MXN', 'MXN — Mexican Peso'], ['BRL', 'BRL — Brazilian Real'], ['KRW', 'KRW — South Korean Won'], ['SEK', 'SEK — Swedish Krona'], ['NOK', 'NOK — Norwegian Krone'], ['NZD', 'NZD — New Zealand Dollar'], ['SGD', 'SGD — Singapore Dollar'], ['HKD', 'HKD — Hong Kong Dollar'], ['ZAR', 'ZAR — South African Rand'], ['AED', 'AED — UAE Dirham'], ['THB', 'THB — Thai Baht']]},
   {'id': 'rate', 'label': 'Exchange rate (1 From = ? To)', 'value': '1'},
 ],
 'custom_body': '''<form id="calcForm" onsubmit="return false;">
<table class="calc-form">
<tr><td><label for="amount">Amount</label></td><td><input type="number" id="amount" data-f="num" value="100" step="any"></td></tr>
<tr><td><label for="from">From currency</label></td><td><select id="from" data-f="str"><option value="USD" selected>USD — US Dollar</option><option value="EUR">EUR — Euro</option><option value="GBP">GBP — British Pound</option><option value="JPY">JPY — Japanese Yen</option><option value="CAD">CAD — Canadian Dollar</option><option value="AUD">AUD — Australian Dollar</option><option value="CHF">CHF — Swiss Franc</option><option value="CNY">CNY — Chinese Yuan</option><option value="INR">INR — Indian Rupee</option><option value="MXN">MXN — Mexican Peso</option><option value="BRL">BRL — Brazilian Real</option><option value="KRW">KRW — South Korean Won</option><option value="SEK">SEK — Swedish Krona</option><option value="NOK">NOK — Norwegian Krone</option><option value="NZD">NZD — New Zealand Dollar</option><option value="SGD">SGD — Singapore Dollar</option><option value="HKD">HKD — Hong Kong Dollar</option><option value="ZAR">ZAR — South African Rand</option><option value="AED">AED — UAE Dirham</option><option value="THB">THB — Thai Baht</option></select></td></tr>
<tr><td><label for="to">To currency</label></td><td><select id="to" data-f="str"><option value="USD">USD — US Dollar</option><option value="EUR" selected>EUR — Euro</option><option value="GBP">GBP — British Pound</option><option value="JPY">JPY — Japanese Yen</option><option value="CAD">CAD — Canadian Dollar</option><option value="AUD">AUD — Australian Dollar</option><option value="CHF">CHF — Swiss Franc</option><option value="CNY">CNY — Chinese Yuan</option><option value="INR">INR — Indian Rupee</option><option value="MXN">MXN — Mexican Peso</option><option value="BRL">BRL — Brazilian Real</option><option value="KRW">KRW — South Korean Won</option><option value="SEK">SEK — Swedish Krona</option><option value="NOK">NOK — Norwegian Krone</option><option value="NZD">NZD — New Zealand Dollar</option><option value="SGD">SGD — Singapore Dollar</option><option value="HKD">HKD — Hong Kong Dollar</option><option value="ZAR">ZAR — South African Rand</option><option value="AED">AED — UAE Dirham</option><option value="THB">THB — Thai Baht</option></select></td></tr>
<tr><td><label for="rate">Exchange rate (1 From = ? To)</label></td><td><input type="number" id="rate" data-f="num" value="1" step="any"></td></tr>
</table>
<button type="button" class="calc-btn" id="calcBtn">Calculate</button>
<button type="button" class="calc-btn secondary" id="clearBtn">Clear</button>
</form>
<div class="calc-results" id="results"></div>
<p class="gen-note">Exchange rates load automatically when the page opens. If they do not load, type the rate into the rate field yourself.</p>''',
 'custom_script': r'''
function calc(inp){
  var converted = inp.amount * inp.rate;
  var inv = inp.rate === 0 ? 0 : 1 / inp.rate;
  return [['Converted amount (' + inp.to + ')', num(converted, 2)],
          ['Exchange rate (1 ' + inp.from + ' = ? ' + inp.to + ')', num(inp.rate, 4)],
          ['Inverse rate (1 ' + inp.to + ' = ? ' + inp.from + ')', num(inv, 4)]];
}
var FX = { rates: null };
function fxUpdateRate(){
  if (!FX.rates) return;
  var fromEl = document.getElementById('from');
  var toEl = document.getElementById('to');
  var rateEl = document.getElementById('rate');
  if (!fromEl || !toEl || !rateEl) return;
  var f = FX.rates[fromEl.value], t = FX.rates[toEl.value];
  if (!f || !t) return;
  rateEl.value = (t / f).toFixed(6);
}
if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', function(){
    var calcBtn = document.getElementById('calcBtn');
    function refresh(){ if (calcBtn) calcBtn.click(); }
    var fromEl = document.getElementById('from');
    var toEl = document.getElementById('to');
    if (fromEl) fromEl.addEventListener('change', function(){ fxUpdateRate(); refresh(); });
    if (toEl) toEl.addEventListener('change', function(){ fxUpdateRate(); refresh(); });
    if (typeof fetch !== 'undefined') {
      fetch('https://open.er-api.com/v6/latest/USD')
        .then(function(r){ return r.json(); })
        .then(function(d){
          if (d && d.result === 'success' && d.rates) { FX.rates = d.rates; fxUpdateRate(); refresh(); }
        })
        .catch(function(){ /* rates unavailable: the rate field stays editable for manual entry */ });
    }
  });
}
if (typeof module !== 'undefined' && typeof calc !== 'undefined') { module.exports = { calc: calc }; }

function money(v){ return '$' + Number(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}); }
function num(v, d){ if(d===undefined) d=2; return Number(v).toLocaleString('en-US',{minimumFractionDigits:d, maximumFractionDigits:d}); }
function num0(v){ return Number(v).toLocaleString('en-US',{maximumFractionDigits:0}); }
function pct(v, d){ if(d===undefined) d=2; return num(v, d) + '%'; }
function parseDate(s){ var p = String(s).split('-'); return new Date(+p[0], +p[1]-1, +p[2]); }
function fmtDate(d){ return d.toLocaleDateString('en-US',{year:'numeric', month:'long', day:'numeric'}); }
function addDays(d, n){ var r = new Date(d); r.setDate(r.getDate()+n); return r; }
function daysBetween(a, b){ return Math.round((b - a) / 86400000); }
function renderOut(out){
  var html = '';
  out.forEach(function(pair){
    var label = pair[0], v = pair[1];
    if (v && typeof v === 'object' && v.table){
      html += '<div class="res-line"><b>' + label + '</b></div><table><tr>' +
        v.table.headers.map(function(h){ return '<th>'+h+'</th>'; }).join('') + '</tr>' +
        v.table.rows.map(function(r){ return '<tr>' + r.map(function(c){ return '<td>'+c+'</td>'; }).join('') + '</tr>'; }).join('') + '</table>';
    } else {
      html += '<div class="res-line">' + label + ': <b>' + v + '</b></div>';
    }
  });
  return html;
}
if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', function(){
    var btn = document.getElementById('calcBtn');
    function run(){
      var inp = {};
      document.querySelectorAll('#calcForm [data-f]').forEach(function(el){
        var t = el.getAttribute('data-f');
        if (t === 'str') inp[el.id] = el.value;
        else inp[el.id] = parseFloat(el.value);
      });
      try {
        var out = calc(inp);
        document.getElementById('results').innerHTML = renderOut(out);
      } catch(e){
        document.getElementById('results').innerHTML = '<div class="res-line">Please check your inputs.</div>';
      }
    }
    var unitSel = document.getElementById('unitSel');
    function applyUnits(){
      if(!unitSel) return;
      var u = unitSel.value;
      document.querySelectorAll('#calcForm tr[data-grp]').forEach(function(tr){
        tr.style.display = (tr.getAttribute('data-grp') === u) ? '' : 'none';
      });
    }
    if (unitSel) { unitSel.addEventListener('change', function(){ applyUnits(); run(); }); applyUnits(); }
    if (btn) btn.addEventListener('click', run);
    var clr = document.getElementById('clearBtn');
    if (clr) clr.addEventListener('click', function(){ document.getElementById('results').innerHTML = ''; });
    run();
  });
}
if (typeof module !== 'undefined' && typeof calc !== 'undefined') { module.exports = { calc: calc }; }
''',
 'how': '''<p>Converting money is one multiplication: the amount times the exchange rate. The exchange rate tells you how many units of the second currency one unit of the first currency buys, so 100 US dollars at a rate of 0.92 becomes 92 euros. The calculator also shows the inverse rate, which is the same exchange quoted the other way round — how many dollars one euro buys.</p>
<p>The rate field fills itself in. When the page opens it fetches current exchange rates from a free public rate service, and whenever you change either currency it works out the rate between the two from those fetched rates, which are all quoted against the US dollar. You can also type a rate in yourself: use your bank's rate, a card provider's rate, or any rate you want to test, and the calculator will use exactly the number in the field.</p>
<p>Rates move during the day, so treat every conversion as an estimate. Banks and card providers usually add their own margin or fee on top of the market rate, so the amount that actually lands in the other currency can be a little less than the calculator shows. If the rate service cannot be reached, the rate field simply stays at 1 and waits for you to type a rate in — the calculator still works.</p>
<p>Example: Using a manually entered rate of 0.92 euros per dollar, $100 converts to 92.00 euros (the inverse rate is 1.0870 dollars per euro).</p>''',
 'test': [
   {'inp': {'amount': 100, 'from': 'USD', 'to': 'EUR', 'rate': 0.92},
    'expect': [['Converted amount (EUR)', '92.00'], ['Exchange rate (1 USD = ? EUR)', '0.9200'], ['Inverse rate (1 EUR = ? USD)', '1.0870']]},
   {'inp': {'amount': 50, 'from': 'EUR', 'to': 'USD', 'rate': 1.27},
    'expect': [['Converted amount (USD)', '63.50'], ['Exchange rate (1 EUR = ? USD)', '1.2700'], ['Inverse rate (1 USD = ? EUR)', '0.7874']]},
   {'inp': {'amount': 250, 'from': 'USD', 'to': 'JPY', 'rate': 159.78},
    'expect': [['Converted amount (JPY)', '39,945.00'], ['Exchange rate (1 USD = ? JPY)', '159.7800'], ['Inverse rate (1 JPY = ? USD)', '0.0063']]},
 ],
}

CATKEY = 'ecommerce'
