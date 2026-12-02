SPEC = {
 'slug': 'fuel-cost-calculator',
 'title': 'Fuel Cost Calculator',
 'seo_title': 'Fuel Cost Calculator',
 'desc': 'Work out how many gallons a trip needs and what the fuel will cost from the distance, your fuel economy in mpg, and the price per gallon.',
 'catname': 'Auto Loan & Lease Calculators',
 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Work out how much fuel a trip needs and what it will cost.',
 'fields': [
   {'id': 'distance', 'label': 'Trip Distance (miles)', 'value': '300'},
   {'id': 'mpg', 'label': 'Fuel Economy (mpg)', 'value': '25'},
   {'id': 'pricePerGallon', 'label': 'Fuel Price ($/gal)', 'value': '3.50', 'step': '0.01'},
 ],
 'js': r'''function calc(inp){
  var D = Number(inp.distance), M = Number(inp.mpg), P = Number(inp.pricePerGallon);
  if(!(D > 0) || !(M > 0) || !(P >= 0)){ return [['Result', 'Please enter a positive distance and fuel economy, and a fuel price of zero or more.']]; }
  var gallons = D / M;
  var cost = gallons * P;
  return [['Gallons Needed', num(gallons, 2)],
          ['Total Fuel Cost', money(cost)]];
}''',
 'how': '''<p>The fuel a trip needs is the distance divided by your fuel economy: gallons = miles / mpg. Multiply those gallons by the price per gallon and you have the total fuel cost. A 300-mile trip in a car that gets 25 mpg needs 12 gallons, which costs $42.00 at $3.50 a gallon.</p>
<p>Your mpg figure is the one that moves the answer most. Use your real average from a few fill-ups — miles driven divided by gallons used — rather than the window-sticker number, because city driving, highway speed, air conditioning, and a loaded car all pull it down. Even 5 mpg makes a visible difference on a long trip.</p>
<p>For a round trip, double the distance before you calculate, and add a small buffer for detours and idling. If fuel prices vary along the route, use the highest price you expect to pay so the estimate stays on the safe side of your budget.</p>
<p>Example: A 300-mile trip in a car getting 25 mpg at $3.50 per gallon needs 12.00 gallons and costs $42.00 in fuel.</p>''',
 'test': [
   {'inp': {'distance': 300, 'mpg': 25, 'pricePerGallon': 3.50},
    'expect': [['Gallons Needed', '12.00'], ['Total Fuel Cost', '$42.00']]},
   {'inp': {'distance': 450, 'mpg': 30, 'pricePerGallon': 3.80},
    'expect': [['Gallons Needed', '15.00'], ['Total Fuel Cost', '$57.00']]},
   {'inp': {'distance': 120, 'mpg': 20, 'pricePerGallon': 4.00},
    'expect': [['Gallons Needed', '6.00'], ['Total Fuel Cost', '$24.00']]},
 ],
}

CATKEY = 'auto'
