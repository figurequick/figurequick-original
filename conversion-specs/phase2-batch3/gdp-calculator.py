SPEC = {
 'slug': 'gdp-calculator',
 'title': 'GDP Calculator',
 'seo_title': 'GDP Calculator — Gross Domestic Product',
 'desc': 'Work out GDP per capita from GDP and population, and the GDP growth rate from a prior year, with this free GDP calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Turn GDP and population into GDP per capita, plus the growth rate.',
 'fields': [
   {'id': 'gdp', 'label': 'GDP ($ billions)', 'value': '1000'},
   {'id': 'population', 'label': 'Population', 'value': '50000000'},
   {'id': 'prior_gdp', 'label': 'Prior-year GDP ($ billions, optional)', 'value': '950'},
 ],
 'js': r'''function calc(inp){
  var gdp = +inp.gdp, pop = +inp.population, prior = +inp.prior_gdp;
  if(!(gdp >= 0)){ return [['Result', 'Enter a GDP of zero or more.']]; }
  if(!(pop > 0)){ return [['Result', 'Enter a population greater than zero.']]; }
  var perCapita = gdp * 1000000000 / pop;
  var growth = (prior > 0) ? pct((gdp - prior) / prior * 100, 2) : 'Enter a prior-year GDP to see the growth rate.';
  return [['GDP per capita', money(perCapita)], ['GDP growth rate', growth]];
}''',
 'how': '''<p>Gross domestic product, or GDP, is the total value of everything a country produces in a year. GDP per capita divides that total by the population, giving the average share of output per person — a rough way to compare living standards between countries of very different sizes. Enter GDP in billions of dollars and the population, and the calculator divides the two.</p>
<p>The growth rate compares this year with a prior year: subtract the prior-year GDP from the current GDP, divide by the prior-year GDP, and multiply by 100. A positive result means the economy grew; a negative one means it shrank. If you leave the prior-year GDP blank, the calculator shows the per-capita figure only.</p>
<p>These are simple displays of the numbers you enter, not economic data — the calculator does not look up any country's GDP or population. GDP per capita is an average, so it says nothing about how income is shared out within a country.</p>
<p>Example: A GDP of $1,000 billion shared across 50,000,000 people gives a GDP per capita of $20,000.00, and growth from $950 billion the year before is 5.26%.</p>''',
 'test': [
   {'inp': {'gdp': 1000, 'population': 50000000, 'prior_gdp': 950},
    'expect': [['GDP per capita', '$20,000.00'], ['GDP growth rate', '5.26%']]},
   {'inp': {'gdp': 500, 'population': 10000000, 'prior_gdp': 0},
    'expect': [['GDP per capita', '$50,000.00'], ['GDP growth rate', 'Enter a prior-year GDP to see the growth rate.']]},
   {'inp': {'gdp': 2100, 'population': 70000000, 'prior_gdp': 2000},
    'expect': [['GDP per capita', '$30,000.00'], ['GDP growth rate', '5.00%']]},
 ],
}

CATKEY = 'ecommerce'
