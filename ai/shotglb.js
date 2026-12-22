// 3D-mudelid (.glb) renderdusprogrammi jaoks: peahoone V1, V3; ridaelamud B, E
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch(); const errs = [];
  const jobs = [['ai.html?v=V1', 'peamaja-V1'], ['ai.html?v=V3', 'peamaja-V3'], ['rida.html?v=B', 'ridaelamu-B'], ['rida.html?v=E', 'ridaelamu-E']];
  for (const [q, name] of jobs) {
    const p = await b.newPage({ viewport: { width: 800, height: 450 } });
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto('file://' + __dirname + '/' + q + '&mode=varv&export=1'); await p.waitForFunction(() => document.title === 'glb', null, { timeout: 60000 });
    const g = await p.evaluate(() => window.GLB); fs.writeFileSync(`${__dirname}/renderdus/${name}.glb`, Buffer.from(g, 'base64')); await p.close(); }
  console.log('errs', errs.length, errs.slice(0, 3)); await b.close(); })();
