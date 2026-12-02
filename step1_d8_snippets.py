"""D8 snippet generators: white-label.html + for-business.html.
Adds &brand= and &cta= (URL-encoded, only when non-empty after trim) to the
generated <iframe src>. Max lengths: brand 60, cta 40 (enforced on input).
"""
import sys

# ---------- white-label.html ----------
path = 'site/white-label.html'
src = open(path).read()

old_build = """  function buildSnippet(slug, hex) {
    var h = cleanHex(hex) || DEFAULT_COLOR;
    return '<iframe src="https://figurequick.com/' + String(slug || 'mortgage-calculator') + '.html?embed=1&wl=YOUR-WHITE-LABEL-KEY&accent=' + h + '" width="100%" height="680" style="border:1px solid #243252;border-radius:14px;" loading="lazy"></iframe>';
  }"""
new_build = """  function buildSnippet(slug, hex, brand, cta) {
    var h = cleanHex(hex) || DEFAULT_COLOR;
    var src = 'https://figurequick.com/' + String(slug || 'mortgage-calculator') + '.html?embed=1&wl=YOUR-WHITE-LABEL-KEY&accent=' + h;
    var b = String(brand || '').trim().slice(0, 60);
    if (b) src += '&brand=' + encodeURIComponent(b);
    var c = String(cta || '').trim().slice(0, 40);
    if (c) src += '&cta=' + encodeURIComponent(c);
    return '<iframe src="' + src + '" width="100%" height="680" style="border:1px solid #243252;border-radius:14px;" loading="lazy"></iframe>';
  }"""
assert src.count(old_build) == 1, 'white-label buildSnippet anchor != 1'
src = src.replace(old_build, new_build, 1)

# label slice 30 -> 40 (cta max 40, matching the receiver); keep DEFAULT_BTN fallback
old_label = "          var label = String(btnInput.value || '').trim().slice(0, 30) || DEFAULT_BTN;"
new_label = "          var label = String(btnInput.value || '').trim().slice(0, 40) || DEFAULT_BTN;\n          var ctaInput = String(btnInput.value || '').trim().slice(0, 40);"
assert src.count(old_label) == 1, 'white-label label anchor != 1'
src = src.replace(old_label, new_label, 1)

old_call = "          snippetCode.textContent = buildSnippet(slug, color);"
new_call = "          snippetCode.textContent = buildSnippet(slug, color, brand, ctaInput);"
assert src.count(old_call) == 1, 'white-label buildSnippet call anchor != 1'
src = src.replace(old_call, new_call, 1)

open(path, 'w').write(src)
print('OK white-label.html')

# ---------- for-business.html ----------
path = 'site/for-business.html'
src = open(path).read()

old_fb = """  function buildEmbedSnippet(slug, accent, title) {
    var hex = String(accent || '#2563EB').replace(/^#/, '').toUpperCase();
    if (!/^[0-9A-F]{6}$/.test(hex)) { hex = '2563EB'; }
    var safeTitle = String(title || 'SIP Calculator').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    return '<iframe src="https://figurequick.com/calculator.html?slug=' + encodeURIComponent(slug || 'sip-calculator') + '&embed=1&accent=' + hex + '" width="100%" height="600" style="border:0" title="' + safeTitle + ' — FigureQuick" loading="lazy"></iframe>';
  }"""
new_fb = """  function buildEmbedSnippet(slug, accent, title, brand, cta) {
    var hex = String(accent || '#2563EB').replace(/^#/, '').toUpperCase();
    if (!/^[0-9A-F]{6}$/.test(hex)) { hex = '2563EB'; }
    var safeTitle = String(title || 'SIP Calculator').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    var src = 'https://figurequick.com/calculator.html?slug=' + encodeURIComponent(slug || 'sip-calculator') + '&embed=1&accent=' + hex;
    var b = String(brand || '').trim().slice(0, 60);
    if (b) src += '&brand=' + encodeURIComponent(b);
    var c = String(cta || '').trim().slice(0, 40);
    if (c) src += '&cta=' + encodeURIComponent(c);
    return '<iframe src="' + src + '" width="100%" height="600" style="border:0" title="' + safeTitle + ' — FigureQuick" loading="lazy"></iframe>';
  }"""
assert src.count(old_fb) == 1, 'for-business buildEmbedSnippet anchor != 1'
src = src.replace(old_fb, new_fb, 1)

old_upd = """  function updateLeadSnippet() {
    if (!leadSnippetCode || !embedCalculatorSelect) { return; }
    var calc = selectedCalculator();
    leadSnippetCode.textContent = buildEmbedSnippet(calc.slug, brandColor, calc.title);
  }"""
new_upd = """  function updateLeadSnippet() {
    if (!leadSnippetCode || !embedCalculatorSelect) { return; }
    var calc = selectedCalculator();
    var brandVal = businessNameInput ? String(businessNameInput.value || '').trim().slice(0, 60) : '';
    var ctaVal = buttonLabelInput ? String(buttonLabelInput.value || '').trim().slice(0, 40) : '';
    leadSnippetCode.textContent = buildEmbedSnippet(calc.slug, brandColor, calc.title, brandVal, ctaVal);
  }"""
assert src.count(old_upd) == 1, 'for-business updateLeadSnippet anchor != 1'
src = src.replace(old_upd, new_upd, 1)

open(path, 'w').write(src)
print('OK for-business.html')
print('D8 snippet generators done.')
