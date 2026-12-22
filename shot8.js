const {chromium}=require('/opt/node-tools/node_modules/playwright');
(async()=>{const b=await chromium.launch();const errs=[];
for(const [w,scheme,name] of [[1280,'light','r-wide'],[390,'dark','r-phone']]){
const p=await b.newPage({viewport:{width:w,height:900},colorScheme:scheme});p.on('pageerror',e=>errs.push(String(e)));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file:///home/user/kaagvere-moisa-peahoone-eskiis/out/8-eeskujud.html');await p.waitForTimeout(800);
await p.click('#r1 .pick');await p.click('#r7 .pick');
console.log(name,await p.textContent('#sel'),'overflowX',await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth), 'cards',await p.locator('.ref').count(),'links',await p.locator('.ref a[href^=http]').count());
await p.screenshot({path:'shots/'+name+'.png'});
await p.evaluate(()=>scrollTo(0,2600));await p.screenshot({path:'shots/'+name+'-2.png'});}
console.log('errors',JSON.stringify(errs));await b.close()})();
