"""Streaming pass on the complete staged desk workbook. Preserve native chart caches and spill areas."""
from pathlib import Path
import re,zipfile,shutil,json,sys
import xml.etree.ElementTree as E
from xml.sax.saxutils import escape,unescape
from reflow_monitors import nodes,put,value,sort,ec,serial
from patch_peer_workbook import maps,q

def rewrite(raw,fn):
    def change(m):
        col=m[2].decode();row=int(m[3]);text=unescape(m[5].decode())
        new=fn(col,row,text)
        if new is None:return b''
        if new==text:return m[0]
        assert len(new)<8192 and new.count('(')==new.count(')'),(col,row,new[:140])
        return m[1]+m[4]+escape(new).encode()+m[6]
    return re.sub(rb'(<ns0:c r="([A-Z]+)(\d+)"[^>]*>)(<ns0:f>)(.*?)((?:</ns0:f>).*?</ns0:c>)',change,raw)

def gate(col,row,f):
    if 'BDS(' in f and '$B$2="On"' not in f:return 'IF($B$2="On",'+f+',"")'
    return f
ACTIONS='JKRLMSOPT'
def deltas(raw,last,positions):
    d=E.fromstring(raw);ns=nodes(d)
    # Resolve each corporate action once per selection, not 2,200 times per series.
    for group,key in enumerate(['S$3','T$28','T$29','T$30']):
        idx='AH!$'+key
        for j,c in enumerate(ACTIONS):
            v=value(ns[c+str(positions[group]+2)])
            put(d,ec(54+j)+str(group+3),v=float(v or 0),f=f'IF({idx}>0,IFERROR(INDEX(${c}$3:${c}${last},{idx}),0),0)')
    d.find(q('dimension')).set('ref',f'A1:BJ{last}')
    for cell in ns.values():
        f=cell.find(q('f'))
        if f is None or f.get('t')!='array':continue
        # LOOKUP accepts a vector without a CSE editing range. Skip saved baselines.
        assert f.get('ref')==cell.get('r')
        row=re.search(r'\d+',cell.get('r'))[0]
        src=re.search(r"ISNUMBER\(('AH Recent'!\$[ADG]\$\d+:\$[ADG]\$\d+)\)",f.text)[1]
        base=src.split(':')[0]
        old=f.text
        assert old.endswith(',1),0),0)') and 'MATCH(2,' in old
        f.text=old.replace('MATCH(2,','LOOKUP(2,').replace(',1),0),0)',f',ROW({src})-ROW({base})+1),0),0)')
        f.text=f.text.replace(f'ISNUMBER(W{row})',f'ISNUMBER(W{row}),W{row}<>N{row}')
        f.attrib.clear();cell.set('t','n');cell.find(q('v')).text='0'
    sort(d)
    return E.tostring(d)

def action(m,group):return "'AH Delta'!$"+ec(54+ACTIONS.index(m[1]))+'$'+str(group+3)
def compact(f,group):
    return re.sub(r"IFERROR\(INDEX\('AH Delta'!\$([JKRLMSOPT])\$3:\$[A-Z]+\$\d+,(?:AH!\$S\$3|\$[A-Z]+\$2)\),0\)",lambda m:action(m,group),f)

def chart_data(col,r,f):
    if r<5:return f
    if col=='B':return compact(f,0)
    if col in ('F','G'):
        check=f'AND(AH!$S$10=1,AH!$S$12=1,$A{r}=TODAY())'
        f=f.replace(f'IF({check},TODAY(),NA())',f'$A{r}')
    return f.replace('TODAY()','AH!$X$2')

def comparison(col,r,f):
    if col=='AK' and r<=5:return f.replace("'AH Compare Live'!","'Live History'!")
    if r<5:return f
    # Series 1 uses the main chart's dates and adjusted premium via defined names.
    if col in list('ABCDEFG'):return None
    if col in ['P','Y','AH']:return compact(f,{'P':1,'Y':2,'AH':3}[col])
    return f.replace('TODAY()','AH!$X$2')

def live_compare(col,r,f):
    return None if col in ('A','D','G') and r==5 else f

def reference(col,r,f):
    if col=='BK' and r>=5:
        f=f.replace('TODAY()','AH!$X$2')
        f=re.sub(r"INDEX\('AH Delta'!\$([JKRLMSOPT])\$3:\$[A-Z]+\$\d+,AH!\$S\$3\)",lambda m:action(m,0),f)
    return f

