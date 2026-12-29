"""Exercise the live-only A/H table with offline field replies and the 29 Dec quote observation."""
import sys,json,math,zipfile,re,random,collections
from pathlib import Path
import xml.etree.ElementTree as ET
import formulas,numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'ipo_lib'))
from patch_peer_workbook import maps,q
from reflow_monitors import nodes,value,serial
from ah_database_links import typed
from market_universe import histories,load
from ah_universe_full import broader
from ah_pair_day import HEADERS
def parse(f):return formulas.Parser().ast('='+f)[1].compile()
def calc(fn,d):
    try:return fn(*[d[k] for k in fn.inputs]).item()
    except Exception as err:raise AssertionError((list(fn.inputs),list(d)))from err
def same(a,b):assert math.isclose(a,b,abs_tol=1e-10,rel_tol=1e-9),(a,b)
def col(v):return np.array(v,dtype=object).reshape(-1,1)
def fx(n,cell):return n[cell].findtext(q('f'),'')
def saved(p):return json.loads((root/'data'/p).read_text())
with zipfile.ZipFile(root/'out/HK_IPO_Database_v1.xlsx')as z:
    wb,_,sm=maps({p:z.read(p)for p in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
    def read(sh):return ET.fromstring(z.read(sm[sh]))
    sh=read('AH');a=nodes(sh);md=nodes(read('Market Data'));d=nodes(read('AH Delta'))
    assert all(value(a[k])=='Bloomberg' and fx(a,k)=='"Bloomberg"'for k in ['E4','H4'])
    assert not {'E4','H4'}&{x.get('sqref')for x in sh.iter(q('dataValidation'))}
    assert fx(a,'X2')=='TODAY()' and value(a['N60'])=='2384'
    assert [value(a[k+'7'])for k in 'ABCDEFGHIJKLM']==HEADERS
    table=next(n for n in [ET.fromstring(z.read(p))for p in z.namelist()if p.startswith('xl/tables/')and p.endswith('.xml')] if n.get('name')=='AHLivePairs')
    assert [n.get('name')for n in table.find(q('tableColumns'))]==HEADERS
    assert table.get('ref')==table.find(q('autoFilter')).get('ref')=='A7:M217'
    for c,h,stamp in [('Q','S88','$W$3:$W$212'),('R','S89','$BY$3:$BY$212')]:
        assert 'CURRENT_MARKET_CAP_SHARE_CLASS' in fx(a,h) and f"${c}$3:${c}$212" in fx(a,h)
        assert stamp in fx(a,h) and '<>$X$2' in fx(a,h)
        cap=parse(fx(a,c+'7'))
        for raw,expect in [(0,'—'),(-1,'—'),('','—'),('Pending','—'),(11880,11880)]:
            assert calc(cap,{h:raw})==expect
    assert sum('CURRENT_MARKET_CAP_SHARE_CLASS' in fx(a,k)for k in a)==2
    ids=[value(md['P'+str(j)]) for j in range(3,213)]
    book={r['code']:r for r in load(root)}
    recs={r['code']:r for r in histories(root)['pairs']+broader(root)}
    rates=dict(saved('ah_study_cache/cnyhkd.json'))
    quotes={r['code']:r for r in saved('ah_live_test_quotes.json')['pairs']}
    assert len(set(ids))==len(recs)==len(quotes)==210
    legH=parse(fx(md,'CB3'));legA=parse(fx(md,'CC3'));sub=parse(fx(a,'H8'));premium=parse(fx(md,'AE3'))
    def hf(last,prev,day=46385):
        return calc(legH,{"'AH DELTA'!W3":day,'AH!X2':46385,'AD3':last,'CA3':prev})
    def af(last,prev,day=46385):
        return calc(legA,{'BY3':day,'AH!X2':46385,'AC3':last,'BZ3':prev})
    def diff(h,b):return calc(sub,{'F8:G8':np.array([[h,b]],dtype=object),'F8':h,'G8':b})
    for test in [hf,af]:
        for inp in [(11,0),(0,10),('Unavailable',10),(11,''),(10,11,46384),(10,11,'')]:
            assert test(*inp)=='',(inp,test(*inp))
    assert diff('—',.02)=='—' and diff(.04,'—')=='—'
    same(diff(.0674,.036),.0314);same(diff(.02,-.02),.04);same(diff(-.02,.02),-.04);same(diff(.02,.02),0)
    base={'BY3':46385,"'AH DELTA'!W3":46385,'AH!X2':46385,'AC3':12,'AD3':11,'AK3':1.1,'Z3':0}
    same(calc(premium,base),.2)
    for bad in [{'BY3':46384},{"'AH DELTA'!W3":46384},{'AK3':0},{'AC3':''},{'AD3':0},{'Z3':1}]:
        assert calc(premium,{**base,**bad})=='',bad
    assert 'ISNUMBER(INDEX($I$8:' in fx(a,'S12')
    assert b'MIN(TODAY()-8,' not in z.read(sm['AH Compare'])
    assert {'F8:H217','J8:L217'}<={n.get('sqref') for n in sh.iter(q('conditionalFormatting'))}
    accepted=0;hs=[];aa=[]
    for j,key in enumerate(ids,3):
        r=j+5;rec=recs[key];mark=quotes[key];s=str(j)
        assert value(a['C'+str(r)])==key and value(a['B'+str(r)])==mark['a']==rec['a_code'][:6]
        assert value(md['Q'+s])==str(int(key))+' HK Equity' and value(md['R'+s])==mark['a']+' CH Equity'
        for c,k,field in [('AC','R','LAST_PRICE'),('AD','Q','LAST_PRICE'),('BZ','R','PX_CLOSE_1D'),('CA','Q','PX_CLOSE_1D'),('BX','R','LAST_UPDATE_DT')]:
            assert f'BDP({k}{j},"{field}")'in fx(md,c+s)and 'Stored'not in fx(md,c+s)
        assert 'LAST_UPDATE_DT'in fx(d,'V'+s)and all(f'W{j}<>AH!$X$2' in fx(d,c+s)for c in ['AD','D','E'])
        assert all(f'W{j}<>N{j}'not in fx(d,c+s)for c in ['AE','AF','AG','AI','AL','AO','AS','AV','AY'])
        for c in 'FGIJKL':
            assert f'$C{r}'in fx(a,c+str(r)) and value(a[c+str(r)])=='—'
        assert f'F{r}-G{r}'in fx(a,'H'+str(r))and value(a['H'+str(r)])=='—'
        h,h0,b,b0=mark['prices']
        x=hf(h,h0);y=af(b,b0);same(x,h/h0-1);same(y,b/b0-1);same(diff(x,y),h/h0-b/b0)
        p=calc(premium,{'Z3':0,'AC3':b,'AD3':h,'AK3':1.1,'BY3':46385,"'AH DELTA'!W3":46385,'AH!X2':46385})
        same(p,1.1*b/h-1)
        hs.append(x);aa.append(y)
        if key=='3308':
            assert mark['a']=='300308' and [round(i*100,2)for i in [x,y,diff(x,y)]]==[6.74,3.6,3.14]
            print('3308',h,h0,b,b0,'H',x,'A',y,'spread',diff(x,y))
        if rec.get('offer_reference_premium_pct')is not None:
            px=next(t[1]for t in reversed(saved(f'ah_study_cache/a_{key}.json'))if t[0]<rec['ipo_date'])
            rate=rates[max(k for k in rates if k<rec['ipo_date'])]
            same(typed(a['M'+str(r)]),px*rate/book[key]['final_price']-1);accepted+=1
        else:assert value(a['M'+str(r)])in ('—','',None)
    assert accepted==71
    args={"'MARKET DATA'!P3:P212":col(ids),"'MARKET DATA'!CB3:CB212":col(hs),"'MARKET DATA'!CC3:CC212":col(aa)}
    fh=parse(fx(a,'F8'));fa=parse(fx(a,'G8'))
    for i in sorted(range(len(ids)),key=lambda j:hs[j]-aa[j],reverse=True):
        row=dict(args,C8=ids[i]);same(diff(calc(fh,row),calc(fa,row)),hs[i]-aa[i])
    for sheet in ['AH Recent','AH Compare Live','Live History']:
        raw=z.read(sm[sheet]);assert b'BDH('in raw and b'TODAY()'in raw
    assert z.read(sm['AH Recent']).count(b'BDH(')==421
    for p in z.namelist():
        if p.startswith('xl/charts/') and p.endswith('.xml'):
            raw=z.read(p)
            if b'!AH' in raw:assert b'numCache' not in raw,p
    for sheet,cell in [('Database','BT5'),('Chart Data','B5'),('AH Compare','P5'),('AH Reference','BK5')]:
        n=nodes(read(sheet))[cell]
        assert value(n) in ('',None,'N/A'),(cell,value(n))
    print('PASS 210 actual paired observations through workbook formulas, 71 fixed IPO anchors, sorted lookups, stale, zero and missing inputs, chart links. Bloomberg mocked.')
