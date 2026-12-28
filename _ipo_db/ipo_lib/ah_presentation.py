"""Compact A/H tape, with independent source selectors and a keyed selected-company strip."""
from copy import deepcopy
import re
import xml.etree.ElementTree as E
from reflow_monitors import nodes,put,value,ec,ci,q
from ah_database_links import typed

def style_ah(doc,styles,root,last):
    cells=nodes(doc);stop=last+5;merges=doc.find(q('mergeCells'))
    sheet_view=next(doc.iter(q('sheetView')));sheet_view.set('zoomScale','85')
    for col,width in zip(doc.iter(q('col')),[24,11,10,15,24,13,13,11,11,11,11,11,15,14,15,15,14,14]):
        col.set('width',str(width));col.set('customWidth','1')
    for row in doc.iter(q('row')):
        n=int(row.get('r'));ht={4:27,5:20,6:20,7:32,26:22,27:22,28:22,29:22,30:22,59:29,60:25}.get(n)
        if 8<=n<=stop and ht is None:ht=20
        if ht:row.set('ht',str(ht));row.set('customHeight','1')
    xf,fonts,fills,borders=[styles.find(q(k))for k in ['cellXfs','fonts','fills','borders']]
    # Text is required for the 002600 / 2600 and similar A/H collisions.
    # Limit this exception to ticker identifiers, leaving formula errors visible.
    flags=doc.find(q('ignoredErrors'))
    if flags is None:flags=E.SubElement(doc,q('ignoredErrors'))
    for flag in list(flags):
        if flag.get('numberStoredAsText')=='1':flags.remove(flag)
    E.SubElement(flags,q('ignoredError'),sqref=f'B4 B8:C{stop} N28:N30 M60 O60',numberStoredAsText='1')
    formats=styles.find(q('numFmts'))
    pp=1+max(int(n.get('numFmtId')) for n in formats)
    E.SubElement(formats,q('numFmt'),numFmtId=str(pp),formatCode='0.00" pp";(0.00" pp");0.00" pp"')
    formats.set('count',str(len(formats)))
    cache={}
    def append(section,item):
        section.append(item);section.set('count',str(len(section)));return str(len(section)-1)
    def part(section,tag,signature,build):
        key=(tag,signature)
        if key not in cache:
            el=E.Element(q(tag));build(el);cache[key]=append(section,el)
        return cache[key]
    def decorate(k,bg,fg='223449',bold=False,align='left',size=10,rule=None,wrap=False,indent=0,number=None):
        src=cells.get(k,cells['A4']);base=xf[int(src.get('s','0'))]
        fmt=base.get('numFmtId','0') if number is None else str(number)
        def font(el):
            E.SubElement(el,q('name'),val='Calibri')
            if bold:E.SubElement(el,q('b'))
            E.SubElement(el,q('color'),rgb='FF'+fg);E.SubElement(el,q('sz'),val=str(size))
        def fill(el):
            patt=E.SubElement(el,q('patternFill'),patternType='solid')
            E.SubElement(patt,q('fgColor'),rgb='FF'+bg);E.SubElement(patt,q('bgColor'),indexed='64')
        def border(el):
            for s in ('left','right','top','bottom','diagonal'):
                item=E.SubElement(el,q(s))
                if rule and s=='bottom':item.set('style','thin');E.SubElement(item,q('color'),rgb='FF'+rule)
        fo=part(fonts,'font',(fg,bold,size),font);fi=part(fills,'fill',bg,fill);bo=part(borders,'border',rule,border)
        def new(el):
            el.attrib.update(dict(fontId=fo,fillId=fi,borderId=bo,numFmtId=fmt,xfId='0',applyFont='1',applyFill='1',applyBorder='1',applyAlignment='1',applyNumberFormat='1'))
            E.SubElement(el,q('alignment'),horizontal=align,vertical='center',indent=str(indent),wrapText=str(int(wrap)),shrinkToFit=str(int(not wrap)))
        style=part(xf,'xf',(fo,fi,bo,fmt,align,indent,wrap),new)
        if k not in cells:cells[k]=put(doc,k,v='',style=style)
        cells[k].set('s',style)
    def setv(k,v,f=None):
        cells[k]=put(doc,k,v=v,f=f,style=cells.get(k,cells['A4']).get('s'))
    def merge(area):E.SubElement(merges,q('mergeCell'),ref=area)
    def title(k,txt):setv(k,txt)
    for rg in ['B4:C4','F4:G4','A6:C6','D6:E6','F6:G6','H6:I6','J6:L6']:merge(rg)
    merges.set('count',str(len(merges)))
    title('A4','A or H code');title('D4','Quotes');title('F4','Chart history');title('G4','')
    for k in ['A4','D4','F4']:decorate(k,'FFFFFF','516174',True,'left',10,indent=1)
    for k in ['B4','E4','H4','N28','N29','N30','M60','O60','Q60']:
        decorate(k,'E7F0FB','154F8B',True,'center',11,'88A9CF',number=49 if k in ['B4','N28','N29','N30']else None)
    decorate('I4','FFFFFF','15283B',True,'left',12,'D71920',indent=1)
    # Repeat only the market identifiers in the chart panel, not the whole stock title.
    old=cells['M4'];formula=old.findtext(q('f'));tail=formula.split('&"   ·   "&')[-1]
    if tail!=formula:setv('M4',value(old).split('   ·   ')[-1],f'IF(S3=0,"Choose a pair",{tail}')
    decorate('M4','1B324C','FFFFFF',True,'center',11)
    for k in ['A5','O5']:decorate(k,'F3F6F9','43556B',False,'left',10,indent=1)
    for k in ['D5','F5','I5','M5']:decorate(k,'F3F6F9','1A5580',True,'center',10)
    for k,txt,color in [('A6','Security','DCE5EF'),('D6','Classification','E6ECF2'),('F6','Class cap  ·  Bloomberg','DCE5EF'),('H6','A/H premium','D5E7EE'),('J6','Change in premium  ·  pp','D9EAE7')]:
        title(k,txt);decorate(k,color,'344962',True,'left',10,indent=1)
    for j in range(12):
        k=ec(j+1)+'7'
        decorate(k,'24384C' if j<7 else '1E485F' if j<9 else '245259','FFFFFF',True,'left',10,wrap=True)
    # Keep the names in the native AutoFilter exactly synchronized with row seven.
    for k,v in {'F7':'A cap\nCNY m','G7':'H cap\nHKD m','H7':'At IPO','I7':'Now','J7':'1D','K7':'7D','L7':'1M'}.items():title(k,v)
    for r in range(8,stop+1):
        shade='FFFFFF' if r%2==0 else 'F4F7FA'
        for col in 'ABCDEFGHIJKL':
            key=col+str(r)
            bg=('EDF5F9' if r%2==0 else 'E6F0F6') if col=='I' else shade
            color='162D46' if col in 'ACI' else '536474' if col in 'BDEFG' else '263951'
            decorate(key,bg,color,col in 'AI','left' if col in 'ADE' else 'center' if col in 'BC' else 'right',10,indent=int(col in 'A'),number=pp if col in 'JKL' else None)
    # Match again by H ticker so a user sort cannot change which issuer the strip describes.
    code=value(cells['B4'])
    ri=next(i for i in range(8,stop+1)if value(cells['C'+str(i)])==code)
    setv('X3',ri-7,f'IFERROR(IF(S3=0,0,MATCH(INDEX(\'Market Data\'!$P$3:$P${last},S3),$C$8:$C${stop},0)),0)')
    for j,(label,c)in enumerate([('At IPO','H'),('Now','I'),('1D · pp','J'),('7D · pp','K'),('1M · pp','L'),('Sector','D')]):
        k=ec(13+j)
        title(k+'6',label);decorate(k+'6','E6ECF2','3D5268',True,'center',10)
        v=typed(cells[c+str(ri)])
        setv(k+'7',v,f'IF($X$3=0,"",INDEX(${c}$8:${c}${stop},$X$3))')
        decorate(k+'7','EDF5F9' if c=='I' else 'FAFBFD','1B354F',True,'center',10 if c=='D' else 12,'CCD6DF',number=xf[int(cells[c+str(ri)].get('s'))].get('numFmtId'))
    tmpl=next(n for n in doc.iter(q('conditionalFormatting')) if n.get('sqref')=='I8:L'+str(stop))
    def rules(target,base,p):
        copy=deepcopy(tmpl);copy.set('sqref',target)
        for j,rule in enumerate(copy):
            rule.set('priority',str(p+j))
            for f in rule.iter(q('formula')):f.text=f.text.replace('I8',base)
        doc.append(copy)
    rules('O7:Q7','O7',570)
    # Keep sign colours on changes, a single shaded column for the current level.
    tmpl.set('sqref',f'J8:L{stop}')
    for f in tmpl.iter(q('formula')):f.text=f.text.replace('I8','J8')
    for k in ['A221','A234','M58','M62']:
        if k in cells:decorate(k,'213B53','FFFFFF',True,'left',11,indent=1)
    for col in 'MNOPQR':
        decorate(col+'26','E1E9F1','314E68',True,'center' if col in 'NQR' else 'left',10)
    for k in ['M59','O59','Q59']:decorate(k,'F3F6F9','455B70',True,'center',10,wrap=True)
    for n in [64,65,67,68,69,70,72,73,75,76]:
        for col in 'MP':
            k=col+str(n)
            if k in cells:decorate(k,'E6F0F6' if n in (72,73) else ('F3F6F9' if n%2 else 'FFFFFF'),'243C55',n in (72,73),'left' if col=='M' else 'right',10,indent=1)
