"""Final A/H view. Keep protected Bloomberg reply areas separate from all controls."""
import re,zipfile,shutil
from pathlib import Path
from copy import deepcopy
from xml.etree import ElementTree as E
from xml.sax.saxutils import escape
from patch_peer_workbook import maps,q
from reflow_monitors import nodes,put,value,sort,serial,c
from market_universe import histories
from ah_universe_full import broader

def scalar(raw,addr,fn):
    pat=rb'(<ns0:c r="'+addr.encode()+rb'"[^>]*><ns0:f[^>]*>)(.*?)(</ns0:f>)'
    def change(m):
        return m[1]+(fn(m[2]) if callable(fn) else escape(fn).encode())+m[3]
    raw,n=re.subn(pat,change,raw,count=1)
    assert n==1,addr
    return raw

def lookup(key,last):
    # Text input preserves leading zeros. An explicitly six-digit code
    # takes the mainland branch, including 002600, 002202 and 000338.
    hk=f'MATCH(TEXT(VALUE({key}),"0000"),\'Market Data\'!$P$3:$P${last},0)'
    cn=f'MATCH(TEXT(VALUE({key}),"000000")&" CH Equity",\'Market Data\'!$R$3:$R${last},0)'
    return f'IFERROR(IF(OR({key}="",LEN({key})>6,VALUE({key})<=0,INT(VALUE({key}))<>VALUE({key})),0,IF(LEN({key})=6,{cn},IFERROR({hk},{cn}))),0)'

