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
| 1 | Dec 25 | owner chat | lines | DraftKings price feed failed all day Dec 24. Check it at the next run and say if it is back. | open. NBA prices are back (Dec 25, 18:04 UTC, 51 players). NFL touchdown prices still fail (21:07 UTC build: OddsPapi RuntimeError, no backup feed key set), last good pull Dec 21. Same at 9:50 PM ET, looks like a rate limit, not confirmed. Needs the owner |
| 3 | Dec 25 | owner chat | nfl_results | Grade the four Dec 24 Thursday TD names: Collins no, DeVonta Smith no, Marks no, Harrison Jr. yes. | open, due Monday Dec 28. CEO confirmed all four on the ESPN final box score |
| 4 | Dec 25 | owner chat | every job | Luka Doncic is OUT today (ESPN). Do not name him on a new post. | open until midnight ET. Also Out on the NBA official report, 9:00 AM ET |
| 5 | Dec 25 | owner chat | owner | Decide if the CEO runs every posting job itself and the duplicate separate tasks turn off. | waiting on owner |
| 6 | Dec 25 | improve | owner | Best card locks at 4 PM, after afternoon games tip. Dec 26 has tips at 1:00 and 3:30 PM ET. Lock earlier on those days, yes or no? (incident 35) | waiting on owner |
| 7 | Dec 25 | audit | owner | No Ladder on Dec 22, 23 or 25: the board could not reach +100. Set those rungs by hand, or change the filters or the +100 floor? (incident 28) | waiting on owner |

## Closed
- #2 results, closed 2026-12-25 09:45 ET. Proof: https://www.instagram.com/p/DhX_ZoYoELj/ shows the rung as missed, 3 of 4 legs. ESPN final HOU 17, PHI 13; Stroud 2 passing TDs; Collins and Marks 0 TDs.
