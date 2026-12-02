SPEC = {
 'slug': 'binary-calculator',
 'title': 'Binary Calculator',
 'desc': 'Convert decimal numbers to binary and binary numbers back to decimal, with a check that binary input uses only 0s and 1s.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Convert between decimal and binary in either direction.',
 'fields': [
   {'id': 'number', 'label': 'Number', 'type': 'text', 'value': '42'},
   {'id': 'direction', 'label': 'Direction', 'type': 'select', 'value': 'dec2bin', 'options': [['dec2bin', 'Decimal to Binary'], ['bin2dec', 'Binary to Decimal']]},
 ],
 'js': r'''function calc(inp){
  if(inp.direction === 'bin2dec'){
    var s = String(inp.number).trim();
    if(!/^[01]+$/.test(s)){ return [['Result', 'Invalid binary number: use only 0s and 1s']]; }
    return [['Result', num0(parseInt(s, 2))]];
  }
  var d = parseInt(inp.number, 10);
  if(isNaN(d)){ return [['Result', 'Invalid decimal number']]; }
  return [['Result', d.toString(2)]];
}''',
 'how': '''<p>Binary is the base-2 number system computers use, with only the digits 0 and 1. Each place in a binary number is worth twice the place to its right, just as each place in decimal is worth ten times the place to its right. So the binary number 1010 means 8 + 0 + 2 + 0, which is 10 in decimal.</p>
<p>To convert decimal to binary, repeatedly divide by 2 and read the remainders backwards. To convert binary to decimal, add up the place values of every 1 bit. This calculator does both directions: choose decimal to binary and enter an ordinary number, or choose binary to decimal and enter a string of 0s and 1s.</p>
<p>If the binary input contains any digit other than 0 or 1, the calculator says so instead of guessing. That check matters because a single wrong digit, like a 2 in 102, is not a binary number at all and has no decimal value.</p>
<p>Example: Converting the decimal number 42 to binary gives 101010.</p>''',
 'test': [
   {'inp': {'number': '42', 'direction': 'dec2bin'},
    'expect': [['Result', '101010']]},
   {'inp': {'number': '1010', 'direction': 'bin2dec'},
    'expect': [['Result', '10']]},
   {'inp': {'number': '102', 'direction': 'bin2dec'},
    'expect': [['Result', 'Invalid binary number: use only 0s and 1s']]},
   {'inp': {'number': '255', 'direction': 'dec2bin'},
    'expect': [['Result', '11111111']]},
 ],
}

CATKEY = 'ecommerce'