def display(sheet,styles,md):
    ac=nodes(sheet);xfs=styles.find(q('cellXfs'));merges=sheet.find(q('mergeCells'))
    def sty(addr):return ac[addr].get('s')
    def newstyle(addr,text=False,align='left',wrap=False):
        xf=deepcopy(xfs[int(sty(addr))])
        if text:xf.set('numFmtId','49');xf.set('applyNumberFormat','1')
        al=xf.find(q('alignment'))
        if al is None:al=E.SubElement(xf,q('alignment'))
        al.set('horizontal',align);al.set('vertical','center');al.set('wrapText','1' if wrap else '0')
        xf.set('applyAlignment','1')
        xfs.append(xf);xfs.set('count',str(len(xfs)));return str(len(xfs)-1)
    def add(addr,v,f=None,src=None,style=None):
        return put(sheet,addr,v=v,f=f,style=style or sty(src or addr))
    def merge(area):E.SubElement(merges,q('mergeCell'),{'ref':area})
    for m in list(merges):
        if m.get('ref') in ['A5:H5','M24:R25','M55:R56']:merges.remove(m)
    for area in ['A5:C5','D5:E5','F5:H5','I5:L5','I4:L4']:merge(area)
    for r in [27,28,29,30]:merge(f'O{r}:P{r}')
    for addr in ['M24','M55']:add(addr,'',src='A4')
    last=max(int(a[1:]) for a in md if re.fullmatch(r'P\d+',a) and value(md[a]))
    bycode={value(md['P'+str(r)]):r for r in range(3,last+1)}
    nr=last-2
    code_style=newstyle('B4',True,'center')
    link=newstyle('O5',False,'center')
    head=newstyle('A222',False,'left')
    price=newstyle('I8',False,'right')
    group=next(a for a,n in ac.items() if a.startswith('A') and value(n)=='Sector averages')
    day=value(ac['A5']).split()[-1]
    add('A4','Chart by H or A code',src='A4')
    add('D4','Prices',src='D4');add('G4','Charts',src='G4')
    add('A5',f'{nr} pairs   ·   {day}',f'IF($E$4="Stored","{nr} pairs   ·   {day}","{nr} pairs   ·   Bloomberg")',src='A5')
    for addr,target,label in [('D5',group,'Sector averages'),('F5','M58','Live price check'),('I5','M8','View charts  →'),('M5','A7','←  All pairs')]:
        add(addr,label,f'HYPERLINK("#\'AH\'!{target}","{label}")',style=link)
    add('O5',value(ac['M24']).replace('Stored through','Stored to').replace('-',' '),'''IF($S$3=0,"Select a valid code",IF($H$4="Stored","Stored to "&TEXT($S$17,"dd mmm yyyy"),IF($S$10=1,"Bloomberg to "&TEXT(IF($S$21=1,TODAY(),MAX('Live History'!$A$5:$A$2204)),"dd mmm yyyy"),"Waiting for Bloomberg history")))''',src='A5')
    for dv in sheet.iter(q('dataValidation')):
        if dv.get('sqref') in ['B4','N28','N29','N30']:
            dv.set('promptTitle','H or A code');dv.set('showInputMessage','1')
            dv.set('prompt','Choose an H code or type the full six-digit A code.')
    for cell in ['B4','N28','N29','N30']:ac[cell].set('s',code_style)
    def get(col,index):return f"INDEX('Market Data'!${col}$3:${col}${last},{index})"
    def txt(col,k):return value(md[col+str(k)])
    for j,(addr,idx) in enumerate([('B4','S3'),('N28','T28'),('N29','T29'),('N30','T30')]):
        code=value(ac[addr]);k=bycode[code];key='T3' if not j else 'T'+str(j+30)
        add(key,code,f'IFERROR(LEFT(TRIM({addr}),FIND(" ",SUBSTITUTE(TRIM({addr}),"."," ")&" ")-1),"")',src='S3')
        add(idx,k-2,lookup(key,last),src='S3')
        name=txt('S',k)
        if not j:
            add('M4',name+'   ·   '+code+' HK   /   '+txt('R',k)[:6]+' CH',
                f'IF(S3=0,"Choose a pair",{get("S",idx)}&"   ·   "&{get("P",idx)}&" HK   /   "&LEFT({get("R",idx)},6)&" CH")',src='M4')
            add('I4',name+'   ·   '+code+' HK',f'IF(S3=0,"Check code",{get("S",idx)}&"   ·   "&{get("P",idx)}&" HK")',src='M4')
        else:
            r=27+j
            add('M'+str(r),'Pair '+str(j+1),src='M28')
            add('O'+str(r),name,f'IF({idx}=0,IF({addr}="","","Check code"),{get("S",idx)})',src='A8')
            for dest,col in [('Q','P'),('R','AE')]:
                v=txt(col,k)
                if col=='AE' and v:v=float(v)
                add(dest+str(r),v,f'IF({idx}=0,"",{get(col,idx)})',style=price if dest=='R' else sty('C8'))
    for col,title in [('M','Compare'),('N','H or A code'),('O','Company'),('P',''),('Q','H code'),('R','Premium')]:
        add(col+'26',title,style=head)
    first=bycode[value(ac['B4'])]
    add('M27','Chart stock',src='M28')
    add('N27',value(ac['B4']),'IF(B4="","",B4)',style=newstyle('M28',False,'center'))
    for col,src in [('O','S'),('Q','P'),('R','AE')]:
        v=txt(src,first)
        add(col+'27',float(v) if col=='R' else v,f'IF(S3=0,"",{get(src,"S3")})',style=price if col=='R' else sty('C8' if col=='Q' else 'A8'))
    # Bound row shading to the whole security, including all added pairs.
    band={}
    for col in 'ABCDEFGHIJKL':
        for odd in (0,1):
            xf=deepcopy(xfs[int(sty(col+'8'))])
            xf.set('fillId',xfs[int(sty('C9' if odd else 'C8'))].get('fillId'))
            xf.set('applyFill','1')
            if col in 'BCFG':
                al=xf.find(q('alignment'))
                if al is None:al=E.SubElement(xf,q('alignment'))
                al.set('horizontal','center' if col in 'BC' else 'right')
                xf.set('applyAlignment','1')
            xfs.append(xf);band[(col,odd)]=str(len(xfs)-1)
    xfs.set('count',str(len(xfs)))
    for i in range(8,last+6):
        for col in 'ABCDEFGHIJKL':ac[col+str(i)].set('s',band[(col,i%2)])
    rule=deepcopy(next(x for x in sheet.iter(q('conditionalFormatting')) if x.get('sqref')=='P72'))
    rule.set('sqref','R27:R30')
    for i,x in enumerate(rule):
        x.set('priority',str(510+i));fx=x.find(q('formula'));fx.text=fx.text.replace('P72','R27')
    sheet.append(rule)
    # Do not cover the status or comparison headings with a chart.

    # Blank or invalid input must not invoke INDEX(...,0) and spill a column.
    for addr in ['S4','S5','S6','S7','S8','S9','S16','S17','S18','S19','S20','S22','S23','S24','S25','S26','S27']:
        f=ac[addr].find(q('f'))
        if f is not None:f.text='IF($S$3=0,"",'+f.text+')'
    ac['S12'].find(q('f')).text=f'IFERROR(IF(AND($H$4="Bloomberg",$E$4="Bloomberg",$S$3>0,COUNT($S$18:$S$20)=3,MIN($S$18:$S$20)>0,INDEX(\'AH Delta\'!$W$3:$W${last},$S$3)=TODAY()),1,0),0)'
    # Offer cap is indicative and must never be substituted for final price.
    ref=ac['S80'].find(q('f'));ref.text=ref.text.split(',IFERROR(INDEX(Pipeline!')[0]+',"")'
    assert 'Pipeline!' not in ref.text and ref.text.count('(')==ref.text.count(')')
    add('M68','HKD per CNY',src='M68')
    add('M65','H IPO price · HKD',src='M65')
    add('M73','A premium vs H IPO',src='M73')
    add('Q59','IPO price override · HKD',style=newstyle('M59',False,'left',True))
    add('P65',float(value(ac['P65'])) if value(ac['P65']) else '',
        'IFERROR(IF($Q$60<>"",IF(AND(COUNT($Q$60),$Q$60>0),$Q$60,""),IF(AND(COUNT($S$80),$S$80>0),$S$80,"")),"")',src='P65')
    for a in ['P69','P72','P73']:
        f=ac[a].find(q('f'));f.text=f.text.replace('ISNUMBER(','COUNT(')
    ac['P73'].find(q('f')).text='IF(P65="","Enter IPO price",'+ac['P73'].findtext(q('f'))+')'
    for r in sheet.find(q('sheetData')):
        num=int(r.get('r'))
        if num in (4,5,27,58,59,60,62) or num>=int(group[1:]):
            r.set('ht',str(28 if num==59 else 24 if num in [4,5,27,58,60,62] else 21));r.set('customHeight','1')
    for n in sheet.iter(q('selection')):
        if n.get('pane')=='bottomRight':n.set('activeCell','D8');n.set('sqref','D8')
    merges.set('count',str(len(merges)));sort(sheet)
    return last

