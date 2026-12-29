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

from ah_basis import CLOSURES

def quote_date(ref):
    # Bloomberg may return an Excel timestamp, YYYYMMDD or a date string.
    # Parse ISO and unambiguous day/month order explicitly. Do not reverse
    # an ambiguous local date in order to make it current.
    t=f'TRIM({ref})'
    a=f'VALUE(LEFT({t},2))'
    b=f'VALUE(MID({t},4,2))'
    yr=f'IF(LEN({t})=8,2000+VALUE(RIGHT({t},2)),VALUE(MID({t},7,4)))'
    ymd=f'DATE(INT({ref}/10000),MOD(INT({ref}/100),100),MOD({ref},100))'
    local=(f'IF(AND(MID({t},3,1)="/",MID({t},6,1)="/"),'
           f'IF({b}>12,DATE({yr},{a},{b}),IF({a}>12,DATE({yr},{b},{a}),'
           f'DATEVALUE(LEFT({t},10)))),DATEVALUE(LEFT({t},10)))')
    iso=(f'IF(OR(MID({t},5,1)="-",MID({t},5,1)="/"),'
         f'DATE(VALUE(LEFT({t},4)),VALUE(MID({t},6,2)),VALUE(MID({t},9,2))),{local})')
    return (f'IFERROR(IF({ref}="","",IF(ISNUMBER({ref}),IF({ref}>=10000000,{ymd},INT({ref})),'
            f'IF(AND(LEN({t})=8,IFERROR(VALUE({t}),0)>=10000000),{ymd},{iso}))),"")')

def calendar_block(doc):
    from reflow_monitors import serial
    dates=sorted({serial(f'{y}-{mmdd[:2]}-{mmdd[2:]}') for y,markets in CLOSURES.items()
                  for market in markets for mmdd in market.split()})
    for i,x in enumerate(dates,5):put(doc,'J'+str(i),v=x)
    put(doc,'J4',v='HK or mainland closed')
    for col,label,ref in [('J','1D','AH!$X$2'),('K','7D','AH!$X$2-6'),('L','1M','EDATE(AH!$X$2,-1)+1')]:
        put(doc,col+'1',v=label)
        put(doc,col+'2',v='',f=f'WORKDAY({ref},-1,$J$5:$J${len(dates)+4})')
        put(doc,col+'3',v='',f=f'IFERROR(MATCH({col}2,$G$5:$G$69,0),0)')
    doc.find(q('dimension')).set('ref',doc.find(q('dimension')).get('ref').replace(':H',':L'))
    sort(doc)

