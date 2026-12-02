SPEC = {
 'slug': 'derivative-calculator', 'title': 'Derivative Calculator',
 'seo_title': 'Derivative Calculator - Differentiate f(x) (2026)',
 'desc': 'Free derivative calculator: find the derivative of f(x) at a point with the central difference method. Supports sin, cos, tan, log, powers, and e^x.',
 'catname': 'Math Calculators', 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the derivative of f(x) at a point with the central difference method.',
 'fields': [{'id': 'fx', 'label': 'Function f(x)', 'type': 'text', 'value': 'x^2'}, {'id': 'a', 'label': 'Point a (find f\'(a))', 'value': '3'}],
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
  var a = parseFloat(inp.a);
  if (isNaN(a)) return [['Result', 'Enter a valid point']];
  var f;
  try { f = makeFn(inp.fx); } catch (e) { return [['Result', 'Could not read that function - check the formula']]; }
  var h = 0.00001, d;
  try {
    var up = f(a + h), dn = f(a - h);
    if (!isFinite(up) || !isFinite(dn)) return [['Result', 'The function is undefined near this point']];
    d = (up - dn) / (2 * h);
  } catch (e) { return [['Result', 'Could not evaluate that function - check the formula']]; }
  if (!isFinite(d)) return [['Result', 'The derivative is undefined at this point']];
  return [["Derivative f'(a)", num(d, 4)],
          ['Method', 'Central difference (h = 0.00001)']];
}
''',
 'how': '''<p>The derivative of f(x) at a point is the slope of the curve there — how fast the function is changing at that exact x. This calculator works it out numerically with the central difference method: it evaluates the function a tiny step above and below the point (h = 0.00001) and divides the difference by the width of the step, which is the slope of the line joining those two nearby points.</p>
<p>Trigonometry here uses radians, which is the standard for calculus: sin(x) completes one full wave from 0 to about 6.28 (2&pi;). Type the function with x as the variable — x^2, sin(x), e^x — using * for multiplication and ^ for powers. The calculator understands sin, cos, tan, log (base 10), ln (natural log), sqrt, abs, exp, pi, and e.</p>
<p>A positive derivative means the function is rising at that point; a negative one means it is falling; zero means it is momentarily flat — the top of a hill or the bottom of a valley. The derivative of x^2 is 2x, so at x = 3 the slope is 6, and at x = 0 it is 0, which is the bottom of the parabola. A derivative only exists where the curve is smooth: at a sharp corner or a break, like 1/x at x = 0, there is no single slope to find.</p><p>Worked example: the derivative of x^2 at x = 3 is <b>6.0000</b>, and the derivative of sin(x) at x = 0 is <b>1.0000</b> — the sine curve rises at 45 degrees as it crosses the origin.</p>''',
 'test': [{'inp': {'fx': 'x^2', 'a': 3},
           'expect': [["Derivative f'(a)", '6.0000'], ['Method', 'Central difference (h = 0.00001)']]},
          {'inp': {'fx': 'sin(x)', 'a': 0},
           'expect': [["Derivative f'(a)", '1.0000'], ['Method', 'Central difference (h = 0.00001)']]},
          {'inp': {'fx': 'e^x', 'a': 0},
           'expect': [["Derivative f'(a)", '1.0000'], ['Method', 'Central difference (h = 0.00001)']]}],
}

CATKEY = 'ecommerce'
