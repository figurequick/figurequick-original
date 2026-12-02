SPEC = {
 'slug': 'iban-calculator', 'title': 'IBAN Calculator',
 'seo_title': 'IBAN Calculator — Validate Check Digits (2026)',
 'desc': 'Free IBAN calculator: validate any International Bank Account Number with the mod-97 check and work out the two check digits from a country code and BBAN.',
 'catname': 'Financial Calculators', 'catpage': 'financial-calculators.html',
 'blurb': 'Validate an IBAN and work out its check digits.',
 'fields': [{'id': 'iban', 'label': 'IBAN to Validate', 'type': 'text', 'value': 'GB29 NWBK 6016 1331 9268 19'}, {'id': 'country', 'label': 'Country Code (for Check Digits)', 'type': 'text', 'value': 'GB'}, {'id': 'bban', 'label': 'BBAN — Basic Bank Account Number', 'type': 'text', 'value': 'NWBK60161331926819'}],
 'js': r'''
function mod97(s){
  var r = 0;
  for (var i = 0; i < s.length; i++){
    var c = s.charAt(i);
    var v = (c >= '0' && c <= '9') ? c : String(c.charCodeAt(0) - 55);
    for (var j = 0; j < v.length; j++){ r = (r * 10 + parseInt(v.charAt(j), 10)) % 97; }
  }
  return r;
}
function calc(inp){
  var raw = String(inp.iban || '').replace(/\s+/g, '').toUpperCase();
  var ok = /^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$/.test(raw) && mod97(raw.slice(4) + raw.slice(0, 4)) === 1;
  var cc = String(inp.country || '').replace(/\s+/g, '').toUpperCase().slice(0, 2);
  var bban = String(inp.bban || '').replace(/\s+/g, '').toUpperCase();
  var cd = '—';
  if (/^[A-Z]{2}$/.test(cc) && /^[A-Z0-9]+$/.test(bban)){
    var n = 98 - mod97(bban + cc + '00');
    cd = (n < 10 ? '0' : '') + n;
  }
  var fmt = raw.replace(/(.{4})/g, '$1 ').trim();
  return [['IBAN Valid', ok ? 'Valid' : 'Invalid'],
          ['Formatted IBAN', fmt || '—'],
          ['Country Code', raw.length >= 2 ? raw.slice(0, 2) : '—'],
          ['Check Digits', cd]];
}
''',
 'how': '''<p>An IBAN (International Bank Account Number) starts with a two-letter country code, then two check digits, then the BBAN — the basic bank account number used inside that country. IBANs are 15 to 34 characters long depending on the country, and the check digits are what catch typing mistakes before money is sent to the wrong account.</p>
<p>Validation uses the mod-97 check from the ISO 13616 standard. Move the first four characters to the end, convert every letter to a number (A = 10 through Z = 35), and divide the long number by 97: a valid IBAN leaves a remainder of exactly 1. The check digits themselves are worked out the other way round — take the BBAN plus the country code plus 00, find its remainder mod 97, and subtract that from 98.</p>
<p>A valid IBAN only proves the number is well formed, not that the account exists or belongs to the person you expect. Always confirm the recipient details separately before sending money, and never share a full IBAN in a public place.</p><p>Worked example: GB29 NWBK 6016 1331 9268 19 rearranges to NWBK60161331926819GB29, converts to a long number, and leaves a remainder of <b>1</b> when divided by 97, so it is <b>Valid</b>. The check digits for country code GB and BBAN NWBK60161331926819 are <b>29</b>, because 98 minus the mod-97 remainder of the BBAN plus GB00 is 29.</p>''',
 'test': [{'inp': {'iban': 'GB29 NWBK 6016 1331 9268 19', 'country': 'GB', 'bban': 'NWBK60161331926819'}, 'expect': [['IBAN Valid', 'Valid'], ['Formatted IBAN', 'GB29 NWBK 6016 1331 9268 19'], ['Country Code', 'GB'], ['Check Digits', '29']]}, {'inp': {'iban': 'DE89 3704 0044 0532 0130 00', 'country': 'DE', 'bban': '370400440532013000'}, 'expect': [['IBAN Valid', 'Valid'], ['Formatted IBAN', 'DE89 3704 0044 0532 0130 00'], ['Country Code', 'DE'], ['Check Digits', '89']]}, {'inp': {'iban': 'GB29 NWBK 6016 1331 9268 18', 'country': 'GB', 'bban': 'NWBK60161331926819'}, 'expect': [['IBAN Valid', 'Invalid'], ['Check Digits', '29']]}],
}

CATKEY = 'loans'
