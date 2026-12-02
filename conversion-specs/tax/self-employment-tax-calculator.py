SPEC = {
 'slug': 'self-employment-tax-calculator',
 'title': '1099 Self-Employment Tax Calculator',
 'seo_title': 'Self-Employment Tax Calculator (2026)',
 'desc': 'Calculate Schedule C net profit, 15.3% SE tax, 50% SE tax deduction, 20% QBI deduction, and exact IRS 1040-ES quarterly payments.',
 'catname': 'Tax & S-Corp Strategy Calculators',
 'catpage': 'tax-calculators.html',
 'niche': 'Tax & S-Corp Strategy',
 'blurb': 'Work out your Schedule C profit, 15.3% self-employment tax, QBI deduction, and exact quarterly 1040-ES payments.',
 'fields': [
   {'id': 'gross', 'label': 'Annual Gross 1099 / Self-Employed Revenue ($)', 'value': '95000'},
   {'id': 'writeoffs', 'label': 'Schedule C Business Write-Offs ($)', 'value': '14000'},
   {'id': 'stdDed', 'label': 'Filing Status Standard Deduction', 'type': 'select', 'value': '14600',
    'options': [[14600, 'Single ($14,600 Standard Deduction)'], [29200, 'Married Filing Jointly ($29,200)'], [21900, 'Head of Household ($21,900)']]},
   {'id': 'stateRate', 'label': 'State Income Tax Rate (%)', 'value': '4.5'},
   {'id': 'credits', 'label': 'Estimated Tax Credits / Withholding Paid ($)', 'value': '0'},
 ],
 'js': r'''
function calc(inp){
  function m(v){ return (v<0?'-':'') + '$' + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2, maximumFractionDigits:2}); }
  var t = Math.max(0, inp.gross - inp.writeoffs);
  var s = t * 0.9235;
  var l = Math.min(s, 168600) * 0.124 + s * 0.029;
  var o = l * 0.5;
  var u = Math.max(0, t - o);
  var d = u * 0.2;
  var b = Math.max(0, u - inp.stdDed - d);
  var p = 0;
  if (b <= 11600) p = b * 0.1;
  else if (b <= 47150) p = 1160 + (b - 11600) * 0.12;
  else if (b <= 100525) p = 5426 + (b - 47150) * 0.22;
  else p = 17168.5 + (b - 100525) * 0.24;
  var x = u * (inp.stateRate / 100);
  var g = Math.max(0, l + p + x - inp.credits);
  var v = g / 4;
  var k = t > 0 ? g / t * 100 : 0;
  return [['Quarterly IRS + State Est.', m(v) + '/qtr'],
          ['Net Take-Home Profit', m(t - g)],
          ['Self-Employment FICA (15.3%)', m(l)],
          ['20% QBI Tax Deduction', m(d)],
          ['1099 tax breakdown', {table: {headers: ['1099 Tax Calculation Step', 'Annual Amount', 'Quarterly (÷ 4)', 'Tax Rule Applied'], rows: [
            ['Gross 1099 Income − Write-Offs', m(t), m(t / 4), 'Schedule C Net Profit'],
            ['Self-Employment Tax (SS + Medicare)', m(l), m(l / 4), '15.3% on 92.35% of Net'],
            ['Federal Taxable Income (After Std + QBI)', m(b), '-', 'Deducted ' + m(inp.stdDed) + ' Std + ' + m(d) + ' QBI'],
            ['Federal Income Tax + State Tax (' + inp.stateRate + '%)', m(p + x), m((p + x) / 4), 'Progressive 2026 Brackets'],
            ['Total Tax Liability (Minus Credits)', m(g), m(v), k.toFixed(1) + '% Effective Tax Rate']]}}]];
}
''',
 'how': '''<p>Your Schedule C net profit is gross 1099 revenue minus business write-offs — equipment, software, home office, mileage, and marketing. Self-employment tax is 15.3% of 92.35% of that profit: 12.4% Social Security on the first $168,600 plus 2.9% Medicare on all of it. Half of the self-employment tax is deductible, and the 20% qualified business income (QBI) deduction under Section 199A applies to what is left after that deduction.</p>
<p>Federal income tax is then worked out on the remaining taxable income — after the standard deduction and the QBI deduction — using the 2026 progressive brackets: 10% up to $11,600, 12% up to $47,150, 22% up to $100,525, and 24% above that. State income tax is charged on the same post-deduction income at the rate you enter, and any credits or withholding you already paid come off the total. Divide the total by four and you have each quarterly 1040-ES payment.</p>
<p>The practical move is to set aside the effective tax rate shown — roughly a quarter of net profit for many freelancers — from every invoice into a separate savings account, so the quarterly payments never catch you short. Track write-offs all year: every deductible dollar lowers both the self-employment tax and the income tax.</p>
<p>Example: $95,000 in gross 1099 revenue with $14,000 in write-offs, the $14,600 single standard deduction, and a 4.5% state rate entered gives a quarterly estimated payment of $5,018.77, $11,444.94 in self-employment tax, and $60,924.93 in net take-home profit.</p>''',
 'test': [
   {'inp': {'gross': 95000, 'writeoffs': 14000, 'stdDed': 14600, 'stateRate': 4.5, 'credits': 0},
    'expect': [['Quarterly IRS + State Est.', '$5,018.77/qtr'], ['Net Take-Home Profit', '$60,924.93'],
               ['Self-Employment FICA (15.3%)', '$11,444.94'], ['20% QBI Tax Deduction', '$15,055.51']]},
   {'inp': {'gross': 120000, 'writeoffs': 20000, 'stdDed': 29200, 'stateRate': 5, 'credits': 1000},
    'expect': [['Quarterly IRS + State Est.', '$5,740.52/qtr'], ['Net Take-Home Profit', '$77,037.91'],
               ['Self-Employment FICA (15.3%)', '$14,129.55'], ['20% QBI Tax Deduction', '$18,587.05']]},
   {'inp': {'gross': 60000, 'writeoffs': 8000, 'stdDed': 21900, 'stateRate': 0, 'credits': 0},
    'expect': [['Quarterly IRS + State Est.', '$2,281.67/qtr'], ['Net Take-Home Profit', '$42,873.31'],
               ['Self-Employment FICA (15.3%)', '$7,347.37'], ['20% QBI Tax Deduction', '$9,665.26']]},
 ],
}

CATKEY = 'tax'
