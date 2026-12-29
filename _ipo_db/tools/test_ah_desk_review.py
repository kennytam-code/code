"""Focused A/H quote, selector and chart tests on the saved workbook."""
from pathlib import Path
import json,math,sys,zipfile,re,bisect
import xml.etree.ElementTree as E
import numpy as np
import formulas
from datetime import date,timedelta
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'ipo_lib'))
from reflow_monitors import q,c,nodes,serial,value
from patch_peer_workbook import maps
from market_universe import histories
from ah_universe_full import broader,trend
from ah_database_links import typed
from ah_basis import adjusted_premium,review_for
def read(name):return json.loads((root/'data'/name).read_text())
book=root/'out/HK_IPO_Database_v1.xlsx'
def compile_f(f):return formulas.Parser().ast('='+f)[1].compile()
def calc(fn,fixture):return fn(*[fixture[k] for k in fn.inputs]).item()
def near(a,b):assert abs(a-b)<1e-8,(a,b)
def arr(v):return np.array(v,dtype=object).reshape(-1,1)
def text(cells,a):return cells[a].findtext(q('f'))
with zipfile.ZipFile(book) as z:
 wb,_,sm=maps({p:z.read(p) for p in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
 def sheet(name):return E.fromstring(z.read(sm[name]))
 def sample(n,addresses):
  out={}
  for _,row in E.iterparse(z.open(sm[n])):
   if row.tag!=q('row'):continue
   out.update({a:k for a,k in nodes(row).items() if a in addresses})
   if len(out)==len(addresses):break
   row.clear()
  assert set(out)==set(addresses)
  return out
 ah=nodes(sheet('AH'));md=nodes(sheet('Market Data'));ss=E.fromstring(z.read('xl/styles.xml')).find(q('cellXfs'))
 ids=[value(md['P'+str(i)]) for i in range(3,213)]
 tickers=[value(md['R'+str(i)]) for i in range(3,213)]
 assert len(set(ids))==len(set(tickers))==210
 inp={"'MARKET DATA'!P3:P212":arr(ids),"'MARKET DATA'!R3:R212":arr(tickers)}
 cases=0
 for address,key,idx in [('B4','T3','S3'),('N28','T31','T28'),('N29','T32','T29'),('N30','T33','T30')]:
  assert ss[int(ah[address].get('s'))].get('numFmtId')=='49'
  trim=compile_f(text(ah,key));find=compile_f(text(ah,idx))
  routes=[(code,i+1) for i,code in enumerate(ids)]+[(ticker[:6],i+1) for i,ticker in enumerate(tickers)]
  routes += [('002600 CH Equity',ids.index('1688')+1),('002202.SZ',ids.index('2208')+1),('000338',ids.index('2338')+1),('2600 HK Equity',ids.index('2600')+1),('0',0),('',0),('999999',0),('bad code',0)]
  for raw,want in routes:
   k=calc(trim,{address:raw});got=calc(find,{key:k,**inp})
   assert got==want,(address,raw,k,got,want)
   cases+=1
 print('PASS',cases,'chart and comparison selector cases.')
 assert 'Pipeline!' not in text(ah,'S80') and 'Database!$M$5' in text(ah,'S80')
 assert 'QUOTE' not in text(ah,'S12') and 'TODAY()' in text(ah,'S12')
 for a,caseset in [('P65',[({'Q60':'','S80':0},''),({'Q60':19,'S80':20},19),({'Q60':'','S80':15},15)]),('P69',[({'P67':12,'P68':1.15},13.8)]),('P72',[({'P69':13.8,'P70':12},.15),({'P69':13.8,'P70':0},'Awaiting prices')]),('P73',[({'P69':13.8,'P65':10},.38),({'P69':13.8,'P65':''},'Enter IPO price')])]:
  fn=compile_f(text(ah,a))
  if a=='P72':caseset.extend([({'P69':13.8,'P70':12,k:46384},'Awaiting prices') for k in ['P75','P76']])
  if a=='P73':caseset.extend([({'P69':13.8,'P65':10,'P75':46384},'Awaiting prices'),({'P69':13.8,'P65':10,'P76':46384},.38)])
  for fixture,want in caseset:
   if a in ['P72','P73']:fixture={'P75':46385,'P76':46385,'X2':46385,**fixture}
   got=calc(fn,fixture)
   if isinstance(want,str):assert got==want,(a,got,want)
   else:near(got,want)
 positions=sample('AH Compare',{'H2','Q2','Z2','AI2','I3','R3','AA3','AJ3'})
 for a,ref in zip(['H2','Q2','Z2','AI2'],['S$3','T$28','T$29','T$30']):assert text(positions,a)=='AH!$'+ref
 for a in ['I3','R3','AA3','AJ3']:
  f=text(positions,a);assert 'AH!$E$4="Bloomberg"' in f and "'AH Delta'!$W$3:$W$212" in f and '=TODAY()' in f
 bench=sample('AH Reference',{'AZ6','BI5','BF5','BG5','BI2204','BG2204','BF2204'})
 assert '$BI$5:$BI$2204' in text(bench,'AZ6')
 for a in ['BI5','BI2204']:assert 'IFERROR(' in text(bench,a) and 'COUNT(BJ' in text(bench,a)
 for a in ['BF5','BG5','BF2204','BG2204']:assert 'ROW()-4>=$AZ$6' in text(bench,a)
 ref=read('ah_reference.json')['pairs'];csi=dict(read('csi300_prices.json')['closes']);dates=sorted(csi)
 rec={r['code']:r for r in histories(root)['pairs']+broader(root)}
 distinct={}
 for code,r in rec.items():
  a=ref[code]['trend_rows'] if code in ref else trend(r,csi)
  ds=[x[0] for x in a];assert ds==sorted(set(ds)) and ds
  first=r.get('ipo_date')
  t=[dt for dt in dates if first and (date.fromisoformat(first)-timedelta(days=31)).isoformat()<=dt<first]+[x[0] for x in r['h_history']]
  def valid(dt,ts):
   i=bisect.bisect_right(ts,dt)-1
   return i>=0 and (date.fromisoformat(dt)-date.fromisoformat(ts[i])).days<=10
  joint=next(dt for dt in t if valid(dt,dates) and valid(dt,ds))
  if t[0]!=joint:distinct[code]=joint
  assert valid(t[-1],ds) and valid(t[-1],dates)
  assert r['latest_date']==t[-1]
 assert distinct=={'2315':'2025-12-10','9969':'2022-09-21','9995':'2022-03-31'},distinct
 print('PASS 210 shared benchmark bases and end dates.',distinct)
 chart=E.fromstring(next(z.read(p) for p in z.namelist() if p.startswith('xl/charts/') and b'!AHCompare1Dates' in z.read(p)))
 assert len(list(chart.iter(c('ser'))))==4
 for idx,ser in enumerate(chart.iter(c('ser')),1):
  for part,label in [('xVal','Dates'),('yVal','Premium')]:
   child=ser.find(c(part))
   assert ('!AHCompare'+str(idx)+label) in next(child.iter(c('f'))).text
   assert not list(child.iter(c('numCache')))
 print('PASS four named Bloomberg chart series, no saved price points.')
 for row,start,n,cat in [(222,223,8,'D'),(235,236,28,'E')]:
  for r in range(start,start+n):
   members=[i for i in range(8,218) if value(ah[cat+str(i)])==value(ah['A'+str(r)])]
   assert len(members)==typed(ah['H'+str(r)])
   for col in 'IJKL':
    cell=ah[col+str(r)]
    assert not value(cell)
    assert 'AVERAGEIF(' in cell.findtext(q('f')) and f'${cat}$8:${cat}$217' in cell.findtext(q('f')) and f'${col}$8:${col}$217' in cell.findtext(q('f'))
 print('PASS all 36 sector and subsector summary ranges. No live terminal used.')
