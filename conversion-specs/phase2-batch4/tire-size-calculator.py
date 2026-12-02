SPEC = {
 'slug': 'tire-size-calculator',
 'title': 'Tire Size Calculator',
 'seo_title': 'Tire Size Calculator',
 'desc': 'Compare two tire sizes side by side: overall diameter, circumference difference, and how the change affects your speedometer reading.',
 'catname': 'Auto Loan & Lease Calculators',
 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Compare two tire sizes and see how the change affects your speedometer.',
 'fields': [
   {'id': 'curWidth', 'label': 'Current Tire Width (mm)', 'value': '225'},
   {'id': 'curAspect', 'label': 'Current Aspect Ratio (%)', 'value': '60'},
   {'id': 'curRim', 'label': 'Current Rim Diameter (in)', 'value': '16'},
   {'id': 'newWidth', 'label': 'New Tire Width (mm)', 'value': '235'},
   {'id': 'newAspect', 'label': 'New Aspect Ratio (%)', 'value': '55'},
   {'id': 'newRim', 'label': 'New Rim Diameter (in)', 'value': '17'},
 ],
 'js': r'''function calc(inp){
  var W1 = Number(inp.curWidth), A1 = Number(inp.curAspect), R1 = Number(inp.curRim);
  var W2 = Number(inp.newWidth), A2 = Number(inp.newAspect), R2 = Number(inp.newRim);
  if(!(W1 > 0) || !(A1 > 0) || !(R1 > 0) || !(W2 > 0) || !(A2 > 0) || !(R2 > 0)){ return [['Result', 'Please enter positive values for the width, aspect ratio, and rim of both tires.']]; }
  var d1 = R1 + 2 * W1 * A1 / 2540;
  var d2 = R2 + 2 * W2 * A2 / 2540;
  var diff = d2 - d1;
  var speed = 60 * d2 / d1;
  return [['Current Tire Diameter', num(d1, 2) + ' in'],
          ['New Tire Diameter', num(d2, 2) + ' in'],
          ['Diameter Difference', num(diff, 2) + ' in'],
          ['Speedometer Difference', pct(diff / d1 * 100)],
          ['Actual Speed at 60 mph', num(speed, 2) + ' mph']];
}''',
 'how': '''<p>A tire size like 225/60R16 reads as three numbers: the width in millimetres (225), the aspect ratio as a percentage of the width (60), and the rim diameter in inches (16). The overall diameter in inches is rim + 2 × width × aspect / 2540, where 2540 converts millimetres to inches through the sidewall height on both sides of the rim. A 225/60R16 measures about 26.63 inches across.</p>
<p>Changing size changes the diameter, and the diameter drives everything else: the circumference (π × diameter), how far the car travels per wheel turn, and what the speedometer reads. Going from 225/60R16 to 235/55R17 grows the diameter by about 0.55 inches, or 2.05%, so when the speedometer reads 60 mph the car is actually travelling about 61.23 mph.</p>
<p>Keep the diameter difference small — within about 3% of the original — so the speedometer, odometer, traction control, and gearing all stay close to how the car was designed. A larger tire also needs clearance in the wheel well at full steering lock and full suspension travel, so check for rubbing before committing to a size.</p>
<p>Example: Switching from 225/60R16 tires (26.63 in diameter) to 235/55R17 tires (27.18 in) adds 0.55 in of diameter, a 2.05% difference, so when the speedometer reads 60 mph the car is actually travelling at 61.23 mph.</p>''',
 'test': [
   {'inp': {'curWidth': 225, 'curAspect': 60, 'curRim': 16, 'newWidth': 235, 'newAspect': 55, 'newRim': 17},
    'expect': [['Current Tire Diameter', '26.63 in'], ['New Tire Diameter', '27.18 in'], ['Diameter Difference', '0.55 in'],
               ['Speedometer Difference', '2.05%'], ['Actual Speed at 60 mph', '61.23 mph']]},
   {'inp': {'curWidth': 205, 'curAspect': 55, 'curRim': 16, 'newWidth': 215, 'newAspect': 50, 'newRim': 17},
    'expect': [['Current Tire Diameter', '24.88 in'], ['New Tire Diameter', '25.46 in'], ['Diameter Difference', '0.59 in'],
               ['Speedometer Difference', '2.36%'], ['Actual Speed at 60 mph', '61.41 mph']]},
   {'inp': {'curWidth': 245, 'curAspect': 45, 'curRim': 18, 'newWidth': 245, 'newAspect': 40, 'newRim': 19},
    'expect': [['Current Tire Diameter', '26.68 in'], ['New Tire Diameter', '26.72 in'], ['Diameter Difference', '0.04 in'],
               ['Speedometer Difference', '0.13%'], ['Actual Speed at 60 mph', '60.08 mph']]},
 ],
}

CATKEY = 'auto'
