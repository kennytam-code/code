"""Recalculate shipped formulas after reorderings; verify the December market roster."""
import collections, json, math, random, re, sys, zipfile
from pathlib import Path
import xml.etree.ElementTree as E
import formulas
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'ipo_lib'))
from patch_peer_workbook import maps, q
from reflow_monitors import nodes, value
from ah_database_links import typed

after, report_path = map(Path, sys.argv[1:])
report = {'bloomberg_terminal_tested': False, 'numeric_checks': 0}

def eq(a, b):
    if isinstance(b, (int, float)):
        assert isinstance(a, (int, float, np.number)) and math.isclose(float(a), b, abs_tol=1e-10), (a, b)
    else: assert a == b, (a, b)
    report['numeric_checks'] += 1
def compile_formula(f): return formulas.Parser().ast('=' + f)[1].compile()
def calc(fn, args): return fn(*[args[k] for k in fn.inputs]).item()
def array(cells, col, first, last):
    return np.array([[typed(cells.get(f'{col}{r}')) if typed(cells.get(f'{col}{r}')) not in [None, ''] else ''] for r in range(first, last + 1)], dtype=object)
with zipfile.ZipFile(after) as z:
    assert z.testzip() is None
    _, _, sheets = maps({p: z.read(p) for p in ['xl/workbook.xml', 'xl/_rels/workbook.xml.rels']})
    def cells(name, archive=z): return nodes(E.fromstring(archive.read(sheets[name])))
    live, md, ah, delta = [cells(n) for n in ['IPO Live', 'Market Data', 'AH', 'AH Delta']]
    # No positional references remain in the sortable Live outputs.
    for r in range(8, 740):
        for col in 'CDE':
            f = live[f'{col}{r}'].findtext(q('f'))
            assert 'MATCH($A' + str(r) in f
            assert not re.search(r"'Market Data'![A-Z]+\d+", f)
        assert f'BDP($A{r},"PX_CLOSE_1D")' in md[f'B{r}'].findtext(q('f'))
        assert f'BDP($A{r},"LAST_PRICE")' in md[f'BV{r}'].findtext(q('f'))
    code_array = array(md, 'A', 8, 739)
    inputs = {"'MARKET DATA'!" + f'{c}8:{c}739': array(md, c, 8, 739) for c in ['A', 'C', 'D', 'BV', 'BW', 'CH']}
    functions = {c: compile_formula(live[c+'8'].findtext(q('f'))) for c in 'CDE'}
    orders = [list(range(732)), list(reversed(range(732)))]
    orders.append(sorted(range(732), key=lambda i: float(inputs["'MARKET DATA'!BW8:BW739"][i,0]) if isinstance(inputs["'MARKET DATA'!BW8:BW739"][i,0], (int,float)) else -999, reverse=True))
    rnd=list(range(732));random.Random(26).shuffle(rnd);orders.append(rnd)
    for order in orders:
        for idx in order:
            args = dict(inputs, A8=code_array[idx,0], B5='Sector')
            for col, src in [('C','C'), ('D','CH'), ('E','BW')]:eq(calc(functions[col], args), inputs[f"'MARKET DATA'!{src}8:{src}739"][idx,0])
    for idx in range(732):
        eq(calc(functions['C'], dict(inputs, A8=code_array[idx,0], B5='Subsector')), inputs["'MARKET DATA'!D8:D739"][idx,0])
    report['live_rows'] = 732; report['sort_orders'] = 4
    # Recompute each stored daily change independently from the dated snapshot.
    daily = compile_formula(md['BW8'].findtext(q('f')))
    for r in range(8,740):
        last, prev = typed(md[f'BV{r}']), typed(md[f'B{r}'])
        want = last/prev-1 if isinstance(last,(int,float)) and last>0 and isinstance(prev,(int,float)) and prev>0 else 'Unavailable'
        eq(calc(daily, {'BV8':last, 'B8':prev}), want)
    for last,prev,want in [(102,100,.02),(1.9,2,-.05),(10,10,0),(10,0,'Unavailable'),(0,10,'Unavailable'),(None,10,'Unavailable'),(10,'Unavailable','Unavailable')]:
        eq(calc(daily, {'BV8':last or '', 'B8':prev}),want)
    # Bloomberg external replies are mocked; formula mode/IPO guards are real.
    prior = compile_formula(md['B8'].findtext(q('f')).replace('BDP($A8,"PX_CLOSE_1D")','ZZ1').replace('AH!$X$2','ZZ2'))
    for mode, today, reply, snapshot, want in [('Bloomberg',50000,20,9,20),('Stored',50000,20,9,9),('Bloomberg',44000,20,9,'No prior close'),('Stored',50000,20,'','Unavailable')]:
        eq(calc(prior, {'A8':'3660 HK Equity',"'IPO LIVE'!B4":mode,'ZZ1':reply,'ZZ2':today,'BS8':snapshot}),want)
    for r in list(range(6,15))+list(range(37,45)):
        for col in ['H','I']:
            assert "'Market Data'!$BW$8:$BW$739" in live[f'{col}{r}'].findtext(q('f'))
            assert '$E$8:' not in live[f'{col}{r}'].findtext(q('f'))
            fn=compile_formula(live[f'{col}{r}'].findtext(q('f')))
            args=dict(inputs,**{f'G{r}':typed(live[f'G{r}']),'H34':typed(live['H34'])})
            eq(calc(fn,args),typed(live[f'{col}{r}']))
    # Cached preview values and Excel's live chart ranges must name the same groups.
    from reflow_monitors import c as chart_tag
    bar_count=0
    for name in z.namelist():
        if not name.startswith('xl/charts/') or not name.endswith('.xml'):continue
        blob=z.read(name)
        if b"'IPO Live'!" not in blob:continue
        bar_count+=1
        rows=range(37,45) if b'LiveSubsectorChanges' in blob else range(6,15)
        labels=[i for i in rows if value(live['G'+str(i)])]
        element=E.fromstring(blob)
        for kind,source in [('strCache','G'),('numCache','H')]:
            cache=next(element.iter(chart_tag(kind)))
            assert int(cache.find(chart_tag('ptCount')).get('val'))==len(labels)
            indexed={int(pt.get('idx')):pt.findtext(chart_tag('v')) for pt in cache.findall(chart_tag('pt'))}
            for idx,i in enumerate(labels):
                v=typed(live[source+str(i)])
                if source=='G':assert indexed[idx]==v
                elif isinstance(v,(int,float)):eq(float(indexed[idx]),v)
                else:assert idx not in indexed
    assert bar_count==2
    report['stored_sector_charts']=bar_count
    # The live A/H tape now has its own 210-observation replay.
    assert len([n for n in ah if re.fullmatch(r'C(?:[89]|[1-9][0-9]|1[0-9]{2}|20[0-9]|21[0-7])',n)and value(ah[n])])==210
    report['ah_pairs'] = 210
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
