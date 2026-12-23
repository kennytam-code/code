import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const browser=await chromium.launch({headless:true,args:['--disable-gpu','--disable-background-networking','--renderer-process-limit=1','--js-flags=--max-old-space-size=300']});
try{
 const page=await browser.newPage({viewport:{width:1440,height:950}});
 const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.log('JS error',e.message)});
 await page.goto(pathToFileURL(resolve('out/hk_ipo_dashboard.html')).href);
 page.setDefaultTimeout(5500);
 const tabs=await page.locator('[data-tab]').evaluateAll(ns=>ns.map(n=>n.dataset.tab));
 for(const name of tabs){
   await page.locator('[data-tab="'+name+'"]').first().click();
   console.log(name,await page.locator('section#'+({market:'issuance',cs:'csleague',sm:'smleague'}[name]||name)).isVisible(),await page.locator('section#'+name+' svg').count());
 }
 await page.locator('[data-tab="ah"]').first().click();
 assert.equal(await page.locator('#ah-tbl tr[data-code]').count(),210);
 for(const [key,h] of [['002600','1688'],['2600','2600'],['002202','2208'],['2202','2202'],['000338','2338'],['0338','0338'],['2315','2315'],['9969','9969'],['9995','9995']]){
   await page.fill('#ah-find',key);
   assert.equal(await page.locator('#ah-tbl tr[data-code]').count(),1,key);
   assert.equal(await page.locator('#ah-stock').inputValue(),h,key);
   const data=await page.locator('#ah-history svg').evaluateAll(ns=>ns.map(n=>[n.dataset.first,n.dataset.last,n.querySelectorAll('path[d]').length]));
   assert.equal(data.length,2);assert(data.every(r=>r[1]==='2026-12-23'&&r[2]>0),key);
   if(['2315','9969','9995'].includes(key)) {
      const disabled=await page.locator('#ah-detail-mode option[value="around"]').evaluate(opt=>opt.disabled);
      console.log(key,disabled,data);assert.equal(disabled,true,key);
      assert.equal(data[0][0],{'2315':'2025-12-10','9969':'2022-09-21','9995':'2022-03-31'}[key]);
   }
 }
 console.log('PASS six ambiguous ticker selections and three later mainland listings');
 await page.fill('#ah-find','1812');
 assert.equal(await page.locator('#ah-tbl tr[data-code="1812"]').count(),1);
 await page.selectOption('#ah-stock','1812');await page.selectOption('#ah-detail-mode','performance');
 assert.equal(await page.locator('#ah-history svg').count(),2);
 console.log('1812',await page.locator('#ah-selected-metrics').innerText());
 await page.screenshot({path:'out/browser-ah.png'});
 await page.fill('#ah-find','');await page.selectOption('#ah-sec','Technology');
 await page.click('#ah-select-sector');console.log(await page.locator('#ah-compare-count').innerText());
 await page.selectOption('#ah-compare-mode','average');await page.selectOption('#ah-compare-horizon','1M');
 await page.selectOption('#ah-sec','');await page.click('#ah-select-all');console.log(await page.locator('#ah-compare-count').innerText());
 await page.selectOption('#ah-compare-mode','stocks');await page.click('#ah-compare-next');
 await page.selectOption('#ah-stock','3228');await page.selectOption('#ah-detail-mode','around');
 assert.equal(await page.locator('#ah-history svg').count(),2);
 await page.locator('[data-tab="pipeline"]').first().click();
 const pipe=await page.locator('section#pipeline').innerText();
 console.log(pipe.slice(0,310));
 assert(!pipe.includes('7682')&&!pipe.includes('6800')&&pipe.includes('6678')&&!pipe.includes('TANBOER'));
 await page.screenshot({path:'out/browser-pipeline.png'});
 await page.locator('[data-tab="peers"]').first().click();
 await page.waitForSelector('#peer-performance svg');
 assert.equal(await page.locator('#peer-min').inputValue(),'20');
 const groups=[['3986','3223','6809'],['0981','1347','2249'],['2476','1989','2384','3228'],['9856','3308'],['6613','1688','2475'],['9660','2533','6880'],['2020','2331']];
 let comparisons=0;
 for(const [i,codes] of groups.entries()){
  await page.click('#peer-groups [data-group="'+i+'"]');
  const shown=await page.locator('#peer-table tr[data-stock]').evaluateAll(rows=>rows.map(r=>r.dataset.stock));
  assert.deepEqual(shown,codes);
  const ids=await page.locator('#peer-pair option').evaluateAll(ns=>ns.map(n=>n.value));
  assert.equal(ids.length,codes.length*(codes.length-1)/2);
  if(i===0)assert.match(await page.innerText('#peer-excluded'),/6678.+2026-12-30/);
  if(i===2)await page.screenshot({path:'out/browser-peers.png'});
  for(const id of ids){
   await page.selectOption('#peer-pair',id);
   const checked=await page.evaluate(()=>{
    const [a,b]=document.getElementById('peer-pair').value.split('/').map(c=>DATA.peer_pairs.stocks.find(s=>s.code===c));
    const map=new Map(b.history),dots=a.history.filter(([d,v])=>d>='2025-12-23'&&map.has(d)),[d,p]=dots[0],[e,q]=dots.at(-1);
    const x=100*(q/p-1),y=100*(map.get(e)/map.get(d)-1);
    const shown=Array.from(document.querySelectorAll('#peer-summary .v'),n=>parseFloat(n.textContent));
    return shown.length===3&&[x,y,x-y].every((v,j)=>Math.abs(v-shown[j])<.00501)&&document.querySelectorAll('#peer-plots svg').length===2&&!document.querySelector('#peer-plots').innerHTML.match(/NaN|Infinity/);
   });
   assert(checked,id); comparisons++;
  }
 }
 await page.click('#peer-groups [data-group="5"]');
 assert.match(await page.innerText('#peer-excluded'),/0600/);
 await page.selectOption('#peer-min','5');assert.equal(await page.locator('#peer-pair option').count(),6);
 assert.equal(await page.locator('#peer-table tr[data-stock="0600"]').count(),1);
 await page.selectOption('#peer-min','100');
 assert.equal(await page.locator('#peer-plots svg').count(),0);
 assert.equal(await page.locator('#peer-summary .v').count(),0);
 await page.selectOption('#peer-min','20');
 await page.click('#peer-groups [data-group="3"]');
 for(const h of ['1M','3M','6M','3Y','5Y','Max','Custom']){await page.selectOption('#peer-horizon',h);if(h!=='Custom')assert.equal(await page.locator('#peer-plots svg').count(),2);}
 await page.fill('#peer-from','2026-12-01');await page.fill('#peer-to','2026-12-22');
 assert.match(await page.innerText('#peer-coverage'),/2026-12-01.*2026-12-22/);
 await page.fill('#peer-from','2026-12-23');assert.equal(await page.locator('#peer-plots svg').count(),0);
 await page.selectOption('#peer-horizon','3M');
 await page.click('#peer-groups [data-group="7"]');assert(await page.locator('#peer-pair option').count()>0);
 assert.equal(await page.locator('#peer-plots svg').count(),2);
 console.log('PASS',comparisons,'curated pair spreads, HKEX turnover thresholds, pre-listing exclusion, other pairs and date controls');
 assert.deepEqual(errors,[]);
 console.log('PASS offline dashboard navigation, pair selection, sectors, averaging, paging and pipeline');
}finally{await browser.close()}
