"""Add the equal-notional daily H minus A return to the sortable A/H monitor."""
from copy import deepcopy
import re,shutil,sys,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from patch_peer_workbook import maps,q
from reflow_monitors import ec,nodes,put,place,sort,value,xd

HEADERS=['Company','A code','H code','Sector','Subsector','H 1D','A 1D','H − A','A/H now','Δ 1D','Δ 7D','Δ 1M','At IPO']
MISSING='—'

def invalidate(c):
    if c.find(q('f')) is None:return
    c.set('t','str')
    v=c.find(q('v'))
    if v is None:v=ET.SubElement(c,q('v'))
    v.text=''

def uncache(raw,db):
    # Leave non-A/H database cells, fixed anchors and raw chart inputs untouched.
    def clean(m):
        if db and m[1]!=b'BT':return m[0]
        if db and b'AH!$I$8:' not in m[0]:return m[0]
        if db and b'>N/A<' in m[0]:return m[0]
        start=m[0].split(b'<ns0:f',1)[0]
        return re.sub(rb' t="[^"]*"',b'',start)[:-1]+b' t="str">'+m[2]+b'<ns0:v /></ns0:c>'
    return re.sub(rb'<ns0:c r="([A-Z]+)\d+"[^>]*>(<ns0:f(?: [^>]*)?>[^<]*</ns0:f>)(?:<ns0:v(?: />|>[^<]*</ns0:v>))?</ns0:c>',clean,raw)

def quote_date(ref):
    # Eight-character local dates such as 12/29/26 aren't YYYYMMDD integers.
    ymd=f'DATE(INT({ref}/10000),MOD(INT({ref}/100),100),MOD({ref},100))'
    return (f'IFERROR(IF(ISNUMBER({ref}),IF({ref}>=10000000,{ymd},INT({ref})),'
            f'IF(AND(LEN(TRIM({ref}))=8,IFERROR(VALUE(TRIM({ref})),0)>=10000000),'
            f'{ymd},DATEVALUE(LEFT(TRIM({ref}),10)))),"")')

def quotes(md,delta):
    ns=nodes(md);dc=nodes(delta)
    last=max(int(a[1:]) for a in ns if re.fullmatch('P[0-9]+',a))
    stop=max(int(a[1:]) for a in ns if re.fullmatch('A[0-9]+',a))
    live={value(ns.get('A'+str(i))) for i in range(8,stop+1)}
    for col,desc in [('BX','A updated'),('BY','A session'),('BZ','A previous close'),('CA','H previous close'),('CB','H 1D'),('CC','A 1D')]:
        assert col+'3' not in ns
        put(md,col+'2',v=desc)
    put(md,'E2',v='',f='IFERROR(BDP("CNYHKD Curncy","LAST_PRICE"),"")')
    for j in range(3,last+1):
        # Reuse the H quote on IPO Live only when that monitor is also live.
        def hk(field,col):
            req=f'BDP(Q{j},"{field}")'
            if value(ns['Q'+str(j)]) in live:
                req=f'IF(\'IPO Live\'!$B$4="Bloomberg",INDEX(${col}$8:${col}${stop},MATCH(Q{j},$A$8:$A${stop},0)),{req})'
            return req
        def setf(col,f):
            put(md,col+str(j),v='',f=f'IFERROR({f},"")')
        setf('AC',f'BDP(R{j},"LAST_PRICE")');setf('AD',hk('LAST_PRICE','BV'))
        setf('BZ',f'BDP(R{j},"PX_CLOSE_1D")');setf('CA',hk('PX_CLOSE_1D','B'))
        setf('BX',f'BDP(R{j},"LAST_UPDATE_DT")')
        put(delta,'W'+str(j),v='',f=quote_date('V'+str(j)))
        put(md,'BY'+str(j),v='',f=quote_date('BX'+str(j)))
        setf('AK','$E$2')
        hdate=f"'AH Delta'!W{j}"
        for c,current,prior,dt in [('CB','AD','CA',hdate),('CC','AC','BZ',f'BY{j}')]:
            setf(c,f'IF(AND({dt}=AH!$X$2,COUNT({current}{j},{prior}{j})=2,MIN({current}{j},{prior}{j})>0),{current}{j}/{prior}{j}-1,"")')
        setf('AE',f'IF(AND($Z{j}<>1,COUNT(AC{j},AD{j},AK{j})=3,MIN(AC{j},AD{j},AK{j})>0,{hdate}=AH!$X$2,BY{j}=AH!$X$2),AC{j}*AK{j}/AD{j}-1,"")')
        put(delta,'V'+str(j),v='',f=f'IFERROR(BDP(\'Market Data\'!$Q{j},"LAST_UPDATE_DT"),"")')
        for c in ('D','E','AD','AE','AF','AG','AI','AL','AO','AS','AV','AY'):
            cell=dc[c+str(j)];fn=cell.find(q('f'))
            if c in ('D','E','AD'):
                fn.text=fn.text.replace(f'OR(AH!$E$4="Stored",W{j}=N{j})',f'W{j}<>AH!$X$2')
                fn.text=re.sub(r'^IF\(W(\d+)<>AH!\$X\$2,IF\(ISNUMBER\([BCU]\d+\),[BCU]\d+,"n.a."\),',r'IF(W\1<>AH!$X$2,"",',fn.text)
                assert f'W{j}<>AH!$X$2,"",' in fn.text
            else:
                fn.text=fn.text.replace(f'W{j}<>N{j}',f'W{j}=AH!$X$2')
            invalidate(cell)
    sort(md);sort(delta)
    return last-2