def daily_tape(md,live,root):
    import json
    snap=json.loads((Path(root)/'data/live_snapshot.json').read_text())
    check=snap.get('hkex_close_review',{})
    held={c for c,m in check.get('withheld',{}).items()
          if m['reason']=='Trading suspended' and check.get('asof')==snap['asof']}
    ns=nodes(md);lc=nodes(live)
    shares={value(n):int(k[1:]) for k,n in ns.items() if re.fullmatch('Q[0-9]+',k) and ' HK Equity' in str(value(n))}
    stop=max(int(a[1:]) for a in ns if re.fullmatch('A[0-9]+',a))
    for key in ['CD2','CE2','CF2','CG2']:assert key not in ns
    put(md,'CD2',v='HK quote date')
    put(md,'CE2',v='HK session')
    put(md,'CF2',v='',f='IFERROR(BDP("CNYHKD Curncy","LAST_UPDATE_DT"),"")')
    put(md,'CG2',v='',f=quote_date('CF2'))
    put(md,'E2',v='',f='IFERROR(IF(CG2=AH!$X$2,BDP("CNYHKD Curncy","LAST_PRICE"),""),"")')
    for i in range(8,stop+1):
        j=shares.get(value(ns['A'+str(i)]))
        # Shared H legs use a single date, even if IPO Live is in Stored.
        if j:
            put(md,f'CE{i}',v='',f=f"'AH Delta'!W{j}")
        else:
            put(md,f'CD{i}',v='',f=f'IFERROR(IF(AND(\'IPO Live\'!$B$4="Bloomberg",$A{i}<>""),BDP($A{i},"LAST_UPDATE_DT"),""),"")')
            put(md,f'CE{i}',v='',f=quote_date(f'CD{i}'))
        # Keep the dated snapshot and the live requests disjoint. Zero, text,
        # and stale prints do not enter the price, return, or summary.
        old=ns[f'BV{i}'].find(q('f'))
        raw=f'BDP($A{i},"LAST_PRICE")'
        assert old.text.count(raw)==1
        old.text=old.text.replace(raw,f'IF(CE{i}=AH!$X$2,{raw},"Unavailable")')
        prior=ns[f'B{i}'].find(q('f'))
        prior.text=prior.text.replace('TODAY()<=DATE(', 'AH!$X$2<=DATE(')
        # Filter invalid raw prices before the sort, without repeating BDP.
        fn=lc[f'D{i}'].find(q('f'))
        fn.text=fn.text.replace('!$BV$8:$BV$', '!$CH$8:$CH$')
        cell=ns[f'BV{i}']
        v=value(cell)
        put(md,f'CH{i}',v=float(v) if cell.get('t','n')=='n' and v else 'Unavailable',
            f=f'IFERROR(IF(AND(ISNUMBER(BV{i}),BV{i}>0),BV{i},"Unavailable"),"Unavailable")')
        code=value(ns['A'+str(i)]).split()[0].zfill(4)
        if code in held:
            assert not v or v=='Unavailable'
            put(md,f'CH{i}',v='Suspended',f=f'''IF('IPO Live'!$B$4="Stored","Suspended",IFERROR(IF(AND(ISNUMBER(BV{i}),BV{i}>0),BV{i},"Unavailable"),"Unavailable"))''')
            put(live,f'D{i}',v='Suspended',f=fn.text,style=lc[f'D{i}'].get('s'))
    put(md,'CH2',v='Valid HK quote')
    md.find(q('dimension')).set('ref',f'A1:CH{stop}')
    lc['C4'].find(q('f')).text=lc['C4'].findtext(q('f')).replace('"Bloomberg live · HKD"','"Bloomberg · "&TEXT(AH!$X$2,"dd mmm yyyy")&" · HKD"')
    put(live,'C5',v=f'{sum(1 for i in range(8,stop+1) if ns["BW"+str(i)].get("t","n")=="n")} / {stop-7} daily returns',
        f=f'COUNT($E$8:$E${stop})&" / {stop-7} daily returns"',style=lc['C4'].get('s'))
    put(live,'G4',v='All sectors',style=lc['G4'].get('s'))
    sort(live);sort(md)

def align_windows(dc,j):
    # One joint session calendar for all pairs. Each date must be present in
    # both price histories and in the FX series. Never substitute an older bar.
    start=5+70*(j-3)
    for ref,h,a,fx in [('J','AE','AF','AG'),('K','AI','AL','AO'),('L','AS','AV','AY')]:
        target=f"'AH Recent'!${ref}$2"
        for col,source in [(h,'A'),(a,'D'),(fx,'G')]:
            cell=dc[col+str(j)]
            rng=f"'AH Recent'!${source}${start}:${source}${start+64}"
            lookup=f'MATCH({target},{rng},0)' if source!='G' else f"'AH Recent'!${ref}$3"
            cell.find(q('f')).text=f'IFERROR(IF(AND(W{j}=AH!$X$2,AH!$E$4="Bloomberg"),{lookup},0),0)'
            invalidate(cell)
    for col,date,aday,fday,hpx,apx,fx,ref in [
            ('AD','X','Z','AB','Y','AA','AC','J'),('D','AJ','AM','AP','AK','AN','AQ','K'),
            ('E','AT','AW','AZ','AU','AX','BA','L')]:
        f=dc[col+str(j)].find(q('f'))
        before=f.text
        pos=before.index(f'{date}{j}>=F{j}')
        end=before.index(f'{hpx}{j}>0,',pos)
        checks=(f'{date}{j}>=F{j},{date}{j}=\'AH Recent\'!${ref}$2,'
                f'{aday}{j}={date}{j},{fday}{j}={date}{j},COUNT({hpx}{j},{apx}{j},{fx}{j})=3,')
        f.text=(before[:pos]+checks+before[end:]).replace('TODAY()+1','AH!$X$2+1')

