"""P0 remainder for the stock profit calculator (step 9 only).
Steps 1-8 of edit_sp_p0.py were already applied; this script does only
the home.js search entry. NOTE: the build re-serializes home.js with
ensure_ascii=True (the EPS entry's em dash is stored as \\u2014), so
the match must use ensure_ascii=True too.
"""
import json, re

hj = 'site/home.js'
hjs = open(hj).read()
m = re.search(r'var FIGUREQUICK_CALCULATORS = (\[.*?\]);', hjs, re.S)
entries = json.loads(m.group(1))
eps_e = [e for e in entries if 'eps-calculator' in e['u']]
assert len(eps_e) == 1
eps_json = json.dumps(eps_e[0], ensure_ascii=True, separators=(',', ':'))
assert hjs.count(eps_json) == 1
sp_e = {'t': 'Stock Profit Calculator', 'u': './stock-profit-calculator.html', 'n': 'Investing & Wealth',
 'k': 'break buy capital commission even gain loss long price profit return sell shares short tax trade',
 'p': 'stock profit calculator how to calculate stock profit stock gain calculator stock profit margin calculator Use this free stock profit calculator to work out the profit on a stock trade, the return on your money, the break-even price, and the profit after tax — whether you went long or short. Enter your'}
sp_json = json.dumps(sp_e, ensure_ascii=True, separators=(',', ':'))
open(hj, 'w').write(hjs.replace(eps_json, eps_json + ',' + sp_json))
entries2 = json.loads(re.search(r'var FIGUREQUICK_CALCULATORS = (\[.*?\]);', open(hj).read(), re.S).group(1))
assert len(entries2) == 241, len(entries2)
assert any('stock-profit' in e['u'] for e in entries2)
print('home.js entry added (241 entries)')
