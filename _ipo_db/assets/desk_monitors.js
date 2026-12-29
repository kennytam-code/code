// Monitoring comparisons share the same dated observations as the workbook.
const deskColors=['#315b7d','#9b4a47','#55745d','#927d54','#6b617d','#397a80'];
const ahCompareColors=['#1D4E89','#16857A','#B17816','#6F5598','#B2505D','#486873'];
function deskLines(box,series,{offset=false,percent=true,label='Comparison',includeZero=offset}={}){
 box.innerHTML='';const valid=s=>s.points.filter(p=>Number.isFinite(p[1])),xval=p=>offset?p[0]:Date.parse(p[0]+'T00:00:00Z');
 const observed=series.map(valid),vals=observed.flat().map(p=>p[1]),xs=observed.flat().map(xval).filter(Number.isFinite);
 if(!vals.length||!xs.length){box.innerHTML='<p class="note">No observed prices for this selection.</p>';return;}
 const W=fitW(box,900),H=box.id?.startsWith('peer-')?276:W<600?340:380,M={l:58,r:W<600?80:122,t:24,b:42},minX=offset?-30:Math.min(...xs),maxX=offset?30:Math.max(...xs);
 const lo=Math.min(...vals,...(includeZero?[0]:[])),hi=Math.max(...vals,...(includeZero?[0]:[])),pad=Math.max(.25,(hi-lo)*.09),low=lo-pad,high=hi+pad;
 const X=maxX===minX?()=>M.l+(W-M.r-M.l)/2:lin(minX,maxX,M.l,W-M.r),Y=lin(low,high,H-M.b,M.t),unit=percent?'%':' pp';
 const svg=el('svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':label,'data-series':series.length,'data-y-min':low,'data-y-max':high},box);
 const heading=el('text',{x:M.l,y:13,fill:'#626E7B','font-size':10},svg);heading.textContent=percent?'Percent (%)':'Percentage points';
 niceTicks(low,high,5).filter(v=>v>=low&&v<=high).forEach(v=>{el('line',{x1:M.l,x2:W-M.r,y1:Y(v),y2:Y(v),stroke:'#E5E9EE','stroke-width':.8},svg);const t=el('text',{x:M.l-9,y:Y(v)+4,'text-anchor':'end',class:'axlabel'},svg);t.textContent=v.toFixed(high-low<5?1:0)+unit;});
 const nt=maxX===minX?1:W<600?3:5;
 for(let i=0;i<nt;i++){const x=nt===1?minX:minX+(maxX-minX)*i/(nt-1),t=el('text',{x:X(x),y:H-14,'text-anchor':nt===1?'middle':i===0?'start':i===nt-1?'end':'middle',class:'axlabel'},svg);t.textContent=offset?(x===0?'Expiry':(x>0?'+':'')+Math.round(x)+' sessions'):new Date(x).toISOString().slice(0,10);}
 if(low<=0&&high>=0)el('line',{x1:M.l,x2:W-M.r,y1:Y(0),y2:Y(0),stroke:'#AEB7C2','stroke-width':1},svg);
 if(offset)el('line',{x1:X(0),x2:X(0),y1:M.t,y2:H-M.b,stroke:'#AEB7C2','stroke-dasharray':'3 4'},svg);
 const items=[],ends=[];
 series.forEach((s,k)=>{let path='',started=false,last=null;const color=s.color||deskColors[k%deskColors.length];
  s.points.forEach(p=>{const x=xval(p);if(!Number.isFinite(p[1])||!Number.isFinite(x)){started=false;last=x;return;}if(!offset&&last!=null&&x-last>10*86400000)started=false;path+=`${started?'L':'M'}${X(x).toFixed(2)},${Y(p[1]).toFixed(2)} `;started=true;last=x;});
  const line=el('path',{d:path,fill:'none',stroke:color,'stroke-width':s.mean?2.6:2,'stroke-dasharray':s.dash||'none','stroke-linejoin':'round','stroke-linecap':'round',opacity:1,'data-name':s.name,'data-code':s.code||'','data-sector':s.sector||'','data-average':s.mean?'true':'false'},svg);
  const elements=[line],joined=(a,b)=>a&&b&&Number.isFinite(a[1])&&Number.isFinite(b[1])&&(offset||xval(b)-xval(a)<=10*86400000);
  s.points.forEach((p,i)=>{if(Number.isFinite(p[1])&&!joined(s.points[i-1],p)&&!joined(p,s.points[i+1]))elements.push(el('circle',{cx:X(xval(p)),cy:Y(p[1]),r:2.7,fill:color,'data-isolated-point':'true','data-name':s.name},svg));});
  const p=observed[k].at(-1);
  if(p){elements.push(el('circle',{cx:X(xval(p)),cy:Y(p[1]),r:3,fill:color,stroke:'#fff','stroke-width':1},svg));ends.push({k,p,color,y:Y(p[1]),elements});}
  items.push(elements);
 });
 // Keep endpoint labels separated; leaders terminate at the actual last observation.
 ends.sort((a,b)=>a.y-b.y);const gap=24;
 ends.forEach((e,i)=>e.labelY=Math.max(M.t+8,e.y,i?ends[i-1].labelY+gap:0));
 for(let i=ends.length-1;i>=0;i--)ends[i].labelY=Math.min(ends[i].labelY,H-M.b-7-(ends.length-1-i)*gap);
 for(const e of ends){
  const x=X(xval(e.p)),labelX=W-M.r+14;
  e.elements.push(el('polyline',{points:`${x+4},${e.y} ${W-M.r+6},${e.y} ${labelX-4},${e.labelY}`,fill:'none',stroke:e.color,'stroke-width':.7,opacity:.55},svg));
  const t=el('text',{x:labelX,y:e.labelY-3,fill:e.color,'font-size':11,'font-weight':600,'data-end-label':true},svg);t.textContent=series[e.k].code||(series.length===1?'Latest':String(e.k+1));e.elements.push(t);
  const v=el('text',{x:labelX,y:e.labelY+10,fill:e.color,'font-size':10},svg);v.textContent=e.p[1].toFixed(1)+unit;e.elements.push(v);
 }
 const focus=el('line',{x1:0,x2:0,y1:M.t,y2:H-M.b,stroke:'#AEB7C2','stroke-dasharray':'3 3',visibility:'hidden'},svg);
 const points=observed.flat();
 svg.addEventListener('mousemove',ev=>{const rect=svg.getBoundingClientRect(),px=(ev.clientX-rect.left)*W/rect.width;if(px<M.l||px>W-M.r){focus.setAttribute('visibility','hidden');hideTT();return;}const v=minX+(px-M.l)/(W-M.r-M.l)*(maxX-minX),point=points.reduce((b,p)=>Math.abs(xval(p)-v)<Math.abs(xval(b)-v)?p:b),at=xval(point);focus.setAttribute('x1',X(at));focus.setAttribute('x2',X(at));focus.setAttribute('visibility','visible');const rows=series.map((s,k)=>{const p=s.points.find(p=>xval(p)===at);return `<span style="color:${s.color||deskColors[k%deskColors.length]}">${safeText(s.name)}</span>: ${p&&Number.isFinite(p[1])?p[1].toFixed(2)+unit:'—'}${p&&p[2]!=null?' ('+p[2]+' '+(s.countUnit||'observations')+')':''}`;}).join('<br>');showTT(`<b>${offset?'Session ':''}${point[0]}</b>${rows}`,ev);});svg.addEventListener('mouseleave',()=>{focus.setAttribute('visibility','hidden');hideTT();});
 const legend=document.createElement('div');legend.className='legend comparison-legend';box.appendChild(legend);
 let pinned=-1;const highlight=k=>items.forEach((group,i)=>group.forEach(n=>n.setAttribute('opacity',k<0||k===i?1:.12))),buttons=[];
 series.forEach((s,k)=>{const button=document.createElement('button'),p=observed[k].at(-1);button.className='chart-key';button.type='button';button.setAttribute('aria-pressed','false');button.setAttribute('aria-label','Focus '+s.name);
  button.innerHTML=`<span class="sw" style="height:0;width:22px;border-top:3px ${s.dash?'dashed':'solid'} ${s.color||deskColors[k%deskColors.length]};background:none"></span><span class="chart-key-name">${safeText(s.name)}<small>${p?(offset?'Session '+p[0]:p[0])+' · '+p[1].toFixed(2)+unit:'No observations'}</small></span>`;
  button.addEventListener('mouseenter',()=>highlight(k));button.addEventListener('mouseleave',()=>highlight(pinned));button.addEventListener('focus',()=>highlight(k));button.addEventListener('blur',()=>highlight(pinned));button.addEventListener('click',()=>{pinned=pinned===k?-1:k;buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===pinned)));highlight(pinned);});buttons.push(button);legend.appendChild(button);
 });
}
const ahComparisons=new Set(['3986','3308','3759']);
function validAHPoint(s,p){
 return p[0]===p[5]&&p[0]===p[6]&&[p[1],p[2],p[3]].every(n=>Number.isFinite(n)&&n>0);
}
function adjustedAHPoint(s,p){const evs=s.entitlement_review?(s.entitlement_review.events||[s.entitlement_review]):[],af=evs.filter(e=>p[5]>=e.a_ex_date).reduce((v,e)=>v*e.ratio,1),hf=evs.filter(e=>p[0]>=e.h_ex_date).reduce((v,e)=>v*e.ratio,1);return 100*(p[2]*p[3]/p[1]*af/hf-1);}
function ahCompareWindow(){const h=$('#ah-compare-horizon').value,end=h==='Custom'?$('#ah-compare-to').value:DATA.ah_asof;if(h==='Custom')return[$('#ah-compare-from').value,end];if(h==='Max')return['1900-01-01',end];const months={'1M':1,'3M':3,'6M':6,'1Y':12,'3Y':36}[h],d=new Date(end+'T00:00:00Z'),day=d.getUTCDate();d.setUTCDate(1);d.setUTCMonth(d.getUTCMonth()-months);d.setUTCDate(Math.min(day,new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)).getUTCDate()));return[d.toISOString().slice(0,10),end];}
function averageSeries(series,name,color,offset=false){
 const sums=new Map();
 series.forEach(s=>s.points.forEach(p=>{if(!sums.has(p[0]))sums.set(p[0],[0,0]);if(Number.isFinite(p[1])){const v=sums.get(p[0]);v[0]+=p[1];v[1]++;}}));
 return {name,color,mean:true,points:[...sums].sort((a,b)=>offset?a[0]-b[0]:a[0].localeCompare(b[0])).map(([date,[sum,n]])=>[date,n?sum/n:null,n])};
}
function selectedAverages(series,bySector=false,offset=false){
 const groups=new Map();
 series.forEach(s=>{if(!groups.has(s.code))groups.set(s.code,[]);groups.get(s.code).push(s);});
 // Each selected stock has one weight, even with several selected expiry dates.
 const stocks=[...groups.values()].map(group=>({...averageSeries(group,group[0].name,null,offset),code:group[0].code,sector:group[0].sector,mean:false}));
 const overall={...averageSeries(stocks,'Selected average','#303A45',offset),countUnit:'stocks'};
 const sectors=bySector?[...new Set(stocks.map(s=>s.sector))].sort().map((sector,i)=>({...averageSeries(stocks.filter(s=>s.sector===sector),sector+' · selected average',deskColors[i%deskColors.length],offset),countUnit:'stocks'})):[];
 return {overall,sectors};
}
function ahSeries(d,from,to){
 const r=AHST[d.code]||{},by=new Map((r.history||[]).map(p=>[p[0],p]));
 return {name:d.name+' ('+d.code+')',code:d.code,sector:d.sector,points:(r.h_history||r.history||[]).filter(h=>h[0]>=from&&h[0]<=to).map(h=>{const p=by.get(h[0]);return[h[0],p&&!d.classReview&&validAHPoint(r,p)?adjustedAHPoint(r,p):null];})};
}
function sectorOptions(rows){return '<option value="">All sectors</option>'+[...new Set(rows.map(d=>d.sector).filter(Boolean))].sort().map(s=>`<option>${safeText(s)}</option>`).join('');}
// The active scope is applied to both raw lines and the average inputs.
const comparisonPages={ah:0,lockup:0},comparisonPageSize=6;
function ahScopeRows(){
 const sector=$('#ah-compare-sector').value,sub=$('#ah-sub').value;
 return ahDeals.filter(d=>ahMatches(d)&&(!sector||d.sector===sector)&&(!sub||d.subsector===sub));
}
function lockScopeRows(){
 const sector=$('#lockup-compare-sector').value,q=$('#lockup-q').value.trim();
 return LOCKUPS.map((e,i)=>({e,i})).filter(({e})=>(!sector||e.sector===sector)&&(!q||matchesDealSearch(deals.find(d=>d.code===e.code),q)));
}
function comparisonLines(stocks,mode,offset=false){
 if(mode==='stocks')return stocks;
 const means=selectedAverages(stocks,mode==='sector',offset);
 return mode==='sector'?means.sectors:[means.overall];
}
function renderComparisonPage(prefix,series,options){
 const available=series.filter(s=>s.points.some(p=>Number.isFinite(p[1]))),pages=Math.max(1,Math.ceil(available.length/comparisonPageSize));
 comparisonPages[prefix]=Math.max(0,Math.min(comparisonPages[prefix],pages-1));
 const start=comparisonPages[prefix]*comparisonPageSize,shown=available.slice(start,start+comparisonPageSize);
 $('#'+prefix+'-compare-pager').hidden=pages===1;
 $('#'+prefix+'-compare-prev').disabled=comparisonPages[prefix]===0;
 $('#'+prefix+'-compare-next').disabled=comparisonPages[prefix]===pages-1;
 $('#'+prefix+'-compare-page').textContent=available.length?`Lines ${start+1}–${start+shown.length} of ${available.length} · page ${comparisonPages[prefix]+1}/${pages}`:'No lines';
 const box=$('#'+prefix+'-compare-chart');
 const palette=prefix==='ah'?ahCompareColors:deskColors;
 deskLines(box,shown.map((s,i)=>({...s,color:s.mean&&available.length===1?'#303A45':palette[i%palette.length],dash:prefix==='ah'&&i>=3?'7 3':undefined})),options);
 const svg=$('#'+prefix+'-compare-chart svg');if(svg){svg.dataset.totalSeries=available.length;svg.dataset.page=comparisonPages[prefix]+1;}
 return {available,shown,svg};
}
$('#ah-compare-sector').innerHTML=sectorOptions(ahDeals);
function renderAHComparison(){
 const [from,to]=ahCompareWindow(),custom=$('#ah-compare-horizon').value==='Custom',mode=$('#ah-compare-mode').value;
 for(const id of ['from','to'])$('#ah-compare-'+id).disabled=!custom;
 if(!custom){$('#ah-compare-from').value=from==='1900-01-01'?'':from;$('#ah-compare-to').value=to;}
 const sector=$('#ah-compare-sector').value;
 $('#ah-select-sector').disabled=!sector;
 document.querySelectorAll('.ah-compare-pick').forEach(x=>x.checked=ahComparisons.has(x.dataset.code));
 if(!from||!to||from>to){$('#ah-compare-chart').innerHTML='';$('#ah-compare-pager').hidden=true;$('#ah-compare-count').textContent='Choose a valid date range.';return;}
 const rows=ahScopeRows().filter(d=>ahComparisons.has(d.code)).sort((a,b)=>a.code.localeCompare(b.code)),stocks=rows.map(d=>ahSeries(d,from,to));
 const series=comparisonLines(stocks,mode),{svg}=renderComparisonPage('ah',series,{label:mode==='stocks'?'Selected A/H premiums':mode==='average'?'Equal-weight premium of selected stocks':'Sector averages of selected stocks'});
 const observed=stocks.filter(s=>s.points.some(p=>Number.isFinite(p[1]))).length;
 $('#ah-compare-count').textContent=`${sector||'All sectors'} · ${rows.length} pairs selected · ${observed} with prices · ${from==='1900-01-01'?'all available dates':from} to ${to}`;
 if(!rows.length)$('#ah-compare-chart').innerHTML='<p class="note">Select pairs in the table or use Select all.</p>';
 if(svg){svg.dataset.from=from;svg.dataset.to=to;svg.dataset.selected=rows.length;svg.dataset.averages=mode==='stocks'?0:series.length;svg.dataset.averageScope='selected';svg.dataset.sector=sector;svg.dataset.mode=mode;}
}
function selectAHScope(){ahComparisons.clear();ahScopeRows().forEach(d=>ahComparisons.add(d.code));comparisonPages.ah=0;renderAHComparison();}
$('#ah-tbl').addEventListener('change',ev=>{if(ev.target.matches('.ah-compare-pick')){const code=ev.target.dataset.code;ev.target.checked?ahComparisons.add(code):ahComparisons.delete(code);comparisonPages.ah=0;renderAHComparison();}});
$('#ah-select-all').addEventListener('click',selectAHScope);
$('#ah-select-sector').addEventListener('click',selectAHScope);
$('#ah-compare-sector').addEventListener('change',()=>{$('#ah-sec').value=$('#ah-compare-sector').value;fillAhSubs();redrawAHTab();comparisonPages.ah=0;renderAHComparison();});
for(const id of ['ah-compare-horizon','ah-compare-from','ah-compare-to','ah-compare-mode'])$('#'+id).addEventListener('change',()=>{comparisonPages.ah=0;renderAHComparison();});
$('#ah-clear-compare').addEventListener('click',()=>{ahComparisons.clear();comparisonPages.ah=0;renderAHComparison();});
$('#ah-compare-prev').addEventListener('click',()=>{comparisonPages.ah--;renderAHComparison();});
$('#ah-compare-next').addEventListener('click',()=>{comparisonPages.ah++;renderAHComparison();});renderAHComparison();
const lockComparisons=new Set(LOCKUPS.map((e,i)=>i));
$('#lockup-compare-sector').innerHTML=sectorOptions(LOCKUPS);
function lockSeries(e){return {name:e.name+' ('+e.code+') · '+e.last_day_locked,code:e.code,sector:e.sector,points:e.window.path.map(p=>[p[0],Number.isFinite(p[2])?100*(p[2]/e.window.anchor_close-1):null])};}
function renderLockComparison(){
 const mode=$('#lockup-compare-mode').value,from=$('#lockup-compare-from').value,to=$('#lockup-compare-to').value,sector=$('#lockup-compare-sector').value;
 $('#lockup-select-sector').disabled=!sector;
 document.querySelectorAll('.lockup-compare-pick').forEach(x=>x.checked=lockComparisons.has(Number(x.dataset.event)));
 if(from&&to&&from>to){$('#lockup-compare-chart').innerHTML='';$('#lockup-compare-pager').hidden=true;$('#lockup-compare-count').textContent='Choose a valid expiry-date range.';return;}
 const inScope=lockScopeRows().filter(x=>lockComparisons.has(x.i));
 const selected=inScope.filter(x=>x.e.last_day_locked&&(!from||x.e.last_day_locked>=from)&&(!to||x.e.last_day_locked<=to));
 const events=selected.filter(x=>x.e.window.anchor_close>0&&x.e.window.path.some(p=>Number.isFinite(p[2]))).sort((a,b)=>a.e.code.localeCompare(b.e.code)||a.e.last_day_locked.localeCompare(b.e.last_day_locked));
 const stocks=events.map(({e})=>lockSeries(e)),series=comparisonLines(stocks,mode,true);
 const {svg}=renderComparisonPage('lockup',series,{offset:true,label:mode==='stocks'?'Selected lock-up returns':mode==='average'?'Equal-weight return of selected stocks around expiry':'Sector averages of selected stocks around expiry'});
 const selectedStocks=new Set(selected.map(x=>x.e.code)).size,observedStocks=new Set(events.map(x=>x.e.code)).size,undated=inScope.filter(x=>!x.e.last_day_locked).length;
 $('#lockup-compare-count').textContent=`${sector||'All sectors'} · ${selectedStocks} stocks selected in range · ${selected.length} expiries · ${observedStocks} stocks with prices`+(undated?` · ${undated} undated excluded`:'');
 if(!inScope.length)$('#lockup-compare-chart').innerHTML='<p class="note">Select events in the table or use Select all.</p>';
 if(svg){svg.dataset.selected=selected.length;svg.dataset.observed=events.length;svg.dataset.averages=mode==='stocks'?0:series.length;svg.dataset.averageScope='selected';svg.dataset.sector=sector;svg.dataset.mode=mode;}
}
function selectLockScope(){lockComparisons.clear();lockScopeRows().forEach(({i})=>lockComparisons.add(i));comparisonPages.lockup=0;renderLockComparison();}
$('#lockup-tbl').addEventListener('change',ev=>{if(ev.target.matches('.lockup-compare-pick')){const i=Number(ev.target.dataset.event);ev.target.checked?lockComparisons.add(i):lockComparisons.delete(i);comparisonPages.lockup=0;renderLockComparison();}});
$('#lockup-select-all').addEventListener('click',selectLockScope);
$('#lockup-select-sector').addEventListener('click',selectLockScope);
$('#lockup-compare-sector').addEventListener('change',()=>{$('#lockup-sec').value=$('#lockup-compare-sector').value;redrawLockupTab();comparisonPages.lockup=0;renderLockComparison();});
$('#lockup-clear-compare').addEventListener('click',()=>{lockComparisons.clear();comparisonPages.lockup=0;renderLockComparison();});
for(const id of ['lockup-compare-mode','lockup-compare-from','lockup-compare-to'])$('#'+id).addEventListener('change',()=>{comparisonPages.lockup=0;renderLockComparison();});
for(const id of ['lockup-sec','lockup-q'])$('#'+id).addEventListener(id==='lockup-q'?'input':'change',()=>{$('#lockup-compare-sector').value=$('#lockup-sec').value;comparisonPages.lockup=0;renderLockComparison();});
$('#lockup-compare-prev').addEventListener('click',()=>{comparisonPages.lockup--;renderLockComparison();});
$('#lockup-compare-next').addEventListener('click',()=>{comparisonPages.lockup++;renderLockComparison();});
renderLockComparison();
function peerWindow(){const end=$('#peer-horizon').value==='Custom'?$('#peer-to').value:PEERS.asof,h=$('#peer-horizon').value;if(h==='Custom')return [$('#peer-from').value,end];if(h==='Max')return ['1900-01-01',end];const months={'1M':1,'3M':3,'6M':6,'1Y':12,'3Y':36,'5Y':60}[h],d=new Date(end+'T00:00:00Z'),day=d.getUTCDate();d.setUTCDate(1);d.setUTCMonth(d.getUTCMonth()-months);d.setUTCDate(Math.min(day,new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)).getUTCDate()));return [d.toISOString().slice(0,10),end];}
const PEERS=DATA.peer_pairs,PST=new Map(PEERS.stocks.map(s=>[s.code,s]));
const peerProfile=c=>PEERS.profiles[c]||{name:PST.get(c).name};
const peerLabel=c=>c+' '+peerProfile(c).name;
let peerGroup=PEERS.groups.findIndex(g=>g.codes.includes('2476')),peerOptions=[];
const peerSource=(key,text)=>'<a href="'+safeText(PEERS.sources[key])+'" target="_blank" rel="noopener noreferrer" title="Open source for '+safeText(text)+'">'+safeText(text)+'<span aria-hidden="true"> ↗</span></a>';
const peerLanes=[...new Set(PEERS.groups.map(g=>g.step))];
const peerTabs=[...PEERS.groups,{step:peerLanes.at(-1),label:'Other pairs'}];
$('#peer-groups').innerHTML=peerLanes.map(lane=>'<div><b>'+safeText(lane)+'</b>'+peerTabs.map((g,i)=>g.step!==lane?'':'<button type="button" data-group="'+i+'">'+safeText(g.label)+'</button>').join('')+'</div>').join('');
const stages=[
 ['GPU design','Biren and Iluvatar design accelerators for training and inference.','6082','Biren'],
 ['Foundry & packaging','Foundries process wafers. Advanced packaging connects GPUs to stacked HBM. ASMPT supplies bonding equipment.','Packaging','TSMC'],
 ['Server memory','DDR5 serves the CPU. Montage supplies interface chips. GigaDevice and XTX overlap in flash storage.','6809','Montage'],
 ['Rack hardware','Accelerator boards, server boards, power and cooling. NVIDIA’s GB200 NVL72 uses copper for NVLink within the rack.','Rack design','NVIDIA'],
 ['Optical links','Switches and transceivers carry data between racks. InnoLight supplies 800G and 1.6T modules.','Networking','NVIDIA'],
 ['Data centres','Grid connections and cooling determine usable capacity. Occupancy determines how much earns rent.','9698','GDS'],
 ['Cloud','Cloud operators buy servers and rent computing capacity. Pricing and utilisation drive returns.','9988','Alibaba Cloud'],
 ['Models & applications','Enterprise deployments, API fees and subscriptions. Inference cost affects margins.','0100','MiniMax']
];
$('#peer-guide-body').innerHTML=stages.map(([a,b,k,t],i)=>'<article><b>'+a+'</b><p>'+b+'</p><span>'+peerSource(k,t)+(i===1?' · '+peerSource('0522 equipment','ASMPT'):i===4?' · '+peerSource('3308','InnoLight'):'')+'</span></article>').join('');
function peerRoster(){
 const prior=$('#peer-pair').value,g=PEERS.groups[peerGroup],cut=Number($('#peer-min').value);
 const eligible=c=>PST.get(c)?.adt>=cut;
 document.querySelectorAll('#peer-groups button').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.group===peerGroup)));
 $('#peer-guide').hidden=!!g && g.codes.includes('2020');
 peerOptions=[];let rows='',extra=[];
 if(g){
  const codes=g.codes.filter(eligible);
  for(const [i,a] of codes.entries())for(const b of codes.slice(i+1))peerOptions.push({id:a+'/'+b,code_a:a,code_b:b});
  for(const c of g.codes){
   const t=PST.get(c),pr=peerProfile(c);
   if(!eligible(c)){
    if(pr.listing>PEERS.asof)extra.push('<b>'+safeText(peerLabel(c))+'</b> · Expected '+pr.listing+' · '+safeText(pr.difference));
    else if(cut<=20&&Number.isFinite(t.adt)&&t.adt>=5)extra.push(safeText(peerLabel(c))+' · Below threshold. <button type="button" data-thin="5">Include at 5m+</button>');
    else if(pr.listing&&pr.listing<=PEERS.asof&&t.sessions<20)extra.push(safeText(peerLabel(c))+' · '+t.sessions+' of 20 required trading sessions');
    continue;
   }
   const second={'2476':'2476 customer reporting','2384':'2384 customer reporting','2475':'2475 cables','9903':'9903 issue'}[c];
   const citation=second?'<div class="peer-source">'+peerSource(second,c==='9903'?'Share issue':c==='2475'?'Product range':'Source')+'</div>':'';
   rows+='<tr data-stock="'+c+'"><td>'+c+'</td><td><b>'+peerSource(c,pr.name)+'</b></td><td>'+safeText(pr.role)+'</td><td class="peer-detail">'+safeText(pr.difference)+citation+'</td><td class="peer-watch">'+safeText(pr.watch)+'</td></tr>';
  }
  $('#peer-table').innerHTML=rows?'<table class="tbl"><thead><tr><th>HK</th><th>Company</th><th>Product</th><th>Exposure</th><th>Key driver</th></tr></thead><tbody>'+rows+'</tbody></table>':'';
 }else{
  peerOptions=PEERS.pairs.filter(p=>eligible(p.code_a)&&eligible(p.code_b));
  $('#peer-table').innerHTML='';
 }
 $('#peer-excluded').innerHTML=extra.join('<br>');
 const menu=$('#peer-pair');
 menu.innerHTML=peerOptions.map(p=>'<option value="'+p.id+'">'+safeText((g?'':p.segment+' · ')+peerLabel(p.code_a)+' vs '+peerLabel(p.code_b))+'</option>').join('')||'<option value="">No eligible pair</option>';
 menu.disabled=!peerOptions.length;if(peerOptions.some(p=>p.id===prior))menu.value=prior;
 renderPeer();
}
function renderPeer(){
 const preset=peerOptions.find(p=>p.id===$('#peer-pair').value),[from,to]=peerWindow(),custom=$('#peer-horizon').value==='Custom';
 document.querySelectorAll('.peer-custom').forEach(x=>x.hidden=!custom);
 if(!custom){$('#peer-from').value=from==='1900-01-01'&&preset?([PST.get(preset.code_a).history[0][0],PST.get(preset.code_b).history[0][0]].sort().at(-1)):from;$('#peer-to').value=to;}
 $('#peer-watch').hidden=true;
 document.querySelectorAll('#peer-table tr[data-stock]').forEach(tr=>{
  tr.classList.toggle('leg-a',tr.dataset.stock===preset?.code_a);tr.classList.toggle('leg-b',tr.dataset.stock===preset?.code_b);
 });
 function clear(msg){$('#peer-coverage').textContent=msg;for(const id of ['peer-summary','peer-performance','peer-spread'])$('#'+id).innerHTML='';$('#peer-plots').hidden=true;}
 if(!preset)return clear('No pair at this turnover threshold.');
 if(!from||!to||from>to||to>PEERS.asof)return clear('Choose dates up to '+PEERS.asof+'.');
 const a=preset.code_a,b=preset.code_b,pa=PST.get(a),pb=PST.get(b),bm=new Map(pb.history);
 const joint=pa.history.filter(([d,p])=>d>=from&&d<=to&&p>0&&bm.get(d)>0);
 if(joint.length<2)return clear('Insufficient overlap.');
 const [start,a0]=joint[0],b0=bm.get(start),last=joint.at(-1)[0];
 const ra=joint.map(([d,v])=>[d,100*(v/a0-1)]),rb=joint.map(([d])=>[d,100*(bm.get(d)/b0-1)]),spread=ra.map(([d,v],i)=>[d,v-rb[i][1]]);
 const info=[preset.watch];
 if([a,b].includes('9903')&&start<'2026-09-15'&&last>='2026-09-15')info.push('Iluvatar · adjusted for the 3-for-1 issue on 15 Sep 2026.');
 if([a,b].includes('2331')&&start<'2026-11-18'&&last>='2026-11-18')info.push('Li Ning ex-dividend 18 Nov 2026 · HK$2.71 excluded from price return.');
 $('#peer-watch').textContent=info.filter(Boolean).join(' · ');$('#peer-watch').hidden=!$('#peer-watch').textContent;
 $('#peer-plots').hidden=false;
 $('#peer-coverage').textContent=start+' – '+last+' · '+joint.length+' sessions';
 $('#peer-title').textContent=a+' − '+b+' spread (pp)';
 $('#peer-summary').innerHTML=[[peerLabel(a),ra.at(-1)[1],'%'],[peerLabel(b),rb.at(-1)[1],'%'],[a+' − '+b,spread.at(-1)[1],' pp']].map(([name,v,u])=>'<div class="tile"><div class="l">'+safeText(name)+'</div><div class="v '+(v>0?'up':v<0?'down':'')+'">'+(v>0?'+':'')+v.toFixed(2)+u+'</div></div>').join('');
 deskLines($('#peer-performance'),[{name:peerLabel(a),code:a,points:ra,color:'#235b91'},{name:peerLabel(b),code:b,points:rb,color:'#af6617'}],{label:a+'/'+b+' price returns'});
 deskLines($('#peer-spread'),[{name:a+' − '+b,points:spread,color:'#28746c'}],{percent:false,label:a+'/'+b+' spread in percentage points'});
}
for(const id of ['peer-pair','peer-horizon','peer-from','peer-to'])$('#'+id).addEventListener('change',renderPeer);
for(const id of ['peer-from','peer-to'])$('#'+id).max=PEERS.asof;
$('#peer-to').value=PEERS.asof;
$('#peer-min').addEventListener('change',peerRoster);
$('#peer-excluded').addEventListener('click',e=>{const b=e.target.closest('[data-thin]');if(!b)return;$('#peer-min').value=b.dataset.thin;peerRoster();});
$('#peer-groups').addEventListener('click',e=>{const b=e.target.closest('button[data-group]');if(b){peerGroup=+b.dataset.group;peerRoster();}});
peerRoster();
if(typeof ResizeObserver!=='undefined'){let width=0;new ResizeObserver(([e])=>{const w=Math.round(e.contentRect.width);if(w&&w!==width){width=w;renderPeer();}}).observe($('#peers'));}

for(const id of ['ah-sec','ah-sub'])$('#'+id).addEventListener('change',()=>{$('#ah-compare-sector').value=$('#ah-sec').value;comparisonPages.ah=0;renderAHComparison();});
$('#ah-when').addEventListener('change',renderAHComparison);
