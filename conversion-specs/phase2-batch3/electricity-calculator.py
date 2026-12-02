SPEC = {
 'slug': 'electricity-calculator',
 'title': 'Electricity Calculator',
 'desc': 'Work out how much electricity an appliance uses in kilowatt-hours per day and month, what it costs at your price per kWh, and the current it draws in amps.',
 'catname': 'Construction & Home Improvement Calculators',
 'catpage': 'construction-calculators.html',
 'niche': 'Construction & Home Improvement',
 'blurb': 'Find the energy use, cost, and current draw of any appliance.',
 'fields': [
   {'id': 'watts', 'label': 'Power (watts)', 'value': '100'},
   {'id': 'hours', 'label': 'Hours used per day', 'value': '5'},
   {'id': 'price', 'label': 'Price per kWh ($)', 'value': '0.15'},
   {'id': 'volts', 'label': 'Voltage (volts)', 'value': '120'},
 ],
 'js': r'''function calc(inp){
  var W = Number(inp.watts), H = Number(inp.hours), P = Number(inp.price), V = Number(inp.volts);
  if(!(W > 0) || !(H >= 0) || !(P >= 0) || !(V > 0)){ return [['Result', 'Please enter a positive power and voltage, and zero or more for hours and price.']]; }
  var dailyKwh = W * H / 1000;
  var monthlyKwh = dailyKwh * 30;
  var amps = W / V;
  return [['Daily energy use (kWh)', num(dailyKwh, 2)], ['Monthly energy use (kWh)', num(monthlyKwh, 2)], ['Daily cost', money(dailyKwh * P)], ['Monthly cost', money(monthlyKwh * P)], ['Current (amps)', num(amps, 2)]];
}''',
 'how': '''<p>Electricity use is measured in kilowatt-hours: one kilowatt-hour is 1,000 watts used for one hour. To find an appliance's daily use, multiply its wattage by the hours it runs each day and divide by 1,000. Multiply that daily figure by 30 for a month, then multiply by your price per kilowatt-hour to get the cost. The current the appliance draws is its watts divided by the voltage of the circuit it is plugged into.</p>
<p>The daily and monthly costs are estimates based on the hours you enter, so they are only as accurate as that guess. A device that runs in bursts, like a refrigerator or a heater with a thermostat, does not draw its full wattage all the time, so its real cost will be lower than a figure based on its rated watts running nonstop.</p>
<p>Use the amps figure to check a circuit before plugging in a heavy appliance. A standard household circuit is usually rated for 15 or 20 amps, and the total current of everything on that circuit should stay comfortably below that rating.</p>
<p>Example: A 100-watt bulb running 5 hours a day uses 0.50 kWh per day (15.00 kWh a month), which costs $2.25 a month at $0.15 per kWh.</p>''',
 'test': [
   {'inp': {'watts': 100, 'hours': 5, 'price': 0.15, 'volts': 120},
    'expect': [['Daily energy use (kWh)', '0.50'], ['Monthly energy use (kWh)', '15.00'], ['Daily cost', '$0.08'], ['Monthly cost', '$2.25'], ['Current (amps)', '0.83']]},
   {'inp': {'watts': 1500, 'hours': 3, 'price': 0.20, 'volts': 120},
    'expect': [['Daily energy use (kWh)', '4.50'], ['Monthly energy use (kWh)', '135.00'], ['Daily cost', '$0.90'], ['Monthly cost', '$27.00'], ['Current (amps)', '12.50']]},
   {'inp': {'watts': 60, 'hours': 8, 'price': 0.12, 'volts': 240},
    'expect': [['Daily energy use (kWh)', '0.48'], ['Monthly energy use (kWh)', '14.40'], ['Daily cost', '$0.06'], ['Monthly cost', '$1.73'], ['Current (amps)', '0.25']]},
 ],
}

CATKEY = 'construction'
