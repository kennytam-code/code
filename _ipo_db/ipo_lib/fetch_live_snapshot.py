"""Small public closing-quote snapshot for the seven-year monitor only.

No quote from this source overwrites IPO terms, historical returns or
Bloomberg valuation fields. Bloomberg mode remains a direct terminal pull.
"""
import json,re,math
from datetime import datetime
from pathlib import Path
import requests
from market_universe import load

ROOT=Path(__file__).resolve().parent.parent

def hkex_url(asof):
 return 'https://www.hkex.com.hk/eng/stat/smstat/dayquot/d'+asof[2:].replace('-','')+'e.htm'

def verify_session(result, content):
 """Repeated marks can carry today's timestamps even under suspension."""
 import html
 day=result['asof']
 if '/'+day[2:].replace('-','') not in content[:2400]:
  raise ValueError('Date mismatch in HKEX bulletin')
 raw=html.unescape(re.sub('<[^>]*>', '', content.replace('\r','')))
 if 'PRV.CLO.' not in raw or 'SHARES TRADED' not in raw:
  raise ValueError('HKEX quotation columns missing')
 rows=re.findall(r'^. *(\d{1,5}) .{1,23}? +HKD +([-0-9.]+) +\S+ +\S+ +[\d,-]+ *\n +([0-9.]+) ',raw,re.M)
 closes={c.zfill(4):float(px) for c,prev,px in rows if float(px)>0}
 halted={c.zfill(4) for c in re.findall(r'^. *(\d{1,5}) .{1,22}? +HKD +TRADING SUSPENDED',raw,re.M)}
 if len(closes)<900:raise ValueError('Incomplete HKEX quotation file')
 withheld={}; quotes=result['quotes']
 for c,v in list(quotes.items()):
  if v['quote_time'][:10]!=day:continue
  if c in halted:reason='Trading suspended'
  elif c not in closes:reason='No confirmed HKD close'
  elif not math.isclose(v['last'],closes[c],abs_tol=1e-7):reason='Price differs from HKEX'
  else:continue
  withheld[c]={'reason':reason,'observation':quotes.pop(c)}
 result['hkex_close_review']={'asof':day,'source':hkex_url(day),'withheld':withheld}
 return result

def checked_snapshot(session,result):
 # Stream only the stock quotation section, not the entire trading log.
 with session.get(hkex_url(result['asof']),stream=True,timeout=20)as response:
  response.raise_for_status()
  buf=bytearray()
  for block in response.iter_content(65536):
   buf.extend(block)
   if len(buf)>=1500000:break
 return verify_session(result,buf.decode('latin1'))
def refresh(root=ROOT):
 root=Path(root);roster={str(d['code']).zfill(4):d for d in load(root)};codes=sorted(roster)
 quotes={};errors=[];session=requests.Session()
 for start in range(0,len(codes),60):
  batch=codes[start:start+60];url='https://qt.gtimg.cn/q='+','.join('hk'+c.zfill(5) for c in batch)
  try:
   response=session.get(url,timeout=25);response.raise_for_status();response.encoding='gb18030'
   for ticker,raw in re.findall(r'v_hk(\d+)="([^"]*)"',response.text):
    fields=raw.split('~');code=str(int(ticker)).zfill(4)
    if code not in batch or len(fields)<33 or fields[2]!=ticker:continue
    price,previous=float(fields[3]),float(fields[4]);stamp=datetime.strptime(fields[30],'%Y/%m/%d %H:%M:%S')
    if not all(math.isfinite(x) and x>0 for x in [price,previous]):continue
    # Stale/suspended names keep their dated price but do not enter today's mean.
    debut=stamp.date().isoformat()<=roster[code]['ipo_date'][:10]
    quotes[code]={'last':price,'previous_close':None if debut else previous,'quote_time':stamp.isoformat(sep=' '),'source':'Tencent HK quote'}
    if debut:quotes[code]['reference_note']='IPO day: provider reference is the offer price, not a previous trading close'
  except (requests.RequestException,ValueError) as exc:errors.append({'codes':batch,'error':str(exc)})
 asof=max((v['quote_time'][:10] for v in quotes.values()),default=None)
 if not quotes:raise RuntimeError('No validated public closing quotes; retained prior snapshot')
 result={'asof':asof,'timezone':'Asia/Hong_Kong','source':'https://qt.gtimg.cn/','quotes':quotes,'requested':len(codes),'missing':sorted(set(codes)-set(quotes)),'request_errors':errors}
 try:checked_snapshot(session,result)
 except (requests.RequestException,ValueError) as exc:
  existing=root/'data/live_snapshot.json'
  if not existing.exists():raise
  print('HKEX close check unavailable. Prior dated snapshot retained.',str(exc)[:100])
  return json.loads(existing.read_text())
 (root/'data/live_snapshot.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')))
 print(f'Live monitor snapshot: {len(quotes)}/{len(codes)} validated quotes, {asof}; {len(errors)} failed batches')
 return result

if __name__=='__main__':refresh()
