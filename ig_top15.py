#!/usr/bin/env python3
"""Build the Saturday Top 15 Instagram carousel spec (cover + three slides of five, with a reason per player).

usage: python ig_top15.py card.json data.json nfl_dvp.json out_spec.json out_caption.txt [Excluded Name,Another Name]

card.json   picks/2026-week-N.json (the locked TD card)
data.json   the board (players with prob, next_opp, dk_odds, inj flags, usage)
nfl_dvp.json  yards allowed by each defense to each position, with ranks (1 = allows the most)
Last argument: players to drop (out, doubtful, inactive), comma separated.

Rules: ONE player per team. Keep the higher card rank, except the owner's picks (PREFER).
Open spots are filled from the board by probability, one per team, skipping bye weeks, IR, Out and Doubtful.
Prices are shown only when real and not shorter than -300. No probabilities anywhere.
"""
import json, sys

PREFER = {"DET": "Amon-Ra St. Brown", "SEA": "Jaxon Smith-Njigba"}

def ordn(k):
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"

def reason(p, dvp):
    g, tg, l5, l5g = p["games"], p["td_games"], p["l5_hits"], p["l5_gp"]
    o, pos = p["next_opp"], p["pos"]
    key, what = ("rbr", "rushing yards to backs") if pos == "RB" else ("wr", "receiving yards to wideouts")
    rk = dvp[o]["r"][key]
    season = tg / g if g else 0
    A = None
    if l5g >= 4 and l5 == l5g:
        A = f"Scored in each of his last {l5g} games."
    elif season >= 0.55:
        A = f"Scored in {tg} of {g} games" + (f", {l5} of his last {l5g}." if l5 >= 4 else ".")
    elif l5 >= 3:
        A = f"Scored in {l5} of his last {l5g}."
    M = f"{o} gives up the {'most' if rk == 1 else ordn(rk) + ' most'} {what}." if rk <= 12 else None
    U = None
    if pos == "RB" and p["rz_pg"] >= 1.8:
        U = f"{p['rz_pg']:.1f} red zone touches a game, {p['gl_pg']:.1f} at the goal line."
    if pos != "RB" and (p.get("yds_pg") or 0) >= 60:
        U = f"Averaging {p['yds_pg']:.0f} receiving yards a game."
    out = [x for x in (A, M, U) if x][:2]
    return " ".join(out) if out else f"Scored in {l5} of his last {l5g}."

def main():
    card_f, data_f, dvp_f, spec_f, cap_f = sys.argv[1:6]
    excl = {x.strip() for x in (sys.argv[6].split(",") if len(sys.argv) > 6 else []) if x.strip()}
    card = json.load(open(card_f)); data = json.load(open(data_f)); dvp = {r["team"]: r for r in json.load(open(dvp_f))["rows"]}
    board = {(x["name"], x["team"]): x for x in data["players"]}
    rows = sorted(card["td_picks"], key=lambda r: r["rank"])
    rows = [r for r in rows if r["name"] not in excl]
    # one per team
    by_team = {}
    for r in rows:
        by_team.setdefault(r["team"], []).append(r)
    keep = []
    for tm, lst in by_team.items():
        pick = lst[0]
        pref = [r for r in lst if r["name"] == PREFER.get(tm)]
        if pref:
            pick = pref[0]
        keep.append(pick)
    keep.sort(key=lambda r: r["rank"])
    used = {r["team"] for r in keep}
    chosen = [(r["name"], r["team"]) for r in keep]
    # fill from the board
    for p in sorted(data["players"], key=lambda x: -x.get("prob", 0)):
        if len(chosen) >= 15:
            break
        if p["team"] in used or p["name"] in excl or not p.get("next_opp") or p.get("out_reason") or p.get("inj_status") in ("Out", "Doubtful"):
            continue
        chosen.append((p["name"], p["team"])); used.add(p["team"])
    ps = []
    for i, (nm, tm) in enumerate(chosen, 1):
        p = board[(nm, tm)]
        pr = p.get("dk_odds")
        price = f"{pr:+d}" if isinstance(pr, (int, float)) and pr >= -300 else ""
        ps.append((i, nm, tm, p, price))
    rows_out = [{"rank": i, "name": nm, "sub": reason(p, dvp), "right": price,
                 "img": {"src": "nfl", "key": f"{nm}|{tm}"}} for i, nm, tm, p, price in ps]
    n = len(rows_out); wk = card["week"]
    slides = [{"type": "title", "k": f"AS OF SATURDAY · WEEK {wk}", "big": f'TOP <span class="g">{n}</span>', "size": 235,
               "sub": "Anytime TD scorers.<br/>One per team."}]
    chunks = [rows_out[i:i + 5] for i in range(0, n, 5)]
    for c, ch in enumerate(chunks):
        s = {"type": "rows", "k": f"RANKS {ch[0]['rank']} TO {ch[-1]['rank']}", "heading": "The reasons", "rows": ch}
        if c == len(chunks) - 1:
            s["closer"] = "Final card locks Sunday 9 AM ET."
        slides.append(s)
    json.dump({"slides": slides}, open(spec_f, "w"))
    lines = [f"Top {n} TD scorers, Week {wk}.", ""]
    for i, nm, tm, p, price in ps[:5]:
        ha = dvp[tm]["ha"]
        lines.append(f"{nm}, {tm} {'at' if ha == '@' else 'vs'} {p['next_opp']}")
    lines += ["", f"Full {n} in the carousel. One per team. Final card Sunday morning.", "", "Who's your anytime TD this week?", "",
              "Model's read, not a lock. 21+. 1-800-GAMBLER.", "", "#NFL #anytimeTD #TDscorer"]
    open(cap_f, "w").write("\n".join(lines))
    for i, nm, tm, p, price in ps:
        print(i, nm, tm, price or "-", "|", reason(p, dvp))

if __name__ == "__main__":
    main()
