"""Offline diagnostic only. No mock quote may enter the published workspace files."""
from pathlib import Path as P
import sys,re,json
sys.path.insert(0,str(P.cwd()/'ipo_lib'))
def rd(p):return json.loads(P(p).read_text())
def data(n):return rd(P('data')/(n+'.json'))
def write(p,x):P(p).write_text(json.dumps(x,ensure_ascii=False))

from zipfile import ZipFile
from patch_peer_workbook import maps,q
from reflow_monitors import nodes,value,serial
from market_universe import histories,load
from ah_universe_full import broader
from ah_basis import review_for,adjusted_premium
from collections import defaultdict,Counter
import xml.etree.ElementTree as ET
import math
roster={v['code']:v for v in load(P('.'))}
base=P('out/monitor_cases');pairs={r['code']:r for r in histories(P('.'))['pairs']+broader(P('.'))}
for mode in ['full','edge','stale_fx','stored','resumed']:
 with ZipFile(base/'done'/(mode+'.xlsx'))as z:
  wb,_,sm=maps({k:z.read(k)for k in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
  shared=[''.join(x.itertext())for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
  def cell(c):
   v=value(c)
   if c.get('t')=='s':return shared[int(v)]
   if c.get('t')in ('str','e','inlineStr'):return v or ''
   try:return float(v)
   except:return v
  def read(name):return {k:cell(c) for k,c in nodes(ET.fromstring(z.read(sm[name]))).items()}
  ah=read('AH');delta=read('AH Delta');md=read('Market Data');live=read('IPO Live')
  recent=read('AH Recent')
  print('calendar',[(k,recent.get(k)) for k in ['J2','K2','L2','J3','K3','L3']])
  for pos,dt in enumerate(['2026-12-24','2026-12-31','2026-02-13','2026-09-30','2027-02-04','2027-03-25','2026-09-30','2025-12-31'],1):
   assert recent['N'+str(pos)]==serial(dt),(pos,recent['N'+str(pos)],serial(dt))
  raw=rd(base/(mode+'.json'))
  today=ah['X2']
  print(mode, 'today',today,'checker',[(k,ah.get(k))for k in ['S3','X3','P64','P67','P69','P70','P72','P73','P75','P76']])
  print('sample',[(k,delta.get(k))for k in 'AE3 X3 AF3 Z3 AG3 AB3 AD3 D3 E3'.split()])
  bad=defaultdict(list);ok=Counter()
  def check(name,v,want):
   if want==v or (isinstance(v,(float,int)) and isinstance(want,(float,int)) and math.isclose(v,want,abs_tol=1e-7)):ok[name]+=1
   else:bad[name].append((key,v,want))
  ahBy={}
  for i in range(8,218):
   key=ah['C'+str(i)]
   rec=pairs[key];rv=review_for(key,P('.'))
   offer=rec.get('offer_reference_premium_pct')
   if offer is None:assert ah.get('M'+str(i)) in ('',None,'—'),(key,ah.get('M'+str(i)))
   else:check('sorted offer',ah.get('M'+str(i)),offer/100)
   h,hp,a,ap,hd,ad=raw[key]
   legs=[]
   for col,now,prev,sess in [('F',h,hp,hd),('G',a,ap,ad)]:
    good=sess in (today,'12/29/26','20261229','2026-12-29',20261229)
    val=now/prev-1 if good and prev else '—'
    legs.append(val);check(col,ah.get(col+str(i)),val)
   check('H',ah.get('H'+str(i)),legs[0]-legs[1] if '—'not in legs else '—')
   now=a*md['E2']/h-1 if mode!='stale_fx' and (ad and hd and today-1 not in (ad,hd)) else '—'
   check('I',ah.get('I'+str(i)),now)
   for col,field in [('A','name'),('B','a_code'),('D','sector'),('E','subsector')]:
    exp=rec[field] if col!='B' else rec[field][:6]
    check('identity '+col,ah.get(col+str(i)),exp)
   ahBy[key]=(ah['D'+str(i)],ah['E'+str(i)],{c:ah.get(c+str(i)) for c in 'IJKL'})
   if mode=='edge':
    check('J gap',ah.get('J'+str(i)),'—')
    for col,end in [('K','2026-12-22'),('L','2026-11-27')]:
     p=next((p for p in reversed(rec['history'])if p[0]==p[5]==p[6]==end),None)
     exp=100*(now-adjusted_premium(rv,p)) if now!='—' and p else '—'
     check(col,ah.get(col+str(i)),exp)
   if mode!='edge':
    for col,end in [('J','2026-12-22'),('K','2026-12-16'),('L','2026-11-23')]:
     p=next(p for p in reversed(rec['history'])if p[0]<=end)
     check(col,ah.get(col+str(i)),100*(now-adjusted_premium(rv,p)) if mode!='stale_fx' else '—')
   if key in ['3308','1688','9630','2384','3228','3986','9976']:print(key,[round(v,5)if isinstance(v,float)else v for v in [ah.get(c+str(i))for c in 'FGHIJKL']])
  for i in [*range(223,232),*range(236,275)]:
   label=ah.get('A'+str(i))
   if not label or not isinstance(ah.get('H'+str(i)),float):continue
   key=label
   rows=[r[2] for r in ahBy.values() if r[int(i>=236)]==label]
   check('group size',ah['H'+str(i)],len(rows))
   for col in 'IJKL':
    series=[x[col]for x in rows if isinstance(x[col],float)]
    check('avg '+col,ah.get(col+str(i)),sum(series)/len(series)if series else '')
  assert not bad,(mode,str(bad)[:450]);print('PASS',dict(ok));print('Discrepancies',[(n,len(items),items[:1])for n,items in bad.items()])
  key='3308';pos=str(int(ah['X3'])+7)
  for c in 'FGH':check('card '+c,ah[{'F':'N7','G':'O7','H':'P7'}[c]],ah[c+pos])
  check('HK cap',ah['Q7'],11540); check('A cap',ah['R7'],25780)
  if mode=='stale_fx':
   assert 'FX pending' in ah['A5'] and ah['P73']=='Awaiting prices'
  elif mode=='stored':
   check('manual no H',ah['P73'],375.83*md['E2']/210-1)
   assert ah['P72']=='Awaiting prices'
  else:
   check('A/H vs IPO',ah['P73'],raw[key][2]*md['E2']/210-1)
   check('A/H now',ah['P72'],ah['I'+pos])
  print('status',ah.get('A5'),ah.get('I6'))
  withheld=data('live_snapshot')['hkex_close_review']['withheld']
  snap=data('live_snapshot')['quotes'];daily=Counter();exam=[]
  liveBy={}
  for i in range(8,740):
   key=live['A'+str(i)].split()[0].zfill(4)
   last,prior=raw[key][:2] if key in raw else (snap.get(key,{}).get('last'),snap.get(key,{}).get('previous_close'))
   pos=str(i)
   sess=raw[key][4] if key in raw else snap.get(key,{}).get('quote_time','')[:10]
   good=sess in [today,20261229,'20261229','2026-12-29','2026-12-23' if mode!='edge'else '2026-12-29']
   if mode=='resumed' and key in withheld:last,prior,good=103.25,100.0,True
   check('issuer',live['B'+pos],roster[key]['name'])
   row=next(str(ix) for ix in range(8,740) if md['A'+str(ix)]==live['A'+pos])
   check('sector',live['C'+pos],md[('D' if mode=='stored' else 'C')+row])
   check('live price',live.get('D'+pos),last if good and last else ('Suspended' if mode=='stored' and key in withheld else 'Unavailable'))
   check('live change',live.get('E'+pos),last/prior-1 if good and last and prior else 'Unavailable')
   liveBy[key]=(md['C'+row],md['D'+row],last/prior-1 if good and last and prior else None)
   if last and prior and good:
    v=live.get('E'+str(i));daily['valid' if isinstance(v,float) and math.isclose(v,last/prior-1,abs_tol=1e-7)else 'mismatch']+=1
   else:daily['no feed']+=1
   if mode=='edge'and key in ['1688','9976']:exam.append((key,live.get('E'+str(i))))
  for j in [*range(6,15),*range(37,45)]:
   label=live.get('G'+str(j)); key=label
   if not label:continue
   vals=[v for broad,sub,v in liveBy.values() if v!=None and (broad==label if j<20 else sub==label and broad==live['H34'])]
   check('live avg',live['H'+str(j)],sum(vals)/len(vals) if vals else '—')
   check('live size',live['I'+str(j)],len(vals))
  allGroups=set()
  for j in range(9):
   slot=800+j*10
   broad=live.get('H'+str(slot))
   for b in range(8):
    row=str(slot+1+b);label=live.get('G'+row)
    if not label:continue
    key=(broad,label)
    allGroups.add(key)
    vals=[v for sec,sub,v in liveBy.values()if sec==broad and sub==label and v is not None]
    check('dropdown rows',live['I'+row],len(vals))
    check('dropdown average',live['H'+row],sum(vals)/len(vals)if vals else '—')
  missed=set((x,y)for x,y,q in liveBy.values())-allGroups
  assert not missed,missed
  key='chart';pos=str(int(ah['X3'])+7)
  for name,cols in [('Chart Data',['B']),('AH Compare',['P','Y','AH'])]:
   series=read(name)
   for c in cols:
    for n,y in enumerate([.32,'#N/A','#N/A',ah['I'+pos] if mode!='stale_fx' else '#N/A','#N/A','#N/A',.584],5):
     check('chart values',series[c+str(n)],y)
  assert len(liveBy)==732 and len(ahBy)==210
  assert daily['valid']=={'full':691,'edge':72,'stale_fx':691,'stored':691,'resumed':716}[mode],(mode,daily)
  assert live['C5']==str(daily['valid'])+' / 732 daily returns'
  assert ok['sorted offer']==71
  if mode=='resumed':
   for k in withheld:assert math.isclose(liveBy[k][2],.0325,abs_tol=1e-10)
  if mode=='stored':
   visible=[live['E'+str(n)]for n in range(8,740)if isinstance(live['E'+str(n)],float)]
   assert visible==sorted(visible)
  print('live',daily,exam,live['C5'])
  print('Discrepancies',[(n,len(items),items[:3])for n,items in bad.items()])
  assert not bad,(mode,str(bad)[:450]);print('PASS',dict(ok))
