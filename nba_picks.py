"""
Best 5 NBA props of the day, locked once per day at the 4 PM Eastern run, graded the next morning.

FLOOR MODE (from 2026-11-23, by request): no sportsbook lines. For each player the model finds a safe
round "X or more" floor well under his projection, in a matchup where the opponent gives up a lot to his
position, and ranks by the matchup first. Example: projected 32 points, card says 25+ points. Projected 11
rebounds against a team that gives up rebounds, card says 8+ rebounds. A floor of 25+ is stored as an Over 24.5
so grading, the record and the site keep working. These are the model's own floors, not sportsbook lines.
Walk-forward test on last 10 games only (about 1,500 floors): 76 to 79 percent hit, before any matchup filter.

Reads nba.json (built by nba.py a moment earlier). For every player with a game
today and every stat, it sets a model line at his season-long average rounded to
a half point, then looks for the spots where:

  * the model's projection for tonight sits well away from that line
    (at least half a typical game-to-game swing), and
  * he has gone that same way in at least 7 of his last 10 games
    (Over: cleared the line. Under: stayed below it.)

Overs only: every Under is skipped, by request. The top 5 by a score built from the gap, the last 10 and the last 20 become the
card. One pick per player, at most 2 per game and 2 per stat.

Lines are real sportsbook lines when nba_lines.py has them. A player with no book line for a
stat falls back to the model line (season average, rounded to a half point), marked line_src "model". The model supplies the projection and the side. If the book's number is worse
than the model line (higher for an Over, lower for an Under) the edge shrinks or
is gone. On last season's games this rule hit about 64% of Overs and 70% of
Unders against these model lines (baseline: 45% Overs, 55% Unders). That says
the projection finds real gaps. It does not say a bet beats the closing price.

The card is not made earlier in the day. It locks at the first run at or after 4 PM Eastern,
which is after the 4 PM research pass has written the day's injury flags into daily.json.
Any player flagged Out, Doubtful or Questionable there is left off the card.

Every pick is graded against its line: win, loss, or void if the player did not
play.

Files:
  nba_picks/YYYY-MM-DD.json   one per day, written once; results fill in later
  nba_picks.json              what the site embeds: today's card, recent days,
                              and the running record

Never raises on a bad day. If ESPN is down it leaves everything as it was and
exits 0, so the NFL board still builds.
"""
import json, sys, math, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import nba
from odds import norm

HERE = Path(__file__).parent
DIR = HERE / "nba_picks"
OUT = HERE / "nba_picks.json"
ET = nba.ET

# Assists are left out of the card by choice: they went 2-3 in the first picks. Still graded in history.
STATS = ["pts", "reb", "fg3", "pra"]
LABEL = {"pts": "points", "reb": "rebounds", "ast": "assists", "fg3": "threes", "pra": "pts+reb+ast"}
MIN_LINE = {"pts": 12.5, "reb": 4.5, "ast": 3.5, "fg3": 1.5, "pra": 24.5}
MIN_HIT10 = 0.7            # went the same way in at least 7 of the last 10
MIN_Z = 0.5                # projection must sit half a typical swing off the line
MAX_PER_GAME = 2
MAX_PER_STAT = 2
N_PICKS = 5
MIN_CARD = 3               # a card shorter than this is filled from looser spots, marked lean
THIN_MU = 0.85             # thin-slate fill: opponent may allow a little less than average to his position
THIN_PER_GAME = 4          # thin-slate fill: a one or two game slate needs more than 2 picks per game
MIN_PRICE = -300           # Best 5 can use alt lines, but never a book price shorter than this (-350 is too short)
FLOOR_MODE = True
FLOOR_FRAC = {"pts": 0.75, "reb": 0.70, "pra": 0.80, "fg3": 0.60}   # floor is this share of tonight's projection (rounded to a whole number first)
FLOOR_MIN = {"pts": 12, "reb": 5, "pra": 20, "fg3": 2}               # smallest floor worth showing
FLOOR_H10 = 0.8            # cleared the floor in at least 8 of the last 10
FLOOR_H20 = 0.7            # and at least 70 percent of the last 20
FLOOR_MAX_SPREAD = 10     # games with a bigger spread than this are dropped
FLOOR_CLOSE_SPREAD = 6     # at or under this the game is close and the pick gets a bonus
FLOOR_MU = 1.0             # opponent must give up at least a league-average amount to his position
LOCK_HOUR = 16             # Eastern. The card locks at the first run at or after this hour.
LADDER_HOUR = 13           # Eastern. The Ladder comes out at the first run at or after this hour.
EARLY_LOCK = {"2026-12-13": 12}   # date -> Eastern lock hour, for days with afternoon tips. Other days use LOCK_HOUR.


MU_SOFT = 1.05            # matchup index at which a soft spot can clear the gap test
MU_W = 2.0                # log-odds weight on the position matchup index. Set by judgment on 2026-11-22, not backtested
ALLOW_W = 4.0              # score points per 100 percent of allowance edge; matches pick_backtest.py
DEPTH_W = 1.0              # score points taken off per second-look flag (nba_depth.py). Set by judgment 2026-12-15, not backtested
DEPTH_P = 0.02             # Ladder win chance taken off per second-look flag

