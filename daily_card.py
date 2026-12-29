#!/usr/bin/env python3
"""daily_card.py: makes sure there is something true to post every day there are NBA games.
usage: daily_card.py nba_all.json nba_lines.json dnb_manual.json nba_depth.json OUT.json [--date YYYY-MM-DD] [--now ISO_UTC]
Prices come FIRST: it only looks at overs DraftKings really sells between -300 and -110 today, then applies the owner's filters.
Writes OUT.json:
  picks    up to 5 props, one per player, one per game (last 10 at least 8, last 20 at least 14, last 5 at least 3, 24+ minutes,
           no back-to-back, no injury, not on the do-not-bet list, no scoring prop with a 9+ spread, matchup at least 0.95,
           second look is not 'drop'). Fewer than 3 means no Best post.
  streaks  up to 5 real streaks, no price, not picks: 9 or 10 of the last 10 at a round number. For the 'Hot streaks' post.
  dropped  why the rest failed
"""
import sys, json, re, datetime as dt
from nba_depth import look
a = sys.argv[1:]
opt = lambda k, d='': a[a.index(k) + 1] if k in a else d
def norm(s):
    s = re.sub(r'[^a-z ]', '', s.lower().replace('-', ' ')); return re.sub(r'\s+(jr|sr|ii|iii|iv)$', '', s.strip()).strip()
A = json.load(open(a[0])); lines = json.load(open(a[1])); dep = json.load(open(a[3])).get('players', {})
dnb = {norm(d['name']) for d in json.load(open(a[2]))}
date = opt('--date') or lines.get('date'); now = dt.datetime.fromisoformat(opt('--now')) if opt('--now') else dt.datetime.now(dt.timezone.utc)
L = {norm(k): v for k, v in lines.get('lines', {}).items()} if lines.get('date') == date else {}
DEF = A.get('defense', {}); IDX = {'pts': 0, 'reb': 1, 'ast': 2, 'fg3': 3}
LAB = {'pts': 'points', 'reb': 'rebounds', 'ast': 'assists', 'fg3': 'threes', 'pra': 'pts + reb + ast'}
val = lambda h, st: h[0] + h[1] + h[2] if st == 'pra' else h[IDX[st]]
dropped = {}; cand = []; streaks = []
def drop(w): dropped[w] = dropped.get(w, 0) + 1
for x in A['players']:
    nx = x.get('next') or {}
    try: tip = dt.datetime.fromisoformat(str(nx.get('date')).replace('Z', '+00:00'))
    except ValueError: continue
    if (tip - dt.timedelta(hours=5)).date().isoformat() != date: continue
    if tip <= now + dt.timedelta(minutes=20): drop('game started or about to'); continue
    if nx.get('b2b'): drop('back-to-back'); continue
    if norm(x['name']) in dnb: drop('do-not-bet'); continue
    if x.get('injury') or x.get('avail', 1) != 1: drop('injury report'); continue
    if (x.get('min_l10') or 0) < 24: drop('under 24 minutes'); continue
    H = x.get('hist') or []          # oldest first
    if len(H) < 20: drop('under 20 games'); continue
    dd = (DEF.get(str(nx.get('opp')), {}) or {}).get(x.get('grp') or x.get('pos'), {}) or {}; spread = abs(nx.get('spread') or 0)
    base = {'name': x['name'], 'team': x['team'], 'opp': nx.get('opp'), 'home': bool(nx.get('home')), 'tip': nx.get('date'), 'pid': str(x.get('id'))}
    # streaks
    top = None
    for st, marks in (('pts', (30, 25, 20, 15)), ('reb', (12, 10, 8)), ('ast', (10, 8, 6)), ('fg3', (4, 3, 2))):
        for i, t in enumerate(marks):
            n = sum(val(h, st) >= t for h in H[-10:])
            if n >= 9:
                sc = (len(marks) - i) / len(marks) + (0.15 if n == 10 else 0)
                if top is None or sc > top['score']: top = {**base, 'stat': st, 'pick': f'{t}+ {LAB[st]}', 'hits': n, 'score': round(sc, 3)}
                break
    if top: streaks.append(top)
    # picks
    best = None
    for st, ent in (L.get(norm(x['name'])) or {}).items():
        if st not in LAB or not isinstance(ent, dict): continue
        if st in ('pts', 'fg3', 'pra') and spread >= 9: continue
        mu = (sum(dd.get(k, 1.0) for k in ('pts', 'reb', 'ast')) / 3) if st == 'pra' else dd.get(st, 1.0)
        if mu < 0.95: continue
        rungs = dict(ent.get('alts') or {})
        if ent.get('line') is not None and ent.get('over') is not None: rungs[str(ent['line'])] = ent['over']
        for ln, pr in rungs.items():
            ln = float(ln)
            if pr is None or not (-300 <= pr <= -110): continue
            v = [val(h, st) > ln for h in H]; h5, h10, h20 = sum(v[-5:]), sum(v[-10:]), sum(v[-20:])
            if h10 < 8 or h20 < 14 or h5 < 3: continue
            lk = look(dep.get(base['pid']), st, ln)
            if not lk or lk['verdict'] == 'drop': drop('second look: drop or no log'); continue
            imp = -pr / (-pr + 100); est = 0.6 * h20 / 20 + 0.4 * h10 / 10
            sc = est - imp + (mu - 1) * 0.5 + (0.03 if lk['verdict'] == 'clean' else 0)
            c = {**base, 'stat': st, 'line': ln, 'pick': f'{int(ln + 0.5)}+ {LAB[st]}', 'price': pr, 'hit5': h5, 'hit10': h10, 'hit20': h20,
                 'matchup': round(mu, 3), 'verdict': lk['verdict'], 'flags': lk['flags'], 'h2h': lk['h2h'], 'score': round(sc, 4)}
            if best is None or c['score'] > best['score']: best = c
    if best: cand.append(best)
def pick(cs, n, per):
    out, g = [], {}
    for c in sorted(cs, key=lambda c: -c['score']):
        k = tuple(sorted([str(c['team']), str(c['opp'])]))
        if g.get(k, 0) >= per: continue
        g[k] = g.get(k, 0) + 1; out.append(c)
        if len(out) == n: break
    return out
out = {'date': date, 'prices_fetched': lines.get('fetched'), 'priced_today': bool(L), 'picks': pick(cand, 5, 1), 'streaks': pick(streaks, 5, 2), 'pool': len(cand), 'dropped': dropped}
json.dump(out, open(a[4], 'w'), indent=1)
print(date, 'picks', len(out['picks']), 'streaks', len(out['streaks']), 'pool', len(cand), dropped)
for c in out['picks']: print(' PICK', c['name'], c['team'], 'v', c['opp'], c['pick'], c['price'], f"{c['hit10']}/10 {c['hit20']}/20", c['verdict'], c['flags'])
for c in out['streaks']: print(' STREAK', c['name'], c['team'], 'v', c['opp'], c['pick'], f"{c['hits']}/10")
