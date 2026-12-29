"""Small offline HTML peer universe. Never increase the Excel request roster."""
import json,re
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parent.parent
QUOTES='https://www.hkex.com.hk/eng/stat/smstat/dayquot/d{}e.htm'
def read(root,filename):
    return json.loads((root/'data'/filename).read_text())
def parse_day(day,txt):
    if day.strftime('%y%m%d') not in txt[:1400]:raise ValueError('Wrong HKEX quotation date')
    text=re.sub('<[^>]+>','',txt.split('name = "quotations"',1)[1])
    lines=text.splitlines()
    found={}
    for i,line in enumerate(lines[:-1]):
        hit=re.match(r'^[* +#]*([0-9]{1,5}) +(.+?) +HKD +(.+)',line)
        if not hit or int(hit[1])>=10000:continue
        code=str(int(hit[1])).zfill(4)
        a=hit[3].replace(',','').split();b=lines[i+1].replace(',','').split()
        if len(a)<4 or len(b)<4:continue
        try:
            px,amt,vol=float(b[0]),int(b[-1]),int(a[-1])
            if px>0 and amt>0 and vol>0:found[code]=[px,amt]
        except ValueError:continue
    if len(found)<1450:raise ValueError('Incomplete quotation sheet')
    return found
def refresh(root=ROOT,cutoff=None):
    import requests
    root=Path(root);file=root/'data/peer_desk.json'
    if not file.exists():return
    saved=read(root,file.name);price=read(root,'peer_pairs.json')
    cutoff=cutoff or price['asof']
    if saved.get('asof')==cutoff:return
    universe=set(saved['profiles'])|{v['code'] for v in price['stocks']}
    dates=sorted(d for d,v in read(root,'batches/benchmark_prices.json')['benchmarks']['Hang Seng Index']['closes'] if d<=cutoff)[-20:]
    if len(dates)!=20 or dates[-1]!=cutoff:raise ValueError('Refresh the Hang Seng calendar before peer turnover.')
    source=saved['sessions'];s=requests.Session()
    for dt in dates:
        if dt in source:continue
        day=date.fromisoformat(dt)
        with s.get(QUOTES.format(day.strftime('%y%m%d')),stream=True,timeout=25) as resp:
            resp.raise_for_status();body=bytearray()
            for block in resp.iter_content(65536):
                body.extend(block)
                if len(body)>1050000:break
        rows=parse_day(day,body.decode('latin1'))
        source[dt]={c:rows[c] for c in sorted(universe) if c in rows}
        if dt==cutoff and (root/'data/ai_chain.json').exists():
            refresh_ai_turnover(root,dt,rows)
    roster={x['code']:x for x in price['stocks']}
    from refresh_ah_history import kline,fetch
    for code,profile in saved['profiles'].items():
        if code in roster:continue
        if profile.get('listing','')>cutoff:continue
        bars=saved['raw'].get(code,[])
        start=bars[-1][0] if bars else profile.get('listing') or dates[0]
        rows,_,_=kline('hk'+code.zfill(5),start,cutoff,fetch)
        merged=dict(bars)
        for dt,px,*_ in rows:
            if dt in merged and abs(px-merged[dt])>.0001:raise ValueError('Review peer price overlap '+code)
            merged[dt]=px
        saved['raw'][code]=sorted(merged.items())
    saved.update(asof=cutoff,sessions={d:source[d] for d in dates})
    build(root,price,saved)
    tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(saved,ensure_ascii=False,separators=(',',':')));tmp.replace(file)
def build(root,price,saved=None):
    from corp_actions import load_actions,price_factor
    root=Path(root);saved=saved or read(root,'peer_desk.json');dates=sorted(saved['sessions'])
    if len(dates)!=20 or dates[-1]!=price['asof'] or saved['asof']!=price['asof']:raise ValueError('Refresh the 20-session HKEX peer window before publication')
    codes=[code for group in saved['groups'] for code in group['codes']]
    if len(codes)!=len(set(codes)) or set(codes)!=set(saved['profiles']):
        raise ValueError('Review issuer group membership')
    actions=load_actions(root);stocks={x['code']:x for x in price['stocks']}
    for c,profile in saved['profiles'].items():
        if c not in stocks:
            total=price_factor(c,actions,dates[-1])
            hist=[[d,v*price_factor(c,actions,d)/total] for d,v in saved['raw'].get(c,[]) if d<=dates[-1]]
            stocks[c]=dict(code=c,name=profile['name'],currency='HKD',history=hist)
    for c,st in stocks.items():
        obs=[saved['sessions'][d].get(c) for d in dates]
        st['sessions']=sum(bool(x) for x in obs)
        st['adt']=None
        if st['sessions']!=20:continue
        vals=dict(st['history'])
        if len(vals)!=len(st['history']) or list(vals)!=sorted(vals):raise ValueError('Duplicate or unordered dates '+c)
        for d,(close,amount) in zip(dates,obs):
            expected=close*price_factor(c,actions,d)/price_factor(c,actions,dates[-1])
            if amount<=0 or d not in vals or abs(vals[d]-expected)>.001:
                raise ValueError('Check HKEX peer close, volume or share action '+c+' '+d)
        st['adt']=sum(x[1] for x in obs)/20e6
        st['daily']=100*(vals[dates[-1]]/vals[dates[-2]]-1) if dates[-2] in vals else None
    sources=read(root,'peer_desk_sources.json')
    if any(not sources.get(c,'').startswith('https://') for c in codes):raise ValueError('Missing peer source')
    price.update(stocks=list(stocks.values()),sources=sources,profiles=saved['profiles'],groups=saved['groups'],turnover_from=dates[0])
    return price


def refresh_ai_turnover(root,session,quotation):
    # The AI screen uses a single dated HKEX traded value. Peer trades
    # separately requires 20 observations for both legs.
    from market_universe import histories
    from ah_universe_full import broader
    p=Path(root)/'data/ai_chain.json'
    data=json.loads(p.read_text())
    if data['session']>session:return
    codes={r['code'] for r in histories(root)['pairs']+broader(root)}
    def amount(c):return quotation.get(c,[None,None])[1]
    if len(quotation)<1450:raise ValueError('Incomplete HKEX turnover sheet')
    data.update(session=session,url=QUOTES.format(date.fromisoformat(session).strftime('%y%m%d')),
                pairTurnover={c:amount(c) for c in sorted(codes)})
    for row in data['rows']:row['turnover']=amount(row['code'])
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    tmp.replace(p)