# The second look (owner's order, Dec 15 2026): chances, full-minutes record, the floor against the line and the
# history against tonight's opponent. Built by nba_depth.py earlier in the same run. A prop it marks 'drop' is left
# out; a 'caution' is marked down. A player with no entry, or an entry built for a different opponent, gets no
# second look at all: no penalty and no pass.
try:
    import nba_depth
    _DEPTH = nba_depth.load()
except Exception:
    nba_depth, _DEPTH = None, {}


def second_look(pid, opp, stat, line):
    if nba_depth is None or not _DEPTH:
        return None
    d = _DEPTH.get(str(pid))
    if not d or d.get("opp") != nba_depth._team(opp):
        return None
    try:
        return nba_depth.look(d, stat, line)
    except Exception:
        return None


def load_extras():
    """Which matchup inputs the walk-forward test (pick_backtest.py) cleared for the card, and the game model."""
    try:
        adopt = json.loads((HERE / "pick_backtest.json").read_text()).get("adopt") or {}
    except Exception:
        adopt = {}
    try:
        gm = json.loads((HERE / "nba_games.json").read_text())
    except Exception:
        gm = None
    return adopt, gm


def load_market(today):
    """Optional market read from nba_market.json (SGP Lab projections, written by the 4 PM routine).
    rows: {"Name|stat": [p10, p25, median]}. Used only when the file is for today; otherwise ignored."""
    try:
        m = json.loads((HERE / "nba_market.json").read_text())
        if m.get("day") == today:
            return m.get("rows") or {}
    except Exception:
        pass
    return {}


def model_margin(gm, today, team, opp):
    """The game model's projected margin (absolute), for today's game between these two teams."""
    for g in (gm or {}).get("games") or []:
        if g.get("day") == today and {g.get("home"), g.get("away")} == {team, opp}:
            return abs(g.get("margin") or 0.0)
    return None


def matchup_idx(n, opp, grp, stat):
    """Opponent allowance to this position group on this stat vs the league (1.00 is average). pra averages pts, reb, ast."""
    try:
        d = n["defense"][opp][grp]
        keys = ("pts", "reb", "ast") if stat == "pra" else (stat,)
        return sum(d[k] for k in keys) / len(keys)
    except Exception:
        return None


def allow_edge(gm, opp, grp, stat):
    """Opponent's per game allowance to this position group against the league mean, as a fraction."""
    try:
        t = gm["allow"]["teams"][opp][grp]; lg = gm["allow"]["league"][grp]
        keys = ("pts", "reb", "ast") if stat == "pra" else (stat,)
        a, b = sum(t[k] for k in keys), sum(lg[k] for k in keys)
        return a / b - 1.0 if b else None
    except Exception:
        return None


def flagged_names(today):
    """Injury flags for today plus everyone on the DNB list (dnb_manual.json), who are never picked."""
    out = set(_flagged_today(today))
    try:
        out |= {m["name"] for m in json.loads((HERE / "dnb_manual.json").read_text()) if m.get("name")}
    except Exception:
        pass
    return out


def _flagged_today(today):
    """Players the research pass flagged Out, Doubtful or Questionable today (daily.json). Probable is fine."""
    try:
        d = json.loads((HERE / "daily.json").read_text())
    except Exception:
        return set()
    if str(d.get("date", ""))[:10] != today:
        return set()
    out = set()
    for f in ((d.get("nba") or {}).get("flags") or []):
        if str(f.get("status", "")).lower().startswith(("out", "doubtful", "questionable")) and f.get("player"):
            out.add(f["player"])
    return out


def book_lines(today):
    """Today's sportsbook lines from nba_lines.json (built by nba_lines.py). Empty if missing or stale."""
    try:
        d = json.loads((HERE / "nba_lines.json").read_text())
    except Exception:
        return {}, "book"
    if d.get("date") != today:
        return {}, d.get("book") or "book"
    return d.get("lines") or {}, d.get("book") or "book"


