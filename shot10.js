const { chromium } = require('/opt/node-tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
  await p.goto('file:///home/user/kaagvere-moisa-peahoone-eskiis/out/10-variant-7AB.html'); await p.waitForTimeout(2500);
  for (const k of ['7A','7B']) { await (await p.$('#v'+k)).screenshot({ path: 'shots/m'+k+'.png' }); }
  for (const k of ['7A','7B']) { await p.click('#c-'+k); await p.click('#v-iso'); await p.waitForTimeout(400); await (await p.$('#stage')).screenshot({ path: 'shots/m3d-'+k+'.png' });
    await p.click('#v-north'); await p.waitForTimeout(400); await (await p.$('#stage')).screenshot({ path: 'shots/m3d-'+k+'n.png' }); }
  
  await p.screenshot({ path: 'shots/m-top.png' });
  await p.evaluate(()=>scrollTo(0,document.body.scrollHeight)); await p.waitForTimeout(300); await p.screenshot({ path: 'shots/m-bot.png' });
  console.log('errors:', JSON.stringify(errs), 'overflowX', await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth)); await b.close();
})();
