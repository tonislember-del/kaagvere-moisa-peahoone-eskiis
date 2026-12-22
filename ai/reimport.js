const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({args: ['--allow-file-access-from-files']});
  for (const f of ['peamaja-V1', 'peamaja-V3', 'ridaelamu-B', 'ridaelamu-E']) {
    const p = await b.newPage({ viewport: { width: 800, height: 450 } });
    await p.goto('file://' + __dirname + '/reimport.html'); await p.evaluate(b64 => window.loadGLB(b64), require('fs').readFileSync(__dirname + '/renderdus/' + f + '.glb').toString('base64')); await p.waitForFunction(() => document.title !== '', null, { timeout: 60000 });
    console.log(f, await p.title(), JSON.stringify(await p.evaluate(() => window.SIZE)));
    await p.screenshot({ path: '/tmp/claude-0/s/112818362011/scratchpad/re-' + f + '.png' }); await p.close(); }
  await b.close(); })();
