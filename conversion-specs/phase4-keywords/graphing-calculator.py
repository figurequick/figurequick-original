SPEC = {
 'slug': 'graphing-calculator', 'title': 'Graphing Calculator',
 'seo_title': 'Graphing Calculator - Plot f(x) Online (2026)',
 'desc': 'Free graphing calculator: plot f(x) on a graph with an adjustable x-range. Supports sin, cos, tan, log, square roots, powers, and e^x — no sign-up.',
 'catname': 'Math Calculators', 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Plot any function f(x) on a graph — set the x-range and see the curve.',
 'custom_body': '''<form id="calcForm" onsubmit="return false;">
<table class="calc-form">
<tr><td><label for="fx">Function f(x)</label></td><td><input type="text" id="fx" data-f="str" value="x^2"></td></tr>
<tr><td><label for="xmin">X minimum</label></td><td><input type="number" id="xmin" data-f="num" value="-10" step="any"></td></tr>
<tr><td><label for="xmax">X maximum</label></td><td><input type="number" id="xmax" data-f="num" value="10" step="any"></td></tr>
</table>
<button type="button" class="calc-btn" id="calcBtn">Plot Graph</button>
<button type="button" class="calc-btn secondary" id="clearBtn">Clear</button>
</form>
<canvas id="graphCanvas" width="600" height="400" style="width:100%;max-width:600px;height:400px;border:1px solid #d0d7de;border-radius:8px;background:#fff"></canvas>
<div class="calc-results" id="results"></div>
<p class="gen-note">Type the function with x as the variable, for example x^2, sin(x), or 2*x+1. Use * for multiplication and ^ for powers. Trigonometry uses radians.</p>''',
 'custom_script': r'''
function makeFn(expr){
  var s = String(expr).trim();
  if (!s) throw new Error('empty');
  if (!/^[\d\s+\-*/().%^a-z]+$/i.test(s)) throw new Error('bad characters');
  var words = s.match(/[a-z]+/gi) || [];
  var ok = ['sin','cos','tan','log','ln','sqrt','abs','exp','pi','e','x'];
  for (var i = 0; i < words.length; i++) { if (ok.indexOf(words[i].toLowerCase()) === -1) throw new Error('unknown function'); }
  s = s.replace(/\^/g, '**')
       .replace(/\bpi\b/gi, 'Math.PI')
       .replace(/\be\b/gi, 'Math.E')
       .replace(/\bsin\(/gi, 'Math.sin(')
       .replace(/\bcos\(/gi, 'Math.cos(')
       .replace(/\btan\(/gi, 'Math.tan(')
       .replace(/\blog\(/gi, 'Math.log10(')
       .replace(/\bln\(/gi, 'Math.log(')
       .replace(/\bsqrt\(/gi, 'Math.sqrt(')
       .replace(/\babs\(/gi, 'Math.abs(')
       .replace(/\bexp\(/gi, 'Math.exp(');
  return Function('x', '"use strict"; return (' + s + ')');
}
function drawPlot(f, xmin, xmax){
  var cv = document.getElementById('graphCanvas');
  if (!cv || !cv.getContext) return;
  var ctx = cv.getContext('2d'), W = 600, H = 400;
  ctx.clearRect(0, 0, W, H);
  var n = 600, pts = [], ymin = Infinity, ymax = -Infinity;
  for (var i = 0; i <= n; i++){
    var x = xmin + (xmax - xmin) * i / n, y;
    try { y = f(x); } catch (e) { y = NaN; }
    if (typeof y !== 'number' || !isFinite(y)) { pts.push(null); continue; }
    pts.push([x, y]);
    if (y < ymin) ymin = y;
    if (y > ymax) ymax = y;
  }
  if (ymin === Infinity) return;
  var pad = (ymax - ymin) * 0.1 || 1;
  ymin -= pad; ymax += pad;
  if (ymin > 0) ymin = 0;
  if (ymax < 0) ymax = 0;
  function px(x){ return (x - xmin) / (xmax - xmin) * W; }
  function py(y){ return H - (y - ymin) / (ymax - ymin) * H; }
  ctx.strokeStyle = '#e5e9ee'; ctx.lineWidth = 1;
  var gx = Math.ceil(xmin), gy = Math.ceil(ymin);
  for (var xg = gx; xg <= xmax; xg++){ ctx.beginPath(); ctx.moveTo(px(xg), 0); ctx.lineTo(px(xg), H); ctx.stroke(); }
  for (var yg = gy; yg <= ymax; yg++){ ctx.beginPath(); ctx.moveTo(0, py(yg)); ctx.lineTo(W, py(yg)); ctx.stroke(); }
  ctx.strokeStyle = '#0f2a44'; ctx.lineWidth = 1.5;
  if (xmin < 0 && xmax > 0){ ctx.beginPath(); ctx.moveTo(px(0), 0); ctx.lineTo(px(0), H); ctx.stroke(); }
  if (ymin < 0 && ymax > 0){ ctx.beginPath(); ctx.moveTo(0, py(0)); ctx.lineTo(W, py(0)); ctx.stroke(); }
  ctx.strokeStyle = '#199d17'; ctx.lineWidth = 2; ctx.beginPath();
  var started = false;
  for (var j = 0; j < pts.length; j++){
    if (!pts[j]) { started = false; continue; }
    var X = px(pts[j][0]), Y = py(pts[j][1]);
    if (!started) { ctx.moveTo(X, Y); started = true; continue; }
    var prev = pts[j - 1];
    if (prev && Math.abs(pts[j][1] - prev[1]) > (ymax - ymin) * 0.5) { ctx.moveTo(X, Y); continue; }
    ctx.lineTo(X, Y);
  }
  ctx.stroke();
}
function calc(inp){
  var xmin = parseFloat(inp.xmin), xmax = parseFloat(inp.xmax);
  if (isNaN(xmin) || isNaN(xmax) || xmin >= xmax) return [['Result', 'X minimum must be less than X maximum']];
  var f;
  try { f = makeFn(inp.fx); } catch (e) { return [['Result', 'Could not plot that function - check the formula']]; }
  var n = 600, lo = Infinity, hi = -Infinity, f0 = NaN, f1 = NaN, any = false;
  for (var i = 0; i <= n; i++){
    var x = xmin + (xmax - xmin) * i / n, y;
    try { y = f(x); } catch (e) { y = NaN; }
    if (typeof y !== 'number' || !isFinite(y)) continue;
    any = true;
    if (y < lo) lo = y;
    if (y > hi) hi = y;
    if (i === 0 && xmin === 0) f0 = y;
  }
  if (!any) return [['Result', 'The function has no values in this range']];
  try { f0 = f(0); } catch (e) { f0 = NaN; }
  try { f1 = f(1); } catch (e) { f1 = NaN; }
  if (typeof document !== 'undefined') drawPlot(f, xmin, xmax);
  return [['f(0)', isFinite(f0) ? num(f0, 4) : 'undefined'],
          ['f(1)', isFinite(f1) ? num(f1, 4) : 'undefined'],
          ['Minimum in range', num(lo, 4)],
          ['Maximum in range', num(hi, 4)]];
}
if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', function(){
    var clr = document.getElementById('clearBtn');
    if (clr) clr.addEventListener('click', function(){
      var cv = document.getElementById('graphCanvas');
      if (cv && cv.getContext) cv.getContext('2d').clearRect(0, 0, 600, 400);
    });
  });
}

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
 'how': '''<p>A graphing calculator turns a formula into a picture: it works out the value of f(x) at hundreds of points across your x-range and joins them into a curve, with the x-axis and y-axis drawn through zero. Enter the function with x as the variable — x^2, sin(x), 2*x+1 — set the x-range, and press Plot Graph. The graph also reports f(0), f(1), and the minimum and maximum values inside the range.</p>
<p>Trigonometry here uses radians, which is the standard for calculus: sin(x) completes one full wave from 0 to about 6.28 (2&pi;). Use * for multiplication and ^ for powers, so x squared is x^2 and two times x is 2*x. The calculator understands sin, cos, tan, log (base 10), ln (natural log), sqrt, abs, exp, pi, and e.</p>
<p>Reading a graph answers questions a single calculation cannot: where the curve crosses the x-axis (the roots), where it peaks or dips, and how fast it grows. A steep section means the function is changing fast there; a flat section means it barely changes. If the curve jumps suddenly — at x = 0 for 1/x, for example — that is a break in the function, not a drawing error.</p><p>Worked example: f(x) = x^2 plotted from &minus;10 to 10 is a parabola with its lowest point at (0, 0). The calculator reports f(0) = <b>0.0000</b>, f(1) = <b>1.0000</b>, a minimum of <b>0.0000</b>, and a maximum of <b>100.0000</b> at the edges of the range.</p>''',
 'test': [{'inp': {'fx': 'x^2', 'xmin': -10, 'xmax': 10},
           'expect': [['f(0)', '0.0000'], ['f(1)', '1.0000'], ['Minimum in range', '0.0000'], ['Maximum in range', '100.0000']]},
          {'inp': {'fx': '2*x+1', 'xmin': -5, 'xmax': 5},
           'expect': [['f(0)', '1.0000'], ['f(1)', '3.0000'], ['Minimum in range', '-9.0000'], ['Maximum in range', '11.0000']]},
          {'inp': {'fx': 'x^3', 'xmin': -2, 'xmax': 2},
           'expect': [['f(0)', '0.0000'], ['f(1)', '1.0000'], ['Minimum in range', '-8.0000'], ['Maximum in range', '8.0000']]}],
}

CATKEY = 'ecommerce'
