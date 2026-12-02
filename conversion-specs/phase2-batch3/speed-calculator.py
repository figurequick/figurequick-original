SPEC = {
 'slug': 'speed-calculator',
 'title': 'Speed Calculator',
 'desc': 'Work out speed from distance and time, or rearrange the formula to find distance or time, with this free speed calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Find speed from distance and time, with the formula rearranged both ways.',
 'fields': [
   {'id': 'distance', 'label': 'Distance (km)', 'value': '120'},
   {'id': 'time', 'label': 'Time (hours)', 'value': '2'},
 ],
 'js': r'''function calc(inp){
  var d = +inp.distance, t = +inp.time;
  if(!(t > 0)){ return [['Result', 'Enter a time greater than zero.']]; }
  if(!(d >= 0)){ return [['Result', 'Enter a distance of zero or more.']]; }
  var s = d / t;
  return [['Speed (km/h)', num(s, 2)], ['Distance covered in 2 hours (km)', num(s * 2, 2)], ['Time to cover 100 km (hours)', num(100 / s, 2)]];
}''',
 'how': '''<p>Speed is distance divided by time. Cover 120 kilometres in 2 hours and the average speed is 60 kilometres per hour. The same formula rearranges two ways: multiply the speed by a time to get the distance covered in that time, or divide a distance by the speed to get how long that trip would take.</p>
<p>The calculator shows all three at once: your speed, the distance you would cover in 2 hours at that speed, and how long 100 kilometres would take at that speed. All three use the same distance and time you entered, so they always agree with each other.</p>
<p>Keep the units consistent. If the distance is in kilometres and the time in hours, the speed comes out in kilometres per hour; if you enter miles and minutes instead, the number still works out, but it is miles per minute, so convert minutes to hours first for a familiar km/h or mph figure.</p>
<p>Example: Travelling 120 km in 2 hours means a speed of 60.00 km/h, and at that speed 100 km takes 1.67 hours.</p>''',
 'test': [
   {'inp': {'distance': 120, 'time': 2},
    'expect': [['Speed (km/h)', '60.00'], ['Distance covered in 2 hours (km)', '120.00'], ['Time to cover 100 km (hours)', '1.67']]},
   {'inp': {'distance': 150, 'time': 3},
    'expect': [['Speed (km/h)', '50.00'], ['Distance covered in 2 hours (km)', '100.00'], ['Time to cover 100 km (hours)', '2.00']]},
   {'inp': {'distance': 90, 'time': 1.5},
    'expect': [['Speed (km/h)', '60.00'], ['Distance covered in 2 hours (km)', '120.00'], ['Time to cover 100 km (hours)', '1.67']]},
 ],
}

CATKEY = 'ecommerce'
