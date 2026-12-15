#!/usr/bin/env python3
"""research_depth.py: the second look every prop gets before it is posted.

Owner's order, Dec 15: every pick weighs, on top of hit rate and position matchup:
  1. chances      shots, threes and free throws attempted, and per-30-minute rates
  2. full minutes the record only in games where he played close to his normal minutes
  3. the floor    his worst result in recent full-minute games, against the line
  4. head to head every game against tonight's opponent, this season and last, game by game
  5. defense      how tonight's opponent defends each play type and each shot zone (nba_defense_depth.json)

Usage:
  research_depth.py nba_all.json PROPS.json OUT.json [nba_defense_depth.json]
PROPS.json is prop_finder.py output (board / best5 / ladder lists) or a plain list of
  {"name": "...", "stat": "pts|reb|ast|fg3|pra|pr|pa|ra", "line": 17.5}
A line is the sportsbook number (17.5 means 18+). Whole numbers are read as N+.
Game logs come from ESPN's public gamelog feed. Nothing here invents a number: a field that
cannot be computed is null and the prop gets the flag 'no game log'.
"""
import sys, json, datetime as dt, statistics as st, urllib.request

SEASONS = (2027, 2026)
STAT = {'pts': lambda r: r['pts'], 'reb': lambda r: r['reb'], 'ast': lambda r: r['ast'], 'fg3': lambda r: r['tpm'],
        'pra': lambda r: r['pts'] + r['reb'] + r['ast'], 'pr': lambda r: r['pts'] + r['reb'],
        'pa': lambda r: r['pts'] + r['ast'], 'ra': lambda r: r['reb'] + r['ast']}
SHOT_STATS = {'pts', 'pra', 'pr', 'pa', 'fg3'}


def gamelog(pid, season):
    url = f'https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{pid}/gamelog?season={season}'
    j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30))
    lab = j.get('labels') or j.get('names') or []
    ev = j.get('events', {}); rows = []
    for stp in j.get('seasonTypes', []):
        if 'Regular' not in stp.get('displayName', ''): continue
        for c in stp.get('categories', []):
            for e in c.get('events', []):
                m = ev.get(e['eventId'], {}); s = dict(zip(lab, e['stats']))
                def pair(x):
                    a = str(x).split('-'); return (int(a[0]), int(a[1])) if len(a) == 2 else (0, 0)
                try:
                    d = (dt.datetime.fromisoformat(m['gameDate'].replace('Z', '+00:00')) - dt.timedelta(hours=5)).date().isoformat()
                    fg, tp, ft = pair(s.get('FG')), pair(s.get('3PT')), pair(s.get('FT'))
                    rows.append(dict(d=d, season=season, opp=(m.get('opponent') or {}).get('abbreviation'), min=float(s.get('MIN') or 0),
                                     fga=fg[1], tpa=tp[1], tpm=tp[0], fta=ft[1], reb=int(s.get('REB') or 0),
                                     ast=int(s.get('AST') or 0), pts=int(s.get('PTS') or 0)))
                except Exception:
                    continue
    rows.sort(key=lambda r: r['d']); return rows


def rec(vals, need, n):
    v = vals[-n:]; return [sum(1 for x in v if x >= need), len(v)]