def benchmark(raw):
    # Base A and CSI on the first *jointly* priced observation, even when
    # the mainland share was admitted months after the H listing.
    raw=scalar(raw,'AZ6','IFERROR(MATCH(1,$BI$5:$BI$2204,0),0)')
    for addr in ['AZ1','AZ2']:
        raw=scalar(raw,addr,lambda f:b'IF(AH!$S$3=0,0,'+f+b')')
    def align(m):
        n=m[2].decode();col=m[1].decode()
        if col=='BI':f=f'IFERROR(--AND(COUNT(BJ{n}:BK{n})=2,MIN(BJ{n}:BK{n})>0),0)'
        else:
            v='BJ' if col=='BF' else 'BK'
            f=f'IFERROR(IF(AND($AZ$6>0,ROW()-4>=$AZ$6,COUNT({v}{n}),{v}{n}>0),{v}{n}/INDEX(${v}$5:${v}$2204,$AZ$6)-1,NA()),NA())'
        return m[0].split(b'<ns0:f>')[0]+b'<ns0:f>'+escape(f).encode()+b'</ns0:f>'
    raw,n=re.subn(rb'<ns0:c r="(BI|BF|BG)(\d+)"[^>]*><ns0:f>.*?</ns0:f>',align,raw)
    assert n==6600,n
    return raw

