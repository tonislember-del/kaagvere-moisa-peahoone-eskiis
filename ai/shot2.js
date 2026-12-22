// Peahoone V1 ja V3 alusvaated: savi ja värv, 4 vaadet, 1600 x 900
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const errs = [];
  for (const v of ['V1', 'V3']) for (const mode of ['clay', 'varv']) for (const view of ['N', 'S', 'A', 'T']) {
    const p = await b.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto('file://' + __dirname + `/ai.html?v=${v}&mode=${mode}&view=${view}`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 30000 });
    await p.waitForTimeout(300); await p.screenshot({ path: `${__dirname}/renderdus/peamaja-${v}-${mode}-${view}.png` }); await p.close(); }
  console.log('errs', errs.length, errs.slice(0, 3)); await b.close(); })();
