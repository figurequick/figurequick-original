SPEC = {
 'slug': 'bac-calculator',
 'title': 'BAC Calculator',
 'seo_title': 'BAC Calculator — Blood Alcohol Content',
 'desc': 'Estimate blood alcohol concentration (BAC) from drinks, body weight, sex, and hours since you started drinking. Estimates only — never drive after drinking.',
 'catname': 'Fitness & Health Calculators',
 'catpage': 'fitness-health-calculators.html',
 'niche': 'Fitness & Health Calculators',
 'blurb': 'Estimate your blood alcohol level from drinks, weight, and time.',
 'fields': [
   {'id': 'drinks', 'label': 'Standard drinks', 'value': '3'},
   {'id': 'weight', 'label': 'Body weight (kg)', 'value': '80'},
   {'id': 'hours', 'label': 'Hours since first drink', 'value': '2'},
   {'id': 'sex', 'label': 'Sex', 'type': 'select', 'value': 'male', 'options': [['male', 'Male'], ['female', 'Female']]},
 ],
 'js': r'''function calc(inp){
  var grams = inp.drinks * 14;
  var r = inp.sex === 'female' ? 0.55 : 0.68;
  var bac = Math.max(0, grams / (inp.weight * r * 10) - 0.015 * inp.hours);
  var zero = bac / 0.015;
  return [['Estimated BAC', num(bac, 3) + '%'],
          ['Alcohol consumed', num0(grams) + ' g'],
          ['Time until BAC reaches zero', num(zero, 1) + ' hours']];
}''',
 'how': '''<p>This calculator uses the Widmark formula. Each standard drink holds about 14 grams of pure alcohol, so the total alcohol is drinks times 14. Your estimated BAC is then total grams divided by body weight in kilograms times a body-water factor (0.68 for men, 0.55 for women) times 10, minus 0.015 percentage points for each hour since the first drink, because the body clears alcohol at roughly that rate.</p>
<p>The result is a percentage: 0.08% is the legal driving limit in most US states. A higher body weight spreads the same amount of alcohol over more body water, so the BAC comes out lower, while drinking over more hours lets the body clear more of it before the estimate is taken.</p>
<p>These are estimates only, not legal or medical guidance. Food, health, medicines, and individual differences all change how alcohol affects you, and the only safe choice after drinking is not to drive. If the estimate is above zero, wait until it reaches zero and you feel fully sober.</p>
<p>Example: A man weighing 80 kg who has 3 standard drinks over 2 hours gets an estimated BAC of 0.047%, from 42 g of alcohol, and the estimate would take about 3.1 hours to reach zero.</p>''',
 'test': [
   {'inp': {'drinks': 3, 'weight': 80, 'hours': 2, 'sex': 'male'},
    'expect': [['Estimated BAC', '0.047%'], ['Alcohol consumed', '42 g'], ['Time until BAC reaches zero', '3.1 hours']]},
   {'inp': {'drinks': 2, 'weight': 60, 'hours': 1, 'sex': 'female'},
    'expect': [['Estimated BAC', '0.070%'], ['Alcohol consumed', '28 g'], ['Time until BAC reaches zero', '4.7 hours']]},
 ],
}

CATKEY = 'health'
