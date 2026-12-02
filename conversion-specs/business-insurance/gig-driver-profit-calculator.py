SPEC = {
 'slug': 'gig-driver-profit-calculator', 'title': 'Gig Driver Profit Calculator',
 'seo_title': 'Gig Driver Profit Calculator (2026)',
 'desc': 'Calculate your real gig driving hourly wage after gas, vehicle maintenance/depreciation, and the $0.67/mile IRS mileage tax deduction.',
 'catname': 'Freelance & Gig Work Calculators', 'catpage': 'freelance-calculators.html',
 'niche': 'Freelance & Gig Work',
 'blurb': 'Find your true net hourly wage after gas, wear, and the IRS mileage deduction.',
 'fields': [
   {'id': 'weeklyGross', 'label': 'Weekly Gross App Payout + Tips ($)', 'value': '1350', 'step': 50},
   {'id': 'hoursOnline', 'label': 'Total Hours Online Per Week (hrs)', 'value': '40', 'step': 1},
   {'id': 'miles', 'label': 'Total Business Miles Driven Per Week (mi)', 'value': '850', 'step': 25},
   {'id': 'gasPrice', 'label': 'Local Gas Price Per Gallon ($)', 'value': '3.45', 'step': 0.1},
   {'id': 'mpg', 'label': 'Vehicle Fuel Economy (MPG)', 'value': '32', 'step': 1},
   {'id': 'wearPerMile', 'label': 'Tires, Oil & Depreciation Per Mile ($)', 'value': '0.12', 'step': 0.01},
 ],
 'js': r'''
function m(v){ return isFinite(v) ? (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}) : '$0.00'; }
function calc(inp){
  var a = inp.weeklyGross, r = Math.max(1, inp.hoursOnline), i = inp.miles, n = inp.gasPrice, c = Math.max(10, inp.mpg), t = inp.wearPerMile;
  var s = i / c * n, l = i * t, o = s + l, u = a - o, d = u / r, b = i * 0.67, p = Math.max(0, a - b);
  return [['True Net Hourly Wage', m(d) + '/hr'],
          ['Weekly Net Profit (After Gas/Wear)', m(u) + '/wk'],
          ['Weekly Fuel + Wear Cost', m(o)],
          ['IRS Mileage Tax Shield ($0.67/mi)', m(b) + '/wk'],
          ['Weekly breakdown', {table: {headers: ['Rideshare / Delivery Metric', 'Weekly', 'Monthly (4.33 wks)', 'Annual (50 wks)'], rows: [
            ['Gross App Payout + Tips', m(a), m(a * 4.33), m(a * 50)],
            ['Gasoline / Charging Cost (' + c + ' MPG)', '-' + m(s), '-' + m(s * 4.33), '-' + m(s * 50)],
            ['Maintenance, Tires & Depreciation', '-' + m(l), '-' + m(l * 4.33), '-' + m(l * 50)],
            ['True Net Take-Home Profit', m(u), m(u * 4.33), m(u * 50)],
            ['IRS Standard Mileage Write-Off ($0.67/mi)', m(b), m(b * 4.33), m(b * 50)]]}}]];
}
''',
 'how': '''<p>The app's payout is gross pay, not profit — the car is the business expense. The formula is True Net Hourly = [Weekly Gross Payout − ((Miles / MPG) × Gas Price) − (Miles × Wear/Mile)] / Hours Online. Gas is miles divided by fuel economy times the pump price, and wear covers tires, oil, and depreciation at a per-mile rate, typically $0.09–$0.15. Only what is left after both is real earnings.</p>
<p>On top of that, the IRS standard mileage deduction of $0.67 per mile shields a large share of the gross from income tax — the mileage write-off is a tax deduction, not cash back, but it means only the gross minus the write-off is taxable income. At 850 miles a week that is a $28,475 annual write-off, which is why tracking every business mile matters as much as tracking tips.</p>
<p>Monthly figures use 4.33 weeks and annual figures use 50 weeks, leaving two weeks for time off and maintenance downtime. If the true net hourly rate lands under your local minimum wage after gas and wear, the fix is fewer dead miles and better hours, not more hours — empty return trips are the biggest leak.</p>
<p>Example: A driver grossing $1,350 a week over 40 hours online and 850 miles, at $3.45 per gallon, 32 mpg, and $0.12 per mile in wear, spends $193.64 on fuel and wear and nets $1,156.36 a week — a true hourly wage of $28.91.</p>''',
 'test': [
   {'inp': {'weeklyGross': 1350, 'hoursOnline': 40, 'miles': 850, 'gasPrice': 3.45, 'mpg': 32, 'wearPerMile': 0.12},
    'expect': [['True Net Hourly Wage', '$28.91/hr'], ['Weekly Net Profit (After Gas/Wear)', '$1,156.36/wk'],
               ['Weekly Fuel + Wear Cost', '$193.64'], ['IRS Mileage Tax Shield ($0.67/mi)', '$569.50/wk']]},
   {'inp': {'weeklyGross': 540, 'hoursOnline': 18, 'miles': 310, 'gasPrice': 3.45, 'mpg': 28, 'wearPerMile': 0.10},
    'expect': [['True Net Hourly Wage', '$26.16/hr'], ['Weekly Net Profit (After Gas/Wear)', '$470.80/wk'],
               ['Weekly Fuel + Wear Cost', '$69.20'], ['IRS Mileage Tax Shield ($0.67/mi)', '$207.70/wk']]},
 ],
}

CATKEY = 'freelance'
