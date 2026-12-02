SPEC = {
 'slug': 'integral-calculator', 'title': 'Integral Calculator',
 'seo_title': 'Integral Calculator - Definite Integrals (2026)',
 'desc': 'Free integral calculator: work out the definite integral of f(x) from a to b with Simpson\'s rule. Supports sin, cos, tan, log, powers, and e^x.',
 'catname': 'Math Calculators', 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Work out the definite integral of f(x) from a to b with Simpson\'s rule.',
 'fields': [{'id': 'fx', 'label': 'Function f(x)', 'type': 'text', 'value': 'x^2'}, {'id': 'a', 'label': 'Lower limit a', 'value': '0'}, {'id': 'b', 'label': 'Upper limit b', 'value': '1'}],
 'js': r'''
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
function calc(inp){
  var a = parseFloat(inp.a), b = parseFloat(inp.b);
  if (isNaN(a) || isNaN(b)) return [['Result', 'Enter valid limits']];
  if (a === b) return [['Definite Integral', '0.0000'], ['Method', "Simpson's rule (1000 intervals)"]];
  var f;
  try { f = makeFn(inp.fx); } catch (e) { return [['Result', 'Could not read that function - check the formula']]; }
  var n = 1000, h = (b - a) / n, s = 0, ok = false;
  try {
    var fa = f(a), fb = f(b);
    if (!isFinite(fa) || !isFinite(fb)) return [['Result', 'The function is undefined at one of the limits']];
    s = fa + fb;
    for (var i = 1; i < n; i++){
      var v = f(a + i * h);
      if (!isFinite(v)) return [['Result', 'The function is undefined inside this range']];
      s += (i % 2 ? 4 : 2) * v;
    }
    ok = true;
  } catch (e) { return [['Result', 'Could not evaluate that function - check the formula']]; }
  if (!ok) return [['Result', 'Could not evaluate that function - check the formula']];
  return [['Definite Integral', num(s * h / 3, 4)],
          ['Method', "Simpson's rule (1000 intervals)"]];
}
''',
 'how': '''<p>A definite integral measures the area under the curve of f(x) between two limits, a and b — the total accumulation of the function over that stretch. It is written with the integral sign and the limits, and this calculator works it out numerically with Simpson's rule, which fits a parabola through every three neighbouring points and adds up the pieces. With 1000 intervals the answer is accurate to four decimal places for the smooth functions people usually integrate.</p>
<p>Trigonometry here uses radians, which is the standard for calculus: sin(x) completes one full wave from 0 to about 6.28 (2&pi;). Type the function with x as the variable — x^2, sin(x), 1/x — using * for multiplication and ^ for powers. The calculator understands sin, cos, tan, log (base 10), ln (natural log), sqrt, abs, exp, pi, and e.</p>
<p>An integral can be negative: if the curve sits below the x-axis, the signed area counts against the parts above it, so the integral of sin(x) from 0 to 2&pi; is zero — the two humps cancel exactly. The integral of a rate of change is the total change, which is why integrating a speed curve gives distance travelled, and integrating a marginal-cost curve gives total cost.</p><p>Worked example: the integral of x^2 from 0 to 1 is <b>0.3333</b> — one third, exactly the area under the parabola. The integral of sin(x) from 0 to &pi; is <b>2.0000</b>.</p>''',
 'test': [{'inp': {'fx': 'x^2', 'a': 0, 'b': 1},
           'expect': [['Definite Integral', '0.3333'], ['Method', "Simpson's rule (1000 intervals)"]]},
          {'inp': {'fx': 'sin(x)', 'a': 0, 'b': 3.1416},
           'expect': [['Definite Integral', '2.0000'], ['Method', "Simpson's rule (1000 intervals)"]]},
          {'inp': {'fx': 'x^3', 'a': 0, 'b': 2},
           'expect': [['Definite Integral', '4.0000'], ['Method', "Simpson's rule (1000 intervals)"]]}],
}

CATKEY = 'ecommerce'