def chart_precision(sheet,col,row,formula):
    """Keep current marks identical to the grid, with no stale fills at chart endpoints."""
    if sheet=='AH Compare' and row==2:
        return formula.replace('>=TODAY()-8',">='AH Recent'!$J$2")
    if row<5:return formula
    if sheet=='Chart Data':
        if col in ('H','I'):return None  # retired comparison against the static snapshot
        if col!='B':return formula
        # Three actual observations on one date, or no point.
        core=formula.replace(f'$F{row}<=$A{row}',f'$F{row}=$A{row}').replace(f'$G{row}<=$A{row}',f'$G{row}=$A{row}')
        core=core.replace(f',$A{row}-$F{row}<=10,$A{row}-$G{row}<=5',f',COUNT($C{row}:$E{row})=3')
        spot="INDEX('Market Data'!$AE$3:$AE$212,AH!$S$3)"
        return f'IF($A{row}=AH!$X$2,IF(AH!$S$12=1,{spot},NA()),{core})'
    if sheet=='AH Compare' and col in ('P','Y','AH'):
        d,a,fx,position={'P':('J','N','O','Q'),'Y':('S','W','X','Z'),'AH':('AB','AF','AG','AI')}[col]
        mark=f"INDEX('Market Data'!$AE$3:$AE$212,${position}$2)"
        core=formula.replace(f'${a}{row}<=${d}{row}',f'${a}{row}=${d}{row}').replace(f'${fx}{row}<=${d}{row}',f'${fx}{row}=${d}{row}')
        end={'P':'M','Y':'V','AH':'AE'}[col]
        start={'P':'K','Y':'T','AH':'AC'}[col]
        core=core.replace(f',${d}{row}-${a}{row}<=10,${d}{row}-${fx}{row}<=5',f',COUNT(${start}{row}:${end}{row})=3')
        return f'IF(${d}{row}=AH!$X$2,IFERROR(IF(ISNUMBER({mark}),{mark},NA()),NA()),{core})'
    if sheet=='AH Reference' and col=='BH':
        return f'IFERROR(IF(AND(ISNUMBER(BJ{row}),BJ{row}>0),1,0),0)'
    if sheet=='AH Reference' and col in ('BJ','BK'):
        # Exact session alignment avoids plotting a flat stale CSI or A close.
        if col=='BJ':
            return f'IFERROR(IF(ISNUMBER(BD{row}),INDEX($BC$5:$BC$2204,MATCH(BD{row},$BB$5:$BB$2204,0)),NA()),NA())'
        price=f"INDEX('Live History'!$E$5:$E$2204,MATCH(BD{row},'Live History'!$D$5:$D$2204,0))"
        factor=''
        for dt,ratio in [('BC','BD'),('BF','BG'),('BI','BJ')]:
            event=f"'AH Delta'!${dt}$3"
            factor+=f"*IF(AND({event}>BD{row},AH!$X$2>={event}),1/'AH Delta'!${ratio}$3,1)"
        return f'IFERROR(IF(ISNUMBER(BD{row}),IF(BD{row}=AH!$X$2,IF(AH!$S$12=1,AH!$S$18,NA()),{price}{factor}),NA()),NA())'
    return formula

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
        align_windows(dc,j)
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
    putc('A5','A5','Waiting for Bloomberg',
         f"""COUNT(H8:H{stop})&"/{size} spreads  ·  "&IF(AND(ISNUMBER('Market Data'!$E$2),'Market Data'!$E$2>0),COUNT(I8:I{stop})&" premiums","FX pending")""")
    putc('O5','O5','Waiting for Bloomberg history',
         """IF($S$3=0,"Select a valid code",IF($S$10=1,COUNT('Chart Data'!$B$5:$B$2204)&" matched closes  ·  "&IF($S$12=1,"incl. today","history only"),"Waiting for Bloomberg history"))""")
    for addr in ('H222','H235'):putc(addr,addr,'All pairs')
    putc('F6','J6','Today   ·   Long H / short A')
    putc('I6','H6','Premium changes · pp', '"Premium Δ (pp)     1D  "&TEXT(\'AH Recent\'!$J$2,"dd mmm")&"     7D  "&TEXT(\'AH Recent\'!$K$2,"dd mmm")&"     1M  "&TEXT(\'AH Recent\'!$L$2,"dd mmm")')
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
    # Query only the selected share classes. Blanks, zero, stale marks
    # and entitlement messages must never be presented as market values.
    for col,raw,session in [('Q','S88',f"'AH Delta'!$W$3:$W${last}"),('R','S89',f"'Market Data'!$BY$3:$BY${last}")]:
        assert raw not in ns
        put(sh,raw,v='',f=f"""IFERROR(IF(OR($S$3=0,INDEX({session},MAX(1,$S$3))<>$X$2),"",BDP(INDEX('Market Data'!${col}$3:${col}${last},$S$3),"CURRENT_MARKET_CAP_SHARE_CLASS")),"")""")
        putc(col+'7','N7',MISSING,f'IFERROR(IF(AND(ISNUMBER({raw}),{raw}>0),{raw},"—"),"—")',cap)
    put(sh,'S60',v='')
    putc('P68','P68','Awaiting Bloomberg',
         """IF(AND($S$81<>"",ISNUMBER('Market Data'!$E$2),'Market Data'!$E$2>0),'Market Data'!$E$2,"Awaiting Bloomberg")""")
    # Reuse dates for matched pairs and support manual pre-listing A overrides.
    put(sh,'S86',v='',f=f'IFERROR(IF($S$81="","",IF($S$83,INDEX(\'Market Data\'!$BX$3:$BX${last},$S$82),BDP($S$81,"LAST_UPDATE_DT"))),"")')
    put(sh,'S87',v='',f=ns['P76'].findtext(q('f')))
    for date,raw in [('P75','S86'),('P76','S87')]:
        putc(date,date,'',quote_date(raw))
    for ref,session,raw in [('P67','P75','S90'),('P70','P76','S91')]:
        initial=ns[ref].findtext(q('f'))
        assert raw not in ns
        put(sh,raw,v='',f=f'IF({session}=$X$2,{initial},"")')
        putc(ref,ref,'Awaiting Bloomberg',f'IFERROR(IF(AND(ISNUMBER({raw}),{raw}>0),{raw},"Awaiting Bloomberg"),"Awaiting Bloomberg")')
    putc('P72','P72','Awaiting prices','IF(AND(P75=$X$2,P76=$X$2,COUNT(P69,P70)=2,MIN(P69,P70)>0),P69/P70-1,"Awaiting prices")')
    putc('P73','P73','Awaiting prices','IF(P65="","Enter IPO price",IF(AND(P75=$X$2,COUNT(P69,P65)=2,MIN(P69,P65)>0),P69/P65-1,"Awaiting prices"))')
    xfs.set('count',str(len(xfs)))
    for k in ['X2','S18','S19','S20','S11','S17','O5','R27','R28','R29','R30']:
        if k in ns:invalidate(ns[k])
    for r in list(range(223,231))+list(range(236,264)):
        for c in 'IJKL':
            if c+str(r) in ns:invalidate(ns[c+str(r)])
    ns['S10'].find(q('f')).text=ns['S10'].findtext(q('f')).replace("MIN(TODAY()-8,$S$17)","'AH Recent'!$J$2")
    ns['S12'].find(q('f')).text=ns['S12'].findtext(q('f')).replace('COUNT($S$18:$S$20)=3','COUNT($S$18:$S$20)=3,$X$3>0,ISNUMBER(INDEX($I$8:$I$'+str(stop)+',$X$3))')
    sort(sh)
