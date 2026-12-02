// Verify the app.js Pro-unlock gating using the ACTUAL shipped bytes.
// Extracts the unlock handler segment from site/app.js and runs it with mocked
// fetch/DOM in 4 scenarios. Exits non-zero if any expectation fails.
const fs = require('fs');
const src = fs.readFileSync('site/app.js', 'utf8');

const startMark = 'Ee.disabled=true;';
const endMark = 'Ee.textContent=_t;';
const start = src.indexOf(startMark);
if (start < 0) { console.error('FAIL: handler start not found'); process.exit(1); }
const end = src.indexOf(endMark, start);
if (end < 0) { console.error('FAIL: handler end not found'); process.exit(1); }
const segment = src.slice(start, end + endMark.length);

// The segment must contain the fetchFailed gate; the old ungated fallback must be gone.
if (!segment.includes('fetchFailed')) { console.error('FAIL: fetchFailed gate missing from shipped code'); process.exit(1); }
if (segment.includes('if(!ok&&p.proUnlockCode')) { console.error('FAIL: old ungated fallback still present'); process.exit(1); }
console.log('Shipped segment:\n' + segment + '\n');

// Build an async function (e, p, fetch, Ee) => ok from the extracted segment.
const run = new Function('e', 'p', 'fetch', 'Ee',
  'return (async () => { ' + segment + ' return ok; })();');

async function scenario(name, code, fetchImpl, expectOk) {
  const Ee = { disabled: false, textContent: 'Unlock' };
  const p = { proUnlockCode: 'FIGUREQUICK-PRO-2026' };
  const ok = await run(code, p, fetchImpl, Ee);
  const pass = ok === expectOk;
  console.log(`${pass ? 'PASS' : 'FAIL'} — ${name}: ok=${ok} (expected ${expectOk})`);
  if (!pass) process.exit(1);
}

(async () => {
  // (a) THE HOLE: function answers valid:false for the literal placeholder code -> must NOT unlock
  await scenario('validate-code says valid:false + literal "FIGUREQUICK-PRO-2026"',
    'FIGUREQUICK-PRO-2026',
    async () => ({ ok: true, json: async () => ({ valid: false }) }),
    false);
  // (b) function unreachable (throws) -> offline fallback still unlocks the legacy static code
  await scenario('fetch throws + literal code (offline fallback)',
    'FIGUREQUICK-PRO-2026',
    async () => { throw new Error('offline'); },
    true);
  // (c) genuinely issued code validated by the function -> unlocks
  await scenario('validate-code says valid:true + issued code',
    'FIGUREQUICK-PRO-2026-ABCD1234',
    async () => ({ ok: true, json: async () => ({ valid: true }) }),
    true);
  // (d) function answers HTTP 500 -> treated as unreachable, fallback applies
  await scenario('fetch returns ok:false (500) + literal code',
    'FIGUREQUICK-PRO-2026',
    async () => ({ ok: false, json: async () => ({}) }),
    true);
  console.log('ALL UNLOCK SCENARIOS PASS');
})();
