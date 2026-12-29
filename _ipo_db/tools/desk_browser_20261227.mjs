import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const browser=await chromium.launch({headless:true,args:['--disable-gpu','--disable-background-networking','--renderer-process-limit=1','--js-flags=--max-old-space-size=300']});
try{
 const page=await browser.newPage({viewport:{width:1440,height:950}});
 const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.log('JS error',e.stack)});
 await page.goto(pathToFileURL(resolve('out/hk_ipo_dashboard.html')).href);
 page.setDefaultTimeout(5500);
 const tabs=await page.locator('[data-tab]').evaluateAll(ns=>ns.map(n=>n.dataset.tab));
 for(const name of tabs){
   await page.locator('[data-tab="'+name+'"]').first().click();
   if(['screener','market','cs','sm','table','pipeline','lockup'].includes(name)){
     if(name==='market'){
       const bins=await page.locator('#chart-hist rect[data-deals]').evaluateAll(ns=>ns.map(n=>+n.dataset.deals));
       assert.equal(bins.reduce((a,b)=>a+b,0),542);
       assert.equal(await page.locator('.deal-leaders span').count(),5);
       console.log('PASS 542 deal-size observations, including both end bins');
     }
     await page.screenshot({path:'out/ui-'+name+'.png'});

   }
   console.log(name,await page.locator('section#'+({market:'issuance',cs:'csleague',sm:'smleague'}[name]||name)).isVisible(),await page.locator('section#'+name+' svg').count());
 }
 await page.click('[data-tab="screener"]');
 assert.equal(await page.locator('#calendar button').count(),6);
 for(const code of ['6678','3671','6155','3257','9875','3917']){
   const next=page.locator('#calendar button').filter({hasText:code});
   await next.click();assert.match(await page.locator('#picker').inputValue(),/^P:/);
   assert((await page.innerText('#deal-brief')).includes(code),code);
   assert(await page.locator('#pick-table tbody tr').count()>0);
 }
 for(const code of ['9607','6678','6800']){
   await page.fill('#finder',code);await page.press('#finder','Enter');
   assert((await page.innerText('#deal-brief')).includes(code),code);
 }
 await page.click('#edit-target summary');await page.fill('#ov-name','Test assumption');await page.press('#ov-name','Tab');
 assert((await page.innerText('#deal-brief')).includes('Test assumption'));
 await page.click('#ov-clear');await page.click('#edit-target summary');
 assert(!(await page.innerText('#deal-brief')).includes('Test assumption'));
 assert(!/[-+]0\.0%/.test(await page.innerText('#pick-table')));
 assert.equal(await page.locator('#tiles .tile:last-child .v').textContent(),'12');
 assert.equal(await page.locator('#cards .pipeline-row').count(),12);
 assert(!/HK\$([0-9.]+)–\1(?=[^0-9.]|$)/.test(await page.locator('#cards').textContent()));
 await page.click('#theme');await page.click('#theme');
 console.log('PASS dated calendar, stock search, deal overrides, Market/Pipeline parity and theme switch');
 await page.locator('[data-tab="ah"]').first().click();
 assert.equal(await page.locator('#ah-tbl tr[data-code]').count(),210);
 await page.click('#ah-chain-view');
 assert.equal(await page.locator('#ai-table tr[data-code]').count(),95);
 for(const code of ['9630','1688'])assert.equal(await page.locator('#ai-table tr[data-code="'+code+'"]').count(),1);
 await page.screenshot({path:'out/ai-chain.png'});
 for(const [raw,want] of [['700','0700'],['20','0020'],['981 HK','0981']]){
   await page.fill('#ai-find',raw);
   assert.deepEqual(await page.locator('#ai-table tr[data-code]').evaluateAll(ns=>ns.map(n=>n.dataset.code)),[want]);
 }
 await page.click('#ai-reset');
 await page.selectOption('#ai-min','0');
 assert.equal(await page.locator('#ai-table tr[data-code]').count(),128);
 assert.equal(await page.locator('#ai-table tr[data-code="0700"] button').count(),0);
 await page.selectOption('#ai-kind','dual');assert.equal(await page.locator('#ai-table tr[data-code]').count(),45);
 await page.selectOption('#ai-stage','PCB equipment & materials');
 assert.equal(await page.locator('#ai-table tr[data-code="9630"]').count(),1);
 await page.click('#ai-compare');
 assert.equal(await page.locator('#ah-tbl tr[data-code]').count(),3);
 assert.equal(await page.locator('#ah-tbl tr[data-code="1688"]').count(),0);
 await page.click('#ah-chain-view');await page.fill('#ai-find','002600');
 await page.click('#ai-table tr[data-code="1688"] button');
 assert.equal(await page.locator('#ah-stock').inputValue(),'1688');
 await page.selectOption('#ah-sec','Healthcare');await page.fill('#ah-find','9630 HK Equity');
 assert.equal(await page.locator('#ah-stock').inputValue(),'9630');
 assert.equal(await page.locator('#ah-history svg').count(),2);
 await page.click('#ah-reset');await page.selectOption('#ah-universe','liquid');
 assert.equal(await page.locator('#ah-tbl tr[data-code]').count(),135);
 await page.click('#ah-reset');
 console.log('PASS 128 AI stocks, 45 pairs, 95 liquid names, 135 liquid pairs, subset comparison, 9630 and 1688');
 for(const [key,h] of [['981','0981'],['002600','1688'],['2600','2600'],['002202','2208'],['2202','2202'],['000338','2338'],['0338','0338'],['2315','2315'],['9969','9969'],['9995','9995']]){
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
 const panels=await page.locator('#ah-history svg').evaluateAll(ns=>ns.map(n=>n.getBoundingClientRect().toJSON()));
 assert(panels[0].right<panels[1].left&&Math.abs(panels[0].top-panels[1].top)<2&&panels[1].bottom<950);
 await page.screenshot({path:'out/browser-ah.png'});
 await page.setViewportSize({width:930,height:950});
 await page.selectOption('#ah-horizon','1M');
 const narrow=await page.locator('#ah-history svg').evaluateAll(ns=>ns.map(n=>n.getBoundingClientRect().toJSON()));
 assert(narrow[0].bottom<narrow[1].top);
 await page.setViewportSize({width:1440,height:950});
 await page.selectOption('#ah-horizon','Max');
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
 const groups=[['6082','9903'],['0981','1347','2249'],['3986','3223','6809'],['2476','1989','2384','3228'],['0992','0763'],['9856','3308'],['6613','1688','2475'],['9698'],['9988','9888'],['2513','0100'],['9660','2533','6880'],['2020','2331']];
 assert.equal(await page.locator('#peer-guide-body article').count(),8);
 await page.click('#peer-guide summary');
 assert.equal(await page.locator('#peer-guide-body article:visible').count(),8);
 await page.screenshot({path:'out/browser-guide27.png'});
 await page.click('#peer-guide summary');
 let comparisons=0;
 for(const [i,codes] of groups.entries()){
  await page.click('#peer-groups [data-group="'+i+'"]');
  const shown=await page.locator('#peer-table tr[data-stock]').evaluateAll(rows=>rows.map(r=>r.dataset.stock));
  assert.deepEqual(shown,codes);
  assert.equal(await page.locator('#peer-table td:nth-child(2) a[href^="https://"]').count(),codes.length);
  assert(!/HK\$|1D|LAST PRICE/.test(await page.innerText('#peer-table')));
  if(i===7){
   assert.equal(await page.locator('#peer-plots svg').count(),0);
   await page.click('#peer-excluded [data-thin]');
   assert.equal(await page.locator('#peer-pair').inputValue(),'9698/1686');
   assert.equal(await page.locator('#peer-plots svg').count(),2);
   await page.selectOption('#peer-min','20');continue;
  }
  const ids=await page.locator('#peer-pair option').evaluateAll(ns=>ns.map(n=>n.value));
  assert.equal(ids.length,codes.length*(codes.length-1)/2);
  if(i===2)assert.match(await page.innerText('#peer-excluded'),/6678.+2026-12-30/);
  if(i===3)await page.screenshot({path:'out/browser-peers.png'});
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
 await page.click('#peer-groups [data-group="10"]');
 assert.match(await page.innerText('#peer-excluded'),/0600/);
 await page.selectOption('#peer-min','5');assert.equal(await page.locator('#peer-pair option').count(),6);
 assert.equal(await page.locator('#peer-table tr[data-stock="0600"]').count(),1);
 await page.selectOption('#peer-min','100');
 assert.equal(await page.locator('#peer-plots svg').count(),0);
 assert.equal(await page.locator('#peer-summary .v').count(),0);
 await page.selectOption('#peer-min','20');
 await page.click('#peer-groups [data-group="5"]');
 for(const h of ['1M','3M','6M','3Y','5Y','Max','Custom']){await page.selectOption('#peer-horizon',h);if(h!=='Custom')assert.equal(await page.locator('#peer-plots svg').count(),2);}
 await page.fill('#peer-from','2026-12-01');await page.fill('#peer-to','2026-12-22');
 assert.match(await page.innerText('#peer-coverage'),/2026-12-01.*2026-12-22/);
 await page.fill('#peer-from','2026-12-23');assert.equal(await page.locator('#peer-plots svg').count(),0);
 await page.selectOption('#peer-horizon','3M');
 await page.click('#peer-groups [data-group="12"]');assert(await page.locator('#peer-pair option').count()>0);
 assert.equal(await page.locator('#peer-plots svg').count(),2);
 console.log('PASS',comparisons,'curated pair spreads, HKEX turnover thresholds, pre-listing exclusion, other pairs and date controls');
 assert.deepEqual(errors,[]);
 console.log('PASS offline dashboard navigation, pair selection, sectors, averaging, paging and pipeline');
}finally{await browser.close()}