def live_preview(raw,live):
    """Only the dated, stored opening view may seed the sector bars."""
    from reflow_monitors import c
    doc=ET.fromstring(raw)
    cells=nodes(live)
    sub=b'LiveSubsectorChanges' in raw
    rows=list(range(37,45) if sub else range(6,15))
    if sub:rows=[i for i in rows if value(cells.get('G'+str(i)))]
    for kind,col in [('str','G'),('num','H')]:
        area='cat' if kind=='str' else 'val'
        ref=next(doc.iter(c(area))).find(c(kind+'Ref'))
        assert ref is not None
        for cache in list(ref.findall(c(kind+'Cache'))):ref.remove(cache)
        if value(cells['B4'])!='Stored':continue
        cache=ET.SubElement(ref,c(kind+'Cache'))
        if kind=='num':ET.SubElement(cache,c('formatCode')).text='0.00%'
        ET.SubElement(cache,c('ptCount'),val=str(len(rows)))
        for idx,i in enumerate(rows):
            cell=cells.get(col+str(i));v=value(cell)
            if not v or (kind=='num' and cell.get('t','n')!='n'):continue
            point=ET.SubElement(cache,c('pt'),idx=str(idx))
            ET.SubElement(point,c('v')).text=v
    return ET.tostring(doc)

