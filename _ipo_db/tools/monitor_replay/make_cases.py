"""Offline diagnostic only. No mock quote may enter the published workspace files."""
from pathlib import Path as P
import sys,re,json
sys.path.insert(0,str(P.cwd()/'ipo_lib'))
def rd(p):return json.loads(P(p).read_text())
def data(n):return rd(P('data')/(n+'.json'))
def write(p,x):P(p).write_text(json.dumps(x,ensure_ascii=False))

from zipfile import ZipFile,ZIP_DEFLATED
from patch_peer_workbook import maps,q,N,R
from reflow_monitors import nodes,value,ec,ci,serial
from ah_database_links import typed
from market_universe import histories
from ah_universe_full import broader
from collections import defaultdict
import xml.etree.ElementTree as ET
from copy import deepcopy
import math,random
base=P('out/monitor_cases');base.mkdir(exist_ok=True); (base/'done').mkdir(exist_ok=True)
file='out/HK_IPO_Database_v1.xlsx'
for mode in ['full','edge','stale_fx','stored','resumed']:
 with ZipFile(file)as z:
  wb,rels,sm=maps({k:z.read(k)for k in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
  def read(sheet):return nodes(ET.fromstring(z.read(sm[sheet])))
  ah=read('AH');md=read('Market Data');d=read('AH Delta');live=read('IPO Live')
  body={k:defaultdict(dict)for k in ['AH','Market Data','AH Delta','AH Recent','IPO Live','Database','Pipeline','Chart Data','AH Compare']}
  def writec(s,addr,v=None,f=None):
   col,num=re.fullmatch(r'([A-Z]+)(\d+)',addr).groups()
   if not f and v is None:return
   c=ET.Element(q('c'),{'r':addr})
   if f:ET.SubElement(c,q('f')).text=f
   elif isinstance(v,str):
    c.set('t','inlineStr');ET.SubElement(ET.SubElement(c,q('is')),q('t')).text=v
   else:ET.SubElement(c,q('v')).text=str(v)
   body[s][int(num)][ci(col)]=c
  def copycell(s,n,src,dst=None,sub=None):
   f=n[src].findtext(q('f'))
   if f and sub:f=sub(f)
   if f:assert 'BDP(' not in f and 'BDH(' not in f,(s,src)
   writec(s,dst or src,typed(n[src]),f)
  def field(s,n,cell,fill):
   return copycell(s,n,cell,sub=lambda f:re.sub(r'BDP\([^()]*(?:\([^()]*\)[^()]*)*\)',fill,f))
  pairs={r['code']:r for r in histories(P('.'))['pairs']+broader(P('.'))}
  inp={r['code']:r['prices']for r in data('ah_live_test_quotes')['pairs']}
  day='2026-12-23'if mode!='edge'else '2026-12-29';today=serial(day)
  writec('AH','X2',today);writec('IPO Live','B4','Stored' if mode=='stored' else 'Bloomberg');writec('IPO Live','B5','Subsector'if mode=='stored'else 'Sector')
  for ref in ['E4','H4','A5','I6','N7','O7','P7','Q7','R7']:copycell('AH',ah,ref)
  writec('AH','B4','3308');writec('AH','N60','' if mode=='stored' else '3308');writec('AH','O60','300308' if mode=='stored'else '');writec('AH','Q60',210)
  for ref in ['S3','T3','X3','S78','S79','S80','S81','S82','S83','S84','S85','S86','S87','S88','S89','S90','S91','P64','P65','P67','P68','P69','P70','P72','P73','P75','P76']:
   override={'S86':str(today),'S90':'375.83'} if mode=='stored' else {}
   field('AH',ah,ref,override.get(ref,{'S88':'11540','S89':'25780'}.get(ref,'NA()')))
  recent=read('AH Recent')
  for k in recent:
   if k[0] in 'JKL':copycell('AH Recent',recent,k)
  for zc,number in enumerate(['2026-12-28','2027-01-04','2026-02-24','2026-10-08','2027-02-15','2027-03-30','2026-10-02','2026-01-05'],1):
   writec('AH Recent','M'+str(zc),serial(number))
   writec('AH Recent','N'+str(zc),f=recent['J2'].findtext(q('f')).replace('AH!$X$2','M'+str(zc)))
  for n in range(222,275):
   for c in 'AHIJKL':
    if c+str(n) in ah:copycell('AH',ah,c+str(n))
  for k in md:
   if re.fullmatch('B[A-I]([2-9]|10)',k):copycell('Market Data',md,k)
  for n in [*range(6,15),*range(37,45)]:
   for c in 'GHI':
    if c+str(n) in live:copycell('IPO Live',live,c+str(n))
  for k in ['C4','C5','H34']:copycell('IPO Live',live,k)
  inputs={}
  for key,rec in pairs.items():
   now=rec['history'][-1];prev=rec['history'][-2]
   h,hprev,a,aprev=[now[1],prev[1],now[2],prev[2]] if mode!='edge'else inp[key]
   hdate=adate=today
   if mode=='edge':
    if key=='9630':adate=today-1
    if key=='1688':hdate=today-1
    if key=='3228':hprev=''
    if key=='3986':aprev=0
    if key=='2384':adate='12/29/26';hdate='20261229'
    if key=='3223':hdate='2026-12-29';adate=20261229
    if key=='9976':hdate='';adate=''
   inputs[key]=[h,hprev,a,aprev,hdate,adate]
  rates=dict(data('ah_study_cache/cnyhkd'));writec('Market Data','CF2',today-1 if mode=='stale_fx' else today);copycell('Market Data',md,'CG2');field('Market Data',md,'E2',str(rates['2026-12-23']))
  for i,(k,v) in enumerate([(k,v)for k,v in sorted(rates.items()) if k>='2026-10-30']):
   writec('AH Recent',f'G{i+5}',serial(k));writec('AH Recent',f'H{i+5}',v)
  ids=list(range(8,218));random.Random(132+len(mode)).shuffle(ids)
  for j in range(3,213):
   s=str(j);key=value(md['P'+s]);h,hprev,a,aprev,hdate,adate=inputs[key];r=str(j+5)
   for col in ['P','Q','R','S','T','U','W','Z','AE','AK','BY','CB','CC']:
    if col+s in md:copycell('Market Data',md,col+s)
   for col,num in [('AC',a),('AD',h),('BX',adate),('BZ',aprev),('CA',hprev)]:
    writec('Market Data','D'+col+s,num);field('Market Data',md,col+s,'D'+col+s)
   for col in [ec(i)for i in range(1,54)]:
    if col+s not in d:continue
    if col=='V':writec('AH Delta','V'+s,hdate)
    else:copycell('AH Delta',d,col+s)
   copycell('AH',ah,'C'+str(ids[j-3]),'C'+r)
   for x in 'ABDEFGHIJKLM':copycell('AH',ah,x+r)
   row=5+70*(j-3)
   for c,points in [('A',[(k,v) for k,v in pairs[key]['h_history'] if k>='2026-10-30']),('D',sorted({p[5]:p[2] for p in pairs[key]['history'] if p[5]>='2026-10-30'}.items()))]:
    assert len(points)<65
    for i,(dt,v) in enumerate(points):
     writec('AH Recent',c+str(row+i),serial(dt));writec('AH Recent',('B' if c=='A'else 'E')+str(row+i),v)
  snap=data('live_snapshot')['quotes']
  # Fifth case is a synthetic return to trading. Rank displayed names on
  # the real saved change, then force held names to have fresh, nonzero moves.
  held=data('live_snapshot')['hkex_close_review']['withheld']
  ranking=list(range(8,740))
  def rank(row):
   n=typed(live['E'+str(row)])
   return n if isinstance(n,(float,int)) else -1e10
  if mode=='resumed':ranking.sort(key=rank,reverse=True)
  elif mode=='stored':ranking.sort(key=rank)
  else:ranking.reverse()
  for j in range(8,740):
   s=str(j);ticker=value(md['A'+s]);key=ticker.split()[0].zfill(4)
   copycell('Market Data',md,'A'+s)
   v=snap.get(key,{})
   if mode=='resumed' and key in held:
    v={'last':103.25,'previous_close':100.0,'quote_time':day+' 10:15:00'}
   if key in inputs:h,hprev=inputs[key][:2]
   else:h,hprev=v.get('last') or '',v.get('previous_close') or ''
   for c,x in [('BV',h),('B',hprev)]:
    writec('Market Data','D'+c+s,x);field('Market Data',md,c+s,'D'+c+s)
   for col in ['BS','BT']:
    if col+s in md:copycell('Market Data',md,col+s)
   for col in ['BW','C','D','CH','CE']:copycell('Market Data',md,col+s)
   if 'CD'+s in md:
    dt=v.get('quote_time','')[:10]
    writec('Market Data','CD'+s,serial(dt) if dt else '')
   for col in 'AB':copycell('IPO Live',live,col+str(ranking[j-8]),col+s)
   for c in 'CDE':copycell('IPO Live',live,c+s)
  for j,src in enumerate('ABCDEFGHI'):
   g='B'+src+'2'
   slot=800+j*10
   writec('IPO Live','H'+str(slot),value(md[g]))
   for b in range(8):
    row=str(slot+1+b)
    for col in 'GHI':
     addr=col+str(37+b)
     f=live[addr].findtext(q('f')).replace('$H$34','$H$'+str(slot)).replace('ROW()-36',str(b+1)).replace('G'+str(37+b),'G'+row)
     writec('IPO Live',col+row,f=f)
  for sh,traces in [('Chart Data',[('A','C','D','E','F','G','B')]),('AH Compare',[('J','K','L','M','N','O','P'),('S','T','U','V','W','X','Y'),('AB','AC','AD','AE','AF','AG','AH')])]:
   needed={g[-1]+str(n)for g in traces for n in range(5,12)}
   a0={}
   for _,node in ET.iterparse(z.open(sm[sh])):
    if node.tag==q('c') and node.get('r') in needed:
     a0[node.get('r')]=node
    if len(a0)==len(needed):break
   if sh=='Chart Data':
    writec('AH','S9',0);writec('AH','S12',int(mode!='stale_fx'))
   else:
    for cl in ['Q2','Z2','AI2']:writec('AH Compare',cl,29)
   for t in traces:
    for n,vals in enumerate([[today-2,100,120,1.1,today-2,today-2],
       [today-2,100,120,1.1,today-3,today-2],[today-2,100,120,1.1,today-2,today-3],
       [today,20,10,1.1,today,today],[today-2,100,0,1.1,today-2,today-2],
       [today-2,100,'Pending',1.1,today-2,today-2],[today-6,100,120,1.1,today-6,today-6]],5):
     for cc,xx in zip(t[:6],vals):writec(sh,cc+str(n),xx)
     copycell(sh,a0,t[-1]+str(n))
  for n in [3,4,5,6]:
   for col,v in [('BB',today-4),('BC',today-7),('BD',1.2)]:writec('AH Delta',col+str(n),v)
  write(base/(mode+'.json'),inputs)
  sn=wb.find(q('sheets'));sn[:]=[x for x in sn if x.get('name')in body]
  rids={x.get('{'+R+'}id')for x in sn}
  for a in sn:a.attrib.pop('state',None)
  rels[:]=[x for x in rels if x.get('Id')in rids]
  for x in list(wb):
   if x.tag not in [q('sheets'),q('calcPr'),q('workbookPr')]:wb.remove(x)
  wb.find(q('calcPr')).attrib.update({'iterate':'0','fullCalcOnLoad':'1','calcMode':'auto','calcId':'0'})
  ct=ET.fromstring(z.read('[Content_Types].xml'));kept={sm[k]for k in body}|{'xl/workbook.xml'}
  ct[:]=[x for x in ct if not x.get('PartName')or x.get('PartName').lstrip('/')in kept]
  rel=ET.fromstring(z.read('_rels/.rels'));rel[:]=[x for x in rel if x.get('Type').endswith('/officeDocument')]
  with ZipFile(base/(mode+'.xlsx'),'w',ZIP_DEFLATED)as out:
   for p,doc in [('xl/workbook.xml',wb),('xl/_rels/workbook.xml.rels',rels),('_rels/.rels',rel),('[Content_Types].xml',ct)]:out.writestr(p,ET.tostring(doc))
   for name,rows in body.items():
    sh=ET.Element(q('worksheet'));sd=ET.SubElement(sh,q('sheetData'))
    for k,v in sorted(rows.items()):
     line=ET.SubElement(sd,q('row'),r=str(k));line.extend([c for _,c in sorted(v.items())])
    out.writestr(sm[name],ET.tostring(sh))
  print(mode,(base/(mode+'.xlsx')).stat().st_size)
