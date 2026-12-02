SPEC = {
 'slug': 'big-number-calculator',
 'title': 'Big Number Calculator',
 'desc': 'Add, subtract, and multiply very large whole numbers exactly, with no rounding or float errors.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Add, subtract, and multiply huge whole numbers exactly.',
 'fields': [
   {'id': 'a', 'label': 'First number', 'type': 'text', 'value': '12345678901234567890'},
   {'id': 'b', 'label': 'Second number', 'type': 'text', 'value': '98765432109876543210'},
 ],
 'js': r'''function calc(inp){
  var a, b;
  try { a = BigInt(String(inp.a).trim()); b = BigInt(String(inp.b).trim()); }
  catch(e){ return [['Result', 'Enter valid whole numbers']]; }
  return [['Sum', (a + b).toString()], ['Difference', (a - b).toString()], ['Product', (a * b).toString()]];
}''',
 'how': '''<p>Ordinary calculators store numbers as floating point values, which only hold about 15 to 16 exact digits. Past that, the last digits get rounded off, so adding two 20-digit numbers can quietly give a wrong answer. This calculator uses exact integer arithmetic, so every digit of the result is correct no matter how large the inputs are.</p>
<p>Enter two whole numbers and it returns their sum, their difference, and their product, each as an exact string of digits. The difference is the first number minus the second, so it can be negative when the second number is larger.</p>
<p>A practical use is checking arithmetic on numbers too big for a phone calculator, like national debt figures, astronomical distances in meters, or long serial and account numbers that need adding up without losing a digit.</p>
<p>Example: Adding 99,999,999,999,999,999,999 and 1 gives exactly 100,000,000,000,000,000,000 — a result a floating-point calculator would round off, but this one gets every digit right.</p>''',
 'test': [
   {'inp': {'a': '12345678901234567890', 'b': '98765432109876543210'},
    'expect': [['Sum', '111111111011111111100'], ['Difference', '-86419753208641975320'], ['Product', '1219326311370217952237463801111263526900']]},
   {'inp': {'a': '99999999999999999999', 'b': '1'},
    'expect': [['Sum', '100000000000000000000'], ['Difference', '99999999999999999998'], ['Product', '99999999999999999999']]},
 ],
}

CATKEY = 'ecommerce'
