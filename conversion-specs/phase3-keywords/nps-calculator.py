SPEC = {
 'slug': 'nps-calculator', 'title': 'NPS Calculator',
 'seo_title': 'NPS Calculator — Net Promoter Score (2026)',
 'desc': 'Free NPS calculator: work out your Net Promoter Score from promoter, passive, and detractor counts, with the score and what it means.',
 'catname': 'Small Business Finance Calculators', 'catpage': 'small-business-calculators.html',
 'niche': 'Small Business Finance',
 'blurb': 'Work out your Net Promoter Score from survey responses.',
 'fields': [{'id': 'promoters', 'label': 'Promoters (Scored 9–10)', 'value': '70'}, {'id': 'passives', 'label': 'Passives (Scored 7–8)', 'value': '20'}, {'id': 'detractors', 'label': 'Detractors (Scored 0–6)', 'value': '10'}],
 'js': r'''
function calc(inp){
  var p = parseFloat(inp.promoters), pa = parseFloat(inp.passives), d = parseFloat(inp.detractors);
  var total = p + pa + d;
  var nps = total > 0 ? (p - d) / total * 100 : 0;
  var interp;
  if (total <= 0) interp = 'No responses yet';
  else if (nps >= 70) interp = 'World-class (70 or above)';
  else if (nps >= 50) interp = 'Excellent (50 to 69)';
  else if (nps >= 20) interp = 'Good (20 to 49)';
  else if (nps >= 0) interp = 'Needs improvement (0 to 19)';
  else interp = 'Poor (below 0)';
  return [['Net Promoter Score', num(nps, 1)],
          ['Promoters', pct(total > 0 ? p / total * 100 : 0, 1)],
          ['Detractors', pct(total > 0 ? d / total * 100 : 0, 1)],
          ['Interpretation', interp]];
}
''',
 'how': '''<p>NPS (Net Promoter Score) measures how likely customers are to recommend you, from a single survey question scored 0 to 10. Respondents who score 9 or 10 are promoters, 7 or 8 are passives, and 0 to 6 are detractors. The score is the percentage of promoters minus the percentage of detractors, so it runs from &minus;100 to +100.</p>
<p>Passives count in the total but not in the score: they dilute it, because every passive respondent is someone who is neither recommending you nor warning people away. That is why the score rewards turning passives into promoters just as much as it punishes detractors.</p>
<p>As a rough guide, above 70 is world-class, 50 to 69 is excellent, 20 to 49 is good, 0 to 19 needs improvement, and below 0 means you have more detractors than promoters. Averages vary a lot by industry, so the most useful comparison is your own score over time, not a single number in isolation.</p><p>Worked example: 70 promoters, 20 passives, and 10 detractors out of 100 responses is 70% promoters minus 10% detractors, for an NPS of <b>60.0</b> — <b>excellent (50 to 69)</b>.</p>''',
 'test': [{'inp': {'promoters': 70, 'passives': 20, 'detractors': 10}, 'expect': [['Net Promoter Score', '60.0'], ['Promoters', '70.0%'], ['Detractors', '10.0%'], ['Interpretation', 'Excellent (50 to 69)']]}, {'inp': {'promoters': 50, 'passives': 30, 'detractors': 20}, 'expect': [['Net Promoter Score', '30.0'], ['Promoters', '50.0%'], ['Detractors', '20.0%'], ['Interpretation', 'Good (20 to 49)']]}, {'inp': {'promoters': 30, 'passives': 30, 'detractors': 40}, 'expect': [['Net Promoter Score', '-10.0'], ['Promoters', '30.0%'], ['Detractors', '40.0%'], ['Interpretation', 'Poor (below 0)']]}],
}

CATKEY = 'small-business'
