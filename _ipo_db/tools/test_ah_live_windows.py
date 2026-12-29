"""Replay dated H/A/FX observations through the Excel premium and change formulas.
The historical input triplets stand in for BDH. No terminal calls or workbook edits.
"""
import sys, math, zipfile, datetime
import xml.etree.ElementTree as ET
from pathlib import Path
import formulas
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'ipo_lib'))
from patch_peer_workbook import maps,q
from reflow_monitors import nodes,value,serial
from ah_database_links import typed
from market_universe import histories
from ah_universe_full import broader
from ah_basis import review_for,share_multiplier

def compile_cell(cells,k):
    return formulas.Parser().ast('='+cells[k].findtext(q('f')).replace('TODAY()','ZZ1'))[1].compile()
def run(fn,arg):return fn(*[arg[k] for k in fn.inputs]).item()
def vec(items):return np.array(items,dtype=object).reshape(-1,1)
def close(a,b):assert isinstance(a,(float,int)) and math.isclose(a,b,abs_tol=1e-8),(a,b)
with zipfile.ZipFile(root/'out/HK_IPO_Database_v1.xlsx')as z:
    _,_,sm=maps({p:z.read(p)for p in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
    def read(s):return nodes(ET.fromstring(z.read(sm[s])))
    ah=read('AH');d=read('AH Delta');md=read('Market Data');recent=read('AH Recent')
pairs={r['code']:r for r in histories(root)['pairs']+broader(root)}
codes=[value(d['A'+str(j)]) for j in range(3,213)]
assert len(pairs)==len(set(codes))==210
asof='2026-12-23';today=serial(asof)
for sheet,key,ref in [(d,'W3','V3'),(md,'BY3','BX3'),(ah,'P75','S86'),(ah,'P76','S87')]:
    datefn=compile_cell(sheet,key)
    for x in [today,today+.75,20261223,'20261223','12/23/26','2026-12-23']:
        result=run(datefn,{ref:x})
        assert result==today,(key,x,result,today)
    assert run(datefn,{ref:''})!=today
print('PASS quote date parsing in four locations')
windows=[('J','AD','2026-12-22','AE X Y AF Z AA AG AB AC','W3-1'),
         ('K','D','2026-12-16','AI AJ AK AL AM AN AO AP AQ','W3-7'),
         ('L','E','2026-11-23','AS AT AU AV AW AX AY AZ BA','EDATE(W3,-1)')]
for output,prior,cutoff,locations,offset in windows:
    assert 'WORKDAY(' in recent[output+'2'].findtext(q('f'))
    fn=compile_cell(d,prior+'3');change=compile_cell(ah,output+'8')
    cols=locations.split();past=[];current=[];expected=[]
    def model(code,p):
        rule=review_for(code,root)
        return p[2]*share_multiplier(rule,p[5],'a')*p[3]/(p[1]*share_multiplier(rule,p[0],'h'))-1
    for j,code in enumerate(codes,3):
        series=pairs[code]['history']
        t=series[-1];assert t[0]==asof
        p=next(v for v in reversed(series) if v[0]<=cutoff)
        first=5+70*(j-3)
        # Check each actual BDH range, including the one shared FX block.
        for i,(date,price,row) in enumerate([('A','B',first),('D','E',first),('G','H',5)]):
            pos,day,px=cols[3*i:3*i+3]
            lookup=d[pos+str(j)].findtext(q('f'))
            target=f"'AH Recent'!${output}$2"
            if i==2:
                assert f"'AH Recent'!${output}$3" in lookup
                lookup=recent[output+'3'].findtext(q('f'))
                assert f'MATCH({output}2,$G$5:$G$69,0)' in lookup
            else:
                assert f"MATCH({target},'AH Recent'!${date}${row}:${date}${row+64},0)" in lookup,lookup
            for ref,c in [(day,date),(px,price)]:
                segment=f'${c}${row}:${c}${row+64}'
                f=d[ref+str(j)].findtext(q('f'))
                assert segment+','+pos+str(j)+')' in f,(code,ref,f)
        v={c+'3':typed(d[c+str(j)]) for c in 'FJKLMOPRST'}
        v["'AH RECENT'!"+output+"2"]=serial(cutoff)
        v.update({'W3':today,'ZZ1':today,'AH!X2':today,'AH!E4':'Bloomberg'})
        v.update({c+'3':a for c,a in zip(cols,[1,serial(p[0]),p[1],1,serial(p[5]),p[2],1,serial(p[6]),p[3]])})
        x=run(fn,v);target=model(code,p);now=model(code,t)
        close(x,target);past.append(x);current.append(now);expected.append(100*(now-target))
        if j==3:
            assert run(fn,{**v,'W3':today-1})==''
            for c in cols[1::3]:
                assert run(fn,{**v,c+'3':serial(cutoff)-1})=='No history'
            for c in cols[::3]:
                assert run(fn,{**v,c+'3':0})=='No history'
    args={"'AH DELTA'!A3:A212":vec(codes),f"'AH DELTA'!{prior}3:{prior}212":vec(past)}
    for i in reversed(range(len(codes))):
        x=run(change,dict(args,C8=codes[i],I8=current[i]))
        close(x,expected[i])
    assert run(change,dict(args,C8=codes[0],I8='—'))=='—'
    print('PASS',output,cutoff,len(past),'reference premiums and changes in percentage points')
