#!/usr/bin/env python3
"""Fix Problem 3 (2026-11-20): Pro unlock modal must show a VISIBLE inline
'Invalid license key' error instead of relying on a native alert() that
automated browsers auto-dismiss and users can miss.

Changes:
- build_catalog.py (calculator template + homepage modal): add
  <p id="proUnlockError"> to the modal; wire the unlock handler to show/hide
  it inline; clear it on open and on typing.
- site/app.js (chart page handler): same wiring.
- site/marketplace-fee-comparison-chart.html: add the error <p> to its modal.
  (done separately via muse.edit)

All replacements are counted and asserted; the script aborts if any count
differs from expectation.
"""
import sys

def replace(path, old, new, expected):
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()
    n = text.count(old)
    assert n == expected, f"{path}: expected {expected}x {old[:60]!r}, found {n}x"
    text = text.replace(old, new)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"{path}: replaced {expected}x {old[:60]!r}")

BC = 'build_catalog.py'
APP = 'site/app.js'

# ---- build_catalog.py: modal HTML (2 copies: calculator template + homepage) ----
replace(BC,
    '<button id="unlockSubmit" class="btn btn-emerald">Unlock</button>\n</div>\n</div>\n</div>\n</div>',
    '<button id="unlockSubmit" class="btn btn-emerald">Unlock</button>\n</div>\n<p id="proUnlockError" role="alert" style="display:none;color:#b91c1c;font-size:0.85rem;margin:10px 0 0;"></p>\n</div>\n</div>\n</div>',
    2)

# ---- build_catalog.py: declare Er in the modal var list (2x) ----
replace(BC,
    ",Ee=document.getElementById('unlockSubmit'),H=document.getElementById('proStatusBadge');",
    ",Ee=document.getElementById('unlockSubmit'),H=document.getElementById('proStatusBadge'),Er=document.getElementById('proUnlockError');",
    2)

# ---- build_catalog.py: clear the error when the modal opens (2x) ----
replace(BC,
    "fqPush('pro_cta_click');F.classList.add('open');});",
    "fqPush('pro_cta_click');if(Er){Er.style.display='none';Er.textContent='';}F.classList.add('open');});",
    2)

# ---- build_catalog.py: empty input -> inline error, not alert (2x) ----
replace(BC,
    "if(!e){alert('Enter your unlock code first.');return;}",
    "if(!e){if(Er){Er.textContent='Enter your unlock code first.';Er.style.display='block';}return;}",
    2)

# ---- build_catalog.py: invalid code -> inline error, not alert (2x) ----
replace(BC,
    "ok?(localStorage.setItem('figurequick_pro_unlocked','true'),Ie(),F.classList.remove('open'),alert('Pro Unlocked! You now have unlimited CSV/Report exports across all 231 calculators.')):alert('Invalid license key. Complete checkout to receive your instant unlock code.');",
    "if(ok){localStorage.setItem('figurequick_pro_unlocked','true');Ie();if(Er){Er.style.display='none';Er.textContent='';}F.classList.remove('open');alert('Pro Unlocked! You now have unlimited CSV/Report exports across all 231 calculators.');}else if(Er){Er.textContent='Invalid license key. Complete checkout to receive your instant unlock code.';Er.style.display='block';}",
    2)

# ---- build_catalog.py: clear the error when the user types a new code (2x) ----
replace(BC,
    "ye&&F&&ye.addEventListener('click',function(){F.classList.remove('open');});",
    "ye&&F&&ye.addEventListener('click',function(){F.classList.remove('open');});_e&&_e.addEventListener('input',function(){if(Er){Er.style.display='none';Er.textContent='';}});",
    2)

# ---- site/app.js: declare Er (1x) ----
replace(APP,
    'H=document.getElementById("proStatusBadge"),Ce=document.getElementById("exportCsvBtn")',
    'H=document.getElementById("proStatusBadge"),Er=document.getElementById("proUnlockError"),Ce=document.getElementById("exportCsvBtn")',
    1)

# ---- site/app.js: clear the error when the modal opens (ge + gv, 2x) ----
replace(APP,
    '}catch(err){}F.classList.add("open")})',
    '}catch(err){}if(Er){Er.style.display="none";Er.textContent=""}F.classList.add("open")})',
    2)

# ---- site/app.js: empty input -> inline error, not alert (1x) ----
replace(APP,
    'if(!e){alert("Enter your unlock code first.");return}',
    'if(!e){if(Er){Er.textContent="Enter your unlock code first.";Er.style.display="block"}return}',
    1)

# ---- site/app.js: invalid code -> inline error, not alert (1x) ----
replace(APP,
    'ok?(localStorage.setItem("figurequick_pro_unlocked","true"),Ie(),F.classList.remove("open"),alert("Pro Unlocked! You now have unlimited CSV/Report exports across all 231 calculators.")):alert("Invalid license key. Complete checkout to receive your instant unlock code.")',
    'if(ok){localStorage.setItem("figurequick_pro_unlocked","true");Ie();if(Er){Er.style.display="none";Er.textContent=""}F.classList.remove("open");alert("Pro Unlocked! You now have unlimited CSV/Report exports across all 231 calculators.")}else if(Er){Er.textContent="Invalid license key. Complete checkout to receive your instant unlock code.";Er.style.display="block"}',
    1)

# ---- site/app.js: clear the error when the user types a new code (1x) ----
replace(APP,
    'ye&&F&&ye.addEventListener("click",()=>F.classList.remove("open"))',
    'ye&&F&&ye.addEventListener("click",()=>F.classList.remove("open")),_e&&_e.addEventListener("input",()=>{if(Er){Er.style.display="none";Er.textContent=""}})',
    1)

print("ALL PRO-MODAL FIXES APPLIED")