def depth(player, stat, line, defense):
    need = int(line + 0.5) if line != int(line) else int(line)
    out = {'name': player['name'], 'stat': stat, 'line': line, 'need': need, 'flags': []}
    nx = player.get('next') or {}; opp = str(nx.get('opp') or '')
    out['opp'] = opp; out['rest_days'] = nx.get('rest_days'); out['b2b'] = bool(nx.get('b2b'))
    try:
        logs = {s: gamelog(player['id'], s) for s in SEASONS}
    except Exception as ex:
        out['flags'].append('no game log'); out['error'] = str(ex)[:120]; return out
    cur = logs[SEASONS[0]]; f = STAT[stat]
    if len(cur) < 5:
        out['flags'].append('no game log'); return out
    vals = [f(r) for r in cur]
    out['record'] = {'l5': rec(vals, need, 5), 'l10': rec(vals, need, 10), 'l20': rec(vals, need, 20), 'season': rec(vals, need, 999)}
    out['last10'] = vals[-10:]
    # full-minutes record: games at 75%+ of his normal (median last 10) minutes
    med = st.median([r['min'] for r in cur[-10:]]); thr = round(0.75 * med, 1)
    full = [r for r in cur if r['min'] >= thr]; fv = [f(r) for r in full]
    short10 = [r for r in cur[-10:] if r['min'] < thr]
    out['minutes'] = {'normal': round(med, 1), 'full_game_is': thr, 'short_games_last10': len(short10),
                      'full_record': {'l10': rec(fv, need, 10), 'l20': rec(fv, need, 20), 'season': rec(fv, need, 999)}}
    out['floor'] = {'l10': min(fv[-10:]) if fv else None, 'l20': min(fv[-20:]) if fv else None}
    if fv: out['floor']['cushion_l10'] = out['floor']['l10'] - need
    # chances
    def avg(k, n):
        s = cur[-n:]; return round(sum(r[k] for r in s) / len(s), 1)
    def per30(n):
        s = cur[-n:]; m = sum(r['min'] for r in s) or 1; return round(30 * sum(f(r) for r in s) / m, 1)
    out['chances'] = {w: {'fga': avg('fga', n), 'tpa': avg('tpa', n), 'fta': avg('fta', n), 'min': avg('min', n), 'stat_per30': per30(n)}
                      for w, n in (('l5', 5), ('l10', 10), ('l20', 20), ('season', 999))}
    # head to head, game by game, both seasons
    h = [r for s in SEASONS for r in logs[s] if str(r['opp']).upper() == opp.upper() or {str(r['opp']).upper(), opp.upper()} <= {'SA', 'SAS'}
         or {str(r['opp']).upper(), opp.upper()} <= {'GS', 'GSW'} or {str(r['opp']).upper(), opp.upper()} <= {'NO', 'NOP'}
         or {str(r['opp']).upper(), opp.upper()} <= {'NY', 'NYK'} or {str(r['opp']).upper(), opp.upper()} <= {'UTAH', 'UTA'}
         or {str(r['opp']).upper(), opp.upper()} <= {'WSH', 'WAS'}]
    h.sort(key=lambda r: r['d'])
    out['h2h'] = {'games': [{'d': r['d'], 'min': r['min'], 'value': f(r)} for r in h], 'hits': sum(1 for r in h if f(r) >= need), 'n': len(h)}
    # opponent defense depth (team level): play types and shot zones, rank 1 = toughest, 30 = softest
    if defense:
        pt = {k: v.get(opp) for k, v in defense.get('playtype', {}).items() if v.get(opp)}
        zn = defense.get('zone', {}).get(opp) or {}
        out['defense'] = {'playtype': pt, 'zone': zn,
                          'soft': sorted([k for k, v in pt.items() if v['rank'] >= 24] + ['zone:' + z for z, v in zn.items() if v.get('rank', 0) >= 24]),
                          'tough': sorted([k for k, v in pt.items() if v['rank'] <= 6] + ['zone:' + z for z, v in zn.items() if v.get('rank', 99) <= 6])}
    # flags: each one is a reason to drop the leg or pick a lower line
    fl = out['flags']
    if out['floor'].get('cushion_l10') is not None and out['floor']['cushion_l10'] < 0: fl.append('missed in a full-minutes game in his last 10')
    elif out['floor'].get('cushion_l10') == 0: fl.append('no cushion: landed exactly on the line in his last 10')
    if len(short10) >= 2: fl.append('minutes risk: 2+ short games in his last 10')
    if out['h2h']['n'] >= 3 and out['h2h']['hits'] / out['h2h']['n'] < 0.6: fl.append('weak history against this opponent')
    if stat in SHOT_STATS and out['chances']['l5']['fga'] < 0.85 * out['chances']['season']['fga']: fl.append('shot attempts falling')
    if out['chances']['l5']['min'] < 0.9 * out['chances']['season']['min']: fl.append('minutes falling')
    if out['b2b']: fl.append('back-to-back')
    out['verdict'] = 'drop' if len(fl) >= 2 else ('caution' if fl else 'clean')
    return out


def main():
    allf, propsf, outf = sys.argv[1:4]
    defense = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
    players = {p['name']: p for p in json.load(open(allf))['players']}
    raw = json.load(open(propsf)); props = []
    if isinstance(raw, dict):
        for k in ('ladder', 'best5', 'board', 'watchlist', 'props'):
            v = raw.get(k)
            if isinstance(v, dict): v = v.get('legs') or v.get('picks') or []
            props += [x for x in (v or []) if isinstance(x, dict)]
    else:
        props = raw
    seen = set(); res = []
    for p in props:
        name = p.get('name') or p.get('player'); stat = p.get('stat'); line = p.get('line')
        if not name or stat not in STAT or line is None or (name, stat, line) in seen: continue
        seen.add((name, stat, line))
        if name not in players:
            res.append({'name': name, 'stat': stat, 'line': line, 'flags': ['not in nba_all.json'], 'verdict': 'drop'}); continue
        res.append(depth(players[name], stat, float(line), defense))
    json.dump({'made': dt.datetime.now(dt.timezone.utc).isoformat(), 'props': res}, open(outf, 'w'), indent=1)
    for r in res:
        rc = r.get('record', {})
        print(f"{r.get('verdict', '?'):8} {r['name']} {r.get('need')}+ {r['stat']} | l10 {rc.get('l10')} season {rc.get('season')} | floor {r.get('floor', {}).get('l10')} | "
              f"h2h {r.get('h2h', {}).get('hits')}/{r.get('h2h', {}).get('n')} | {'; '.join(r['flags']) or 'no flags'}")


if __name__ == '__main__':
    main()
