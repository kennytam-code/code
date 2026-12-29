"""Market-wide monitor. Older H lines never enter the IPO or Live population."""
from datetime import date,timedelta
from pathlib import Path
from calendar import monthrange
import json
from refresh_ah_history import aligned_append,asof
from ah_basis import adjusted_premium,review_for,joint_session,same_close
from market_universe import histories

def marks(r,root):
    rv=review_for(r['code'],root)
    valid=r['history'];hs=r['h_history']
    if not valid or not hs or not same_close(valid[-1]) or valid[-1][0]!=hs[-1][0]:return [None]*4
    day=date.fromisoformat(valid[-1][0]);m=day.month-1 or 12;y=day.year-int(m==12)
    month=date(y,m,min(day.day,monthrange(y,m)[1]))
    out=[adjusted_premium(rv,valid[-1])]
    for target in (day-timedelta(days=1),day-timedelta(days=7),month):
        expected=joint_session(target).isoformat()
        p=asof(valid,expected)
        out.append(adjusted_premium(rv,p) if same_close(p) and p[0]==expected else None)
    return out

def broader(root):
    p=Path(root)/'data/ah_extended.json'
    return json.loads(p.read_text())['pairs'] if p.exists() else []

def refresh(root,get,cutoff):
    """Daily updater for the non-IPO cohort. Every saved row retains its actual date."""
    root=Path(root);p=root/'data/ah_extended.json'
    if not p.exists():return
    info=json.loads(p.read_text());fx=json.loads((root/'data/ah_study_cache/cnyhkd.json').read_text())
    from refresh_ah_history import kline
    for r in info['pairs']:
        c=r['code'];a,v=r['a_code'].split('.')
        if r['latest_date']>=cutoff:continue
        for key,sym in [('h_history','hk'+c.zfill(5)),('a_history',('sh' if v=='SS' else 'sz')+a)]:
            obs,_,_=kline(sym,r[key][-1][0],cutoff,get)
            r[key].extend([dt,px] for dt,px,*_ in obs if dt>r[key][-1][0])
        r['history']=aligned_append(r['history'],r['h_history'],r['a_history'],fx)
        finish(r)
    info['asof']=max(r['latest_date'] for r in info['pairs'])
    p.with_suffix('.tmp').write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')))
    p.with_suffix('.tmp').replace(p)

def finish(r):
    dt,h,a,fx,p,ad,fd=r['history'][-1]
    r.update(latest_date=dt,latest_h_date=r['h_history'][-1][0],latest_a_date=ad,latest_fx_date=fd,
             latest_h_hkd=h,latest_a_cny=a,latest_fx=fx,latest_premium_pct=100*p)

def trend(r,csi):
    return [[d,a,csi[d]] for d,a in r['a_history'] if d in csi]
