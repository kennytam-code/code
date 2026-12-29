const {chromium}=require(process.cwd()+'/node_modules/playwright');
const{resolve}=require('node:path');const{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--disable-gpu','--disable-background-networking','--renderer-process-limit=1','--js-flags=--max-old-space-size=290']});
 try{
 let p=await browser.newPage({viewport:{width:1366,height:768},offline:true});p.setDefaultTimeout(4200);
 const errs=[];p.on('pageerror',e=>errs.push(e.message))
 await p.goto(pathToFileURL(resolve('out/hk_ipo_dashboard.html')).href);
 const count=async f=>[await p.locator('.'+f+'-compare-pick:checked').count(),(await p.innerText('#'+f+'-compare-count')).slice(0,98)]
 await p.click('[data-tab="ah"]')
 await p.click('#ah-clear-compare');
 for(const code of ['3308','3986'])await p.locator('.ah-compare-pick[data-code="'+code+'"]').check();
 await p.selectOption('#ah-compare-mode','average');
 console.log('AH manual',await count('ah'))
 await p.fill('#ah-find','3308');await p.fill('#ah-find','');
 console.log('AH after search and clear',await count('ah'))
 await p.click('#theme');if((await count('ah'))[0]!==2)throw Error('Theme lost selection');console.log('AH theme switch',await count('ah'))
 await p.click('#theme');await p.selectOption('#ah-sec','Technology');console.log('AH filter',await count('ah'))
 await p.selectOption('#ah-sec','');if((await count('ah'))[0]!==2)throw Error('Lost selection');console.log('AH filter cleared',await count('ah'))
 await p.fill('#ah-find','3308');await p.selectOption('#ah-horizon','1M');
 console.log('AH chart',await p.locator('#ah-history svg').evaluateAll(a=>a.map(s=>[s.dataset.first,s.dataset.last,s.querySelectorAll('path[data-name]').length])))
 await p.click('[data-tab="lockup"]');await p.click('#lockup-clear-compare');
 for(let i of [0,1])await p.locator('.lockup-compare-pick').nth(i).check()
 await p.selectOption('#lockup-compare-mode','average');console.log('lock manual',await count('lockup'))
 await p.fill('#lockup-q','2706');console.log('lock during filter',await count('lockup'))
 await p.fill('#lockup-q','');if((await count('lockup'))[0]!==2)throw Error('Search lost selection');console.log('lock after clear search',await count('lockup'))
 await p.fill('#lockup-q','99999999');console.log('lock zero',await count('lockup'),await p.innerText('#lockup-history-title'))
 await p.fill('#lockup-q','');await p.fill('#lockup-compare-from','2026-08-12');await p.locator('#lockup-compare-from').press('Tab')
 console.log('lock date',await count('lockup'))
 if(errs.length)throw Error(errs.join(',')); console.log('PASS manual selections and no JS errors')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