def model_line(avg):
    """Season-long average, rounded to the nearest half point (always x.5, so no pushes)."""
    f = int(avg // 1)
    return min((f - 0.5, f + 0.5, f + 1.5), key=lambda v: abs(v - avg))


def hit_rate(vals, line):
    return sum(1 for v in vals if v > line) / len(vals) if vals else 0.0


EDGE_MIN = 0.03     # estimated win probability must beat the price break-even by 3 points for a full pick
EDGE_LEAN = 0.01    # a lean needs at least 1 point; below that the card stays short rather than forcing a bet


def _ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def breakeven(price):
    """Break-even win probability for an American price (-115 if the feed gave none)."""
    pr = price if isinstance(price, (int, float)) else -115
    return 100.0 / (pr + 100.0) if pr > 0 else -pr / (-pr + 100.0)


SHRINK = 0.5        # share of the model-vs-book gap that is believed (audit 2026-11-17: 6-12 on real lines)
PRICE_FLOOR = -150  # skip overs priced worse than this


def candidates(n, now, min_z=MIN_Z, min_h=MIN_HIT10):
    today = now.astimezone(ET).date().isoformat()
    adopt, gm = load_extras()
    flagged = flagged_names(today)
    lines, book = book_lines(today)
    out = []
    for p in n["players"]:
        if p["name"] in flagged:
            continue                       # the research pass says he is out or doubtful tonight
        nx = p.get("next")
        if not nx or not p.get("proj") or not p.get("log20"):
            continue
        if nba.et_date(nx["date"]) != today:
            continue
        if dt.datetime.fromisoformat(nx["date"].replace("Z", "+00:00")) <= now:
            continue                       # already tipped off
        if p["avail"] < 0.9:
            continue                       # out, doubtful, questionable or day to day
        if (p.get("min_l10") or 0) < 22:
            continue
        log = p["log20"]
        if len(log) < 10:
            continue
        for s in STATS:
            avg = (p.get("avg60") or {}).get(s)
            proj = p["proj"].get(s)
            if avg is None or proj is None:
                continue
            bl = (lines.get(norm(p["name"])) or {}).get(s)
            if not bl:
                continue                   # no sportsbook line, no pick: the model's own lines proved nothing (see AUDIT in record note)
            pr = bl.get("over")
            if isinstance(pr, (int, float)) and pr < PRICE_FLOOR:
                continue                   # paying -150 or worse needs a 60%+ hit rate to break even
            line = bl["line"]
            if line < MIN_LINE[s]:
                continue
            sd = max((p.get("sd10") or {}).get(s) or 0, 1.0)
            proj = line + SHRINK * (proj - line)   # the book line is a strong prior: keep only part of the gap
            z = (proj - line) / sd
            side = "over" if z > 0 else "under"
            if side != "over":
                continue                   # overs only, by request
            z = abs(z)
            mu = matchup_idx(n, nx["opp"], p.get("grp"), s)
            if z < min_z and not (mu and mu >= MU_SOFT and z > 0):
                continue                   # a soft position matchup (index MU_SOFT or more) can stand in for a wide gap
            v10 = [g[s] for g in log[-10:]]
            v20 = [g[s] for g in log]
            if side == "over":
                h10, h20 = hit_rate(v10, line), hit_rate(v20, line)
            else:
                h10, h20 = 1 - hit_rate(v10, line), 1 - hit_rate(v20, line)
            if h10 < min_h:
                continue
            # Conservative win probability: half a normal curve around the shrunk projection, half his own
            # recent hit rate pulled toward 50%. Audit 2026-11-17: recency and averages all predict within 1-2% of
            # each other, so most of any gap is noise; the probability is deliberately kept near a coin flip.
            p_norm = 1 - _ncdf((line - proj) / sd)
            p_emp = (h20 * len(v20) + 0.5 * 10) / (len(v20) + 10)
            p_hat = 0.5 * p_norm + 0.5 * p_emp
            # Position matchup: how much the opponent gives up to his position (G, F or C) on this stat, against
            # the league. Added in the log odds so a soft matchup lifts the win chance and a tough one cuts it.
            if mu:
                lo = math.log(p_hat / (1 - p_hat)) + MU_W * math.log(mu)
                p_hat = 1 / (1 + math.exp(-lo))
            be = breakeven(bl.get("over"))
            edge = p_hat - be
            if edge < EDGE_LEAN:
                continue
            score = 100.0 * edge + 0.2 * (z + 2.0 * (h10 - 0.7) + 1.5 * (h20 - 0.6))
            spread = nx.get("spread")
            mm = None
            if spread is None and adopt.get("blowout_model"):
                spread = mm = model_margin(gm, today, p["team"], nx["opp"])     # the model's own margin stands in for a posted spread
            blow = spread is not None and spread >= 10 and (p.get("min_l10") or 0) >= 26 and side == "over"
            if blow:
                # Big spread: starters can sit the fourth quarter. Overs lose score, and past 15 they are dropped.
                if spread >= 15:
                    continue
                score -= 1.0
            ae = allow_edge(gm, nx["opp"], p.get("grp"), s) if adopt.get("allowance") else None
            if ae is not None:
                score += ALLOW_W * ae * (1 if side == "over" else -1)
            sl = second_look(p["id"], nx["opp"], s, line) if side == "over" else None
            if sl:
                if sl["verdict"] == "drop":
                    continue               # two or more second-look flags: not a pick
                score -= DEPTH_W * len(sl["flags"])
            f = (p.get("factors") or {}).get(s) or {}
            out.append({
                "pid": p["id"], "name": p["name"], "team": p["team"], "pos": p["pos"],
                "opp": nx["opp"], "home": nx["home"], "tip": nx["date"], "b2b": nx.get("b2b", False),
                "stat": s, "line": line, "side": side, "line_src": bl.get("src", "book"), "book": book, "price": bl.get("over"),
                "hit10": round(h10, 2), "hit20": round(h20, 2), "n20": len(v20),
                "proj": round(proj, 1), "avg": round(avg, 1), "l5": p["windows"]["5"].get(s), "l10": p["windows"]["10"].get(s),
                "sd10": sd, "z": round(z, 2), "score": round(score, 3),
                "spread": nx.get("spread") if mm is None else None, "model_margin": round(mm, 1) if mm is not None else None,
                "matchup": round(mu, 3) if mu else None, "allow_edge": round(ae, 3) if ae is not None else None, "fav": nx.get("fav"), "blowout": bool(blow), "def": f.get("def"), "teammates_out": p.get("teammates_out") or [],
                "opp_out": (n.get("injuries_out") or {}).get(nx["opp"], []),
                "lean": not (z >= MIN_Z and h10 >= MIN_HIT10 and edge >= EDGE_MIN), "p_hat": round(p_hat, 3), "breakeven": round(be, 3), "edge": round(edge, 3),
                "result": None, "actual": None, "depth": sl,
            })
    return out


def floor_candidates(n, now, min_mu=FLOOR_MU):
    """Safe floors in soft matchups. No sportsbook lines are used."""
    today = now.astimezone(ET).date().isoformat()
    flagged = flagged_names(today)
    adopt, gm = load_extras()
    mkt = load_market(today)
    out = []
    for p in n["players"]:
        if p["name"] in flagged:
            continue
        nx = p.get("next")
        if not nx or not p.get("proj") or not p.get("log20"):
            continue
        if nba.et_date(nx["date"]) != today:
            continue
        if dt.datetime.fromisoformat(nx["date"].replace("Z", "+00:00")) <= now:
            continue
        if p["avail"] < 0.9 or (p.get("min_l10") or 0) < 24:
            continue
        log = p["log20"]
        if len(log) < 15:
            continue
        # Game closeness. A posted spread is used when there is one, else the game model's own margin.
        # Over 10 points: dropped (starters sit the fourth quarter). 7 to 10: allowed but marked down.
        # 6 or less: marked up, because a close game keeps starters on the floor to the end.
        spread = nx.get("spread")
        if spread is None:
            spread = model_margin(gm, today, p["team"], nx["opp"])
        if spread is not None and spread > FLOOR_MAX_SPREAD:
            continue
        blow = spread is not None and spread > FLOOR_CLOSE_SPREAD
        for s in STATS:
            proj = p["proj"].get(s)
            if proj is None:
                continue
            mu = matchup_idx(n, nx["opp"], p.get("grp"), s)
            if mu is None or mu < min_mu:
                continue
            v10 = [g[s] for g in log[-10:]]
            v20 = [g[s] for g in log]
            # Round the projection to a whole number (half rounds up), then take a set share of it.
            floor = int(math.floor(proj + 0.5) * FLOOR_FRAC[s] + 0.5)
            if floor < FLOOR_MIN[s]:
                continue
            if sum(1 for v in v10 if v >= floor) / len(v10) < FLOOR_H10 or sum(1 for v in v20 if v >= floor) / len(v20) < FLOOR_H20:
                continue
            h10 = sum(1 for v in v10 if v >= floor) / len(v10)
            h20 = sum(1 for v in v20 if v >= floor) / len(v20)
            cushion = (proj - floor) / max(proj, 1.0)
            # matchup first, then how far the floor sits under the projection, then the recent run
            score = 40.0 * (mu - 1.0) + 6.0 * cushion + 2.0 * (h10 - 0.8) + 1.0 * (h20 - 0.7)
            if spread is not None:
                score += 1.5 if spread <= FLOOR_CLOSE_SPREAD else -1.5
            # Market check: the fitted market range must support the floor (its 25th percentile at or above it, one point of slack).
            mk = mkt.get(p["name"] + "|" + s)
            if mk:
                if mk[1] + 1 < floor:
                    continue
                score += 3.0 * min(max((mk[1] - floor) / max(floor, 1), -0.2), 0.3)
            sl = second_look(p["id"], nx["opp"], s, floor - 0.5)
            if sl:
                if sl["verdict"] == "drop":
                    continue               # two or more second-look flags: not a pick
                score -= DEPTH_W * len(sl["flags"])
            f = (p.get("factors") or {}).get(s) or {}
            out.append({
                "mkt_p25": mk[1] if mk else None, "mkt_med": mk[2] if mk else None,
                "pid": p["id"], "name": p["name"], "team": p["team"], "pos": p["pos"],
                "opp": nx["opp"], "home": nx["home"], "tip": nx["date"], "b2b": nx.get("b2b", False),
                "stat": s, "line": floor - 0.5, "floor": floor, "side": "over", "line_src": "model", "floor_mode": True, "book": None, "price": None,
                "hit10": round(h10, 2), "hit20": round(h20, 2), "n20": len(v20),
                "proj": round(proj, 1), "avg": round((p.get("avg60") or {}).get(s) or 0, 1),
                "l5": p["windows"]["5"].get(s), "l10": p["windows"]["10"].get(s),
                "sd10": (p.get("sd10") or {}).get(s), "z": None, "score": round(score, 3),
                "spread": nx.get("spread"), "model_margin": None if nx.get("spread") is not None else spread, "matchup": round(mu, 3), "allow_edge": None, "fav": nx.get("fav"),
                "blowout": bool(blow), "def": f.get("def"), "teammates_out": p.get("teammates_out") or [],
                "opp_out": (n.get("injuries_out") or {}).get(nx["opp"], []),
                "lean": False, "p_hat": None, "breakeven": None, "edge": None,
                "result": None, "actual": None, "depth": sl,
            })
    return out


def floor_why(c):
    t = {"pts": "points", "reb": "rebounds", "pra": "pts+reb+ast", "fg3": "threes"}[c["stat"]]
    bits = [f"{c['floor']}+ {t}.",
            f"Model has him at {c['proj']} tonight.",
            f"Cleared {c['floor']} in {round(c['hit10'] * 10)} of his last 10 and {round(c['hit20'] * c['n20'])} of his last {c['n20']}.",
            f"{c['opp']} gives up {abs(c['matchup'] - 1) * 100:.0f} percent {'more' if c['matchup'] >= 1 else 'less'} {t} than average to his position."]
    if c.get("teammates_out"): bits.append("Teammates out: " + ", ".join(c["teammates_out"]) + ".")
    if c.get("b2b"): bits.append("Back to back, so watch the minutes.")
    sp = c.get("spread") if c.get("spread") is not None else c.get("model_margin")
    if sp is not None:
        bits.append(f"Close game, {sp:g} points either way, so he should play to the end." if sp <= FLOOR_CLOSE_SPREAD else f"Spread is {sp:g}, so some blowout risk.")
    return " ".join(bits)


def choose(cands, picks=None, per_game=None):
    per_game = MAX_PER_GAME if per_game is None else per_game
    cands = sorted(cands, key=lambda c: -c["score"])
    picks = list(picks or [])
    players, games, stats = {c["pid"] for c in picks}, {}, {}
    for c in picks:
        g = tuple(sorted((c["team"], c["opp"])))
        games[g] = games.get(g, 0) + 1; stats[c["stat"]] = stats.get(c["stat"], 0) + 1
    if len(picks) >= N_PICKS:
        return picks
    for c in cands:
        g = tuple(sorted((c["team"], c["opp"])))
        if c["pid"] in players or games.get(g, 0) >= per_game or stats.get(c["stat"], 0) >= MAX_PER_STAT:
            continue
        picks.append(c); players.add(c["pid"])
        games[g] = games.get(g, 0) + 1; stats[c["stat"]] = stats.get(c["stat"], 0) + 1
        if len(picks) == N_PICKS:
            break
    return picks


def thin_fill(n, now, picks, today):
    """A short slate (one or two games, or two strong defenses) can leave the card under MIN_CARD. Fill it, marked lean:
    first floors against a slightly tougher matchup, then overs from the Ladder's own pool (real sportsbook lines,
    cleared in 8 of the last 10 or better). One pick per player, overs only, same injury and blowout filters."""
    have = {c["pid"] for c in picks}
    picks = choose(floor_candidates(n, now, THIN_MU), picks, THIN_PER_GAME)
    for c in picks:
        if c["pid"] not in have:
            c["lean"] = True
            c["thin_fill"] = "matchup"
    if len(picks) >= N_PICKS:
        return picks
    legs = []
    fp = LADDER_DIR / f"{today}.json"
    try:
        pool = json.loads(fp.read_text()) if fp.exists() else ladder_pool(n, now, [], None)
        legs = pool.get("legs") or []
    except Exception:
        legs = []
    players = {c["pid"] for c in picks}
    games, stats = {}, {}
    for c in picks:
        g = tuple(sorted((c["team"], c["opp"])))
        games[g] = games.get(g, 0) + 1; stats[c["stat"]] = stats.get(c["stat"], 0) + 1
    for lg in sorted(legs, key=lambda l: (-l["hit10"], -l["hit20"], -(l.get("p") or 0))):
        g = tuple(sorted((lg["team"], lg["opp"])))
        if lg.get("price") is None or lg["price"] < MIN_PRICE:
            continue
        if lg["pid"] in players or lg["hit10"] < 0.8 or games.get(g, 0) >= THIN_PER_GAME or stats.get(lg["stat"], 0) >= MAX_PER_STAT:
            continue
        if lg["name"] == "Donovan Mitchell":
            continue
        picks.append({
            "mkt_p25": None, "mkt_med": None, "pid": lg["pid"], "name": lg["name"], "team": lg["team"], "pos": lg.get("pos"),
            "opp": lg["opp"], "home": lg.get("home"), "tip": lg["tip"], "b2b": False,
            "stat": lg["stat"], "line": lg["line"], "floor": int(math.ceil(lg["line"])), "side": "over", "line_src": "book",
            "floor_mode": True, "book": lg.get("book"), "price": lg.get("price"),
            "hit10": lg["hit10"], "hit20": lg["hit20"], "n20": 20, "proj": lg.get("proj"), "avg": None, "l5": None, "l10": None,
            "sd10": None, "z": None, "score": round(lg.get("p") or 0, 3), "spread": None, "model_margin": None, "matchup": None,
            "allow_edge": None, "fav": None, "blowout": False, "def": None, "teammates_out": [], "opp_out": [],
            "lean": True, "thin_fill": "book", "p_hat": None, "breakeven": None, "edge": None, "result": None, "actual": None,
            "why": f"Cleared {lg['line']:g} in {round(lg['hit10'] * 10)} of his last 10 at a real {lg.get('book') or 'sportsbook'} line ({lg['price']:+d}).",
        })
        players.add(lg["pid"]); games[g] = games.get(g, 0) + 1; stats[lg["stat"]] = stats.get(lg["stat"], 0) + 1
        if len(picks) >= N_PICKS:
            break
    return picks


def short_card(path, now):
    """A card locked with fewer than MIN_CARD picks, before any of its games has tipped, is rebuilt. Once a game has
    tipped, or the card has enough picks, it is frozen like any other."""
    try:
        f = json.loads(path.read_text())
    except Exception:
        return False
    ps = f.get("picks") or []
    if not FLOOR_MODE or any(c.get("result") for c in ps):
        return False
    too_short = any(c.get("price") is not None and c["price"] < MIN_PRICE for c in ps)
    if len(ps) >= MIN_CARD and not too_short:
        return False
    tips = [dt.datetime.fromisoformat(c["tip"].replace("Z", "+00:00")) for c in ps if c.get("tip")]
    return bool(tips) and now < min(tips)


def why(c):
    word = "over" if c["side"] == "over" else "under"
    src = f" ({c['book']} line, {c['price']:+d})" if c.get("line_src") == "book" and isinstance(c.get("price"), int) else ""
    bits = [f"{word.title()} {c['line']} {LABEL[c['stat']]}{src}.",
            f"Went {word} in {round(c['hit10'] * 10)} of his last 10 and {round(c['hit20'] * c['n20'])} of his last {c['n20']}.",
            f"Season average {c['avg']}, model has him at {c['proj']} tonight.",
            f"Estimated win chance {round(100 * c['p_hat'])}% against a {round(100 * c['breakeven'])}% break-even." if c.get("p_hat") else ""]
    d = c.get("def")
    good = (d is not None) and ((d >= 1.03) == (c["side"] == "over")) and abs(d - 1) >= 0.03
    if d is not None and abs(d - 1) >= 0.03:
        bits.append(("Matchup helps this side." if good else "Matchup works against this side."))
    if c["teammates_out"]: bits.append("Teammates out: " + ", ".join(c["teammates_out"]) + ".")
    if c["b2b"]: bits.append("Back to back, so watch the minutes.")
    if c.get("blowout"):
        bits.append(f"Spread is {c['spread']:g}, so blowout risk. Minutes could get cut late." if c.get("spread") is not None
                    else f"The model has this game decided by {c['model_margin']:g}, so blowout risk. Minutes could get cut late.")
    if c.get("matchup") and abs(c["matchup"] - 1) >= 0.03:
        bits.append(f"Position matchup: {c['matchup']:.2f} (opponent gives up {abs(c['matchup'] - 1) * 100:.0f} percent {'more' if c['matchup'] > 1 else 'less'} {LABEL[c['stat']]} than average to his position).")
    ae = c.get("allow_edge")
    if ae is not None and abs(ae) >= 0.03:
        bits.append(f"Opponent allows {abs(ae) * 100:.0f} percent {'more' if ae > 0 else 'less'} {LABEL[c['stat']]} than average to his position.")
    if c.get("lean"): bits.append("A lean: the gap or the recent run is smaller than on a full pick.")
    sl = c.get("depth")
    if sl and c["side"] == "over":
        bits.append(f"Second look: {sl['full10'][0]} of his last {sl['full10'][1]} full-minutes games, worst of those {sl['floor10']}."
                    + (f" Against {c['opp']}: {sl['h2h'][0]} of {sl['h2h'][1]}." if sl["h2h"][1] else "")
                    + (" Flag: " + "; ".join(sl["flags"]) + "." if sl["flags"] else " No flags."))
    return " ".join(b for b in bits if b)


def grade(files, today):
    """Fill in results for any pick whose game is finished."""
    need = {}
    for f in files:
        for c in f["picks"]:
            if c["result"] is None and f["date"] < today:
                need.setdefault(c["pid"], None)
    if not need:
        return
    with ThreadPoolExecutor(6) as ex:
        logs = dict(zip(need, ex.map(lambda pid: nba.gamelog(pid), need)))
    for f in files:
        d0 = dt.date.fromisoformat(f["date"])
        for c in f["picks"]:
            if c["result"] is not None or f["date"] >= today:
                continue
            rows = [r for r in logs.get(c["pid"], []) if r["date"] == f["date"]]
            if rows:
                a = rows[0][c["stat"]]
                c["actual"] = a
                won = a > c["line"] if c["side"] == "over" else a < c["line"]
                c["result"] = "win" if won else "loss"
            elif (dt.date.fromisoformat(today) - d0).days >= 2:
                c["result"] = "void"          # did not play, or the feed never showed the game


def record(files):
    w = l = v = 0
    by_stat, by_day = {}, []
    seq = []
    for f in sorted(files, key=lambda f: f["date"]):
        dw = dl = dv = 0
        for c in f["picks"]:
            r = c["result"]
            if r == "win": w += 1; dw += 1; seq.append("W")
            elif r == "loss": l += 1; dl += 1; seq.append("L")
            elif r == "void": v += 1; dv += 1
            if r in ("win", "loss"):
                b = by_stat.setdefault(c["stat"], {"w": 0, "l": 0})
                b["w" if r == "win" else "l"] += 1
        by_day.append({"date": f["date"], "w": dw, "l": dl, "v": dv,
                       "pending": sum(1 for c in f["picks"] if c["result"] is None)})
    src = {"book": {"w": 0, "l": 0}, "model": {"w": 0, "l": 0}}
    for f in files:
        for c in f["picks"]:
            if c["result"] in ("win", "loss"):
                src[c.get("line_src") or "model"]["w" if c["result"] == "win" else "l"] += 1
    streak = ""
    if seq:
        k = 1
        while k < len(seq) and seq[-1 - k] == seq[-1]:
            k += 1
        streak = f"{seq[-1]}{k}"
    return {"w": w, "l": l, "v": v, "pct": round(100.0 * w / (w + l), 1) if (w + l) else None,
            "by_stat": by_stat, "by_day": by_day[-30:], "streak": streak, "by_line_src": src,
            "note": ("Each pick is graded against its model line, on the side shown. A pick is void if the player did not "
                     "play. The lines are the model's own (season average, rounded to a half point), not sportsbook "
                     "lines. Picks from November 12 on use the sportsbook line shown on the pick; earlier picks used the model's own line. AUDIT: the model-line record is NOT evidence of an edge (the model grades itself); the real test is by_line_src.book, break-even 52.4% at -110. From Nov 17 picks need a book line, keep half the model-vs-book gap and skip prices worse than -150.")}


# ---- The Ladder: today's legs for the doubling ladder ----
LADDER_PRICE_MIN = -450    # no legs juiced past this; they barely move the price
LADDER_PRICE_MAX = 250
LADDER_H10 = 0.7
LADDER_H20 = 0.6
LADDER_PER_PLAYER = 6      # rungs kept per player
LADDER_MAX = 90
LADDER_REC_DEFAULT = 0.65


def floor_rate(files):
    """Share of graded floor-mode picks that won: the model's real track record on these legs."""
    w = l = 0
    for f in files:
        for c in f["picks"]:
            if c.get("floor_mode") and c.get("result") in ("win", "loss"):
                w += c["result"] == "win"; l += c["result"] == "loss"
    return (w / (w + l), w + l) if (w + l) >= 20 else (LADDER_REC_DEFAULT, w + l)


def ladder_pool(n, now, files, cur):
    """Every over the Ladder may use today: a real DraftKings alt price (nba_lines.py), cleared in at least 7 of the
    last 10 and 60 percent of the last 20, tipping later today, player not out or on the DNB list, game not a likely
    blowout. Prices are never made up: a player with no price today has no legs. Win chance is half his own clear
    rate and half the book's own no-vig chance, nudged 3 points at most by the position matchup. That is modest on
    purpose: raw 80-100 percent clear rates ran about 61-70 percent on the card."""
    today = now.astimezone(ET).date().isoformat()
    rec, rec_n = floor_rate(files)
    lines, book = book_lines(today)
    out = {"date": today, "made_at": now.strftime("%Y-%m-%d %H:%M UTC"), "rec": round(rec, 3), "rec_n": rec_n,
           "book": book, "legs": [], "note": None}
    if not lines:
        out["note"] = "No sportsbook prices for today yet. They load with the morning run."
        return out
    flagged = flagged_names(today)
    adopt, gm = load_extras()
    card = {(c["pid"], c["stat"]) for c in ((cur or {}).get("picks") or [])}
    legs = []
    for p in n["players"]:
        if p["name"] in flagged:
            continue
        nx = p.get("next")
        if not nx or not p.get("log20") or len(p["log20"]) < 15:
            continue
        if nba.et_date(nx["date"]) != today:
            continue
        if dt.datetime.fromisoformat(nx["date"].replace("Z", "+00:00")) <= now:
            continue
        if p["avail"] < 0.9 or (p.get("min_l10") or 0) < 24:
            continue
        spread = nx.get("spread")
        if spread is None:
            spread = model_margin(gm, today, p["team"], nx["opp"])
        if spread is not None and spread > FLOOR_MAX_SPREAD:
            continue
        log = p["log20"]
        mine = []
        for s in STATS:
            ent = (lines.get(norm(p["name"])) or {}).get(s) or {}
            alts = dict(ent.get("alts") or {})
            if ent.get("line") is not None and isinstance(ent.get("over"), (int, float)):
                alts.setdefault(f"{ent['line']:g}", ent["over"])
            mu = matchup_idx(n, nx["opp"], p.get("grp"), s)
            for k, pr in alts.items():
                try:
                    line = float(k)
                except ValueError:
                    continue
                if not isinstance(pr, (int, float)) or line % 1 != 0.5 or line < FLOOR_MIN[s] - 0.5:
                    continue
                if not (LADDER_PRICE_MIN <= pr <= LADDER_PRICE_MAX):
                    continue
                v10 = [g[s] for g in log[-10:]]; v20 = [g[s] for g in log]
                h10, h20 = hit_rate(v10, line), hit_rate(v20, line)
                if h10 < LADDER_H10 or h20 < LADDER_H20:
                    continue
                sl = second_look(p["id"], nx["opp"], s, line)
                if sl and sl["verdict"] == "drop":
                    continue               # two or more second-look flags: not a Ladder leg
                be = breakeven(pr)
                pw = 0.5 * (0.5 * h10 + 0.5 * h20) + 0.5 * (be * 0.95)
                if mu:
                    pw += max(-0.03, min(0.03, 0.15 * (mu - 1.0)))
                if sl:
                    pw -= DEPTH_P * len(sl["flags"])
                pw = round(min(0.85, max(0.35, pw)), 3)
                mine.append({"pid": p["id"], "name": p["name"], "team": p["team"], "opp": nx["opp"], "home": nx["home"],
                             "tip": nx["date"], "stat": s, "line": line, "price": int(pr), "book": book,
                             "hit10": round(h10, 2), "hit20": round(h20, 2), "p": pw, "edge": round(pw - be, 3),
                             "matchup": round(mu, 3) if mu else None, "spread": spread, "b2b": nx.get("b2b", False),
                             "proj": p["proj"].get(s) if p.get("proj") else None, "in_card": (p["id"], s) in card, "depth": sl})
        mine.sort(key=lambda x: -x["p"])
        legs += mine[:LADDER_PER_PLAYER]
    legs.sort(key=lambda x: -x["p"])
    out["legs"] = legs[:LADDER_MAX]
    if not out["legs"]:
        out["note"] = "No legs cleared the bar today."
    return out


LADDER_DIR = HERE / "ladder_picks"


def ladder_today(n, now, files, cur):
    """The Ladder comes out at 1 PM Eastern, earlier than the Best 5: nothing before then, then built once and frozen for the day.
    A frozen file is never rewritten. If the first run after 1 PM has no priced legs, nothing is frozen, so a later
    run the same day can still fill it."""
    et = now.astimezone(ET)
    today = et.date().isoformat()
    path = LADDER_DIR / f"{today}.json"
    if path.exists():
        return json.loads(path.read_text())
    if et.hour < LADDER_HOUR:
        return {"date": today, "made_at": None, "locked": False, "legs": [], "rec": None, "rec_n": 0, "book": None,
                "note": f"The Ladder comes out at {LADDER_HOUR - 12} PM Eastern."}
    pool = ladder_pool(n, now, files, cur)
    if pool["legs"]:
        pool["locked"] = True
        LADDER_DIR.mkdir(exist_ok=True)
        path.write_text(json.dumps(pool, indent=1))
        print(f"nba_picks: froze {len(pool['legs'])} ladder legs for {today}")
    else:
        pool["locked"] = False
    return pool


def main(now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    today = now.astimezone(ET).date().isoformat()
    wide = HERE / "nba_all.json"            # every modeled player, not just the 100 on the site
    n = json.loads((wide if wide.exists() else HERE / "nba.json").read_text())
    DIR.mkdir(exist_ok=True)

    # 1. Lock today's card once.
    path = DIR / f"{today}.json"
    lock_hour = EARLY_LOCK.get(today, LOCK_HOUR)
    if not path.exists() and now.astimezone(ET).hour < lock_hour:
        print(f"nba_picks: before {lock_hour}:00 Eastern, so today's card is not locked yet")
    elif not path.exists() or short_card(path, now):
        if FLOOR_MODE:
            picks = [c for c in choose(floor_candidates(n, now)) if c.get("price") is None or c["price"] >= MIN_PRICE]
            if len(picks) < MIN_CARD:
                picks = thin_fill(n, now, picks, today)
            for c in picks:
                if not c.get("why"):
                    c["why"] = floor_why(c)
        else:
            picks = choose(candidates(n, now))
            if len(picks) < N_PICKS:
                # Short on clean spots: fill with looser ones, marked as leans on the card.
                picks = choose(candidates(n, now, 0.3, 0.6), picks)
            for c in picks:
                c["why"] = why(c)
        if picks:
            path.write_text(json.dumps({"date": today, "made_at": now.strftime("%Y-%m-%d %H:%M UTC"),
                                        "picks": picks}, indent=1))
            print(f"nba_picks: locked {len(picks)} picks for {today}")
        else:
            print(f"nba_picks: no picks cleared the bar for {today}")

    # 2. Grade anything that has finished.
    files = [json.loads(p.read_text()) for p in sorted(DIR.glob("*.json"))]
    grade(files, today)
    for f in files:
        (DIR / f"{f['date']}.json").write_text(json.dumps(f, indent=1))

    # 3. What the site embeds.
    rec = record(files)
    cur = next((f for f in files if f["date"] == today), None)
    try:
        pool = ladder_today(n, now, files, cur)
    except Exception as e:                         # the Ladder is optional; never break the card
        print("nba_picks: ladder pool skipped,", e)
        pool = None
    OUT.write_text(json.dumps({
        "generated": now.strftime("%Y-%m-%d %H:%M UTC"), "today": today,
        "card": cur, "history": [f for f in files if f["date"] != today][-14:][::-1], "record": rec,
        "pool": pool,
    }, separators=(",", ":")))
    print(f"nba_picks.json: record {rec['w']}-{rec['l']}-{rec['v']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:                         # noqa
        print("nba_picks.py: skipped,", e)
        sys.exit(0)
