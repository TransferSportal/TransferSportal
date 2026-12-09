#!/usr/bin/env python3
"""
Take anyone the morning injury check lists as out, on IR, doubtful or suspended out of the touchdown pool.

The roster feed from nflverse lags the news by a day or more, so a player placed on IR can still read as
active in data.json, and the touchdown card would keep him. The daily check (daily.json) is written the same
day, so it is only trusted when its date is today in Eastern time. Questionable players stay in.

Questionable players get a probability haircut instead of a removal: they play most weeks but not all, and the
card should not rate a game-time decision like a healthy starter. The cut is applied once, from the pre-injury
probability, so a rebuild never compounds it. Probable and healthy players are untouched.

A flagged player is marked not rostered with the reason. picks.py skips players who are not rostered, so he
leaves the card (it is refilled from the next best pick, as on any other morning), and the board dims him.
A pick whose game has already started stays frozen exactly as written, because picks.py freezes those.

Runs between games.py and picks.py. Never blocks the build.
"""
import json
import pandas as pd

OUT_WORDS = ("out", "ir", "doubtful", "suspended")
# Share of the normal probability kept when the daily check lists a player Questionable. About three in four
# Questionable players suit up, and several of those are limited. Not backtested: the history has no designations.
QUESTIONABLE_KEEP = 0.75


def main(path="data.json"):
    try:
        dj = json.load(open("daily.json"))
        if dj.get("date") != pd.Timestamp.now("America/New_York").strftime("%Y-%m-%d"):
            print("apply_flags: daily.json is not from today, skipping")
            return 0
        flags = (dj.get("nfl") or {}).get("flags") or []
    except Exception as e:
        print("apply_flags: no daily check,", e)
        return 0
    gone = {}
    shaky = {}
    for f in flags:
        first = str(f.get("status", "")).strip().lower().split(" ")[0].strip(".,;:")
        if first in OUT_WORDS:
            gone[(f.get("player"), f.get("team"))] = str(f.get("status")).strip()
        elif first == "questionable":
            shaky[(f.get("player"), f.get("team"))] = str(f.get("note") or "").strip()
    data = json.load(open(path))
    n = 0
    for p in data.get("players", []):
        st = gone.get((p.get("name"), p.get("team")))
        if st:
            p["rostered"] = False
            p["out_reason"] = p.get("out_reason") or (st + " (daily injury check)")
            n += 1
    q = 0
    for p in data.get("players", []):
        key = (p.get("name"), p.get("team"))
        if key in shaky and p.get("prob") is not None and p.get("rostered", True):
            base = p.get("prob_pre_injury", p["prob"])
            p["prob_pre_injury"] = base
            p["prob"] = round(base * QUESTIONABLE_KEEP, 4)
            p["inj_status"] = "Questionable"
            p["inj_note"] = shaky[key]
            q += 1
    if n or q:
        json.dump(data, open(path, "w"), separators=(",", ":"))
    print(f"apply_flags: {n} flagged players taken out of the pool, {q} questionable players discounted")
    return n


if __name__ == "__main__":
    main()
