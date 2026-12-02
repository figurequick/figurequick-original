SPEC = {
 'slug': 'mortgage-payoff-calculator',
 'title': 'Mortgage Payoff Calculator',
 'seo_title': 'Mortgage Payoff Calculator',
 'desc': 'See how extra monthly payments shorten your mortgage, how many months you save, and how much interest you avoid paying.',
 'catname': 'Real Estate & Mortgages Calculators',
 'catpage': 'real-estate-calculators.html',
 'niche': 'Real Estate & Mortgages',
 'blurb': 'Find out how much faster your mortgage disappears with extra monthly payments.',
 'fields': [
   {'id': 'balance', 'label': 'Current Mortgage Balance ($)', 'value': '300000'},
   {'id': 'rate', 'label': 'Interest Rate (APR) (%)', 'value': '6.5'},
   {'id': 'remYears', 'label': 'Years Left on Mortgage', 'value': '25'},
   {'id': 'extraMonthly', 'label': 'Extra Payment Each Month ($)', 'value': '200'},
 ],
 'js': r'''
function pmt(principal, aprPct, months){
  if (months <= 0 || principal <= 0) return 0;
  var r = aprPct / 100 / 12;
  return r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months));
}
function calc(inp){
  var bal = inp.balance, rate = inp.rate, remY = Math.max(1, inp.remYears), extra = inp.extraMonthly;
  var r = rate / 100 / 12, n = remY * 12;
  var base = pmt(bal, rate, n), pay = base + extra;
  var b = bal, totInt = 0, mo = 0;
  while (b > 0.01 && mo < 1200){
    var intr = b * r;
    totInt += intr;
    var due = b + intr;
    b = due - Math.min(pay, due);
    mo++;
  }
  var origInt = Math.max(0, base * n - bal);
  var savedInt = Math.max(0, origInt - totInt);
  var yrs = Math.floor(mo / 12), rem = mo % 12;
  var payoffStr = yrs + ' Years' + (rem > 0 ? ' ' + rem + ' Months' : '');
  return [['New Monthly Payment', money(pay)],
          ['Time to Pay Off', payoffStr],
          ['Months Saved', num0(n - mo) + ' Months'],
          ['Total Interest Saved', money(savedInt)]];
}
''',
 'how': '''<p>Every mortgage payment is split between interest and principal, and the interest is always charged on the balance that is left. An extra payment goes straight to principal, so it shrinks the balance that all future interest is charged on. The effect compounds month after month, which is why a modest extra payment can cut years off a loan: $200 extra a month on a $300,000 mortgage at 6.5% with 25 years left pays it off 57 months early and saves about $68,042 in interest.</p>
<p>The calculation runs a month-by-month simulation. It starts from the standard payment M = P &times; r / (1 &minus; (1 + r)<sup>&minus;n</sup>), adds your extra payment, then steps forward: each month adds one month of interest to the balance and subtracts the full payment, until the balance reaches zero. The months saved are the original remaining months minus the simulated months, and the interest saved is the interest on the original schedule minus the interest in the simulation.</p>
<p>Extra payments help most early in the loan, when the balance is biggest and most of each payment is interest. The same $200 a month saves far less on a loan with only a few years left, because there is less future interest left to avoid. Before committing to extra payments, make sure the lender applies them to principal and that you still keep an emergency fund — money sent to the mortgage is hard to get back.</p>
<p>Example: On a $300,000 mortgage at 6.5% with 25 years left, adding $200 extra each month raises the payment to $2,225.62, pays the loan off in 20 years and 3 months — 57 months early — and saves $68,041.94 in interest.</p>''',
 'test': [
   {'inp': {'balance': 300000, 'rate': 6.5, 'remYears': 25, 'extraMonthly': 200},
    'expect': [['New Monthly Payment', '$2,225.62'], ['Time to Pay Off', '20 Years 3 Months'],
               ['Months Saved', '57 Months'], ['Total Interest Saved', '$68,041.94']]},
   {'inp': {'balance': 180000, 'rate': 5.75, 'remYears': 20, 'extraMonthly': 0},
    'expect': [['New Monthly Payment', '$1,263.75'], ['Time to Pay Off', '20 Years'],
               ['Months Saved', '0 Months'], ['Total Interest Saved', '$0.00']]},
   {'inp': {'balance': 250000, 'rate': 7.0, 'remYears': 30, 'extraMonthly': 150},
    'expect': [['New Monthly Payment', '$1,813.26'], ['Time to Pay Off', '23 Years 5 Months'],
               ['Months Saved', '79 Months'], ['Total Interest Saved', '$90,313.81']]},
 ],
}

CATKEY = 'real-estate'
