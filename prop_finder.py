#!/usr/bin/env python3
"""prop_finder.py: the research desk. Finds tonight's best props the way the owner picks them:
a strong record over the last 5, 10, 20 and 40 games AT THE LINE DRAFTKINGS ACTUALLY SELLS, plus a matchup to exploit.
usage: prop_finder.py nba_all.json nba_lines.json dnb_manual.json OUT.json [--exclude-teams A,B] [--exclude-players "X,Y"] [--date YYYY-MM-DD]
Writes OUT.json: board (every qualifying prop, best first), best5 (one per player, one per game, price -300 or longer),
watchlist (props that pass on record and matchup but have no DraftKings price in the file, such as assists),
ladder (2 to 5 legs from different games that combine to +100 or longer with the best chance), dropped (why others failed).
Hard rules: overs only, real DraftKings price from today's file, no back-to-back, no do-not-bet names, healthy, 24+ minutes,
last 5 at least 4 of 5, last 10 at least 8 of 10, last 20 at least 15 of 20, last 40 at least 70 percent,
matchup at least 1.03 (the opponent gives up 3 percent more of that stat to his position than average),
no points/threes/combo prop for a team favored or trailing by 9 or more. Never pads: fewer picks is fine.
"""
import sys, json, re, itertools, datetime as dt
a = sys.argv[1:]
def opt(k, d=''): return a[a.index(k) + 1] if k in a else d
ALL, LINES, DNB, OUT = a[0], a[1], a[2], a[3]
norm = lambda s: re.sub(r'\s+(jr|sr|ii|iii|iv)$', '', re.sub(r'[^a-z ]', '', s.lower().replace('-', ' ')).strip()).strip()
ex_teams = {t.strip().upper() for t in opt('--exclude-teams').split(',') if t.strip()}
ex_players = {norm(t) for t in opt('--exclude-players').split(',') if t.strip()}
try: ex_players |= {norm(d['name']) for d in json.load(open(DNB))}
except Exception as e: print('dnb file not read:', e)
lines = json.load(open(LINES)); L = {norm(k): v for k, v in lines.get('lines', {}).items()}
date = opt('--date') or lines.get('date'); nxt = (dt.date.fromisoformat(date) + dt.timedelta(days=1)).isoformat()
A = json.load(open(ALL)); P = A['players']; DEF = A.get('defense', {})
IDX = {'pts': 0, 'reb': 1, 'ast': 2, 'fg3': 3}
LABEL = {'pts': 'points', 'reb': 'rebounds', 'ast': 'assists', 'fg3': 'threes', 'pra': 'pts + reb + ast'}
def val(h, st): return h[0] + h[1] + h[2] if st == 'pra' else h[IDX[st]]
def dec(p): return 1 + (p / 100 if p > 0 else 100 / -p)
def amer(d): return round((d - 1) * 100) if d >= 2 else round(-100 / (d - 1))
MU_MIN, MU_GREAT = 1.03, 1.06
board, watch, dropped = [], [], {}
def drop(w): dropped[w] = dropped.get(w, 0) + 1
for x in P:
    nx = x.get('next') or {}; d = str(nx.get('date', ''))
    if not (d.startswith(date + 'T1') or d.startswith(date + 'T2') or d.startswith(nxt + 'T0')): continue
    e = L.get(norm(x['name'])) or {}
    if not e: drop('no DraftKings line (checked for the watchlist)')
    if nx.get('b2b') or x['team'].upper() in ex_teams: drop('back-to-back or excluded team'); continue
    if norm(x['name']) in ex_players: drop('do-not-bet or excluded player'); continue
    if x.get('injury') or x.get('avail', 1) != 1: drop('injury report'); continue
    if (x.get('min_l10') or 0) < 24: drop('under 24 minutes'); continue
    H = x.get('hist') or []
    if len(H) < 20: drop('under 20 games'); continue
    spread = abs(nx.get('spread') or 0); home = 1 if nx.get('home') else 0
    dd = (DEF.get(str(nx.get('opp')), {}) or {}).get(x.get('grp') or x.get('pos'), {}) or {}
    best = None
    for st in LABEL:  # watchlist: props that pass on record and matchup but have no DraftKings price in the file
        if isinstance(e.get(st), dict): continue
        mu = (sum(dd.get(k, 1.0) for k in ('pts', 'reb', 'ast')) / 3) if st == 'pra' else dd.get(st, 1.0)
        if mu < MU_MIN or (st in ('pts', 'fg3', 'pra') and spread >= 9): continue
        v = [val(h, st) for h in H]; l5, l10, l20, l40 = v[-5:], v[-10:], v[-20:], v[-40:]; top = None
        for t in sorted(set(l20)):
            ln = t - 0.5
            if ln < 0.5: continue
            h5 = sum(q > ln for q in l5); h10 = sum(q > ln for q in l10); h20 = sum(q > ln for q in l20); h40 = sum(q > ln for q in l40)
            if h5 >= 4 and h10 >= 8 and h20 >= 15 and h40 >= 0.70 * len(l40): top = (ln, h5, h10, h20, h40)
        if top and top[0] >= 0.6 * (sum(l10) / len(l10)):
            watch.append({'name': x['name'], 'team': x['team'], 'opp': nx.get('opp'), 'stat': st, 'pick': f"{int(top[0] + 0.5)}+ {LABEL[st]}", 'hit5': top[1], 'hit10': top[2], 'hit20': top[3], 'hit40': top[4], 'n40': len(l40),
                          'matchup': round(mu, 3), 'avg10': round(sum(l10) / len(l10), 1), 'note': 'no DraftKings price in the file: read it off the app before using',
                          'score': round(0.15 * top[1] / 5 + 0.30 * top[2] / 10 + 0.30 * top[3] / 20 + 0.25 * top[4] / len(l40) + (mu - 1) * 1.2, 4)})
    for st, ent in e.items():
        if st not in LABEL or not isinstance(ent, dict): continue
        mu = (sum(dd.get(k, 1.0) for k in ('pts', 'reb', 'ast')) / 3) if st == 'pra' else dd.get(st, 1.0)
        if mu < MU_MIN: drop('matchup not good enough'); continue
        if st in ('pts', 'fg3', 'pra') and spread >= 9: drop('blowout spread on a scoring prop'); continue
        rungs = dict(ent.get('alts') or {})
        if ent.get('line') is not None and ent.get('over') is not None: rungs[str(ent['line'])] = ent['over']
        v = [val(h, st) for h in H]; l5, l10, l20, l40 = v[-5:], v[-10:], v[-20:], v[-40:]
        ven = [val(h, st) for h in H if len(h) > 4 and h[4] == home][-10:]   # h[4] is the home flag (fixed Dec 16: h[6] is not)
        for ln, pr in rungs.items():
            ln = float(ln)
            if pr is None or pr < -450 or pr > 130: continue
            h5 = sum(t > ln for t in l5); h10 = sum(t > ln for t in l10); h20 = sum(t > ln for t in l20); h40 = sum(t > ln for t in l40)
            if h5 < 4 or h10 < 8 or h20 < 15 or h40 < 0.70 * len(l40): continue
            hv = sum(t > ln for t in ven)
            if len(ven) >= 6 and hv < 0.7 * len(ven): continue
            rec = 0.15 * h5 / 5 + 0.30 * h10 / 10 + 0.30 * h20 / 20 + 0.25 * h40 / len(l40)
            p_est = min(0.93, (0.5 * (h20 + 1.5) / 22 + 0.3 * (h10 + 1) / 12 + 0.2 * (h40 + 2) / (len(l40) + 3)) * (1 + (mu - 1) * 0.5))
            implied = 1 / dec(pr)
            score = rec + (mu - 1) * 1.2 + (0.03 if len(ven) >= 6 and hv >= 0.9 * len(ven) else 0)
            cushion = round(sum(l10) / len(l10) - ln, 1)
            c = {'name': x['name'], 'team': x['team'], 'opp': nx.get('opp'), 'home': bool(home), 'tip': nx.get('date'), 'pid': x.get('id'),
                 'stat': st, 'line': ln, 'pick': f"{int(ln + 0.5)}+ {LABEL[st]}", 'price': pr, 'book': 'DraftKings',
                 'hit5': h5, 'hit10': h10, 'hit20': h20, 'hit40': h40, 'n40': len(l40), 'venue_hits': hv, 'venue_n': len(ven),
                 'matchup': round(mu, 3), 'great_matchup': mu >= MU_GREAT, 'avg10': round(sum(l10) / len(l10), 1), 'cushion': cushion,
                 'last10': l10, 'min_l10': x.get('min_l10'), 'spread': nx.get('spread'), 'teammates_out': x.get('teammates_out') or [],
                 'p_est': round(p_est, 3), 'implied': round(implied, 3), 'edge': round(p_est - implied, 3), 'score': round(score, 4)}
            c['why'] = (f"{h5} of his last 5, {h10} of 10, {h20} of 20 and {h40} of {len(l40)}. "
                        f"{nx.get('opp')} gives up {round((mu - 1) * 100)} percent more {LABEL[st]} than average to his position. "
                        f"{hv} of {len(ven)} {'at home' if home else 'on the road'}. Averaging {c['avg10']} over his last 10.")
            if best is None or (c['score'] + 0.5 * c['edge']) > (best['score'] + 0.5 * best['edge']): best = c
    if best: board.append(best)
    else: drop('no priced line with a strong enough record and matchup')