def compare(raw,last):
    for i,(key,length,summary) in enumerate([('H','I','AK'),('Q','R','AL'),('Z','AA','AM'),('AI','AJ','AN')]):
        pos=f'${key}$2'
        if i:raw=scalar(raw,key+'2',f'AH!$T${27+i}')
        for y in ['3','4']:
            raw=scalar(raw,key+y,lambda f:f'IF({pos}=0,0,'.encode()+f+b')')
        # Append an intraday point only when the H quote itself is dated today.
        # Switching just H4 cannot re-date a saved snapshot to the current day.
        quote=f"INDEX('Market Data'!$AE$3:$AE${last},{pos})"
        dt=f"INDEX('AH Delta'!$W$3:$W${last},{pos})"
        extra=f'IFERROR(--AND(AH!$E$4="Bloomberg",${summary}$4<TODAY(),{dt}=TODAY(),COUNT({quote})=1),0)'
        raw=scalar(raw,length+'3',f'MAX(1,MIN(2200,IF(AH!$H$4="Stored",${key}$3,IF(${length}$2=1,${summary}$2+{extra},0))))')
    return raw

def chart(raw,ac,roster):
    doc=E.fromstring(raw)
    for i,ser in enumerate(doc.iter(c('ser'))):
        code=value(ac[['B4','N28','N29','N30'][i]])
        r=roster[code];dates=r['h_history']
        title=ser.find(c('tx'));title.clear();sr=E.SubElement(title,c('strRef'))
        E.SubElement(sr,c('f')).text=['AH!$I$4','AH!$O$28','AH!$O$29','AH!$O$30'][i]
        cache=E.SubElement(sr,c('strCache'));E.SubElement(cache,c('ptCount'),{'val':'1'})
        E.SubElement(E.SubElement(cache,c('pt'),{'idx':'0'}),c('v')).text=value(ac['I4']) if not i else r['name']
        x=ser.find(c('xVal')).find(c('numRef'))
        if x.find(c('numCache')) is not None:x.remove(x.find(c('numCache')))
        cache=E.SubElement(x,c('numCache'));E.SubElement(cache,c('formatCode')).text='dd-mmm-yy'
        E.SubElement(cache,c('ptCount'),{'val':str(len(dates))})
        for j,(dt,px) in enumerate(dates):
            E.SubElement(E.SubElement(cache,c('pt'),{'idx':str(j)}),c('v')).text=str(serial(dt))
    return E.tostring(doc)

def update(source,dest,root):
    roster={r['code']:r for r in histories(root)['pairs']+broader(root)}
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as out:
        sm=maps({p:z.read(p) for p in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})[2]
        sheet=E.fromstring(z.read(sm['AH']));styles=E.fromstring(z.read('xl/styles.xml'))
        md=nodes(E.fromstring(z.read(sm['Market Data'])))
        last=display(sheet,styles,md)
        edits={sm['AH']:E.tostring(sheet),'xl/styles.xml':E.tostring(styles)}
        from reflow_monitors import drawing_path
        rel=sm['AH'].replace('/worksheets/','/worksheets/_rels/')+'.rels'
        dp=drawing_path({rel:z.read(rel)},sm['AH'])
        dr=E.fromstring(z.read(dp))
        for anchor in dr:
            target=anchor.find('{*}to/{*}row')
            if target is not None and target.text=='26':target.text='25'
        edits[dp]=E.tostring(dr)
        for p in z.namelist():
            if p in edits:out.writestr(p,edits[p])
            elif p==sm['AH Reference']:out.writestr(p,benchmark(z.read(p)))
            elif p==sm['AH Compare']:out.writestr(p,compare(z.read(p),last))
            elif p.startswith('xl/charts/') and p.endswith('.xml') and b'!AHCompare1Dates' in z.read(p):
                out.writestr(p,chart(z.read(p),nodes(sheet),roster))
            elif p in ['xl/charts/monitor_chart3.xml','xl/charts/chartAHMarketReturns.xml']:
                doc=E.fromstring(z.read(p))
                for axis in doc.iter(c('valAx')):
                    if axis.find(c('axPos')).get('val') in ('b','t') and axis.find(c('majorUnit')) is not None:
                        axis.remove(axis.find(c('majorUnit')))
                out.writestr(p,E.tostring(doc))
            else:
                with z.open(p) as src,out.open(p,'w') as dst:shutil.copyfileobj(src,dst)
    print('Checked chart selectors, benchmark dates and quote sources for',last-2,'pairs.')
