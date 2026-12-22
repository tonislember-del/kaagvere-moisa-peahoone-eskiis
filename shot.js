const { chromium } = require('/opt/node-tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p = await b.newPage({ viewport: { width: 1500, height: 1000 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
  await p.goto('file:///home/user/kaagvere-moisa-peahoone-eskiis/out/1-korruseplaanid.html'); await p.waitForTimeout(800);
  for (const i of [1,2,3,4,5,6,7,8]) { const el = await p.$('#s'+i+' svg'); await el.screenshot({ path: 'shots/p'+i+'.png' }); }
  await p.goto('file:///home/user/kaagvere-moisa-peahoone-eskiis/out/2-asendiplaan.html'); await p.waitForTimeout(500);
  const svgs = await p.$$('.sheet svg'); let k=0; for (const s of svgs) await s.screenshot({ path: 'shots/site'+(++k)+'.png' });
  await p.goto('file:///home/user/kaagvere-moisa-peahoone-eskiis/out/4-mahumudel.html'); await p.waitForTimeout(2500);
  await (await p.$('#stage')).screenshot({ path: 'shots/3d-iso.png' });
  await p.click('#v-front'); await p.waitForTimeout(600); await (await p.$('#stage')).screenshot({ path: 'shots/3d-front.png' });
  await p.click('#f-B'); await p.click('#v-back'); await p.waitForTimeout(600); await (await p.$('#stage')).screenshot({ path: 'shots/3d-backB.png' });
  for (const f of ['3-pindade-tabel','5-kontrolltabel','6-vordlus']) { await p.goto('file:///home/user/kaagvere-moisa-peahoone-eskiis/out/'+f+'.html'); await p.waitForTimeout(400); await p.screenshot({ path: 'shots/'+f+'.png', fullPage: true }); }
  console.log('errors:', JSON.stringify(errs)); await b.close();
})();
