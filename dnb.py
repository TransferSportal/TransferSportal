"""DNB list: props to avoid. Two parts.
manual: entries kept in dnb_manual.json (added after a lost bet or a bad read). Their recent numbers are recalculated each build.
auto: tonight's props where the model's own floor looks like a trap (cold, volatile, low minutes, blowout risk, tough matchup).
Nothing here is a pick. It only marks spots to leave alone."""
import json, math, datetime as dt
from pathlib import Path

HERE = Path(__file__).parent
STATS = ("pts", "reb", "fg3", "pra")
LABEL = {"pts": "Points", "reb": "Rebounds", "fg3": "Threes", "pra": "Pts+Reb+Ast"}
FLOOR_FRAC = {"pts": .75, "reb": .70, "pra": .80, "fg3": .60}
FLOOR_MIN = {"pts": 12, "reb": 5, "pra": 20, "fg3": 2}


def _floor(proj, s):
    return int(math.floor(proj + 0.5) * FLOOR_FRAC[s] + 0.5)


def _mean(v):
    return sum(v) / len(v) if v else 0.0


def build(nba, daily):
    players = (nba or {}).get("players") or []
    flags = {f["player"]: f["status"] for f in ((daily or {}).get("nba") or {}).get("flags") or []}
    try:
        manual = json.loads((HERE / "dnb_manual.json").read_text())
    except Exception:
        manual = []
    by = {p["name"]: p for p in players}
    out_manual = []
    for m in manual:
        p = by.get(m["name"])
        row = {"name": m["name"], "team": m.get("team") or (p or {}).get("team"), "stat": m["stat"], "label": LABEL.get(m["stat"], m["stat"]),
               "line": m.get("line"), "note": m.get("note", ""), "added": m.get("added")}
        if p and p.get("log20"):
            l10 = [g[m["stat"]] for g in p["log20"][-10:]]
            row["l10"] = l10
            row["avg10"] = round(_mean(l10), 1)
            if m.get("line") is not None:
                row["under_line"] = sum(1 for v in l10 if v < m["line"])
            nx = p.get("next")
            if nx:
                row["opp"] = nx["opp"]
                row["tip"] = nx["date"]
        out_manual.append(row)
    seen = {(m["name"], m["stat"]) for m in manual}
    auto = []
    now = dt.datetime.now(dt.timezone.utc)
    for p in players:
        nx = p.get("next")
        if not nx or not p.get("proj") or not p.get("log20") or len(p["log20"]) < 12:
            continue
        try:
            tip = dt.datetime.fromisoformat(nx["date"].replace("Z", "+00:00"))
        except Exception:
            continue
        if tip <= now or (tip - now).total_seconds() > 36 * 3600:
            continue
        log = p["log20"]
        for s in STATS:
            proj = p["proj"].get(s)
            if proj is None or (p.get("name"), s) in seen:
                continue
            floor = _floor(proj, s)
            if floor < FLOOR_MIN[s]:
                continue
            l10 = [g[s] for g in log[-10:]]
            l5 = l10[-5:]
            h10 = sum(1 for v in l10 if v >= floor) / len(l10)
            avg60 = (p.get("avg60") or {}).get(s) or 0
            why = []
            if h10 < 0.6:
                why.append(f"Cleared {floor}+ in only {round(h10 * 10)} of his last 10")
            if avg60 and _mean(l5) < 0.8 * avg60:
                why.append(f"Cold: {_mean(l5):.1f} a game over his last 5, {avg60:.1f} on the season")
            sp = nx.get("spread")
            if sp is not None and sp >= 10:
                why.append(f"Blowout risk: {sp:g} point spread")
            if (p.get("min_l10") or 0) < 26:
                why.append(f"Light minutes: {p.get('min_l10') or 0:.0f} a game lately")
            st = flags.get(p["name"])
            if st == "Out":
                continue
            if st in ("Doubtful", "Questionable"):
                why.append(f"Listed {st} tonight")
            if len(why) < 2 and not (h10 < 0.5):
                continue
            auto.append({"name": p["name"], "team": p["team"], "opp": nx["opp"], "tip": nx["date"], "stat": s, "label": LABEL[s],
                         "floor": floor, "proj": round(proj, 1), "l10": l10, "h10": round(h10, 2), "why": why})
    auto.sort(key=lambda r: (-len(r["why"]), r["h10"]))
    return {"asof": now.strftime("%Y-%m-%d"), "manual": out_manual, "auto": auto[:30]}