def peer(raw,root):
    data=json.loads((root/'data/peer_pairs.json').read_text())
    asof=data['asof'];end=1+sum(len(s['history'])for s in data['stocks']);stop=len(data['stocks'])+2
    def line(c,r,f):
        if c=='R' and r==5:return re.sub(r'DATE\(\d+,\d+,\d+\)',"DATE("+','.join(str(int(a))for a in asof.split('-'))+")",f)
        if c=='Z' and r in [9,10]:return f.replace('PX_YEST_CLOSE','PX_CLOSE_1D')
        if r<5 or c not in ['A','E','F']:return f
        if c=='A':
            return f'IFERROR(IF(AND({r-4}<=$J$2,$H$6>0,$I$2<=$K$2),IF($U$4="Stored",IF(AND($H$2>0,$H$5>0,$AA$2+$H$6+{r-5}-1<=$AB$2),INDEX(\'Peer Data\'!$A$1:$A${end},$AA$2+$H$6+{r-5}-1),""),INDEX(\'Peer Live\'!$A$5:$A$3004,$H$6+{r-5})),""),"")'
        if c=='E':
            saved=f"INDEX('Peer Data'!$B$1:$B${end},$AA$2+$H$6+{r-5}-1)"
            live=f"INDEX('Peer Live'!$B$5:$B$3004,$H$6+{r-5})"
        else:
            dates=f"'Peer Data'!$A$1:$A${end}"
            span=f'INDEX({dates},$AC$2):INDEX({dates},$AD$2)'
            saved=f"INDEX('Peer Data'!$B$1:$B${end},$AC$2-1+MATCH(A{r},{span},0))"
            live=f"INDEX('Peer Live'!$E$5:$E$3004,MATCH(A{r},'Peer Live'!$D$5:$D$3004,0))"
        return f'IFERROR(IF(ISNUMBER(A{r}),IF($U$4="Stored",{saved},{live}),NA()),NA())'
    d=E.fromstring(rewrite(raw,line));ns=nodes(d)
    for idx,start,finish in [(2,'AA','AB'),(5,'AC','AD')]:
        i=int(value(ns[f'H{idx}']))
        offset=2+sum(len(s['history'])for s in data['stocks'][:i-1]);limit=offset+len(data['stocks'][i-1]['history'])-1
        put(d,start+'2',v=offset,f=f'IF($H${idx}>0,INDEX(\'Peer Data\'!$K$3:$K${stop},$H${idx}),1)')
        put(d,finish+'2',v=limit,f=f'IF($H${idx}>0,${start}$2+INDEX(\'Peer Data\'!$L$3:$L${stop},$H${idx})-1,1)')
    d.find(q('dimension')).set('ref','A1:AD3004');sort(d)
    return E.tostring(d)

def update(source,dest,root):
    root=Path(root)
    from ah_presentation import style_ah
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as out:
        wb,_,sm=maps({n:z.read(n) for n in ('xl/workbook.xml','xl/_rels/workbook.xml.rels')})
        names={n.get('name'):n for n in wb.iter(q('definedName'))}
        for key,src in [('AHCompare1Dates','AHChartDates'),('AHCompare1Premium','AHChartPremium')]:names[key].text=names[src].text
        sheet=E.fromstring(z.read(sm['AH']));ac=nodes(sheet)
        styles=E.fromstring(z.read('xl/styles.xml'))
        positions=[int(value(ac[k]))for k in ['S3','T28','T29','T30']]
        last=len([k for k in ac if re.fullmatch(r'C\d+',k)and re.fullmatch(r'\d{4}',str(value(ac[k]))) and int(k[1:])>=8])+2
        assert last>200
        style_ah(sheet,styles,root,last)
        put(sheet,'X2',v=serial(json.loads((root/'data/live_snapshot.json').read_text())['asof']),f='TODAY()')
        sheet.find(q('dimension')).set('ref','A1:X'+str(max(int(r.get('r'))for r in sheet.iter(q('row')))))
        sort(sheet)
        edits={'xl/workbook.xml':E.tostring(wb),'xl/styles.xml':E.tostring(styles),sm['AH']:E.tostring(sheet)}
        fns={sm['AH Compare']:comparison,sm['AH Compare Live']:live_compare,sm['Chart Data']:chart_data,sm['AH Reference']:reference,sm['BBG Verify']:gate}
        for p in z.namelist():
            if p in edits:out.writestr(p,edits[p])
            elif p in fns:out.writestr(p,rewrite(z.read(p),fns[p]))
            elif p.startswith("xl/tables/") and p.endswith(".xml"):
                table=E.fromstring(z.read(p))
                if table.get('name')=='AHLivePairs':
                    labels=nodes(sheet)
                    for i,field in enumerate(table.find(q("tableColumns")),1):field.set("name",value(labels[ec(i)+'7']))
                    out.writestr(p,E.tostring(table))
                else:out.writestr(p,z.read(p))
            elif p in ('xl/charts/chartAHMarketReturns.xml','xl/charts/monitor_chart4.xml'):
                out.writestr(p,z.read(p).replace(b'formatCode="d mmm yy"',b'formatCode="d/m/yy"'))
            elif p==sm['AH Delta']:out.writestr(p,deltas(z.read(p),last,positions))
            elif p==sm['Peer Chart']:out.writestr(p,peer(z.read(p),root))
            elif p==sm['Peer Trades']:
                d=E.fromstring(z.read(p));dt=json.loads((root/'data/peer_pairs.json').read_text())['asof'];cells=nodes(d)
                for a,yr in [('F4',-1),('H4',0)]:
                    day=str(int(dt[:4])+yr)+dt[4:]
                    try:num=serial(day)
                    except ValueError:num=serial(day[:-2]+'28')
                    put(d,a,v=num,style=cells[a].get('s'))
                sort(d);out.writestr(p,E.tostring(d))
            else:
                with z.open(p)as src,out.open(p,'w')as dst:shutil.copyfileobj(src,dst)
    print('Applied native calculation and A/H display pass')
if __name__=='__main__':update(sys.argv[1],sys.argv[2],Path.cwd())
