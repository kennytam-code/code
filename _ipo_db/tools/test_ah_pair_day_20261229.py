"""Recalculate the published H minus A return and check all offer anchors, caps and input cells."""
from pathlib import Path
import json,sys,zipfile,re,math,random
import xml.etree.ElementTree as ET
import numpy as np
import formulas
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'ipo_lib'))
from patch_peer_workbook import q,maps
from reflow_monitors import nodes,value,xd
from ah_database_links import typed
from market_universe import histories,load
from ah_universe_full import broader
def read(f):return json.loads((root/'data'/f).read_text())
def same(x,y):assert math.isclose(x,y,abs_tol=2e-9,rel_tol=1e-9),(x,y)
def compile_f(x):return formulas.Parser().ast('='+x)[1].compile()
def calc(f,d):return f(*[d[k]for k in f.inputs]).item()
def vec(v):return np.array(v,dtype=object).reshape(-1,1)
with zipfile.ZipFile(root/'out/HK_IPO_Database_v1.xlsx')as z:
 wb,_,sm=maps({key:z.read(key)for key in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
 sh=ET.fromstring(z.read(sm['AH']));ah=nodes(sh);md=nodes(ET.fromstring(z.read(sm['Market Data'])))
 assert value(ah['M7'])=='1D return'
 assert all(int(x.find(xd('from')).findtext(xd('col')))==13 for x in ET.fromstring(z.read('xl/drawings/monitor_drawing2.xml')))
 assert not any(re.match(r'M([89]|[1-9][0-9]+):',x.get('ref')) for x in sh.iter(q('mergeCell')))
 assert value(ah['N60'])=='2384'
 assert 'N60' in [x.get('sqref') for x in sh.iter(q('dataValidation'))]
 assert 'N60' in ah['S78'].findtext(q('f')) and '$N$60' in ah['S84'].findtext(q('f'))
 assert all(ah['M'+str(i)].findtext(q('f')) for i in range(8,218))
 assert 'PX_CLOSE_1D' not in ah['M8'].findtext(q('f'))
 f=compile_f(md['CB3'].findtext(q('f')))
 def spread(a,h,pa,ph):
  return calc(f,{'AC3:AD3':np.array([[a,h]],dtype=object),'BZ3:CA3':np.array([[pa,ph]],dtype=object),'AC3':a,'AD3':h,'BZ3':pa,'CA3':ph})
 for test,expected in [((98,102,100,100),.04),((102,98,100,100),-.04),((96,48,100,50),0),((10,15,10,15),0),((11,92,10,100),-.18)]:
  same(spread(*test),expected)
 for t in [(0,10,2,1),(10,30,23,0),(10,40,'Unavailable',1),('—',40,15,1)]:
  assert spread(*t)=='—',t
 data={r['code']:r for r in histories(root)['pairs']+broader(root)}
 db={r['code']:r for r in load(root)}
 fx=dict(read('ah_study_cache/cnyhkd.json'))
 totals={};offers=0
 for idx in range(3,213):
  i=idx+5;k=str(idx);code=value(md['P'+k]);r=data[code]
  assert f'BDP(R{k},"PX_CLOSE_1D")' in md['BZ'+k].findtext(q('f'))
  assert f'BDP(Q{k},"PX_CLOSE_1D")' in md['CA'+k].findtext(q('f'))
  assert f'$C{i}' in ah['M'+str(i)].findtext(q('f'))
  for col,source in [('F','R'),('G','Q')]:
   formula=ah[col+str(i)].findtext(q('f'))
   assert 'CURRENT_MARKET_CAP_SHARE_CLASS' in formula and f"'Market Data'!${source}$3:" in formula
  today,prev=r['history'][-1],r['history'][-2]
  assert (today[0],prev[0],today[5],prev[5])==('2026-12-23','2026-12-22')*2
  expected=(today[1]-prev[1])/prev[1]-(today[2]-prev[2])/prev[2]
  totals[code]=expected
  same(typed(md['CB'+k]),expected);same(typed(ah['M'+str(i)]),expected)
  same(spread(*(typed(md[c+k])for c in ['AC','AD','BZ','CA'])),expected)
  if r.get('offer_reference_premium_pct') is not None:
   arows=read(f'ah_study_cache/a_{code}.json');d=r['ipo_date']
   price=db[code]['final_price'];assert price==r['offer_hkd']
   aref,ap=next(a[:2]for a in reversed(arows)if a[0]<d)
   fref=max(dt for dt in fx if dt<d)
   assert (aref,fref)==(r['offer_reference_a_date'],r['offer_reference_fx_date']),(code,aref,fref)
   same(typed(ah['H'+str(i)]),ap*fx[fref]/price-1);offers+=1
  else:assert value(ah['H'+str(i)])in (None,'','—'),code
 assert offers==71 and len(totals)==210
 pull=compile_f(ah['M8'].findtext(q('f')))
 arr={"'MARKET DATA'!P3:P212":vec(list(totals)),"'MARKET DATA'!CB3:CB212":vec(list(totals.values()))}
 for key in sorted(totals,key=totals.get,reverse=True):same(calc(pull,dict(arr,C8=key)),totals[key])
 # Live scalar reply fixtures exercise both modes without a Bloomberg connection.
 for col,leg,src in [('BZ','R','BX'),('CA','Q','BY')]:
  for idx in [3,78]:
   raw=md[col+str(idx)].findtext(q('f'));fn=compile_f(raw.replace(f'BDP({leg}{idx},"PX_CLOSE_1D")','ZZ1'))
   for mode,want in [('Bloomberg',99.),('Stored',87.)]:
    args={'AH!E4':mode,"'IPO LIVE'!B4":'Stored','ZZ1':99.,src+str(idx):87.,'A8:A739':vec(['x']*732),'B8:B739':vec([97.]*732),'Q3':'x'}
    same(calc(fn,args),want)
   if 'MATCH(' in raw:
    args.update({'AH!E4':'Bloomberg',"'IPO LIVE'!B4":'Bloomberg'});same(calc(fn,args),97.)
 print('PASS 210 daily equal-notional H minus A returns, sorted lookups and 71 pre-listing offers. +4% / -4% / zero / missing prices and quote source tests passed.')
 print('Samples',[(c,round(totals[c]*100,4))for c in ['3986','3223','6809','9976']])
