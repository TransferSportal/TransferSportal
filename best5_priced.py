#!/usr/bin/env python3
"""best5_priced.py: build the Best picks card from REAL DraftKings prices.
Why: the model's own card picks the safest line it can find and ignores the price, so its picks land at -900
and cannot be posted. This picks, for each steady player, the rung DraftKings actually offers between
-300 and +100, and keeps it only if the player's record at THAT line holds up.
usage: best5_priced.py nba_all.json nba_lines.json dnb_manual.json OUT.json [--exclude-teams DET,BKN] [--exclude-players "A,B"] [--date YYYY-MM-DD]
Rules (owner's orders): overs only, real DraftKings price from today's file, price no shorter than -300,
no back-to-back teams, no stat the opponent defends well (matchup under 0.96), no do-not-bet names, no injured players, one pick per player, one pick per game,
last 10 at least 8 of 10, last 20 at least 16 of 20, last 40 at least 30 of 40, steady minutes,
no points/threes/combo leg when the spread is 9 or more. At most 5. Fewer is fine. Never pad.
"""
import sys, json, re, datetime as dt
a = sys.argv[1:]
def opt(k, d=''):
    return a[a.index(k) + 1] if k in a else d
ALL, LINES, DNB, OUT = a[0], a[1], a[2], a[3]
ex_teams = {t.strip().upper() for t in opt('--exclude-teams').split(',') if t.strip()}
norm = lambda s: re.sub(r'[^a-z ]', '', s.lower().replace('-', ' ')).strip()
ex_players = {norm(t) for t in opt('--exclude-players').split(',') if t.strip()}
try: ex_players |= {norm(d['name']) for d in json.load(open(DNB))}
except Exception as e: print('dnb file not read:', e)
lines = json.load(open(LINES)); L = {norm(k): v for k, v in lines.get('lines', {}).items()}
date = opt('--date') or lines.get('date')
_A = json.load(open(ALL)); P = _A['players']; DEF = _A.get('defense', {})
IDX = {'pts': 0, 'reb': 1, 'ast': 2, 'fg3': 3}
def val(h, st): return h[0] + h[1] + h[2] if st == 'pra' else h[IDX[st]]
LABEL = {'pts': 'points', 'reb': 'rebounds', 'ast': 'assists', 'fg3': 'threes', 'pra': 'pts + reb + ast'}
FLOOR, CEIL = -300, 100
cands, dropped = [], {}
def drop(why): dropped[why] = dropped.get(why, 0) + 1
nxt_day = (dt.date.fromisoformat(date) + dt.timedelta(days=1)).isoformat()
for x in P:
    nx = x.get('next') or {}; d = str(nx.get('date', ''))
    if not (d.startswith(date + 'T1') or d.startswith(date + 'T2') or d.startswith(nxt_day + 'T0')): continue
    e = L.get(norm(x['name']))
    if not e: drop('no DraftKings line'); continue
    if nx.get('b2b') or x['team'].upper() in ex_teams: drop('back-to-back or excluded team'); continue
    if norm(x['name']) in ex_players: drop('do-not-bet or excluded player'); continue
    if x.get('injury') or x.get('avail', 1) != 1: drop('injury report'); continue
    if (x.get('min_l10') or 0) < 24: drop('under 24 minutes'); continue
    H = x.get('hist') or []
    if len(H) < 20: drop('under 20 games'); continue
    spread = abs(nx.get('spread') or 0); home = 1 if nx.get('home') else 0
    best = None
    for st, ent in e.items():
        if st not in LABEL or not isinstance(ent, dict): continue
        rungs = dict(ent.get('alts') or {})
        if ent.get('line') is not None and ent.get('over') is not None: rungs[str(ent['line'])] = ent['over']
        if st in ('pts', 'fg3', 'pra') and spread >= 9: drop('blowout spread on a scoring leg'); continue
        dd = (DEF.get(str(nx.get('opp')), {}) or {}).get(x.get('grp') or x.get('pos'), {}) or {}
        mu = (sum(dd.get(k, 1.0) for k in ('pts', 'reb', 'ast')) / 3) if st == 'pra' else dd.get(st, 1.0)
        if mu < 0.96: drop('bad matchup for that stat'); continue
        v = [val(h, st) for h in H]; l10, l20, l40 = v[-10:], v[-20:], v[-40:]
        ven = [val(h, st) for h in H if len(h) > 6 and h[6] == home][-10:]
        for ln, pr in rungs.items():
            ln = float(ln)
            if pr is None or pr < FLOOR or pr > CEIL: continue
            h10 = sum(t > ln for t in l10); h20 = sum(t > ln for t in l20); h40 = sum(t > ln for t in l40)
            if h10 < 8 or h20 < 16 or h40 < 0.75 * len(l40): continue
            hv = sum(t > ln for t in ven)
            if len(ven) >= 6 and hv < 0.7 * len(ven): continue
            score = 0.45 * h20 / 20 + 0.30 * h10 / 10 + 0.25 * h40 / len(l40)
            c = {'name': x['name'], 'team': x['team'], 'opp': nx.get('opp'), 'home': bool(home), 'tip': nx.get('date'),
                 'stat': st, 'line': ln, 'pick': f"{int(ln + 0.5)}+ {LABEL[st]}", 'price': pr, 'book': 'DraftKings', 'line_src': 'draftkings',
                 'hit10': h10, 'hit20': h20, 'hit40': h40, 'n40': len(l40), 'venue_hits': hv, 'venue_n': len(ven),
                 'matchup': round(mu, 3), 'last10': l10, 'min_l10': x.get('min_l10'), 'spread': nx.get('spread'), 'pid': x.get('id'), 'score': round(score, 4)}
            if best is None or (c['score'], c['price']) > (best['score'], best['price']): best = c
    if best: cands.append(best)
    else: drop('no rung between -300 and +100 with a strong enough record')
cands.sort(key=lambda c: (c['score'], c['price']), reverse=True)
card, games = [], set()
for c in cands:
    g = frozenset([c['team'], c['opp']])
    if g in games: continue
    games.add(g); card.append(c)
    if len(card) == 5: break
json.dump({'date': date, 'prices_fetched': lines.get('fetched'), 'picks': card, 'bench': [c for c in cands if c not in card][:10], 'dropped': dropped}, open(OUT, 'w'), indent=1)
print('date', date, '| candidates', len(cands), '| card', len(card), '| dropped', dropped)
for c in card: print(f"{c['name']} ({c['team']} vs {c['opp']}) {c['pick']} {c['price']:+d} | L10 {c['hit10']}/10 L20 {c['hit20']}/20 L40 {c['hit40']}/{c['n40']} venue {c['venue_hits']}/{c['venue_n']} min {c['min_l10']} spread {c['spread']} | {c['last10']}")
