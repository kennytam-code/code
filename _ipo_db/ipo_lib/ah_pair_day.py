"""Add the equal-notional daily H minus A return to the sortable A/H monitor."""
from copy import deepcopy
import json,re,shutil,sys,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from patch_peer_workbook import maps,q
from reflow_monitors import ec,nodes,put,place,sort,value,xd
from market_universe import histories
from ah_universe_full import broader
from ah_basis import review_for,share_multiplier

def previous(series,day,review,leg):
    # Each exchange has its own prior session. A repeated date is not a new close.
    for item in reversed(series):
        d,px=item[:2]
        if d<day and px and px>0:
            return px*share_multiplier(review,d,leg)/share_multiplier(review,day,leg)
    return None

def extend_market(md,root):
    pairs={r['code']:r for r in histories(root)['pairs']+broader(root)}
    ns=nodes(md);last=len(pairs)+2
    latest=max(int(a[1:])for a in ns if re.fullmatch('A[0-9]+',a))
    live={value(ns.get('A'+str(i))) for i in range(8,latest+1)}
    assert not any(k in ns for k in ('BX3','BY3','BZ3','CA3','CB3'))
    for a,label in zip(('BX','BY','BZ','CA','CB'),('A prev stored','H prev stored','A prev','H prev','H minus A · 1D')):
        put(md,a+'2',v=label)
    saved={}
    for j in range(3,last+1):
        code=value(ns['P'+str(j)]);r=pairs[code]
        arecs=r.get('a_history') or json.loads((root/'data/ah_study_cache'/('a_'+code+'.json')).read_text())
        rv=review_for(code,root)
        a0=previous(arecs,r['latest_a_date'],rv,'a')
        h0=previous(r['h_history'],r['latest_h_date'],rv,'h')
        a1,h1=r['latest_a_cny'],r['latest_h_hkd']
        if r['latest_a_date']!=r['latest_h_date']:a0=h0=None
        put(md,'BX'+str(j),v=a0);put(md,'BY'+str(j),v=h0)
        # IPO Live may already own the H request. Do not query it twice.
        prior=f'BDP(Q{j},"PX_CLOSE_1D")'
        if value(ns['Q'+str(j)]) in live:
            prior=f'IF(\'IPO Live\'!$B$4="Bloomberg",INDEX($B$8:$B${latest},MATCH(Q{j},$A$8:$A${latest},0)),{prior})'
        for col,base,req,px in [('BZ','BX',f'BDP(R{j},"PX_CLOSE_1D")',a0),('CA','BY',prior,h0)]:
            formula=f'IF(AH!$E$4="Bloomberg",IFERROR({req},""),IF(AH!$E$4="Stored",{base}{j},""))'
            put(md,col+str(j),f=formula,v=px if px else '')
        v=(h1/h0-1)-(a1/a0-1) if a0 and h0 and a1 and h1 else '—'
        formula=(f'IFERROR(IF(AND(COUNT(AC{j}:AD{j},BZ{j}:CA{j})=4,MIN(AC{j}:AD{j},BZ{j}:CA{j})>0),'
                 f'(AD{j}/CA{j}-1)-(AC{j}/BZ{j}-1),"—"),"—")')
        put(md,'CB'+str(j),f=formula,v=v);saved[code]=v
    md.find(q('dimension')).set('ref',f'A1:CB{latest}')
    sort(md)
    return saved

def extend_sheet(sh,styles,saved):
    ns=nodes(sh);stop=len(saved)+7;last=len(saved)+2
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
    for el in sh.iter(q('conditionalFormatting')):
        if el.get('sqref')=='O7:Q7':
            el.set('sqref','P7:R7')
            for f in el.iter(q('formula')):f.text=f.text.replace('O7','P7')
        elif el.get('sqref')==f'J8:L{stop}':el.set('sqref',f'J8:M{stop}')
    for col in sh.iter(q('col')):
        if col.get('min') in ('13','14','15','16','17','18'):
            col.set('width','16' if col.get('min')=='13' else '17')
    put(sh,'M6',v='Long H / short A',style=ns['J6'].get('s'))
    put(sh,'M7',v='1D return',style=ns['L7'].get('s'))
    formats=styles.find(q('numFmts'));num=str(max(int(f.get('numFmtId'))for f in formats)+1)
    ET.SubElement(formats,q('numFmt'),numFmtId=num,formatCode='+0.00%;-0.00%;0.00%')
    formats.set('count',str(len(formats)))
    xfs=styles.find(q('cellXfs'));translated={}
    for i in range(8,stop+1):
        ref=ns['I'+str(i)].get('s')
        if ref not in translated:
            xf=deepcopy(xfs[int(ref)]);xf.set('numFmtId',num);xf.set('applyNumberFormat','1')
            translated[ref]=str(len(xfs));xfs.append(xf)
        f=f'IFERROR(INDEX(\'Market Data\'!$CB$3:$CB${last},MATCH(TEXT(VALUE($C{i}),"0000"),\'Market Data\'!$P$3:$P${last},0)),"—")'
        put(sh,'M'+str(i),v=saved[value(ns['C'+str(i)])],f=f,style=translated[ref])
    xfs.set('count',str(len(xfs)))
    sort(sh)

def update(source,dest,root):
    root=Path(root)
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as out:
        wb,_,sm=maps({p:z.read(p)for p in ['xl/workbook.xml','xl/_rels/workbook.xml.rels']})
        sh,md,styles=[ET.fromstring(z.read(p))for p in (sm['AH'],sm['Market Data'],'xl/styles.xml')]
        saved=extend_market(md,root);extend_sheet(sh,styles,saved)
        edits={sm['AH']:sh,sm['Market Data']:md,'xl/styles.xml':styles}
        drawing='xl/drawings/monitor_drawing2.xml'
        anchors=ET.fromstring(z.read(drawing));assert len(anchors)==3
        for loc in anchors.iter(xd('from')):
            col=loc.find(xd('col'));assert col.text=='12';col.text='13'
        edits[drawing]=anchors
        for entry in z.namelist():
            if not entry.startswith('xl/tables/') or not entry.endswith('.xml'):continue
            table=ET.fromstring(z.read(entry))
            if table.get('name')!='AHLivePairs':continue
            ref=f'A7:M{len(saved)+7}';table.set('ref',ref);table.find(q('autoFilter')).set('ref',ref)
            columns=table.find(q('tableColumns'));assert len(columns)==12
            ET.SubElement(columns,q('tableColumn'),id='13',name='1D return')
            columns.set('count','13');edits[entry]=table
        assert len(edits)==5
        for p in z.namelist():
            if p in edits:out.writestr(p,ET.tostring(edits[p]))
            else:
                with z.open(p)as src,out.open(p,'w')as dst:shutil.copyfileobj(src,dst)
    print('Added H minus A daily returns',len(saved),'pairs')
if __name__=='__main__':update(sys.argv[1],sys.argv[2],Path.cwd())