def update(source,dest,root):
    root=Path(root)
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as out:
        wb,_,sm=maps({p:z.read(p)for p in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
        sh,md,styles=[ET.fromstring(z.read(p))for p in (sm['AH'],sm['Market Data'],'xl/styles.xml')]
        delta=ET.fromstring(z.read(sm['AH Delta']))
        from desk_performance import rewrite
        live=ET.fromstring(z.read(sm['IPO Live']))
        size=quotes(md,delta)
        daily_tape(md,live,root)
        # The dependency audit assumes no iterative calculation.
        calc=wb.find(q('calcPr'))
        calc.set('iterate','0');calc.set('calcMode','auto');calc.set('fullCalcOnLoad','1')
        for attr in ('iterateCount','iterateDelta'):calc.attrib.pop(attr,None)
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
        edits[sm['IPO Live']]=live
        edits['xl/workbook.xml']=wb
        for p in z.namelist():
            if p in edits:out.writestr(p,ET.tostring(edits[p]))
            elif p == sm['AH Recent']:
                raw=z.read(p)
                raw,n=re.subn(rb"OR\(AH!\$E\$4&lt;&gt;\"Bloomberg\",IFERROR\('AH Delta'!\$W\$\d+='AH Delta'!\$N\$\d+,FALSE\)\)",b'AH!$E$4&lt;&gt;"Bloomberg"',raw)
                assert n==2*size,n
                recent=ET.fromstring(raw)
                calendar_block(recent)
                out.writestr(p,ET.tostring(recent))
            elif p in (sm['Chart Data'],sm['AH Compare'],sm['AH Reference'],sm['Database']):
                raw=uncache(z.read(p),p==sm['Database'])
                if p==sm['AH Compare']:
                    # Reject stale histories even when the offline file is old.
                    raw,count=re.subn(rb"MIN\(TODAY\(\)-8,INDEX\('AH Delta'!\$N\$3:\$N\$\d+,\$[A-Z]+\$2\)\)",b'TODAY()-8',raw)
                    assert count==4,count
                if p!=sm['Database']:
                    key=next(k for k in ['AH Reference','Chart Data','AH Compare'] if sm[k]==p)
                    raw=rewrite(raw,lambda c,r,f:chart_precision(key,c,r,f))
                out.writestr(p,raw)
            elif p.startswith('xl/charts/') and p.endswith('.xml') and b"'IPO Live'!" in z.read(p):
                out.writestr(p,live_preview(z.read(p),live))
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
