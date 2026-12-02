SPEC = {
 'slug': 'gas-mileage-calculator',
 'title': 'Gas Mileage Calculator',
 'seo_title': 'Gas Mileage Calculator',
 'desc': 'Work out your miles per gallon from the miles driven and gallons used, plus the total fuel cost at your price per gallon.',
 'catname': 'Auto Loan & Lease Calculators',
 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Work out your miles per gallon and what that fuel cost.',
 'fields': [
   {'id': 'miles', 'label': 'Miles Driven', 'value': '300'},
   {'id': 'gallons', 'label': 'Gallons Used', 'value': '12'},
   {'id': 'pricePerGallon', 'label': 'Fuel Price ($/gal)', 'value': '3.50', 'step': '0.01'},
 ],
 'js': r'''function calc(inp){
  var M = Number(inp.miles), G = Number(inp.gallons), P = Number(inp.pricePerGallon);
  if(!(M > 0) || !(G > 0) || !(P >= 0)){ return [['Result', 'Please enter positive miles and gallons, and a fuel price of zero or more.']]; }
  var mpg = M / G;
  var cost = G * P;
  return [['Miles Per Gallon', num(mpg, 2) + ' mpg'],
          ['Total Fuel Cost', money(cost)]];
}''',
 'how': '''<p>Gas mileage is miles per gallon: mpg = miles driven / gallons used. Fill the tank, reset the trip meter, drive as usual, then fill up again — the miles on the trip meter divided by the gallons on the second fill-up is your real mpg. A 300-mile stretch on 12 gallons works out to 25.00 mpg.</p>
<p>The total fuel cost is simply the gallons used times the price per gallon, so the same fill-up costs $42.00 at $3.50 a gallon. One tank gives a rough figure; averaging over three or four fill-ups smooths out differences in how full the tank was each time and gives a number you can trust for budgeting.</p>
<p>City driving almost always scores lower than highway driving, so note the mix when you measure. If your mpg has dropped suddenly with no change in driving, it is worth checking tire pressure and the air filter first — both are cheap fixes that can pull mileage back up.</p>
<p>Example: Driving 300 miles on 12 gallons works out to 25.00 mpg, and at $3.50 per gallon the fuel for that trip costs $42.00.</p>''',
 'test': [
   {'inp': {'miles': 300, 'gallons': 12, 'pricePerGallon': 3.50},
    'expect': [['Miles Per Gallon', '25.00 mpg'], ['Total Fuel Cost', '$42.00']]},
   {'inp': {'miles': 420, 'gallons': 14, 'pricePerGallon': 3.25},
    'expect': [['Miles Per Gallon', '30.00 mpg'], ['Total Fuel Cost', '$45.50']]},
   {'inp': {'miles': 250, 'gallons': 10, 'pricePerGallon': 4.00},
    'expect': [['Miles Per Gallon', '25.00 mpg'], ['Total Fuel Cost', '$40.00']]},
 ],
}

CATKEY = 'auto'
