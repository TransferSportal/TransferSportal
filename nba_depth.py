#!/usr/bin/env python3
"""nba_depth.py: the second look, computed for every player with a game tonight.

Owner's order, Dec 15 2026. Hit rate and position matchup are not enough, so the daily run also saves, per player:
  rows     this season's games: [date, minutes, FGA, 3PA, FTA, points, rebounds, assists, threes made]
  h2h      every game against tonight's opponent, this season and last, same shape
  minutes  his normal minutes (median of the last 10) and what counts as a full game (75 percent of that)
  chances  shots, threes, free throws and minutes per game over the last 5, 10, 20 and season
  def      where tonight's opponent ranks by play type and shot zone (nba_defense_depth.json; 1 toughest, 30 softest)

look(d, stat, line) turns that into the record in full-minutes games, the floor, the cushion against the line,
the head-to-head record, the flags and a verdict (clean, caution or drop). nba_picks.py uses it to mark down or
drop a prop before it reaches the card or the Ladder pool; the site shows it on the player card.

Writes nba_depth.json. If ESPN cannot be reached the old file is kept, and everything downstream treats a player
with no entry as 'no second look' (no penalty, no flags), never as a pass.
"""
import json, pathlib, sys, datetime as dt, statistics, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).parent
MIN_MINUTES = 18.0          # players under this are not prop candidates
FULL_SHARE = 0.75           # a full game is 75 percent of his normal minutes
ALIAS = {"SAS": "SA", "GSW": "GS", "NOP": "NO", "NYK": "NY", "UTA": "UTAH", "WAS": "WSH"}
STAT = {"pts": lambda r: r[5], "reb": lambda r: r[6], "ast": lambda r: r[7], "fg3": lambda r: r[8],
        "pra": lambda r: r[5] + r[6] + r[7], "pr": lambda r: r[5] + r[6], "pa": lambda r: r[5] + r[7], "ra": lambda r: r[6] + r[7]}
SHOT_STATS = {"pts", "pra", "pr", "pa", "fg3"}


def _team(a):
    a = str(a or "").upper()
    return ALIAS.get(a, a)


def gamelog(pid, season):
    """One season of one player's regular-season games from ESPN's public gamelog feed, oldest first."""
    url = f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{pid}/gamelog?season={season}"
    j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))
    lab = j.get("labels") or j.get("names") or []
    ev = j.get("events", {})
    rows = []
    for stp in j.get("seasonTypes", []):
        if "Regular" not in stp.get("displayName", ""):
            continue
        for c in stp.get("categories", []):
            for e in c.get("events", []):
                m = ev.get(e["eventId"], {})
                s = dict(zip(lab, e["stats"]))
                try:
                    d = (dt.datetime.fromisoformat(m["gameDate"].replace("Z", "+00:00")) - dt.timedelta(hours=5)).date().isoformat()
                    att = lambda x: int(str(x).split("-")[1])
                    made = lambda x: int(str(x).split("-")[0])
                    rows.append([d, float(s.get("MIN") or 0), att(s["FG"]), att(s["3PT"]), att(s["FT"]), int(s["PTS"]),
                                 int(s["REB"]), int(s["AST"]), made(s["3PT"]), _team((m.get("opponent") or {}).get("abbreviation"))])
                except Exception:
                    continue
    rows.sort(key=lambda r: r[0])
    return rows


def _avg(rows, i, n):
    s = rows[-n:]
    return round(sum(r[i] for r in s) / len(s), 1) if s else None


def material(p, season, defense):
    """Everything saved for one player. Raises if ESPN has no usable log."""
    cur = gamelog(p["id"], season)
    if len(cur) < 5:
        raise ValueError("fewer than 5 games")
    prev = gamelog(p["id"], season - 1)
    nx = p.get("next") or {}
    opp = _team(nx.get("opp"))
    med = statistics.median([r[1] for r in cur[-10:]])
    full = round(FULL_SHARE * med, 1)
    out = {"name": p["name"], "opp": opp, "normal_min": round(med, 1), "full_min": full,
           "short10": sum(1 for r in cur[-10:] if r[1] < full),
           "rows": [r[:9] for r in cur],
           "h2h": [r[:9] for r in prev + cur if r[9] == opp],
           "chances": {w: {"fga": _avg(cur, 2, n), "tpa": _avg(cur, 3, n), "fta": _avg(cur, 4, n), "min": _avg(cur, 1, n)}
                       for w, n in (("l5", 5), ("l10", 10), ("l20", 20), ("season", 999))}}
    if defense and opp:
        pt = {k: v[opp]["rank"] for k, v in (defense.get("playtype") or {}).items() if opp in v}
        zn = {z: v["rank"] for z, v in ((defense.get("zone") or {}).get(opp) or {}).items() if "rank" in v}
        out["def"] = {"playtype": pt, "zone": zn,
                      "soft": sorted([k for k, r in pt.items() if r >= 24] + ["zone:" + z for z, r in zn.items() if r >= 24]),
                      "tough": sorted([k for k, r in pt.items() if r <= 6] + ["zone:" + z for z, r in zn.items() if r <= 6])}
    return out


