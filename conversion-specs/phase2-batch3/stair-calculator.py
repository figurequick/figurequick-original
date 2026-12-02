SPEC = {
 'slug': 'stair-calculator',
 'title': 'Stair Calculator',
 'desc': 'Work out the number of risers and treads, the riser height, and the total run for a staircase from the total rise and the tread depth.',
 'catname': 'Construction & Home Improvement Calculators',
 'catpage': 'construction-calculators.html',
 'niche': 'Construction & Home Improvement',
 'blurb': 'Plan a staircase: riser count, riser height, treads, and total run.',
 'fields': [
   {'id': 'rise', 'label': 'Total rise (in)', 'value': '60'},
   {'id': 'tread', 'label': 'Tread depth (in)', 'value': '10'},
 ],
 'js': r'''function calc(inp){
  var rise = Number(inp.rise), tread = Number(inp.tread);
  if(!(rise > 0) || !(tread > 0)){ return [['Result', 'Please enter positive values for total rise and tread depth.']]; }
  var risers = Math.ceil(rise / 7.5);
  var riserHeight = rise / risers;
  var treads = risers - 1;
  var totalRun = treads * tread;
  return [['Number of risers', num0(risers)], ['Riser height (in)', num(riserHeight, 2)], ['Number of treads', num0(treads)], ['Total run (in)', num(totalRun, 2)]];
}''',
 'how': '''<p>A staircase is planned from its total rise, the vertical distance from one finished floor to the next, and its tread depth, the horizontal depth of each step. The number of risers is found by dividing the total rise by the standard riser height of 7.5 inches and rounding up, so every step is the same height and none is taller than the standard. The actual riser height is then the total rise divided by that number of risers.</p>
<p>There is always one fewer tread than there are risers, because the top step lands on the upper floor itself. The total run, the horizontal length the staircase takes up, is the number of treads multiplied by the tread depth.</p>
<p>Keep every riser the same height: even a small difference between steps is a tripping hazard, because people expect each step to feel the same. If the total rise does not divide evenly, the calculator spreads the difference across all the risers rather than leaving one odd step at the top or bottom.</p>
<p>Example: For a total rise of 60 inches with a 10-inch tread, the calculator gives 8 risers of 7.50 inches each, 7 treads, and a total run of 70.00 inches.</p>''',
 'test': [
   {'inp': {'rise': 60, 'tread': 10},
    'expect': [['Number of risers', '8'], ['Riser height (in)', '7.50'], ['Number of treads', '7'], ['Total run (in)', '70.00']]},
   {'inp': {'rise': 105, 'tread': 11},
    'expect': [['Number of risers', '14'], ['Riser height (in)', '7.50'], ['Number of treads', '13'], ['Total run (in)', '143.00']]},
   {'inp': {'rise': 100, 'tread': 10},
    'expect': [['Number of risers', '14'], ['Riser height (in)', '7.14'], ['Number of treads', '13'], ['Total run (in)', '130.00']]},
 ],
}

CATKEY = 'construction'
