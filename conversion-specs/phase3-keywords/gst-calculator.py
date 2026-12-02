SPEC = {
 'slug': 'gst-calculator', 'title': 'GST Calculator',
 'seo_title': 'GST Calculator India — Add or Remove GST',
 'desc': 'Free GST calculator for India: add GST to a price or pull GST out of a GST-inclusive price at 0%, 5%, 12%, 18%, or 28%.',
 'catname': 'Tax & S-Corp Strategy Calculators', 'catpage': 'tax-calculators.html',
 'niche': 'Tax & S-Corp Strategy',
 'blurb': 'Add GST to a price or pull it out of a GST-inclusive price.',
 'fields': [{'id': 'price', 'label': 'Price (₹)', 'value': '1000'}, {'id': 'rate', 'label': 'GST Rate', 'type': 'select', 'value': '18', 'options': [['0', '0% (Exempt)'], ['5', '5%'], ['12', '12%'], ['18', '18%'], ['28', '28%']]}, {'id': 'mode', 'label': 'Price Type', 'type': 'select', 'value': 'exclusive', 'options': [['exclusive', 'Price excludes GST (add GST)'], ['inclusive', 'Price includes GST (remove GST)']]}],
 'js': r'''
function inr(v){ return '₹' + Number(v).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}); }
function calc(inp){
  var price = parseFloat(inp.price), rate = parseFloat(inp.rate);
  var gst, net, gross;
  if (inp.mode === 'inclusive'){
    gst = price * rate / (100 + rate);
    net = price - gst;
    gross = price;
  } else {
    gst = price * rate / 100;
    net = price;
    gross = price + gst;
  }
  return [['GST Amount', inr(gst)],
          ['Net Price', inr(net)],
          ['Gross Price', inr(gross)]];
}
''',
 'how': '''<p>GST (Goods and Services Tax) is India's tax on the supply of goods and services, charged in slabs of 0%, 5%, 12%, 18%, and 28% depending on what is being sold. When a price excludes GST, the tax is simply price &times; rate / 100, and the gross price is the price plus that tax.</p>
<p>When a price already includes GST, the tax is not price &times; rate / 100 — that would overstate it, because the price itself contains the tax. Instead the GST inside an inclusive price is price &times; rate / (100 + rate), and the net price is the price minus that GST. At 18%, the GST in a ₹1,000 inclusive price is ₹152.54, not ₹180.</p>
<p>Businesses registered for GST usually quote prices exclusive of tax and add GST at the till, while consumer prices on a shelf are usually inclusive. Pick the price type that matches your number before you calculate, because the two give very different answers.</p><p>Worked example: a ₹1,000 price excluding GST at 18% carries <b>₹180.00</b> of GST, for a gross price of <b>₹1,180.00</b>. The same ₹1,000 as a GST-inclusive price contains only <b>₹152.54</b> of GST, leaving a net price of <b>₹847.46</b>.</p>''',
 'test': [{'inp': {'price': 1000, 'rate': '18', 'mode': 'exclusive'}, 'expect': [['GST Amount', '₹180.00'], ['Net Price', '₹1,000.00'], ['Gross Price', '₹1,180.00']]}, {'inp': {'price': 1000, 'rate': '18', 'mode': 'inclusive'}, 'expect': [['GST Amount', '₹152.54'], ['Net Price', '₹847.46'], ['Gross Price', '₹1,000.00']]}, {'inp': {'price': 10000, 'rate': '28', 'mode': 'exclusive'}, 'expect': [['GST Amount', '₹2,800.00'], ['Net Price', '₹10,000.00'], ['Gross Price', '₹12,800.00']]}],
}

CATKEY = 'tax'
