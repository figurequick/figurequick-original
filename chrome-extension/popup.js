(function() {
  const cfg = window.FIGUREQUICK_CONFIG;
  const platforms = window.FIGUREQUICK_PLATFORMS;

  const modeEl = document.getElementById('extMode');
  const platWrap = document.getElementById('platWrap');
  const sel = document.getElementById('extPlatform');
  const lbl1 = document.getElementById('lbl1');
  const lbl2 = document.getElementById('lbl2');
  const lbl3 = document.getElementById('lbl3');
  const inp1 = document.getElementById('inp1');
  const inp2 = document.getElementById('inp2');
  const inp3 = document.getElementById('inp3');

  const k1Title = document.getElementById('k1Title');
  const k1Val = document.getElementById('k1Val');
  const k1Sub = document.getElementById('k1Sub');
  const k2Title = document.getElementById('k2Title');
  const k2Val = document.getElementById('k2Val');
  const k2Sub = document.getElementById('k2Sub');
  const k3Title = document.getElementById('k3Title');
  const k3Val = document.getElementById('k3Val');
  const k3Sub = document.getElementById('k3Sub');

  const revLabel = document.getElementById('revLabel');
  const revVal = document.getElementById('revVal');
  const affBadge = document.getElementById('extAffBadge');
  const affTitle = document.getElementById('extAffTitle');
  const affLink = document.getElementById('extAffLink');
  const openWebLink = document.getElementById('openWebLink');

  platforms.forEach(p => {
    const opt = document.createElement('option');
    opt.value = p.id;
    opt.textContent = p.name + ' (' + p.percentFee + '% + $' + p.fixedFee.toFixed(2) + ')';
    sel.appendChild(opt);
  });

  const modePresets = {
    ecom:      { l1: 'Sale Price ($)', v1: 100, l2: 'Product COGS ($)', v2: 25, l3: 'Ship Cost ($)', v3: 0, aff: 'shopify', page: 'index.html' },
    mortgage:  { l1: 'Home Price ($)', v1: 425000, l2: 'Down Pmt (%)', v2: 20, l3: 'Rate APR (%)', v3: 6.25, aff: 'real-estate', page: 'mortgage-payment-calculator.html' },
    sba:       { l1: 'Loan Amt ($)', v1: 150000, l2: 'APR Rate (%)', v2: 9.25, l3: 'Term (Years)', v3: 10, aff: 'small-business', page: 'sba-business-loan-calculator.html' },
    insurance: { l1: 'Annual Inc ($)', v1: 95000, l2: 'Years Needed', v2: 15, l3: 'Debts/Mort ($)', v3: 320000, aff: 'insurance', page: 'life-insurance-calculator.html' },
    freelance: { l1: 'Target Net ($)', v1: 100000, l2: 'Billable Hrs/Wk', v2: 28, l3: 'Tax + Exp (%)', v3: 32, aff: 'freelance', page: 'freelance-hourly-rate-calculator.html' },
    concrete:  { l1: 'Length (Ft)', v1: 24, l2: 'Width (Ft)', v2: 24, l3: 'Depth (In)', v3: 4, aff: 'construction', page: 'concrete-calculator.html' },
    scorp:     { l1: 'Net Profit ($)', v1: 140000, l2: 'S-Corp Salary', v2: 60000, l3: 'Admin Cost ($)', v3: 1800, aff: 'tax', page: 'llc-vs-scorp-tax-calculator.html' },
    fire:      { l1: 'Annual Spend', v1: 72000, l2: 'Saved Now ($)', v2: 145000, l3: 'Save/Mo ($)', v3: 2500, aff: 'retirement', page: 'fire-retirement-calculator.html' },
    invest:    { l1: 'Initial ($)', v1: 25000, l2: 'Monthly ($)', v2: 1000, l3: 'Years @ 9%', v3: 20, aff: 'investing', page: 'compound-interest-calculator.html' },
    tdee:      { l1: 'Weight (lbs)', v1: 180, l2: 'Height (in)', v2: 70, l3: 'Goal (+/- kcal)', v3: -500, aff: 'health', page: 'tdee-calorie-calculator.html' },
    auto:      { l1: 'Car Price ($)', v1: 38000, l2: 'Down + Trade', v2: 6000, l3: 'APR (%) 60m', v3: 6.49, aff: 'auto', page: 'auto-loan-calculator.html' }
  };

  function fmt(n) {
    return (n < 0 ? '-$' : '$') + Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function pmt(p, apr, mos) {
    const r = (apr / 100) / 12;
    return r > 0 ? p * (r * Math.pow(1 + r, mos)) / (Math.pow(1 + r, mos) - 1) : p / mos;
  }

  modeEl.addEventListener('change', () => {
    const m = modePresets[modeEl.value] || modePresets.ecom;
    platWrap.style.display = modeEl.value === 'ecom' ? 'block' : 'none';
    lbl1.textContent = m.l1; inp1.value = m.v1;
    lbl2.textContent = m.l2; inp2.value = m.v2;
    lbl3.textContent = m.l3; inp3.value = m.v3;
    update();
  });

  function update() {
    const mode = modeEl.value;
    const m = modePresets[mode] || modePresets.ecom;
    const v1 = parseFloat(inp1.value) || 0;
    const v2 = parseFloat(inp2.value) || 0;
    const v3 = parseFloat(inp3.value) || 0;

    openWebLink.href = (cfg.siteUrl || 'https://figurequick.com') + '/' + m.page;

    if (mode === 'ecom') {
      const p = platforms.find(x => x.id === sel.value) || platforms[0];
      const fee = v1 > 0 ? (v1 * (p.percentFee / 100)) + p.fixedFee : 0;
      const payout = v1 - fee;
      const profit = payout - v2 - v3;
      const rev = v1 > 0 ? (v1 + p.fixedFee) / (1 - p.percentFee / 100) : 0;
      k1Title.textContent = 'Platform Fee'; k1Val.textContent = fmt(fee); k1Sub.textContent = (v1 > 0 ? (fee / v1 * 100).toFixed(1) : 0) + '% rate';
      k2Title.textContent = 'Net Payout'; k2Val.textContent = fmt(payout); k2Sub.textContent = 'After fees';
      k3Title.textContent = 'Net Profit'; k3Val.textContent = fmt(profit); k3Sub.textContent = (v1 > 0 ? (profit / v1 * 100).toFixed(1) : 0) + '% margin';
      revLabel.textContent = 'Reverse Invoice (to net 100%):'; revVal.textContent = fmt(rev);
    } else if (mode === 'mortgage') {
      const loan = v1 * (1 - v2 / 100);
      const pi = pmt(loan, v3, 360);
      const taxIns = (v1 * 0.014) / 12;
      k1Title.textContent = 'Monthly P&I'; k1Val.textContent = fmt(pi); k1Sub.textContent = '30-Yr Fixed';
      k2Title.textContent = 'Est. Tax & Ins'; k2Val.textContent = fmt(taxIns); k2Sub.textContent = 'Escrow/mo';
      k3Title.textContent = 'Total PITI/Mo'; k3Val.textContent = fmt(pi + taxIns); k3Sub.textContent = 'Loan: ' + fmt(loan);
      revLabel.textContent = '30-Yr Total Interest:'; revVal.textContent = fmt(pi * 360 - loan);
    } else if (mode === 'sba') {
      const mos = Math.max(12, v3 * 12);
      const moPmt = pmt(v1, v2, mos);
      const totInt = moPmt * mos - v1;
      k1Title.textContent = 'Monthly Pmt'; k1Val.textContent = fmt(moPmt); k1Sub.textContent = v3 + ' yrs @ ' + v2 + '%';
      k2Title.textContent = 'Annual Debt'; k2Val.textContent = fmt(moPmt * 12); k2Sub.textContent = 'Per year';
      k3Title.textContent = 'Total Interest'; k3Val.textContent = fmt(totInt); k3Sub.textContent = 'Over term';
      revLabel.textContent = 'Min NOI Needed (1.25x DSCR):'; revVal.textContent = fmt(moPmt * 12 * 1.25) + '/yr';
    } else if (mode === 'insurance') {
      const need = (v1 * v2) + v3;
      const estMo = (need / 1000) * 0.065;
      k1Title.textContent = 'DIME Need'; k1Val.textContent = '$' + Math.round(need / 1000) + 'k'; k1Sub.textContent = 'Total shield';
      k2Title.textContent = 'Income Pool'; k2Val.textContent = '$' + Math.round((v1 * v2) / 1000) + 'k'; k2Sub.textContent = v2 + ' yrs pay';
      k3Title.textContent = 'Est. 20Yr Term'; k3Val.textContent = fmt(estMo) + '/mo'; k3Sub.textContent = 'Preferred rate';
      revLabel.textContent = 'Recommended Policy Size:'; revVal.textContent = fmt(need);
    } else if (mode === 'freelance') {
      const hrsYr = Math.max(1, v2 * 48);
      const gross = v1 / Math.max(0.1, 1 - v3 / 100);
      const hr = gross / hrsYr;
      k1Title.textContent = 'Min Hourly'; k1Val.textContent = fmt(hr) + '/hr'; k1Sub.textContent = hrsYr + ' hrs/yr';
      k2Title.textContent = '8-Hr Day Rate'; k2Val.textContent = fmt(hr * 8); k2Sub.textContent = 'Per day';
      k3Title.textContent = 'Gross Needed'; k3Val.textContent = '$' + Math.round(gross / 1000) + 'k/yr'; k3Sub.textContent = 'Before tax/exp';
      revLabel.textContent = 'Weekly Retainer (at ' + v2 + 'h/wk):'; revVal.textContent = fmt(hr * v2);
    } else if (mode === 'concrete') {
      const cuFt = v1 * v2 * (v3 / 12) * 1.10;
      const yds = cuFt / 27;
      const bags = Math.ceil(cuFt / 0.60);
      k1Title.textContent = 'Cubic Yards'; k1Val.textContent = yds.toFixed(2) + ' yd³'; k1Sub.textContent = 'Inc 10% waste';
      k2Title.textContent = '80-lb Bags'; k2Val.textContent = bags + ' bags'; k2Sub.textContent = '0.60 ft³/bag';
      k3Title.textContent = 'Est. Truck Cost'; k3Val.textContent = fmt(yds * 165); k3Sub.textContent = '@$165/yd³';
      revLabel.textContent = 'Slab Area (' + v1 + '\' × ' + v2 + '\'):'; revVal.textContent = Math.round(v1 * v2) + ' sq ft';
    } else if (mode === 'scorp') {
      const llcSe = v1 * 0.9235 * 0.153;
      const scorpSe = Math.min(v1, v2) * 0.153;
      const saved = Math.max(0, llcSe - scorpSe - v3);
      k1Title.textContent = 'LLC SE Tax'; k1Val.textContent = fmt(llcSe); k1Sub.textContent = '15.3% FICA';
      k2Title.textContent = 'S-Corp FICA'; k2Val.textContent = fmt(scorpSe); k2Sub.textContent = 'On salary only';
      k3Title.textContent = 'Net Saved/Yr'; k3Val.textContent = fmt(saved); k3Sub.textContent = 'After admin';
      revLabel.textContent = '0%-FICA Distribution:'; revVal.textContent = fmt(Math.max(0, v1 - v2 - v3));
    } else if (mode === 'fire') {
      const fireNum = v1 / 0.04;
      let b = v2, m = 0;
      while (b < fireNum && m < 600) { b = b * (1 + 0.075 / 12) + v3; m++; }
      k1Title.textContent = 'FIRE Number'; k1Val.textContent = '$' + Math.round(fireNum / 1000) + 'k'; k1Sub.textContent = '25x Spend (4%)';
      k2Title.textContent = 'Years to FIRE'; k2Val.textContent = (m / 12).toFixed(1) + ' yrs'; k2Sub.textContent = '@ 7.5% real';
      k3Title.textContent = 'Safe Monthly'; k3Val.textContent = fmt(v1 / 12); k3Sub.textContent = 'Perpetual';
      revLabel.textContent = 'Remaining FIRE Gap:'; revVal.textContent = fmt(Math.max(0, fireNum - v2));
    } else if (mode === 'invest') {
      const r = 0.09 / 12, n = Math.max(1, v3) * 12;
      const fv = v1 * Math.pow(1 + r, n) + v2 * ((Math.pow(1 + r, n) - 1) / r);
      const prin = v1 + v2 * n;
      k1Title.textContent = 'Future Value'; k1Val.textContent = '$' + Math.round(fv / 1000) + 'k'; k1Sub.textContent = 'In ' + v3 + ' yrs';
      k2Title.textContent = 'Contributed'; k2Val.textContent = '$' + Math.round(prin / 1000) + 'k'; k2Sub.textContent = 'Principal';
      k3Title.textContent = 'Total Growth'; k3Val.textContent = '$' + Math.round((fv - prin) / 1000) + 'k'; k3Sub.textContent = 'Compound int';
      revLabel.textContent = 'Exact Ending Balance:'; revVal.textContent = fmt(fv);
    } else if (mode === 'tdee') {
      const bmr = 10 * (v1 * 0.4536) + 6.25 * (v2 * 2.54) - 5 * 30 + 5;
      const tdee = bmr * 1.55;
      const target = tdee + v3;
      k1Title.textContent = 'Target Kcal'; k1Val.textContent = Math.round(target) + ''; k1Sub.textContent = 'kcal / day';
      k2Title.textContent = 'Maint. TDEE'; k2Val.textContent = Math.round(tdee) + ''; k2Sub.textContent = 'kcal / day';
      k3Title.textContent = 'Daily Protein'; k3Val.textContent = Math.round(v1) + 'g'; k3Sub.textContent = '1.0g per lb';
      revLabel.textContent = 'Weekly Weight Change:'; revVal.textContent = ((v3 * 7) / 3500).toFixed(2) + ' lbs/wk';
    } else if (mode === 'auto') {
      const loan = Math.max(0, v1 * 1.07 - v2);
      const moPmt = pmt(loan, v3, 60);
      const totInt = moPmt * 60 - loan;
      k1Title.textContent = 'Monthly Pmt'; k1Val.textContent = fmt(moPmt); k1Sub.textContent = '60 mos @ ' + v3 + '%';
      k2Title.textContent = 'Loan Amount'; k2Val.textContent = fmt(loan); k2Sub.textContent = 'Inc 7% tax';
      k3Title.textContent = 'Total Interest'; k3Val.textContent = fmt(totInt); k3Sub.textContent = 'Over 60 mos';
      revLabel.textContent = 'Total Out-of-Pocket Cost:'; revVal.textContent = fmt(v2 + moPmt * 60);
    }

    const aff = (cfg.affiliates && cfg.affiliates[m.aff]) || cfg.affiliates.shopify;
    if (aff) {
      affBadge.textContent = aff.badge;
      affTitle.textContent = aff.headline;
      affLink.href = aff.url;
    }
  }

  [sel, inp1, inp2, inp3].forEach(el => el.addEventListener('input', update));
  update();
})();