def look(d, stat, line):
    """The second look at one prop. d is a player's entry from nba_depth.json; line is the book number (17.5 = 18+).
    Returns None when there is nothing to judge with."""
    if not d or stat not in STAT or not d.get("rows"):
        return None
    f = STAT[stat]
    need = int(line + 0.5) if line != int(line) else int(line)
    rows = d["rows"]
    full = [r for r in rows if r[1] >= d["full_min"]]
    fv = [f(r) for r in full]
    if not fv:
        return None
    rec = lambda vals, n: [sum(1 for x in vals[-n:] if x >= need), len(vals[-n:])]
    h = d.get("h2h") or []
    out = {"need": need, "full10": rec(fv, 10), "full20": rec(fv, 20), "full_season": rec(fv, 999),
           "floor10": min(fv[-10:]), "floor20": min(fv[-20:]), "cushion": min(fv[-10:]) - need,
           "h2h": [sum(1 for r in h if f(r) >= need), len(h)], "flags": []}
    fl = out["flags"]
    if out["cushion"] < 0:
        fl.append("missed in a full-minutes game in his last 10")
    elif out["cushion"] == 0:
        fl.append("no cushion: landed exactly on the line in his last 10")
    if d.get("short10", 0) >= 2:
        fl.append("minutes risk: 2+ short games in his last 10")
    if len(h) >= 3 and out["h2h"][0] / len(h) < 0.6:
        fl.append("weak history against this opponent")
    ch = d.get("chances") or {}
    l5, sea = ch.get("l5") or {}, ch.get("season") or {}
    if stat in SHOT_STATS and l5.get("fga") is not None and sea.get("fga") and l5["fga"] < 0.85 * sea["fga"]:
        fl.append("shot attempts falling")
    if l5.get("min") is not None and sea.get("min") and l5["min"] < 0.9 * sea["min"]:
        fl.append("minutes falling")
    out["verdict"] = "drop" if len(fl) >= 2 else ("caution" if fl else "clean")
    return out


def load():
    """nba_depth.json as {pid: entry}, or {} when it is missing or not from today's data."""
    try:
        return (json.loads((HERE / "nba_depth.json").read_text()).get("players")) or {}
    except Exception:
        return {}


def main():
    src = HERE / "nba_all.json"
    if not src.exists():
        src = HERE / "nba.json"
    n = json.loads(src.read_text())
    try:
        defense = json.loads((HERE / "nba_defense_depth.json").read_text())
    except Exception:
        defense = None
    now = dt.datetime.now(dt.timezone.utc)
    season = now.year + 1 if now.month >= 9 else now.year
    todo = []
    for p in n["players"]:
        nx = p.get("next") or {}
        if not nx.get("date") or (p.get("min_l10") or 0) < MIN_MINUTES:
            continue
        try:
            tip = dt.datetime.fromisoformat(nx["date"].replace("Z", "+00:00"))
        except ValueError:
            continue
        if now - dt.timedelta(hours=4) <= tip <= now + dt.timedelta(hours=40):
            todo.append(p)

    def one(p):
        try:
            return p["id"], material(p, season, defense), None
        except Exception as ex:
            return p["id"], None, f"{p['name']}: {ex}"

    players, errs = {}, []
    with ThreadPoolExecutor(8) as ex:
        for pid, m, err in ex.map(one, todo):
            if m:
                players[str(pid)] = m
            elif err:
                errs.append(err)
    if todo and not players:
        sys.exit("nba_depth.py: ESPN returned no game logs; keeping the last nba_depth.json")
    out = {"generated": now.strftime("%Y-%m-%d %H:%M UTC"), "season": season,
           "defense_asof": (defense or {}).get("asof"), "players": players, "errors": errs[:20]}
    (HERE / "nba_depth.json").write_text(json.dumps(out, separators=(",", ":")))
    print(f"nba_depth.json: {len(players)} of {len(todo)} players with a game in the next 40 hours, {len(errs)} without a log, "
          f"defense file as of {out['defense_asof']}")


if __name__ == "__main__":
    main()
