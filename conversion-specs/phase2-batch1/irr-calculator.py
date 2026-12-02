SPEC = {
 'slug': 'irr-calculator',
 'title': 'IRR Calculator',
 'seo_title': 'IRR Calculator — Internal Rate of Return',
 'desc': 'Find the internal rate of return (IRR) for an investment from the initial outlay and the cash flow in each of the next five years.',
 'catname': 'Investing & Wealth Calculators',
 'catpage': 'investing-calculators.html',
 'niche': 'Investing & Wealth',
 'blurb': 'Find the internal rate of return from the initial outlay and the cash flow in each of the next five years.',
 'fields': [
   {'id': 'initialInvestment', 'label': 'Initial Investment ($)', 'value': '10000'},
   {'id': 'cashFlow1', 'label': 'Year 1 Cash Flow ($)', 'value': '3000'},
   {'id': 'cashFlow2', 'label': 'Year 2 Cash Flow ($)', 'value': '3500'},
   {'id': 'cashFlow3', 'label': 'Year 3 Cash Flow ($)', 'value': '4000'},
   {'id': 'cashFlow4', 'label': 'Year 4 Cash Flow ($)', 'value': '4500'},
   {'id': 'cashFlow5', 'label': 'Year 5 Cash Flow ($)', 'value': '5000'},
 ],
 'js': r'''
function calc(inp){
  var cfs = [inp.cashFlow1, inp.cashFlow2, inp.cashFlow3, inp.cashFlow4, inp.cashFlow5];
  var init = inp.initialInvestment;
  function npv(r){
    var v = -init;
    for (var i=0; i<cfs.length; i++) { v += cfs[i]/Math.pow(1+r, i+1); }
    return v;
  }
  var lo = -0.9, hi = 10, flo = npv(lo);
  for (var k=0; k<100; k++) {
    var mid = (lo+hi)/2, fm = npv(mid);
    if (flo*fm<=0) { hi = mid; } else { lo = mid; flo = fm; }
  }
  var irr = (lo+hi)/2*100;
  var total = 0;
  for (var j=0; j<cfs.length; j++) { total += cfs[j]; }
  return [['Internal Rate of Return (IRR)', pct(irr)],
          ['Total Cash Inflows', money(total)],
          ['Net Profit', money(total-init)]];
}
''',
 'how': '''<p>The internal rate of return is the discount rate that makes the net present value of an investment exactly zero: the present value of all future cash flows equals the initial investment. There is no closed-form formula for it when the cash flows differ from year to year, so this calculator finds it by bisection — it repeatedly halves the interval between −90% and 1000% until the rate that zeroes the NPV is pinned down.</p>
<p>An IRR above the return you could earn elsewhere means the investment clears your hurdle; an IRR below it means the money would do better in the alternative. Because IRR is a percentage, it is handy for ranking projects of different sizes, but it says nothing about scale — a small project can have a high IRR and still return fewer dollars than a larger one.</p>
<p>The total cash inflows line adds up the five yearly cash flows, and net profit is that total minus the initial investment. Enter zero for any year with no cash flow, and keep the cash flows in year order, since a dollar received in year 1 is worth more in present-value terms than the same dollar in year 5.</p>
<p>Example: Invest $10,000 and receive $3,000 in year 1, $3,500 in year 2, $4,000 in year 3, $4,500 in year 4, and $5,000 in year 5 — $20,000 in total — and the IRR is 25.75%, for a net profit of $10,000.</p>''',
 'test': [
   {'inp': {'initialInvestment': 10000, 'cashFlow1': 3000, 'cashFlow2': 3500, 'cashFlow3': 4000, 'cashFlow4': 4500, 'cashFlow5': 5000},
    'expect': [['Internal Rate of Return (IRR)', '25.75%'], ['Total Cash Inflows', '$20,000.00'],
               ['Net Profit', '$10,000.00']]},
   {'inp': {'initialInvestment': 20000, 'cashFlow1': 5000, 'cashFlow2': 6000, 'cashFlow3': 7000, 'cashFlow4': 8000, 'cashFlow5': 0},
    'expect': [['Internal Rate of Return (IRR)', '10.48%'], ['Total Cash Inflows', '$26,000.00'],
               ['Net Profit', '$6,000.00']]},
 ],
}

CATKEY = 'investing'
