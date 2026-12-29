"""Cross-check each delivered quote, historical mark, key, lookup span and chart cursor."""
import sys,math,zipfile,json,gzip,base64,re,collections,datetime,calendar
from pathlib import Path
import xml.etree.ElementTree as E
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'ipo_lib'))
from patch_peer_workbook import maps,q
from reflow_monitors import value,nodes,serial
from ah_database_links import typed
from market_universe import load,histories
from ah_basis import review_for,share_multiplier
def read(n):return json.loads((root/'data'/n).read_text())
def eq(a,b):assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-7),(a,b)
def premium(code,p):
    rv=review_for(code,root)
    return p[2]*share_multiplier(rv,p[5],'a')*p[3]/(p[1]*share_multiplier(rv,p[0],'h'))-1
html=(root/'out/hk_ipo_dashboard.html').read_text()
web=json.loads(gzip.decompress(base64.b64decode(re.search(r'id="ipo-payload"[^>]*>([^<]+)',html)[1])))
del html
with zipfile.ZipFile(root/'out/HK_IPO_Database_v1.xlsx') as z:
    w,_,sm=maps({p:z.read(p) for p in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
    def sheet(name):return nodes(E.fromstring(z.read(sm[name])))
    tables={t.get('name'):t.get('ref') for t in [E.fromstring(z.read(p)) for p in z.namelist() if p.startswith('xl/tables/') and p.endswith('.xml')]}
    assert tables['AHLivePairs']=='A7:M217' and tables['IPOLiveQuotes']=='A7:E739',tables
    assert next(n.text for n in w.iter(q('definedName')) if n.get('name')=='AHPairList')=="'Market Data'!$P$3:$P$212"
    assert len([n for n in w.iter(q('definedName')) if n.get('name','').startswith('W_')])==11
    md=sheet('Market Data');ah=sheet('AH');delta=sheet('AH Delta');recent=sheet('AH Recent');live=sheet('IPO Live')
    for monitor in ['AH','IPO Live']:
        for block in E.fromstring(z.read(sm[monitor])).iter(q('conditionalFormatting')):
            left=block.get('sqref').split(':')[0]
            for guard in block.iter(q('formula')):
                assert 'COUNT('+left+')' in guard.text and (left+'>' in guard.text or left+'<' in guard.text),(monitor,left,guard.text)
    saved=read('live_snapshot.json');universe={r['code']:r for r in load()};ret={}
    assert len(universe)==732
    for i in range(8,740):
        c=value(live['A'+str(i)]).split()[0].zfill(4);d=universe[c]
        assert c==value(md['A'+str(i)]).split()[0].zfill(4)
        assert d['name']==value(live['B'+str(i)]),(c,d['name'],value(live['B'+str(i)]))
        quote=saved['quotes'].get(c)
        if not quote or quote['quote_time'][:10]!=saved['asof']:
            assert value(live['D'+str(i)])==('Suspended' if c in saved['hkex_close_review']['withheld'] else 'Unavailable'),c
            assert not value(md.get('BT'+str(i))) and not value(md.get('BS'+str(i))),c
            quote=None
        if quote:
            eq(typed(live['D'+str(i)]),quote['last'])
        if quote and quote['previous_close']:
            ret[c]=quote['last']/quote['previous_close']-1;eq(typed(live['E'+str(i)]),ret[c])
        else:assert value(live['E'+str(i)])=='Unavailable',c
    held=saved['hkex_close_review']['withheld']
    assert len(held)==25 and all(v['reason']=='Trading suspended' for v in held.values())
    assert not set(held).intersection(ret)
    assert len(ret)==691 and max(ret,key=ret.get)=='0917'
    recs={r['code']:r for r in histories()['pairs']+read('ah_extended.json')['pairs']}
    official={r['code']:r for r in read('batches/ah_snapshot.json')['pairs']}
    assert set(recs)==set(official)==set(web['ahstudy']) and len(recs)==210
    book={r['code']:r for r in web['deals']};assert len(book)==542
    start=2;ext={};observations=0;edates=collections.Counter()
    for j in range(3,213):
        i=j+5;code=value(ah['C'+str(i)]);rec=recs[code];a=official[code]
        assert code==value(md['P'+str(j)])==value(delta['A'+str(j)])
        assert value(ah['A'+str(i)])==rec['name'] and value(ah['B'+str(i)])==a['a_code'][:6]
        assert rec['latest_date']==rec['latest_h_date']==rec['latest_a_date']==rec['latest_fx_date']=='2026-12-23'
        vs=rec['history'];eq(a['h_price'],vs[-1][1]);eq(a['a_price'],vs[-1][2])
        assert all(x[5]<=x[0] and x[6]<=x[0] for x in vs)
        assert all(x[0]<y[0] for x,y in zip(vs,vs[1:]))
        observations+=len(vs);now=premium(code,vs[-1]);assert value(ah['I'+str(i)])=='—' and '$AE$3:' in ah['I'+str(i)].findtext(q('f'))
        eq(web['ahstudy'][code]['latest_premium_pct'],now*100)
        if code in book:eq(book[code]['a_premium_now'],now)
        for end,col,desc,target in [('2026-12-22','J','delta1','AD'),('2026-12-16','K','delta7','D'),('2026-11-23','L','delta1m','E')]:
            x=next(x for x in reversed(vs) if x[0]<=end);p=premium(code,x)
            assert value(ah[col+str(i)])=='—' and f'${target}$3:' in ah[col+str(i)].findtext(q('f'));assert f'W{j}<>AH!$X$2' in delta[target+str(j)].findtext(q('f'))
            eq(web['ahstudy'][code][desc],100*(now-p));edates[(desc,x[0])]+=1
        for col in ['A','B','D','E','F','G','M','I','J','K','L']:
            assert f'$C{i}' in ah[col+str(i)].findtext(q('f'))
        for col,src in [('A','Q'),('D','R')]:
            anchor=5+70*(j-3);f=recent[col+str(anchor)].find(q('f'))
            assert f"'Market Data'!${src}${j}," in f.text and f.get('ref') is None and f.get('t')!='array'
            assert f"'AH Delta'!$W${j}='AH Delta'!$N${j}" not in f.text and 'BDH(' in f.text
        for col in ('AE','AI','AS'):
            assert f'$A${anchor}:$A${anchor+64}' in delta[col+str(j)].findtext(q('f')),(j,col)
        assert typed(md['X'+str(j)])==typed(delta['H'+str(j)])==start
        assert typed(md['Y'+str(j)])==typed(delta['I'+str(j)])==len(rec['h_history'])
        ext[start]=rec['h_history'][0];start+=len(rec['h_history']);ext[start-1]=rec['h_history'][-1]
    print('PASS 691 returns. 210 pair identities and two closing legs. 630 HTML premium changes and live Excel reference paths.',dict(edates),observations)
    selected={}
    for _,n in E.iterparse(z.open(sm['AH History'])):
        if n.tag!=q('row'):continue
        k=int(n.get('r'))
        if k in ext:
            cols=nodes(n);dt,price=ext[k]
            assert typed(cols['A'+str(k)])==serial(dt);eq(typed(cols['B'+str(k)]),price);selected[k]=1
        n.clear()
    assert set(ext)==set(selected)
    intervals=[];last=0
    for _,n in E.iterparse(z.open(sm['AH Reference'])):
        if n.tag!=q('row'):continue
        k=int(n.get('r'));cs=nodes(n)
        if 3<=k<=212:intervals.append([typed(cs['AG'+str(k)]),typed(cs['AH'+str(k)])])
        if 'AK'+str(k) in cs:last=k
        n.clear()
    assert all(a+b==c for (a,b),(c,d) in zip(intervals,intervals[1:])) and sum(intervals[-1])-1==last
    db=sheet('Database');nowby={value(ah[f'C{i}']):typed(ah[f'I{i}']) for i in range(8,218)}
    for i in range(5,547):
        c=value(db['A'+str(i)])
        if c in recs:
            assert value(db['BT'+str(i)])in('',None,'—');assert '$I$217' in db['BT'+str(i)].findtext(q('f'))
    stockset={x.get('expected_code') for x in web['pipe']};assert {'6678','3671','6155','3257','9875','3917'}<=stockset and '6800' not in stockset and not set(book)&stockset
    assert len(web['pipe'])==20
    for r in read('batches/latest_listed_review_20261215.json')['deals']:
        assert r['code'] in book
        eq(r['mktcap_ipo_hkdm'],round(r['shares_outstanding']*r['final_price']/1e6,2))
        eq(r['first_day_return_pct'],100*(r['first_close']/r['final_price']-1))
    print('PASS charts, offsets, ticker-based Database links, 542 IPOs, 15 listing calculations and 20 pipeline rows')
