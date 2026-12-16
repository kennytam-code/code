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
    for r in range(8, 739):
        for col in 'CDE':
            f = live[f'{col}{r}'].findtext(q('f'))
            assert 'MATCH($A' + str(r) in f
            assert not re.search(r"'Market Data'![A-Z]+\d+", f)
        assert f'BDP($A{r},"PX_CLOSE_1D")' in md[f'B{r}'].findtext(q('f'))
        assert f'BDP($A{r},"LAST_PRICE")' in md[f'BV{r}'].findtext(q('f'))
    code_array = array(md, 'A', 8, 738)
    inputs = {"'MARKET DATA'!" + f'{c}8:{c}738': array(md, c, 8, 738) for c in ['A', 'C', 'D', 'BV', 'BW']}
    functions = {c: compile_formula(live[c+'8'].findtext(q('f'))) for c in 'CDE'}
    orders = [list(range(731)), list(reversed(range(731)))]
    orders.append(sorted(range(731), key=lambda i: float(inputs["'MARKET DATA'!BW8:BW738"][i,0]) if isinstance(inputs["'MARKET DATA'!BW8:BW738"][i,0], (int,float)) else -999, reverse=True))
    rnd=list(range(731));random.Random(26).shuffle(rnd);orders.append(rnd)
    for order in orders:
        for idx in order:
            args = dict(inputs, A8=code_array[idx,0], B5='Sector')
            for col, src in [('C','C'), ('D','BV'), ('E','BW')]:eq(calc(functions[col], args), inputs[f"'MARKET DATA'!{src}8:{src}738"][idx,0])
    for idx in range(731):
        eq(calc(functions['C'], dict(inputs, A8=code_array[idx,0], B5='Subsector')), inputs["'MARKET DATA'!D8:D738"][idx,0])
    report['live_rows'] = 731; report['sort_orders'] = 4
    # Recompute each stored daily change independently from the dated snapshot.
    daily = compile_formula(md['BW8'].findtext(q('f')))
    for r in range(8,739):
        last, prev = typed(md[f'BV{r}']), typed(md[f'B{r}'])
        want = last/prev-1 if isinstance(last,(int,float)) and last>0 and isinstance(prev,(int,float)) and prev>0 else 'Unavailable'
        eq(calc(daily, {'BV8':last, 'B8':prev}), want)
    for last,prev,want in [(102,100,.02),(1.9,2,-.05),(10,10,0),(10,0,'Unavailable'),(0,10,'Unavailable'),(None,10,'Unavailable'),(10,'Unavailable','Unavailable')]:
        eq(calc(daily, {'BV8':last or '', 'B8':prev}),want)
    # Bloomberg external replies are mocked; formula mode/IPO guards are real.
    prior = compile_formula(md['B8'].findtext(q('f')).replace('BDP($A8,"PX_CLOSE_1D")','ZZ1').replace('TODAY()','ZZ2'))
    for mode, today, reply, snapshot, want in [('Bloomberg',50000,20,9,20),('Stored',50000,20,9,9),('Bloomberg',44000,20,9,'No prior close'),('Stored',50000,20,'','Unavailable')]:
        eq(calc(prior, {'A8':'3660 HK Equity',"'IPO LIVE'!B4":mode,'ZZ1':reply,'ZZ2':today,'BS8':snapshot}),want)
    for r in list(range(6,15))+list(range(37,45)):
        for col in ['H','I']:
            assert "'Market Data'!$BW$8:$BW$738" in live[f'{col}{r}'].findtext(q('f'))
            assert '$E$8:' not in live[f'{col}{r}'].findtext(q('f'))
            fn=compile_formula(live[f'{col}{r}'].findtext(q('f')))
            args=dict(inputs,**{f'G{r}':typed(live[f'G{r}']),'H34':typed(live['H34'])})
            eq(calc(fn,args),typed(live[f'{col}{r}']))
    # A/H outputs, identity, caps and three premium changes use the displayed code.
    minputs = {f"'MARKET DATA'!{c}3:{c}212":array(md,c,3,212) for c in ['P','Q','R','S','T','U','W','Z','AE']}
    dinputs = {f"'AH DELTA'!{c}3:{c}212":array(delta,c,3,212) for c in ['A','AD','D','E']}
    ahfunc={c:compile_formula(ah[c+'8'].findtext(q('f'))) for c in ['A','B','D','E','H','I','J','K','L']}
    for r in range(8,218):
        assert ah[f'C{r}'].find(q('f')) is None
        for c in ['A','B','D','E','F','G','H','I','J','K','L']:
            f=ah[c+str(r)].findtext(q('f'));assert f'TEXT(VALUE($C{r}),"0000")' in f
    for order in [list(range(210)),list(reversed(range(210)))]:
        for idx in order:
            r=idx+8; key=value(ah['C'+str(r)])
            args=dict(minputs,**dinputs,C8=key,I8=typed(ah['I'+str(r)]))
            for col,fn in ahfunc.items():
                want=typed(ah[col+str(r)])
                eq(calc(fn,args),('' if col=='H' and want=='—' else want) if want is not None else '')
    # Verify the ticker argument of each share-class cap request in live mode.
    for col, source in [('F','R'),('G','Q')]:
        f=ah[col+'8'].findtext(q('f'))
        f=re.sub(r'BDP\((INDEX\(.*\)),"CURRENT_MARKET_CAP_SHARE_CLASS"\)',r'\1',f)
        assert 'BDP(' not in f
        fn=compile_formula(f)
        for idx in range(210):
            eq(calc(fn,dict(minputs,C8=value(ah[f'C{idx+8}']),E4='Bloomberg')),minputs[f"'MARKET DATA'!{source}3:{source}212"][idx,0])
    h=compile_formula(md['AD3'].findtext(q('f')).replace('BDP(Q3,"LAST_PRICE")','ZZ1'))
    idx=list(code_array[:,0]).index(value(md['Q3']))
    for am,lm,want in [('Stored','Stored',typed(md['AG3'])),('Stored','Bloomberg',typed(md['AG3'])),('Bloomberg','Stored',45.6),('Bloomberg','Bloomberg',typed(md[f'BV{idx+8}']))]:
        eq(calc(h,{'AH!E4':am,"'IPO LIVE'!B4":lm,'BV8:BV738':inputs["'MARKET DATA'!BV8:BV738"],'A8:A738':code_array,'Q3':value(md['Q3']),'AG3':typed(md['AG3']),'ZZ1':45.6}),want)
    # Inspect the actual premium: A(CNY) * HKD per CNY / H(HKD) - 1.
    f=compile_formula(md['AE3'].findtext(q('f')))
    for r in range(3,213):
        args={f'{col}3':typed(md[f'{col}{r}']) for col in ['Z','AC','AD','AK','AI','AJ','AB']};args['AH!E4']='Stored'
        want=typed(md[f'AC{r}'])*typed(md[f'AK{r}'])/typed(md[f'AD{r}'])-1
        eq(calc(f,args),want);eq(typed(md[f'AE{r}']),want)
    eq(calc(f,{'Z3':0,'AC3':100,'AD3':100,'AK3':1.1,'AI3':0,'AJ3':0,'AB3':50000,'AH!E4':'Bloomberg'}),.1)
    base={'Z3':0,'AC3':100,'AD3':100,'AK3':1.1,'AI3':50000,'AJ3':50000,'AB3':50000,'AH!E4':'Stored'}
    for patch,want in [({'AC3':0},''),({'AD3':0},''),({'AK3':0},''),({'AC3':'Unavailable'},''),({'Z3':1},'Class ratio review'),({'AI3':50001},''),({'AJ3':49990},''),({'AC3':80},-.12)]:
        eq(calc(f,dict(base,**patch)),want)
    report['ah_pairs'] = 210
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
