"""Last native pass. Keep the market roster separate from the IPO book."""
import json,re,gc,xml.etree.ElementTree as E
from copy import deepcopy
from openpyxl.formula.translate import Translator
from patch_peer_workbook import q
from reflow_monitors import nodes,put,value,serial,sort,ec,ci
from ah_universe_full import broader,marks,trend,histories
from ah_database_links import typed

def num(c,i,v):
    if v is None:return b''
    return f'<ns0:c r="{c}{i}"><ns0:v>{v}</ns0:v></ns0:c>'.encode()

def row_xml(i,cols,vals):
    return f'<ns0:row r="{i}">'.encode()+b''.join(num(c,i,v) for c,v in zip(cols,vals))+b'</ns0:row>'

def append(raw,rows,end):
    assert b'</ns0:sheetData>' in raw
    raw=raw.replace(b'</ns0:sheetData>',bytes(rows)+b'</ns0:sheetData>',1)
    return re.sub(rb'(<ns0:dimension ref="A1:[A-Z]+)\d+',lambda m:m[1]+str(end).encode(),raw,1)

def finish_display(parts,sheets):
    """Test a single cell or scalar lookup for a numeric mark before colouring it.
    A copied conditional format must start on the first row of its own range.
    """
    for name in ['AH','IPO Live']:
        sheet=E.fromstring(parts[sheets[name]])
        for rule in sheet.iter(q('conditionalFormatting')):
            origin=rule.get('sqref').split(':',1)[0]
            for f in rule.iter(q('formula')):
                if name=='AH' and origin.startswith('I'):
                    f.text=re.sub(r'(?<![A-Z])I8(?![0-9])',origin,f.text)
                f.text=f.text.replace('ISNUMBER(','COUNT(')
        if name=='AH':
            for a,c in nodes(sheet).items():
                if not re.fullmatch(r'[HIJKL][0-9]+',a):continue
                f=c.find(q('f'))
                if f is not None:
                    f.text=f.text.replace('ISNUMBER(','COUNT(')
        parts[sheets[name]]=E.tostring(sheet)

