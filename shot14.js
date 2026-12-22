const { chromium } = require('/opt/node-tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
  await p.goto('file:///home/user/kaagvere-moisa-peahoone-eskiis/out/14-kelder-ja-fassaadid.html'); await p.waitForTimeout(1500);
  const sh = await p.$$('.sheet'); console.log('sheets', sh.length);
  for (let i = 0; i < sh.length; i++) await sh[i].screenshot({ path: 'shots/t' + i + '.png' });
  await p.screenshot({ path: 'shots/t-full.png', fullPage: true });
  console.log('errors:', JSON.stringify(errs), 'overflowX', await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth));
  await p.setViewportSize({ width: 390, height: 800 }); await p.waitForTimeout(300);
  console.log('phone overflowX', await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth)); await b.close();
})();