def extend_sheet(sh,styles,size):
    ns=nodes(sh);stop=size+7;last=size+2
    def move(src,dst):
        node=deepcopy(ns[src]);node.set('r',dst);place(sh,node)
    for r in [6,7]:
        for j in range(17,12,-1):move(ec(j)+str(r),ec(j+1)+str(r))
    for r in (58,59,60,62,64,65,67,68,69,70,72,73,75,76):
        move('M'+str(r),'N'+str(r))
    for key in ['S78','S84','F5','I5']:
        f=ns[key].find(q('f'))
        f.text=f.text.replace('M60','N60').replace('$M$60','$N$60').replace('!M58','!N58').replace('!M8','!N8')
    for el in sh.iter(q('dataValidation')):
        if el.get('sqref')=='M60':el.set('sqref','N60')
    for el in sh.iter(q('ignoredError')):
        el.set('sqref',el.get('sqref').replace('M60','N60'))
    merges=sh.find(q('mergeCells'))
    for el in list(merges):
        ref=el.get('ref')
        if ref in ('M59:N59','M60:N60'):merges.remove(el)
        elif ref.startswith('M') and int(re.search(r'\d+',ref)[0])>=58:el.set('ref','N'+ref[1:])
    merges.set('count',str(len(merges)))
    # Keep the conditional colours on the new location of the selected changes.
    for el in list(sh.iter(q('conditionalFormatting'))):
        if el.get('sqref')=='O7:Q7':
            el.set('sqref','N7:P7')
            for f in el.iter(q('formula')):f.text=f.text.replace('O7','N7')
        elif el.get('sqref')==f'J8:L{stop}':
            premium=deepcopy(el)
            for n,rule in enumerate(premium.iter(q('cfRule')),3):rule.set('priority',str(n))
            sh.append(premium)
            el.set('sqref',f'F8:H{stop}')
            for f in el.iter(q('formula')):f.text=f.text.replace('J8','F8')
    for col in sh.iter(q('col')):
        if col.get('min') in ('13','14','15','16','17','18'):
            col.set('width','16' if col.get('min')=='13' else '17')
    # Keep the old data-range positions for premium and sector links. The trade
    # is deliberately a visible two-cell subtraction with no FX conversion.
    for el in merges:
        if el.get('ref')=='F6:G6':el.set('ref','F6:H6')
        elif el.get('ref')=='H6:I6':el.set('ref','I6:M6')
        elif el.get('ref')=='J6:L6':merges.remove(el)
    merges.set('count',str(len(merges)))
    dvs=sh.find(q('dataValidations'))
    for dv in list(dvs):
        if dv.get('sqref') in ('E4','H4'):dvs.remove(dv)
    dvs.set('count',str(len(dvs)))
    for col,width in zip(sh.iter(q('col')),[21,10,10,15,23,11,11,12,12,12,12,12,11,16,16,16,17,17]):
        col.set('width',str(width))
    formats=styles.find(q('numFmts'));xfs=styles.find(q('cellXfs'))
    def number(mask):
        num=str(max(int(n.get('numFmtId')) for n in formats)+1)
        ET.SubElement(formats,q('numFmt'),numFmtId=num,formatCode=mask)
        formats.set('count',str(len(formats)));return num
    pct=number('+0.00%;-0.00%;0.00%')
    cap=number('#,##0')
    cache={}
    def fmt(src,num=None):
        old=ns[src].get('s','0')
        if not num:return old
        if (old,num) not in cache:
            xf=deepcopy(xfs[int(old)]);xf.set('numFmtId',num);xf.set('applyNumberFormat','1')
            cache[old,num]=str(len(xfs));xfs.append(xf)
        return cache[old,num]
    def putc(key,src,v='',f=None,num=None):
        put(sh,key,v=v,f=f,style=fmt(src,num))
    putc('D4','D4','Source')
    putc('E4','F4','Bloomberg','"Bloomberg"')
    putc('F4','F4','', 'IFERROR(TEXT($X$2,"ddd  dd mmm yyyy"),"")')
    # Keep the chart engine's linked mode switch but show the feed only once.
    putc('H4','F4','Bloomberg','"Bloomberg"',number(';;;'))
    putc('I4','I4',value(ns['I4']).split('   ·')[0],
         f'IF(S3=0,"Check code",INDEX(\'Market Data\'!$S$3:$S${last},S3))')
    putc('A5','A5','Waiting for Bloomberg',f'IF(COUNT(H8:H{stop})=0,"No live trades · "&TEXT($X$2,"dd mmm"),COUNT(H8:H{stop})&" / {size} trades · "&TEXT($X$2,"dd mmm"))')
    putc('F6','J6','Today   ·   Long H / short A')
    putc('I6','H6','A/H premium    ·    changes in percentage points')
    for key in ['G6','H6','J6','K6','L6','M6']:putc(key,'I6')
    for n,label in enumerate(HEADERS,1):
        c=ec(n);putc(c+'7',('J' if c in 'FGH' else 'H' if n>8 else c)+'7',label)
    for r in range(8,stop+1):
        s=str(r)
        move('H'+s,'M'+s)
        position=f'MATCH(TEXT(VALUE($C{r}),"0000"),\'Market Data\'!$P$3:$P${last},0)'
        for c,src in [('F','CB'),('G','CC'),('I','AE')]:
            raw=f"INDEX('Market Data'!${src}$3:${src}${last},{position})"
            f=f'IFERROR(IF(ISNUMBER({raw}),{raw},"—"),"—")'
            putc(c+s,'H'+s if c!='I' else 'I'+s,MISSING,f,pct if c!='I' else None)
        putc('H'+s,'I'+s,MISSING,f'IFERROR(IF(COUNT(F{r}:G{r})=2,F{r}-G{r},"—"),"—")',pct)
        for c,b in [('J','AD'),('K','D'),('L','E')]:
            raw=f'INDEX(\'AH Delta\'!${b}$3:${b}${last},MATCH(TEXT(VALUE($C{r}),"0000"),\'AH Delta\'!$A$3:$A${last},0))'
            putc(c+s,c+s,MISSING,f'IFERROR(IF(COUNT(I{r},{raw})=2,100*(I{r}-{raw}),"—"),"—")')
    for c,label in zip('NOPQR',['H 1D','A 1D','H − A','H cap · HKD m','A cap · CNY m']):
        putc(c+'6','N6',label)
    for c,b in zip('NOP','FGH'):
        putc(c+'7','N7',MISSING,f'IF($X$3=0,"—",INDEX(${b}$8:${b}${stop},$X$3))',pct)
    for c in 'QR':
        putc(c+'7','N7',MISSING,f'IFERROR(IF($S$3=0,"—",BDP(INDEX(\'Market Data\'!${c}$3:${c}${last},$S$3),"CURRENT_MARKET_CAP_SHARE_CLASS")),"—")',cap)
    # Reuse dates for matched pairs and support manual pre-listing A overrides.
    put(sh,'S86',v='',f=f'IFERROR(IF($S$81="","",IF($S$83,INDEX(\'Market Data\'!$BX$3:$BX${last},$S$82),BDP($S$81,"LAST_UPDATE_DT"))),"")')
    put(sh,'S87',v='',f=ns['P76'].findtext(q('f')))
    for date,raw in [('P75','S86'),('P76','S87')]:
        putc(date,date,'',quote_date(raw))
    for ref,session in [('P67','P75'),('P70','P76')]:
        initial=ns[ref].findtext(q('f'))
        putc(ref,ref,'Awaiting Bloomberg',f'IF({session}=$X$2,{initial},"Awaiting Bloomberg")')
    putc('P72','P72','Awaiting prices','IF(AND(P75=$X$2,P76=$X$2,COUNT(P69,P70)=2,MIN(P69,P70)>0),P69/P70-1,"Awaiting prices")')
    putc('P73','P73','Awaiting prices','IF(P65="","Enter IPO price",IF(AND(P75=$X$2,COUNT(P69,P65)=2,MIN(P69,P65)>0),P69/P65-1,"Awaiting prices"))')
    xfs.set('count',str(len(xfs)))
    for k in ['X2','S18','S19','S20','S11','S17','O5','R27','R28','R29','R30']:
        if k in ns:invalidate(ns[k])
    for r in list(range(223,231))+list(range(236,264)):
        for c in 'IJKL':
            if c+str(r) in ns:invalidate(ns[c+str(r)])
    ns['S10'].find(q('f')).text=ns['S10'].findtext(q('f')).replace('MIN(TODAY()-8,$S$17)','TODAY()-8')
    ns['S12'].find(q('f')).text=ns['S12'].findtext(q('f')).replace('COUNT($S$18:$S$20)=3','COUNT($S$18:$S$20)=3,$X$3>0,ISNUMBER(INDEX($I$8:$I$'+str(stop)+',$X$3))')
    sort(sh)
