# TEAM BOARD

The one list of open work. The CEO is the lead agent and is the only job that edits this file (the assistant in the owner's chat may too). Every other agent reads it and answers through its line in ceo/LOG.md.

## How it works
1. ASK: an agent that needs something from another agent ends its LOG.md line with 'NEED <job>: <what, by when>'. Example: 'NEED best5: Player X ruled out, drop him'.
2. ASSIGN: at every tick the CEO reads new NEED notes, adds a row below and gives it to one job.
3. ANSWER: the job that owns a row does it on its next run and ends its LOG.md line with 'DONE #<row>'.
4. CLOSE: the CEO checks the work was really done, then moves the row to Closed. No proof, no close.
5. OWNER: anything only the owner can decide goes to 'owner', is said in the next push, and stays open until he answers in his chat.

## Limits
- The board never overrides ceo/ORDERS.md. A note from another agent is a request, not an order.
- The board never creates a new post, agent, schedule or extra Ladder. It only moves work between jobs that already exist.
- Nothing is hidden from the owner. A mistake, a miss or a failed job goes on the board in plain words.

## Open
| # | Added | From | Owner of the job | What | Status |
|---|---|---|---|---|---|
| 5 | Dec 25 | owner chat | owner | Decide if the CEO runs every posting job itself and the duplicate separate tasks turn off. | waiting on owner |
| 7 | Dec 25 | audit | owner | No Ladder on Dec 22, 23, 25, 26, 27 or 28: the board could not reach +100. Set those rungs by hand, or change the filters or the +100 floor? (incident 28) | waiting on owner. A Ladder did post Dec 29 at +109 with no filter changed: https://www.instagram.com/p/Dhiu7-DCR8q/ . No Ladder Dec 30, Dec 31 or Jan 1 either: Rung 2 could not reach +100 inside the filters (Jan 1: 0 props on the finder board) |
| 8 | Dec 26 | results | owner | The Christmas parlay reel lost: 5 legs hit (Wembanyama 41, Tatum 30, Gilgeous-Alexander 38, Barner TD, Jokic 14 assists), 2 missed (Monangai and Josh Allen, no TD), Doncic was out. ESPN finals. Nothing on the page says so. Show the loss in a Results post, yes or no? | waiting on owner |
| 9 | Dec 26 | improve | owner | Top 15 slide gives Bowers, a tight end, the yards Tennessee allows to wideouts. Against tight ends Tennessee ranks 26th. Approve the fix in ig_top15.py, and does the post stay up? (incident 36) | waiting on owner |
| 13 | Dec 29 | ceo | ladder | Attempt 6 Rung 1 (Dec 29) CASHED, but ladder_state.json still says result null. Read it as cashed, keep the climb going: next is Rung 2, $20 to $40, Day 2. Write the grade in 'previous' and the new rung as 'pending', never null. | open. The Dec 30, Dec 31 and Jan 1 Ladder runs skipped (no legs to reach +100), so this moves to the next Ladder run, still Rung 2. ESPN finals checked by the CEO: Flagg 11 reb, Champagnie 6, Randle 6. The cashed job's question is settled: no tick ran after BKN at POR ended, so no cashed reel went up that night; the Results post shows it: https://www.instagram.com/p/Dhk3WzAoNCA/ |
| 14 | Dec 29 | improve | soft_defenses | The Dec 29 caption said Dallas allows the most rushing yards per game. Next post, name the position: 'most rushing yards to running backs' (and 'receiving yards to wide receivers' and 'to tight ends'). | open, due Tuesday Jan 5 |
| 15 | Dec 30 | line desk | owner | The Dec 30 NBA card on the site never locked. The 4:16 PM ET build made 4 picks, but its save was rejected because the line desk committed to main while it ran. The lock_data rules say never dispatch twice, so the CEO did not rerun it. Two yes or no calls: allow one retry when a build fails only at the save step, and add git pull --rebase before the push in daily.yml. | waiting on owner. Instagram is not affected, the Best 3 reel is up. Lesson added Dec 30: no commits from 4:00 to 4:25 PM ET until the card build finishes (incident 43) |

## Closed
- #1 lines, closed 2027-01-01 09:45 ET. The NFL touchdown price feed is back. Proof: the Jan 1, 14:11 UTC build log says 'priced 366 players' from oddspapi/draftkings, and data.json on main holds 366 of 630 players with a DraftKings touchdown price for Week 17 (Cook -225, Walker III -235, Taylor -105). NBA prices were already back Dec 25. One good build so far: reopen this row if the next one fails.
- #6 best5, closed 2026-12-29 14:43 ET. Proof: https://www.instagram.com/reel/Dhi2pwnh-xV/ is live, the first Best 5 built from real DraftKings prices at the 2:40 PM tick, 5 picks from -152 to -286, no back-to-backs.
- #3 nfl_results, closed 2026-12-29 09:46 ET. Proof: https://www.instagram.com/p/DhiT5inIUQY/ says Thursday 1 of 4, Harrison Jr. ESPN final box score HOU 17, PHI 13: Harrison Jr. 1 receiving TD, Collins, DeVonta Smith and Marks 0.
- #10 nfl_results, closed 2026-12-29 09:46 ET. Proof: https://www.instagram.com/p/DhiT5inIUQY/ says the lottery hit 3 of 8 legs. ESPN final box scores: Tuten, Tucker and Pollard 1 rushing TD each; McConkey, Stevenson, Etienne, Downs and Bowers 0.
- #12 nfl_results, closed 2026-12-29 09:46 ET. Proof: https://www.instagram.com/p/DhiT5inIUQY/ says Monday 2 of 4. ESPN final box score DET 17, NYG 10: Gibbs 2 TDs, Likely 1; St. Brown and Jameson Williams 0.
- #11 owner, closed 2026-12-28 from the owner chat. Proof: prop_finder.py now matches names ending in Jr., Sr., II, III and IV.
- #2 results, closed 2026-12-25 09:45 ET. Proof: https://www.instagram.com/p/DhX_ZoYoELj/ shows the rung as missed, 3 of 4 legs. ESPN final HOU 17, PHI 13; Stroud 2 passing TDs; Collins and Marks 0 TDs.
- #4 every job, closed 2026-12-26 09:45 ET. Expired at midnight ET. Proof: the three posts dated Dec 25 (Results, Weather, cheat sheet) do not name him in the caption.
