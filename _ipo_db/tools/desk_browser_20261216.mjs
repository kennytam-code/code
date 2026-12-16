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
 assert(!pipe.includes('7682')&&pipe.includes('6800')&&!pipe.includes('TANBOER'));
 await page.screenshot({path:'out/browser-pipeline.png'});
 assert.deepEqual(errors,[]);
 console.log('PASS offline dashboard navigation, pair selection, sectors, averaging, paging and pipeline');
}finally{await browser.close()}
