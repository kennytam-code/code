"""Keep quotes, classifications and premiums attached to security keys on sort.

Scalar Bloomberg requests live on the immutable Market Data roster. This is
the final native stage; it preserves all history requests and native charts.
"""
import json
import re
import xml.etree.ElementTree as E
from patch_peer_workbook import q
from reflow_monitors import nodes, value, put, sort
from ah_database_links import typed


def apply(parts, sheets, root):
    cfg = json.loads((root / 'data/sort_safe_formulas.json').read_text())
    live = E.fromstring(parts[sheets['IPO Live']])
    market = E.fromstring(parts[sheets['Market Data']])
    ah = E.fromstring(parts[sheets['AH']])
    lc, mc, ac = nodes(live), nodes(market), nodes(ah)
    rows = sorted(int(a[1:]) for a, cell in mc.items()
                  if re.fullmatch(r'A\d+', a) and str(value(cell)).endswith(' HK Equity'))
    lend = max(rows)
    assert len({value(mc[f'A{r}']) for r in rows}) == len(rows)
    live_rows = {value(lc[f'A{r}']): r for r in rows}
    assert set(live_rows) == {value(mc[f'A{r}']) for r in rows}
    for r in rows:
        old_r = live_rows[value(mc[f'A{r}'])]
        date = re.search(r'DATE\(\d+,\d+,\d+\)', mc[f'B{r}'].findtext(q('f'))).group()
        def formula(key):
            return cfg[key].replace('{r}', str(r)).replace('{end}', str(lend)).replace('{ipo}', date)
        prev = typed(mc[f'B{r}'])
        put(market, f'B{r}', v=prev if isinstance(prev, (int, float)) else 'Unavailable',
            f=formula('previous'), style=mc[f'B{r}'].get('s'))
        put(market, f'BV{r}', v=typed(lc[f'D{old_r}']), f=formula('last'), style=lc[f'D{old_r}'].get('s'))
        ret = typed(lc[f'E{old_r}'])
        put(market, f'BW{r}', v=ret if isinstance(ret, (int, float)) else 'Unavailable',
            f=formula('change'), style=lc[f'E{old_r}'].get('s'))
    put(market, 'BV7', v='Current price (HKD)')
    put(market, 'BW7', v='Change vs previous close')
    market.find(q('dimension')).set('ref', f'A1:BW{lend}')
    for r in rows:
        for col, key in [('C', 'classification'), ('D', 'display_last'), ('E', 'display_change')]:
            old = lc[f'{col}{r}']; cached = typed(old)
            if col == 'E' and not isinstance(cached, (int, float)): cached = 'Unavailable'
            f = cfg[key].replace('{r}', str(r)).replace('{end}', str(lend))
            put(live, f'{col}{r}', v=cached, f=f, style=old.get('s'))
    # Sector and subsector returns must use the same immutable source ordering.
    for r in list(range(6, 15)) + list(range(37, 45)):
        for col in ['H', 'I']:
            cell = lc[f'{col}{r}']; f = cell.find(q('f'))
            assert f is not None and f'$E$8:$E${lend}' in f.text
            put(live, f'{col}{r}', v=typed(cell),
                f=f.text.replace(f'$E$8:$E${lend}', f"'Market Data'!$BW$8:$BW${lend}"), style=cell.get('s'))
    ahrows = sorted(int(a[1:]) for a, cell in mc.items()
                    if re.fullmatch(r'P\d+', a) and int(a[1:]) >= 3 and value(cell))
    mend = max(ahrows)
    keys = [str(value(mc[f'P{r}'])).zfill(4) for r in ahrows]
    assert len(keys) == len(set(keys))
    for r in range(8, mend + 6):
        key = str(value(ac[f'C{r}'])).zfill(4)
        assert key in keys
        # A stable H code travels with the sorted record. Every result keys to it.
        put(ah, f'C{r}', v=key, style=ac[f'C{r}'].get('s'))
        for col in ['A', 'B', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L']:
            cell = ac[f'{col}{r}']; f = cell.findtext(q('f'))
            def keyed(match):
                sheet, source_col = match.group(1), match.group(2)
                key_col = 'P' if sheet == 'Market Data' else 'A'
                return (f"INDEX('{sheet}'!${source_col}$3:${source_col}${mend},"
                        f"MATCH(TEXT(VALUE($C{r}),\"0000\"),'{sheet}'!${key_col}$3:${key_col}${mend},0))")
            f = re.sub(r"'(Market Data|AH Delta)'!\$?([A-Z]+)\$?\d+", keyed, f)
            cached = typed(cell)
            if col in ['H', 'I', 'J', 'K', 'L'] and isinstance(cached, str) and re.fullmatch(r'-?\d+(?:\.\d+)?(?:e[+-]?\d+)?', cached, re.I):
                cached = float(cached)
            put(ah, f'{col}{r}', v=cached, f=f, style=cell.get('s'))
    # Reuse the immutable H quote source when both switches are live.
    for r in ahrows:
        cell = mc[f'AD{r}']
        f = cfg['h_quote'].replace('{r}', str(r)).replace('{end}', str(lend))
        cached = typed(cell)
        if isinstance(cached, str) and re.fullmatch(r'\d+(?:\.\d+)?', cached): cached = float(cached)
        put(market, f'AD{r}', v=cached, f=f, style=cell.get('s'))
        a = mc[f'AC{r}']; cached = typed(a)
        if isinstance(cached, str) and re.fullmatch(r'\d+(?:\.\d+)?', cached):
            put(market, f'AC{r}', v=float(cached), f=a.findtext(q('f')), style=a.get('s'))
    for name, doc in [('IPO Live', live), ('Market Data', market), ('AH', ah)]:
        sort(doc)
        parts[sheets[name]] = E.tostring(doc)
