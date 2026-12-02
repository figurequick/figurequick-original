SPEC = {
 'slug': 'mileage-calculator',
 'title': 'Mileage Calculator',
 'seo_title': 'Mileage Calculator',
 'desc': 'Work out a trip mileage reimbursement from the miles driven and your per-mile rate — enter the rate that applies to your trip.',
 'catname': 'Auto Loan & Lease Calculators',
 'catpage': 'auto-calculators.html',
 'niche': 'Auto Loan & Lease',
 'blurb': 'Work out a mileage reimbursement from miles driven and a per-mile rate.',
 'fields': [
   {'id': 'miles', 'label': 'Miles Driven', 'value': '100'},
   {'id': 'rate', 'label': 'Reimbursement Rate ($/mile)', 'value': '0.70', 'step': '0.01'},
 ],
 'js': r'''function calc(inp){
  var M = Number(inp.miles), R = Number(inp.rate);
  if(!(M > 0) || !(R >= 0)){ return [['Result', 'Please enter positive miles and a rate of zero or more.']]; }
  var amount = M * R;
  return [['Miles Driven', num0(M) + ' miles'],
          ['Reimbursement Amount', money(amount)]];
}''',
 'how': '''<p>A mileage reimbursement is miles times the per-mile rate: amount = miles × rate. At a rate of $0.70 per mile, a 100-mile trip reimburses $70.00. The rate is yours to enter — the default of $0.70 is only a starting point, so replace it with the rate your employer, client, or tax situation calls for.</p>
<p>Count only the miles the trip actually covers, and keep the route consistent: use the odometer readings at the start and end of the trip rather than estimating from a map, since detours and parking add up. Round-trip mileage is the one-way distance doubled, not two separate entries.</p>
<p>Log each trip as you go — date, purpose, start and end readings, and the rate used — instead of reconstructing it at the end of the month. A short written log is what turns a calculator result into a reimbursement claim you can actually submit.</p>
<p>Example: Driving 100 miles at a reimbursement rate of $0.70 per mile gives a reimbursement of $70.00.</p>''',
 'test': [
   {'inp': {'miles': 100, 'rate': 0.70},
    'expect': [['Miles Driven', '100 miles'], ['Reimbursement Amount', '$70.00']]},
   {'inp': {'miles': 250, 'rate': 0.70},
    'expect': [['Miles Driven', '250 miles'], ['Reimbursement Amount', '$175.00']]},
   {'inp': {'miles': 85, 'rate': 0.65},
    'expect': [['Miles Driven', '85 miles'], ['Reimbursement Amount', '$55.25']]},
 ],
}

CATKEY = 'auto'
