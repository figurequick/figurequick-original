SPEC = {
 'slug': 'prime-factorization-calculator',
 'title': 'Prime Factorization Calculator',
 'desc': 'Break a whole number down into its prime factors, shown as a product of prime numbers.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Find the prime factors of any whole number.',
 'fields': [
   {'id': 'number', 'label': 'Number', 'value': '60'},
 ],
 'js': r'''function calc(inp){
  var n = Number(inp.number);
  if(isNaN(n) || n < 2 || Math.floor(n) !== n){ return [['Result', 'Enter a whole number of 2 or more']]; }
  var factors = [], d = 2, m = n;
  while(d * d <= m){ while(m % d === 0){ factors.push(d); m = m / d; } d++; }
  if(m > 1){ factors.push(m); }
  return [['Prime factorization', factors.join(' \u00d7 ')], ['Number of prime factors', num0(factors.length)]];
}''',
 'how': '''<p>Prime factorization splits a whole number into prime numbers that multiply together to make it. A prime number has only two divisors, 1 and itself, so it cannot be broken down any further. Every whole number greater than 1 has exactly one prime factorization, up to the order of the factors.</p>
<p>The usual way to find it is trial division: divide by 2 as many times as possible, then by 3, then by 5, and so on, keeping each divisor that divides evenly. When the remaining number is itself prime, it is the last factor. For 60, dividing by 2 twice leaves 15, dividing by 3 leaves 5, and 5 is prime, so 60 = 2 x 2 x 3 x 5.</p>
<p>Prime factors are the building blocks behind greatest common divisors and least common multiples. If two numbers share prime factors, those shared factors make up their greatest common divisor, which is how fractions get reduced to lowest terms.</p>
<p>Example: The prime factorization of 60 is 2 × 2 × 3 × 5 — four prime factors in total.</p>''',
 'test': [
   {'inp': {'number': 60},
    'expect': [['Prime factorization', '2 \u00d7 2 \u00d7 3 \u00d7 5'], ['Number of prime factors', '4']]},
   {'inp': {'number': 97},
    'expect': [['Prime factorization', '97'], ['Number of prime factors', '1']]},
   {'inp': {'number': 12},
    'expect': [['Prime factorization', '2 \u00d7 2 \u00d7 3'], ['Number of prime factors', '3']]},
 ],
}

CATKEY = 'ecommerce'
