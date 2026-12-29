"""Independent arithmetic on the archived stock sessions and exact benchmark dates."""
from pathlib import Path
from collections import Counter
from bisect import bisect_left
from datetime import date, timedelta
import json, math, sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'ipo_lib'))
from corp_actions import load_actions,price_factor

def read(fname):
    return json.loads((root/'data'/f'{fname}.json').read_text())

db=read('deals')['deals']
paths={r['code']:r for r in read('batches/h_paths')['deals']}
quote={r['code']:r for r in read('batches/prices')['deals']}
bench={k:dict(v['closes']) for k,v in read('batches/benchmark_prices')['benchmarks'].items()}
actions=load_actions(root)
stats=Counter()
def check(field,want,tol=.00501):
    actual=d.get(field)
    assert isinstance(actual,(int,float)) and abs(actual-want)<=tol,(code,field,actual,want,tol)

assert len(set(r['code']for r in db))==len(db)==len(paths)==len(quote)
for d in db:
    code=d['code'];start=d['ipo_date'];offer=d['final_price'];debut=d['first_close']
    p=quote[code];assert p['last_date']==d['price_asof']
    mult=price_factor(code,actions,p['last_date'])/price_factor(code,actions,start)
    check('first_day_return_pct',100*(debut/offer-1))
    check('since_ipo_pct',100*(p['last_close']*mult/offer-1))
    stats['corporate_action']+=mult!=1
    ref=bench[d['benchmark']];days=sorted(ref);idx=bisect_left(days,start)
    assert idx>0 and start in ref
    base=ref[days[idx-1]]
    check('bench_day1_pct',100*(ref[start]/base-1))
    check('alpha_day1_pct',d['first_day_return_pct']-d['bench_day1_pct'],.01001)
    path={(date.fromisoformat(start)+timedelta(days=offset)).isoformat():price
          for offset,price,*rest in paths[code]['closes']}
    for h in ('1w','1m','3m'):
        ret=d.get('ret_'+h+'_pct')
        if ret is None:continue
        end=d['ret_'+h+'_date'];px=path[end]
        # The compact session path rounds to 4 significant digits. Allow half
        # of the last retained digit and half of 0.01 pp for stored returns.
        half_tick=.5*10**(-max(0,3-math.floor(math.log10(px))))
        check(f'ret_{h}_pct',100*(px/offer-1),.00501+100*half_tick/offer)
        # The original batch compounded published percentage returns. Newer
        # listings instead use closes, so verify against both documented bases.
        ex=100*((100+ret)/(100+d['first_day_return_pct'])-1)
        field=f'aftermkt_{h}_pct'
        if abs(d[field]-ex)>.00501:
            check(field,100*(px/debut-1),.00501+100*half_tick/debut)
        check(f'bench_{h}_pct',100*(ref[end]/base-1))
        check(f'alpha_{h}_pct',ret-d[f'bench_{h}_pct'])
        for k in ('ret','bench','alpha'):
            field=f'{k}_{h}_pct'
            assert p[field]==d[field],(code,field)
        if h=='1m':
            check('bench_1m_expop_pct',100*(ref[end]/ref[start]-1),.01501)
            check('alpha_1m_expop_pct',d['aftermkt_1m_pct']-d['bench_1m_expop_pct'],.01001)
        stats[h]+=1
print('PASS',len(db),'debut and since-IPO checks,',dict(stats),'matched stock and benchmark periods')
