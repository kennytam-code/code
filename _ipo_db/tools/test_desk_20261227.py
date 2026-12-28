from pathlib import Path as P
import sys,json
root=P(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'ipo_lib'))
def data(name):return json.loads((root/'data'/(name+'.json')).read_text())
import zipfile,collections
from patch_peer_workbook import maps,q
from reflow_monitors import value
import xml.etree.ElementTree as E
z=zipfile.ZipFile('out/HK_IPO_Database_v1.xlsx')
wb,_,sm=maps({k:z.read(k)for k in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
visible=[s.get('name') for s in wb.find(q('sheets')) if s.get('state','visible')=='visible'];print(visible)
errs=collections.Counter();bad=[];refs=[]
for n,p in sm.items():
 with z.open(p)as f:
  for _,r in E.iterparse(f):
   if r.tag!=q('row'):continue
   for c in r.iter(q('c')):
    if c.get('t')=='e':
     errs[(n,value(c))]+=1
     if n in visible or value(c)!='#N/A':bad.append((n,c.get('r'),value(c)))
    if '#REF!' in str(c.findtext(q('f'))).upper():refs.append((n,c.get('r')))
   r.clear()
print('Errors',errs,'visible errors',bad[:10],'broken formulas',refs[:5])
assert not refs and not bad
assert len([s for s in wb.iter(q('definedName')) if s.get('name','').startswith('W_')])==11
assert not any(p.startswith('xl/externalLinks/')for p in z.namelist())
assert 'Lock-up' not in visible and 'Notes' not in sm
assert not any(b'#REF!' in z.read(p) for p in z.namelist() if p.startswith('xl/charts/') or p=='xl/workbook.xml')
from peer_groups import build
snapshot=build(root,data('peer_pairs'))
for c,info in snapshot['profiles'].items():
 s=next(v for v in snapshot['stocks']if v['code']==c)
 if c=='6678':assert not s['history'] and not s['adt'];continue
 assert s['sessions']==20 and s['history'][-1][0]=='2026-12-23'
 assert (s['adt']>=20)==(c not in ('0600','1686'))
for s in snapshot['stocks']:
 if s['code']!='6678':assert s['sessions']==20
assert len(snapshot['profiles'])==32 and len(snapshot['groups'])==12
print('PASS peer close parity and turnover coverage',len(snapshot['stocks'])-1,'x 20')