board.sort(key=lambda c: c['score'] + 0.5 * c['edge'], reverse=True)
watch.sort(key=lambda c: c['score'], reverse=True); watch = watch[:15]
def one_per_game(cs, n, floor):
    out, games = [], set()
    for c in cs:
        g = frozenset([c['team'], c['opp']])
        if g in games or c['price'] < floor: continue
        games.add(g); out.append(c)
        if len(out) == n: break
    return out
best5 = one_per_game(board, 5, -300)
pool = one_per_game(board, 12, -450); ladder = None
for k in (2, 3, 4, 5):
    for combo in itertools.combinations(pool, k):
        dprod = 1.0; pprod = 1.0
        for c in combo: dprod *= dec(c['price']); pprod *= c['p_est']
        if dprod >= 2.0 and (ladder is None or pprod > ladder['p']): ladder = {'legs': list(combo), 'decimal': round(dprod, 3), 'combined': amer(dprod), 'p': round(pprod, 3)}
json.dump({'date': date, 'prices_fetched': lines.get('fetched'), 'board': board, 'watchlist': watch, 'best5': best5, 'ladder': ladder, 'dropped': dropped}, open(OUT, 'w'), indent=1)
def show(c): return f"{c['name']} ({c['team']} {'vs' if c['home'] else 'at'} {c['opp']}) {c['pick']} {c['price']:+d} | L5 {c['hit5']}/5 L10 {c['hit10']}/10 L20 {c['hit20']}/20 L40 {c['hit40']}/{c['n40']} | matchup {c['matchup']} | venue {c['venue_hits']}/{c['venue_n']} | edge {c['edge']:+.3f}"
print('date', date, '| board', len(board), '| dropped', dropped)
print('BOARD'); [print(' ', show(c)) for c in board[:15]]
print('BEST5'); [print(' ', show(c)) for c in best5]
print('WATCHLIST (no price in file)'); [print('  ', w['name'], w['team'], 'vs', w['opp'], w['pick'], f"L5 {w['hit5']}/5 L10 {w['hit10']}/10 L20 {w['hit20']}/20 L40 {w['hit40']}/{w['n40']}", 'matchup', w['matchup'], 'avg', w['avg10']) for w in watch]
print('LADDER', (ladder or {}).get('combined'), (ladder or {}).get('p')); [print(' ', show(c)) for c in (ladder or {}).get('legs', [])]
