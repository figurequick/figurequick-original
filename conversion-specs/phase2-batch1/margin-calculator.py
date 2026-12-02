SPEC = {
 'slug': 'margin-calculator',
 'title': 'Margin Calculator',
 'seo_title': 'Margin Calculator',
 'desc': 'Work out gross profit, gross margin, and markup from a selling price and a cost, and see how margin and markup differ.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Work out gross profit, gross margin, and markup from a selling price and a cost.',
 'fields': [
   {'id': 'salePrice', 'label': 'Selling Price ($)', 'value': '100'},
   {'id': 'cost', 'label': 'Cost ($)', 'value': '60'},
 ],
 'js': r'''
function calc(inp){
  var p = inp.salePrice, c = inp.cost;
  var gp = p - c;
  var margin = p>0 ? gp/p*100 : 0;
  var markup = c>0 ? gp/c*100 : 0;
  return [['Gross Profit', money(gp)],
          ['Gross Margin', pct(margin)],
          ['Markup', pct(markup)]];
}
''',
 'how': '''<p>Gross profit is the simplest figure on the page: Selling Price minus Cost. Everything else is that same profit expressed as a percentage, and the only difference between margin and markup is what the percentage is taken against.</p>
<p>Gross margin divides the profit by the selling price: Margin = (Price − Cost) / Price × 100. A $100 sale with a $60 cost leaves $40 of profit, which is a 40% margin — 40 cents of every sales dollar is profit. Margin can never exceed 100%.</p>
<p>Markup divides the same $40 profit by the cost instead: Markup = (Price − Cost) / Cost × 100. The same sale is a 66.67% markup, because the price is two thirds higher than the cost. Markup can exceed 100%, which is why the two numbers must not be swapped when pricing: marking up by 40% gives a smaller price than earning a 40% margin.</p>
<p>Example: Sell an item for $100 that cost $60 and the gross profit is $40.00, a 40.00% gross margin and a 66.67% markup.</p>''',
 'test': [
   {'inp': {'salePrice': 100, 'cost': 60},
    'expect': [['Gross Profit', '$40.00'], ['Gross Margin', '40.00%'], ['Markup', '66.67%']]},
   {'inp': {'salePrice': 250, 'cost': 180},
    'expect': [['Gross Profit', '$70.00'], ['Gross Margin', '28.00%'], ['Markup', '38.89%']]},
 ],
}

CATKEY = 'investing'
