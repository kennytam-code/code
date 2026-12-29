"""Primary-filed A/H entitlement dates; never infer a class ratio from prices."""
import json
from pathlib import Path
from corp_actions import load_actions

ROOT = Path(__file__).resolve().parent.parent

def review_for(code, root=None):
    root = Path(root or ROOT)
    path = root / 'data/ah_entitlement_reviews.json'
    if not path.exists():
        return None
    review = json.loads(path.read_text())['pairs'].get(code)
    if not review:
        return None
    actions = load_actions(root).get(code, [])
    # A newly detected action invalidates this historical exception until its
    # class dates and ratio have also been reviewed.
    events=review.get('events',[review])
    if any(not any(a['date'] == e['h_ex_date'] and abs(a['ratio'] - e['ratio']) < 1e-10 for e in events) for a in actions):
        return None
    return review

def comparable(review, h_date, a_date):
    if not review:
        return True
    return bool(h_date and a_date) and all((h_date >= e['h_ex_date']) == (a_date >= e['a_ex_date']) for e in review.get('events',[review]))

def share_multiplier(review, day, leg):
    """Shares held per original share after verified non-cash events."""
    result=1.0
    for event in review.get('events',[review]) if review else []:
        if day and day>=event[leg+'_ex_date']:result*=event['ratio']
    return result

def adjusted_premium(review, point):
    """Premium on the common capital-entitlement basis, with no price fitting."""
    return point[2]*point[3]/point[1]*share_multiplier(review,point[5],'a')/share_multiplier(review,point[0],'h')-1

def chart_review(code, record, root=None):
    review = review_for(code, root)
    if not review or not comparable(review, record.get('latest_date'), record.get('latest_a_date')):
        return None
    return review


# Full trading closures from the exchange notices. Keep half days. Amend
# the dated list when HKEX and SSE release the next year's notices.
# HKEX SEHK CT/075/2025, CT/077/2026. SSE 10802507, 10841920.
CLOSURES={
    2026:('0101 0217 0218 0219 0403 0406 0407 0501 0525 0619 0701 1001 1019 1225',
          '0101 0102 0216 0217 0218 0219 0220 0223 0406 0501 0504 0505 0619 0925 1001 1002 1005 1006 1007'),
    2027:('0101 0208 0209 0326 0329 0405 0513 0609 0701 0916 1001 1008 1227',
          '0101 0205 0208 0209 0210 0211 0212 0405 0503 0504 0505 0609 0915 1001 1004 1005 1006 1007')
}

def joint_session(day):
    """Latest scheduled trading day on or before a calendar target."""
    from datetime import timedelta
    while day.weekday() >= 5 or any(day.strftime("%m%d") in market.split()
                                    for market in CLOSURES.get(day.year, ())):
        day -= timedelta(days=1)
    return day


def same_close(p):
    """A premium on date t requires H, A and HKD per CNY from t."""
    from math import isfinite
    return bool(p and len(p)>=7 and p[0]==p[5]==p[6] and
                all(isinstance(x,(int,float)) and isfinite(x) and x>0 for x in p[1:4]))
