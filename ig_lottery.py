#!/usr/bin/env python3
"""Build the Sunday TD lottery carousel spec: cover, the ticket, and a reason for every leg.

usage: python ig_lottery.py card.json data.json nfl_dvp.json out_spec.json out_caption.txt [Excluded Name,Another Name]

Legs: the 4 highest-ranked scorers on the card (one per team) with a real DraftKings price, plus 2 VALUE legs
from the board (plus money, real price, highest model chance, a team not already used).
Out, doubtful, IR, bye-week and excluded players never make the ticket. Combined price = product of the legs.
No probabilities anywhere. Prices shown only when real.
"""
import json, sys
from ig_top15 import reason, PREFER

CHALK, VALUE = 4, 2

def dec(a):
    return 1 + a / 100 if a > 0 else 1 + 100 / -a

def am(d):
    return f"+{round((d - 1) * 100)}" if d >= 2 else f"-{round(100 / (d - 1))}"

def main():
    card_f, data_f, dvp_f, spec_f, cap_f = sys.argv[1:6]
    excl = {x.strip() for x in (sys.argv[6].split(",") if len(sys.argv) > 6 else []) if x.strip()}
    card = json.load(open(card_f)); data = json.load(open(data_f)); dvp = {r["team"]: r for r in json.load(open(dvp_f))["rows"]}
    board = {(x["name"], x["team"]): x for x in data["players"]}
    def ok(p):
        pr = p.get("dk_odds")
        return (p["name"] not in excl and p.get("next_opp") and not p.get("out_reason")
                and p.get("inj_status") not in ("Out", "Doubtful") and isinstance(pr, (int, float)) and pr >= -300)
    rows = sorted(card["td_picks"], key=lambda r: r["rank"])
    by_team = {}
    for r in rows:
        by_team.setdefault(r["team"], []).append(r)
    cands = []
    for tm, lst in by_team.items():
        pick = next((r for r in lst if r["name"] == PREFER.get(tm)), lst[0])
        cands.append(pick)
    cands.sort(key=lambda r: r["rank"])
    legs, used = [], set()
    for r in cands:
        p = board.get((r["name"], r["team"]))
        if p and ok(p) and len(legs) < CHALK:
            legs.append(p); used.add(p["team"])
    nv = 0
    for p in sorted(data["players"], key=lambda x: -x.get("prob", 0)):
        if nv >= VALUE:
            break
        if p["team"] in used or not ok(p) or p["dk_odds"] < 100:
            continue
        legs.append(p); used.add(p["team"]); nv += 1
    prods = 1.0
    for p in legs:
        prods *= dec(p["dk_odds"])
    comb = am(prods); pay = round(5 * prods)
    n = len(legs); wk = card["week"]
    def hd(p):
        ha = dvp[p["team"]]["ha"]
        return f"{p['team']} {'at' if ha == '@' else 'vs'} {p['next_opp']} · {p['pos']}"
    img = lambda p: {"src": "nfl", "key": f"{p['name']}|{p['team']}"}
    ticket = {"type": "rows", "k": "THE TICKET", "heading": f"{n} legs. Anytime TD.",
              "rows": [{"name": p["name"], "sub": hd(p), "right": f"{p['dk_odds']:+d}", "img": img(p)} for p in legs],
              "bigline": f"{comb} combined", "note": f"A $5 ticket pays about ${pay}. Prices from DraftKings."}
    reasons = {"type": "rows", "k": "WHY THE MODEL LIKES THEM", "heading": "The reasons",
               "rows": [{"name": p["name"], "sub": reason(p, dvp), "img": img(p)} for p in legs],
               "closer": "Lottery ticket. Small stake.<br/>Posted before kickoff. Graded after."}
    cover = {"type": "title", "k": f"SUNDAY · WEEK {wk}", "big": 'TD<br/><span class="g">LOTTERY</span>', "size": 190,
             "sub": f"{n} legs. Anytime TD.<br/>Small stake."}
    json.dump({"slides": [cover, ticket, reasons]}, open(spec_f, "w"))
    lines = [f"Sunday TD lottery. {n} legs.", ""]
    for p in legs:
        ha = dvp[p["team"]]["ha"]
        lines.append(f"{p['name']}, {p['team']} {'at' if ha == '@' else 'vs'} {p['next_opp']} ({p['dk_odds']:+d})")
    lines += ["", f"{comb} combined. A $5 ticket pays about ${pay}.", "", "Small stake. Lottery ticket.", "",
              "Model's read, not a lock. 21+. 1-800-GAMBLER.", "", "#anytimeTD #NFLprops #parlay"]
    open(cap_f, "w").write("\n".join(lines))
    for p in legs:
        print(p["name"], p["team"], f"{p['dk_odds']:+d}", "|", reason(p, dvp))
    print("combined", comb, "pays", pay)

if __name__ == "__main__":
    main()
