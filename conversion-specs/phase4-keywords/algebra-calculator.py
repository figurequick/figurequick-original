SPEC = {
 'slug': 'algebra-calculator', 'title': 'Algebra Calculator',
 'seo_title': 'Algebra Calculator - Solve Linear & Quadratic Equations (2026)',
 'desc': 'Free algebra calculator: solve linear equations (ax + b = 0) and quadratic equations (ax squared + bx + c = 0) with the discriminant and steps shown.',
 'catname': 'Math Calculators', 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Solve linear and quadratic equations — roots, discriminant, and steps.',
 'fields': [{'id': 'type', 'label': 'Equation type', 'type': 'select', 'value': 'quadratic', 'options': [['quadratic', 'Quadratic: ax squared + bx + c = 0'], ['linear', 'Linear: ax + b = 0']]}, {'id': 'a', 'label': 'Coefficient a', 'value': '1'}, {'id': 'b', 'label': 'Coefficient b', 'value': '-3'}, {'id': 'c', 'label': 'Coefficient c', 'value': '2'}],
 'js': r'''
function fmtNum(v){ var s = num(Math.abs(v), 2); return s.replace(/\.00$/, ''); }
function fmtEq(a, b){
  var s = (a === 1) ? 'x' : (a === -1 ? '-x' : fmtNum(a) + 'x');
  s += (b >= 0 ? ' + ' : ' - ') + fmtNum(b);
  return s + ' = 0';
}
function calc(inp){
  var a = Number(inp.a), b = Number(inp.b), c = Number(inp.c);
  if (isNaN(a) || isNaN(b) || isNaN(c)) return [['Result', 'Enter valid numbers']];
  if (inp.type === 'linear') {
    if (a === 0) {
      if (b === 0) return [['Result', 'Every value of x is a solution']];
      return [['Result', 'No solution']];
    }
    var x = -b / a;
    return [['Equation', fmtEq(a, b)],
            ['Solution', 'x = ' + num(x, 2)],
            ['Working', 'x = -b / a = ' + num(-b, 2) + ' / ' + num(a, 2) + ' = ' + num(x, 2)]];
  }
  if (a === 0) {
    if (b === 0) return [['Result', c === 0 ? 'Every value of x is a solution' : 'No solution']];
    var xl = -c / b;
    return [['Equation', fmtEq(b, c)],
            ['Solution', 'x = ' + num(xl, 2)],
            ['Working', 'a is 0, so this is the linear equation ' + fmtEq(b, c)]];
  }
  var d = b * b - 4 * a * c;
  if (d < 0) return [['Discriminant', num(d, 2)], ['Result', 'No real roots (discriminant is negative)']];
  var r1 = (-b + Math.sqrt(d)) / (2 * a);
  var r2 = (-b - Math.sqrt(d)) / (2 * a);
  return [['Discriminant', num(d, 2)], ['Root 1', num(r1, 2)], ['Root 2', num(r2, 2)]];
}
''',
 'how': '''<p>An algebra equation asks for the values of x that make both sides equal. A linear equation, ax + b = 0, has one solution: move b to the other side and divide by a, so x = &minus;b / a. A quadratic equation, ax&sup2; + bx + c = 0, is solved with the quadratic formula: x = (&minus;b &plusmn; &radic;(b&sup2; &minus; 4ac)) / 2a.</p>
<p>The part under the square root, b&sup2; &minus; 4ac, is the discriminant, and it tells you what kind of roots to expect before you finish. A positive discriminant means two different real roots; zero means exactly one repeated root; a negative discriminant means no real roots, because you cannot take the square root of a negative number in ordinary arithmetic.</p>
<p>If the quadratic coefficient a is 0, the equation is not quadratic at all — it is the linear equation bx + c = 0, and this calculator solves it as one. Likewise a linear equation with a = 0 has either no solution or every value of x as a solution, depending on b.</p><p>Worked example: x&sup2; &minus; 3x + 2 = 0 has a discriminant of <b>1.00</b> and roots <b>2.00</b> and <b>1.00</b>. And 2x + 4 = 0 has the single solution <b>x = -2.00</b>.</p>''',
 'test': [{'inp': {'type': 'linear', 'a': 2, 'b': 4, 'c': 0},
           'expect': [['Equation', '2x + 4 = 0'], ['Solution', 'x = -2.00'], ['Working', 'x = -b / a = -4.00 / 2.00 = -2.00']]},
          {'inp': {'type': 'linear', 'a': 3, 'b': -9, 'c': 0},
           'expect': [['Equation', '3x - 9 = 0'], ['Solution', 'x = 3.00'], ['Working', 'x = -b / a = 9.00 / 3.00 = 3.00']]},
          {'inp': {'type': 'quadratic', 'a': 1, 'b': -3, 'c': 2},
           'expect': [['Discriminant', '1.00'], ['Root 1', '2.00'], ['Root 2', '1.00']]},
          {'inp': {'type': 'quadratic', 'a': 1, 'b': 2, 'c': 1},
           'expect': [['Discriminant', '0.00'], ['Root 1', '-1.00'], ['Root 2', '-1.00']]},
          {'inp': {'type': 'quadratic', 'a': 1, 'b': 0, 'c': 1},
           'expect': [['Discriminant', '-4.00'], ['Result', 'No real roots (discriminant is negative)']]}],
}

CATKEY = 'ecommerce'
