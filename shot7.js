const { chromium } = require('/opt/node-tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
  await p.goto('file:///home/user/kaagvere-moisa-peahoone-eskiis/out/7-ideevariandid.html'); await p.waitForTimeout(2500);
  for (const k of [1,2,3,4,5]) { await (await p.$('#v'+k)).screenshot({ path: 'shots/c'+k+'.png' }); }
  for (const k of [1,2,3,4,5]) { await p.click('#c-'+k); await p.waitForTimeout(400); await (await p.$('#stage')).screenshot({ path: 'shots/c3d-'+k+'.png' }); }
  await p.click('#c-3'); await p.click('#v-north'); await p.waitForTimeout(500); await (await p.$('#stage')).screenshot({ path: 'shots/c3d-north.png' });
  await p.click('#v-south'); await p.waitForTimeout(500); await (await p.$('#stage')).screenshot({ path: 'shots/c3d-south.png' });
  await p.screenshot({ path: 'shots/c-full.png', fullPage: true });
  console.log('errors:', JSON.stringify(errs)); await b.close();
})();
