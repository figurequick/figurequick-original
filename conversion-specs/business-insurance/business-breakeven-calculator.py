SPEC = {
 'slug': 'business-breakeven-calculator', 'title': 'Business Break-Even Calculator',
 'seo_title': 'Business Break-Even Calculator (2026)',
 'desc': 'Find the exact monthly unit sales and gross revenue needed to cover fixed overhead and hit your target monthly net profit.',
 'catname': 'Small Business Finance Calculators', 'catpage': 'small-business-calculators.html',
 'niche': 'Small Business Finance',
 'blurb': 'Find the monthly unit sales and revenue needed to cover overhead and hit your profit goal.',
 'fields': [
   {'id': 'fixedOverhead', 'label': 'Fixed Monthly Overhead & Payroll ($)', 'value': '12000', 'step': 500},
   {'id': 'unitPrice', 'label': 'Average Selling Price Per Unit/Sale ($)', 'value': '85', 'step': 5},
   {'id': 'varCost', 'label': 'Variable Cost Per Unit (COGS + Fees) ($)', 'value': '32', 'step': 1},
   {'id': 'targetProfit', 'label': 'Target Monthly Net Profit Goal ($)', 'value': '10000', 'step': 1000},
   {'id': 'currentUnits', 'label': 'Current Monthly Unit Sales', 'value': '350', 'step': 25},
 ],
 'js': r'''
function m(v){ return isFinite(v) ? (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}) : '$0.00'; }
function calc(inp){
  var a = inp.fixedOverhead, r = inp.unitPrice, i = inp.varCost, n = inp.targetProfit, c = inp.currentUnits;
  var t = r - i, s = r > 0 ? t / r * 100 : 0, l = t > 0 ? Math.ceil(a / t) : 0, o = l * r,
      u = t > 0 ? Math.ceil((a + n) / t) : 0, d = c * t - a;
  return [['Break-Even Units / Mo', num0(l) + ' units'],
          ['Unit Contribution Margin', m(t) + '/unit'],
          ['Units for ' + m(n) + ' Profit', num0(u) + ' units'],
          ['Current Monthly Net Profit', m(d)],
          ['Volume milestones', {table: {headers: ['Volume Milestone', 'Monthly Units', 'Monthly Revenue', 'Variable Costs', 'Net Operating Profit'], rows: [
            ['50% of Break-Even', num0(l * 0.5), m(l * 0.5 * r), m(l * 0.5 * i), m(l * 0.5 * t - a)],
            ['Exact Break-Even Point', num0(l), m(o), m(l * i), '$0.00'],
            ['Current Volume', num0(c), m(c * r), m(c * i), m(d)],
            ['Target Profit Goal', num0(u), m(u * r), m(u * i), m(n)]]}}]];
}
''',
 'how': '''<p>Break-even is the sales volume where a business stops losing money and starts making it. The formula is Break-Even Units = Fixed Monthly Overhead / (Unit Selling Price − Unit Variable Cost). The difference between price and variable cost is the contribution margin — the cash each sale contributes toward overhead — so dividing overhead by that margin gives the number of units that exactly covers costs.</p>
<p>Every unit sold past break-even adds its full contribution margin straight to profit, which is why the table shows the milestones from half of break-even up to the target-profit volume. The target-profit line uses the same idea with the goal added on top: Units for Target Profit = (Fixed Overhead + Target Profit) / Contribution Margin.</p>
<p>There are only three levers: raise the price, cut the variable cost per unit, or cut fixed overhead. Of the three, a higher price usually moves break-even fastest, because it raises the contribution margin on every unit without touching costs — but only if volume holds.</p>
<p>Example: With $12,000 in monthly fixed overhead, an $85 selling price, and $32 in variable cost per unit, each unit contributes $53.00, so break-even is 227 units a month and 416 units a month earns the $10,000 profit target — while the current 350 units a month earns $6,550.00.</p>''',
 'test': [
   {'inp': {'fixedOverhead': 12000, 'unitPrice': 85, 'varCost': 32, 'targetProfit': 10000, 'currentUnits': 350},
    'expect': [['Break-Even Units / Mo', '227 units'], ['Unit Contribution Margin', '$53.00/unit'],
               ['Units for $10,000.00 Profit', '416 units'], ['Current Monthly Net Profit', '$6,550.00']]},
   {'inp': {'fixedOverhead': 18500, 'unitPrice': 350, 'varCost': 110, 'targetProfit': 15000, 'currentUnits': 120},
    'expect': [['Break-Even Units / Mo', '78 units'], ['Unit Contribution Margin', '$240.00/unit'],
               ['Units for $15,000.00 Profit', '140 units'], ['Current Monthly Net Profit', '$10,300.00']]},
 ],
}

CATKEY = 'small-business'
