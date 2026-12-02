SPEC = {
 'slug': 'hex-calculator',
 'title': 'Hex Calculator',
 'seo_title': 'Hex Calculator — Hexadecimal Converter',
 'desc': 'Convert decimal numbers to hexadecimal and hexadecimal numbers back to decimal, with a check for valid hex digits.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Convert between decimal and hexadecimal in either direction.',
 'fields': [
   {'id': 'number', 'label': 'Number', 'type': 'text', 'value': '255'},
   {'id': 'direction', 'label': 'Direction', 'type': 'select', 'value': 'dec2hex', 'options': [['dec2hex', 'Decimal to Hex'], ['hex2dec', 'Hex to Decimal']]},
 ],
 'js': r'''function calc(inp){
  if(inp.direction === 'hex2dec'){
    var s = String(inp.number).trim();
    if(!/^[0-9a-fA-F]+$/.test(s)){ return [['Result', 'Invalid hexadecimal number: use only 0-9 and A-F']]; }
    return [['Result', num0(parseInt(s, 16))]];
  }
  var d = parseInt(inp.number, 10);
  if(isNaN(d)){ return [['Result', 'Invalid decimal number']]; }
  return [['Result', d.toString(16).toUpperCase()]];
}''',
 'how': '''<p>Hexadecimal is the base-16 number system, using the digits 0–9 plus the letters A–F for the values 10–15. Each hex place is worth 16 times the place to its right. So the hex number FF means 15 × 16 + 15, which is 255 in decimal, and 1A means 1 × 16 + 10, which is 26.</p>
<p>To convert decimal to hex, repeatedly divide by 16 and read the remainders backwards, turning remainders of 10–15 into A–F. To convert hex to decimal, add up each digit times its place value. This calculator does both directions — choose one and enter the number.</p>
<p>If the hex input contains a letter past F, such as G, the calculator says so instead of guessing, because that is not a hexadecimal number. Hex is common in computing, where it is a compact way to write binary values and colors: two hex digits hold exactly one byte.</p>
<p>Example: Converting the decimal number 26 to hexadecimal gives 1A.</p>''',
 'test': [
   {'inp': {'number': '255', 'direction': 'dec2hex'},
    'expect': [['Result', 'FF']]},
   {'inp': {'number': 'FF', 'direction': 'hex2dec'},
    'expect': [['Result', '255']]},
   {'inp': {'number': 'GG', 'direction': 'hex2dec'},
    'expect': [['Result', 'Invalid hexadecimal number: use only 0-9 and A-F']]},
   {'inp': {'number': '26', 'direction': 'dec2hex'},
    'expect': [['Result', '1A']]},
 ],
}

CATKEY = 'ecommerce'