def extend(parts,sheets,root):
    extra=broader(root)
    if not extra:return
    meta=json.loads((root/'data/desk_chart_data.json').read_text())
    md,ah,delta,recent,live=[E.fromstring(parts[sheets[n]]) for n in ['Market Data','AH','AH Delta','AH Recent','IPO Live']]
    mc,ac,dc,rc,lc=map(nodes,[md,ah,delta,recent,live])
    base=len(meta['pairs']);end=base+len(extra)+7;me=end-5;old=base+7;om=old-5;oldh=meta['ah_cache_end']
    live_end=7+meta['listed_count']
    core={r['code']:r for r in histories(root)['pairs']}
    combined=[core[m['code']] for m in meta['pairs']]+extra
    assert len(set(r['code'] for r in combined))==len(combined)
    for cf in live.iter(q('conditionalFormatting')):
        if cf.get('sqref','').startswith('E8:E'):cf.set('sqref','E8:E'+str(live_end))
    snapshot=json.loads((root/'data/live_snapshot.json').read_text())
    for i in range(8,live_end+1):
        t=value(mc['A'+str(i)]);code=t.split()[0].zfill(4)
        assert t==value(lc['A'+str(i)])
        quote=snapshot['quotes'].get(code,{})
        last=quote.get('last');prev=quote.get('previous_close')
        if (quote.get('quote_time') or '')[:10]!=snapshot['asof']:last=prev=None
        ret=last/prev-1 if last and prev else None
        for col,v in [('B',prev),('BV',last),('BW',ret),('D',last),('E',ret)]:
            doc,cells=(live,lc) if col in ['D','E'] else (md,mc)
            cell=cells[col+str(i)]
            put(doc,col+str(i),v=v if v is not None else 'Unavailable',f=cell.findtext(q('f')),style=cell.get('s'))
    sort(live);parts[sheets['IPO Live']]=E.tostring(live)
    # Replace the summaries below the original roster, preserving the right panel.
    data=ah.find(q('sheetData'));merges=ah.find(q('mergeCells'))
    for row in list(data):
        if int(row.get('r'))<=old:continue
        for cell in list(row):
            if ci(re.match('[A-Z]+',cell.get('r'))[0])<=12:row.remove(cell)
        if not len(row):data.remove(row)
    for n in list(merges):
        if int(re.search(r'\d+',n.get('ref'))[0])>old and n.get('ref').startswith('A'):merges.remove(n)
    cf0=next(n for n in ah.iter(q('conditionalFormatting')) if n.get('sqref').startswith('I8:L'))
    for n in list(ah.findall(q('conditionalFormatting'))):
        if re.match(r'I\d+:L',n.get('sqref')) and n!=cf0:ah.remove(n)
    cf0.set('sqref',f'I8:L{end}')
    results=[];payload=bytearray();hrow=oldh+1;bench=bytearray()
    ref=parts[sheets['AH Reference']]
    raw_end=int(re.search(rb'<ns0:dimension ref="A1:BK(\d+)"',ref)[1])
    cursor=raw_end+1;offsets={}
    csi=dict(json.loads((root/'data/csi300_prices.json').read_text())['closes'])
    def clone(doc,source,addr,dest,v):
        cell=source[addr];f=cell.findtext(q('f'))
        if f:f=Translator('='+f,origin=addr).translate_formula(dest)[1:]
        return put(doc,dest,v=v,f=f,style=cell.get('s'))
    for i,r in enumerate(combined,3):
        row=i+5;code=r['code'];hs=r['h_history'];pts=r['history']
        now,one,week,month=marks(r,root)
        ret=[100*(now-v) if v is not None and now is not None else None for v in [one,week,month]]
        name=r['name'];sector,sub=r['sector'],r['subsector']
        results.append((sector,sub,now,*ret))
        if i>om:
            first=hrow;aligned={x[0]:x for x in pts}
            for dt,h in hs:
                obs=aligned.get(dt)
                vals=[serial(dt),h]+([obs[2],obs[3],serial(obs[5]),serial(obs[6])] if obs else [])
                payload+=row_xml(hrow,'ABCDEF',vals);hrow+=1
            tr=trend(r,csi);offsets[i]=(cursor,len(tr))
            for dt,a,b in tr:
                bench+=row_xml(cursor,['AK','AL','AM'],[serial(dt),a,b]);cursor+=1
            last=pts[-1];since=serial(hs[0][0])
            for col,v in zip('P Q R S T U V W X Y Z AA AB AF AG AH AI AJ'.split(),[code,str(int(code))+' HK Equity',r['a_code'][:6]+' CH Equity',name,sector,sub,since,'—',first,len(hs),0,hs[0][1],serial(last[0]),last[2],last[1],last[3],serial(last[5]),serial(last[6])]):
                put(md,col+str(i),v=v,style=mc[col+'3'].get('s'))
            for col,v in [('AC',last[2]),('AE',now),('AK',last[3])]:clone(md,mc,col+'3',col+str(i),v)
            put(md,'AD'+str(i),v=last[1],f=f'IF(AH!$E$4="Bloomberg",IFERROR(BDP(Q{i},"LAST_PRICE"),""),AG{i})',style=mc['AD3'].get('s'))
            constants=dict(A=code,B=week,C=month,D=week,E=month,F=since,G=hs[0][1],H=first,I=len(hs),N=serial(last[0]),U=one,AD=one,J=0,K=0,L=0,M=0,O=0,P=0,R=1,S=1,T=1)
            for k in range(1,54):
                col=ec(k);addr=col+str(i)
                if col+'3' not in dc:continue
                n=clone(delta,dc,col+'3',addr,constants.get(col))
                f=n.find(q('f'))
                if f is None:continue
                f.text=re.sub(r"('AH Recent'!\$([ABDE])\$)5(:\$\2\$)69",lambda m:m[1]+str(5+(i-3)*70)+m[3]+str(69+(i-3)*70),f.text)
                if dc[col+'3'].find(q('f')).get('t')=='array':f.set('t','array');f.set('ref',addr)
            for col in 'AD':
                j=5+(i-3)*70;addr=col+str(j)
                f=rc[col+'5'].findtext(q('f')).replace('$3,',f'${i},')
                # Bloomberg owns the two-column reply area. A legacy array
                # lock prevents resizing when switching sources.
                put(recent,addr,f=f)
        else:
            assert value(mc['P'+str(i)])==code
            for col,v in [('B',week),('C',month),('U',one)]:put(delta,col+str(i),v=v,style=dc[col+str(i)].get('s'))
        vals=[name,r['a_code'][:6],code,sector,sub,'—','—',r.get('offer_reference_premium_pct'),now,*ret]
        if vals[7] is not None:vals[7]/=100
        for k,v in enumerate(vals,1):
            col=ec(k);addr=col+str(row)
            if i<=om and k<=8:continue
            if col=='C':put(ah,addr,v=code,style=ac['C8'].get('s'))
            else:clone(ah,ac,col+'8',addr,v if v is not None else '—')
    # Reuse closed comparison sessions only while the H quote date matches.
    dc=nodes(delta);rc=nodes(recent)
    for i in range(3,me+1):
        for out,source in [('AD','U'),('D','B'),('E','C')]:
            cell=dc[out+str(i)];oldf=cell.findtext(q('f'))
            oldf=oldf.replace('AH!$E$4="Stored"',f'OR(AH!$E$4="Stored",W{i}=N{i})',1)
            put(delta,out+str(i),v=typed(dc[source+str(i)]),f=oldf,style=cell.get('s'))
        for col in 'AD':
            f=rc[col+str(5+70*(i-3))].find(q('f'))
            f.text=f.text.replace('AH!$E$4<>"Bloomberg"',f'OR(AH!$E$4<>"Bloomberg",IFERROR(\'AH Delta\'!$W${i}=\'AH Delta\'!$N${i},FALSE))')
    delta.find(q('dimension')).set('ref',f'A1:BA{me}');recent.find(q('dimension')).set('ref',f'A1:H{69+70*(me-3)}')
    def add(addr,source,v,f=None):put(ah,addr,v=v,f=f,style=ac[source].get('s'))
    def merge(area):E.SubElement(merges,q('mergeCell'),{'ref':area})
    row=end+4
    add('M5','M5','Group averages ↓',f'HYPERLINK("#\'AH\'!A{row}","Group averages ↓")')
    label=f'{len(combined)} A/H pairs';asof=max(r['latest_date'] for r in combined)
    add('A5','A5',f'{label}   ·   {asof}',f'IF($E$4="Stored","{label}   ·   {asof}","{label}   ·   Bloomberg")')
    for idx,criterion in enumerate('DE'):
        title=['Sector','Subsector'][idx]
        add('A'+str(row),'A86',title+' averages');merge(f'A{row}:L{row}');row+=1
        for col in 'AHIJKL':add(col+str(row),col+'87',title if col=='A' else value(ac[col+'87']))
        merge(f'A{row}:G{row}');row+=1;start=row
        for group in sorted({r[idx] for r in results}):
            members=[r for r in results if r[idx]==group]
            add('A'+str(row),'A88',group);merge(f'A{row}:G{row}')
            area=f'${criterion}$8:${criterion}${end}'
            add('H'+str(row),'H88',len(members),f'COUNTIF({area},$A{row})')
            for j,col in enumerate('IJKL',2):
                vs=[v[j] for v in members if v[j] is not None]
                add(col+str(row),col+'88',sum(vs)/len(vs) if vs else '',f'IFERROR(AVERAGEIF({area},$A{row},${col}$8:${col}${end}),"")')
            row+=1
        rule=deepcopy(cf0);rule.set('sqref',f'I{start}:L{row-1}')
        for z in rule.iter(q('cfRule')):z.set('priority',str(int(z.get('priority'))+30+10*idx))
        ah.append(rule);row+=3
    merges.set('count',str(len(merges)))
    ah.find(q('dimension')).set('ref',f'A1:T{row-4}')
    for n in data:
        if 8<=int(n.get('r'))<=end:n.set('ht','21');n.set('customHeight','1')
    for name,doc in [('AH',ah),('Market Data',md),('AH Delta',delta),('AH Recent',recent)]:
        sort(doc)
        if name=='AH Recent':doc.find(q('dimension')).set('ref',f'A1:H{69+70*(me-3)}')
        parts[sheets[name]]=E.tostring(doc)
    del md,ah,delta,recent,live,mc,ac,dc,rc,lc,data,doc
    gc.collect()
    for p,raw in list(parts.items()):
        if p.startswith('xl/tables/') and b'AHLivePairs' in raw:
            parts[p]=raw.replace(f'A7:L{old}'.encode(),f'A7:L{end}'.encode())
    def ranges(raw):
        for lo,hi,endrow in [(3,om,me),(1,oldh,hrow-1)]:
            pat=rb'(\$([A-Z]+)\$'+str(lo).encode()+rb':\$\2\$)'+str(hi).encode()+rb'(?!\d)'
            raw=re.sub(pat,lambda m:m[1]+str(endrow).encode(),raw)
        return raw
    for name in ['AH','AH Compare','AH Compare Live','Chart Data','AH Reference','Live History']:
        parts[sheets[name]]=ranges(parts[sheets[name]])
    parts['xl/workbook.xml']=ranges(parts['xl/workbook.xml'])
    db=parts[sheets['Database']]
    for col in ('C','I'):
        db=db.replace(f'AH!${col}$8:${col}${old}'.encode(),f'AH!${col}$8:${col}${end}'.encode())
    parts[sheets['Database']]=db
    ref=parts[sheets['AH Reference']]
    ref=re.sub(rb'(\$A[KL]\$3:\$A[KL]\$)'+str(raw_end).encode()+rb'(?!\d)',lambda m:m[1]+str(cursor-1).encode(),ref)
    ref=re.sub(rb'(<ns0:c r="AZ4"[^>]*><ns0:f>)(.*?)(</ns0:f>)',lambda m:m[1]+f'IF(AH!$S$3&gt;{base},0,'.encode()+m[2]+b')'+m[3],ref,count=1)
    def inject(m):
        i=int(m[2]);raw=m[0]
        if i not in offsets:return raw
        pair=b''.join(num(col,i,v) for col,v in zip(['AG','AH'],offsets[i]))
        at=re.search(rb'<ns0:c r="(?:A[I-Z]|B[A-Z])\d+"',raw)
        k=at.start() if at else raw.index(b'</ns0:row>')
        return raw[:k]+pair+raw[k:]
    ref=re.sub(rb'(<ns0:row r="(\d+)"[^>]*>).*?</ns0:row>',inject,ref,count=me+5)
    parts[sheets['AH Reference']]=append(ref,bench,cursor-1)
    parts[sheets['AH History']]=append(parts[sheets['AH History']],payload,hrow-1)
    finish_display(parts,sheets)
    print('A/H table:',len(combined),'pairs,',hrow-2,'H closes,',cursor-3,'CSI / A rows')