def update(source,dest,root):
    root=Path(root)
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as out:
        wb,_,sm=maps({p:z.read(p)for p in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
        sh,md,styles=[ET.fromstring(z.read(p))for p in (sm['AH'],sm['Market Data'],'xl/styles.xml')]
        delta=ET.fromstring(z.read(sm['AH Delta']))
        size=quotes(md,delta)
        extend_sheet(sh,styles,size)
        edits={sm['AH']:sh,sm['Market Data']:md,sm['AH Delta']:delta,'xl/styles.xml':styles}
        drawing='xl/drawings/monitor_drawing2.xml'
        anchors=ET.fromstring(z.read(drawing));assert len(anchors)==3
        for loc in anchors.iter(xd('from')):
            col=loc.find(xd('col'));assert col.text=='12';col.text='13'
        edits[drawing]=anchors
        for entry in z.namelist():
            if not entry.startswith('xl/tables/') or not entry.endswith('.xml'):continue
            table=ET.fromstring(z.read(entry))
            if table.get('name')!='AHLivePairs':continue
            ref=f'A7:M{size+7}';table.set('ref',ref);table.find(q('autoFilter')).set('ref',ref)
            columns=table.find(q('tableColumns'));assert len(columns)==12
            ET.SubElement(columns,q('tableColumn'),id='13',name='At IPO')
            for column,header in zip(columns,HEADERS):column.set('name',header)
            columns.set('count','13');edits[entry]=table
        assert len(edits)==6
        for p in z.namelist():
            if p in edits:out.writestr(p,ET.tostring(edits[p]))
            elif p == sm['AH Recent']:
                raw=z.read(p)
                raw,n=re.subn(rb"OR\(AH!\$E\$4&lt;&gt;\"Bloomberg\",IFERROR\('AH Delta'!\$W\$\d+='AH Delta'!\$N\$\d+,FALSE\)\)",b'AH!$E$4&lt;&gt;"Bloomberg"',raw)
                assert n==2*size,n
                out.writestr(p,raw)
            elif p in (sm['Chart Data'],sm['AH Compare'],sm['AH Reference'],sm['Database']):
                raw=uncache(z.read(p),p==sm['Database'])
                if p==sm['AH Compare']:
                    # Reject stale histories even when the offline file is old.
                    raw,count=re.subn(rb"MIN\(TODAY\(\)-8,INDEX\('AH Delta'!\$N\$3:\$N\$\d+,\$[A-Z]+\$2\)\)",b'TODAY()-8',raw)
                    assert count==4,count
                out.writestr(p,raw)
            elif p.startswith('xl/charts/') and p.endswith('.xml') and any(k in z.read(p) for k in (b'!AHMarket',b'!AHCompare',b'!AHChart')):
                chart=ET.fromstring(z.read(p))
                for series in chart.iter('{http://schemas.openxmlformats.org/drawingml/2006/chart}numRef'):
                    for cache in list(series):
                        if cache.tag.endswith('}numCache'):series.remove(cache)
                out.writestr(p,ET.tostring(chart))
            else:
                with z.open(p)as src,out.open(p,'w')as dst:shutil.copyfileobj(src,dst)
    print('Added H minus A daily returns',size,'pairs')
if __name__=='__main__':update(sys.argv[1],sys.argv[2],Path.cwd())
