SPEC = {
 'slug': 'rounding-calculator',
 'title': 'Rounding Calculator',
 'desc': 'Round a number to any number of decimal places, rounding half up.',
 'catname': 'Math Calculators',
 'catpage': 'math-calculators.html',
 'niche': 'Math Calculators',
 'blurb': 'Round any number to the decimal places you need.',
 'fields': [
   {'id': 'number', 'label': 'Number', 'value': '3.456'},
   {'id': 'places', 'label': 'Decimal places', 'value': '2'},
 ],
 'js': r'''function calc(inp){
  var x = Number(inp.number), p = Number(inp.places);
  if(isNaN(x) || isNaN(p) || p < 0 || p > 10 || Math.floor(p) !== p){ return [['Result', 'Enter a valid number and 0 to 10 decimal places']]; }
  var f = Math.pow(10, p);
  var r = Math.round((x + Number.EPSILON) * f) / f;
  return [['Rounded number', num(r, p)]];
}''',
 'how': '''<p>Rounding trims a number to a chosen number of decimal places. Look at the first digit you are dropping: if it is 5 or more, the last kept digit rounds up; if it is 4 or less, the last kept digit stays the same. This is round half up, the rule used in most everyday and schoolbook rounding. For example, 3.456 rounded to two decimal places is 3.46, because the dropped digit is 6.</p>
<p>Choosing zero decimal places rounds to the nearest whole number, so 7.5 becomes 8. Rounding to more places keeps more precision, which matters when small differences add up — rounding each line of an invoice to cents before adding is different from adding first and rounding once.</p>
<p>A practical use is money. Prices, tax, and change are all handled in cents, so amounts are rounded to two decimal places — and rounding half up is why 2.345 dollars becomes $2.35, not $2.34.</p>''',
 'test': [
   {'inp': {'number': 3.456, 'places': 2},
    'expect': [['Rounded number', '3.46']]},
   {'inp': {'number': 12.3456, 'places': 2},
    'expect': [['Rounded number', '12.35']]},
   {'inp': {'number': 7.5, 'places': 0},
    'expect': [['Rounded number', '8']]},
 ],
}

CATKEY = 'ecommerce'
