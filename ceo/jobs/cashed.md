# cashed (daily; the 'cashed' reel the night a Ladder rung hits)

Owner's order, Dec 20 (standing order 13). Wins get shared, so the win goes up the same night instead of waiting for the morning Results post. Posts at most one reel a day. Common rules in ceo/COMMON.md apply. Read ceo/ORDERS.md 'Today only' first: if a line there holds this job, stop.

STEPS:
1. STATE: read ladder_state.json. Continue only if posted is true, result is 'pending' and legs is not empty. Otherwise stop quietly (normal skip, no push).
2. DEDUPE: INSTAGRAM_GET_IG_USER_MEDIA {limit 15, fields 'id,permalink,timestamp,caption,media_type'}. If a post in the last 24 hours has a caption starting 'Cashed', stop and notify with its link.
3. ARE THE GAMES FINAL: for every leg find its game on the ESPN scoreboard for the state's date (NBA or NFL). If any game is not final, stop quietly; the next tick tries again.
4. GRADE every leg from the final ESPN summary box score, never from a live score or a news story:
 - Player prop 'N+ <stat>': the player's final number must be N or more. Combined stats (PRA, PR, PA, rush+rec) are added from the same box score.
 - Spread 'Team +X' or 'Team -X': team final score plus X (or minus X) must beat the opponent's final score. A tie on the number is a push, not a hit.
 - Moneyline: the team won.
 - Anytime TD: the player has a rushing or receiving touchdown in the box score.
 A player who did not play makes the leg void, not a hit. If ANY leg is a miss, a push, void or cannot be confirmed: write result 'lost' (a clear miss) or leave it 'pending' (push, void or unsure) in ladder_state.json with the numbers in 'graded', notify the owner with the numbers, and STOP. No reel. Never post 'cashed' on a ticket with a push or void leg; the owner decides those.
5. ALL LEGS HIT: N = the rung, stake and pays from the state, next = pays doubled.
 SPEC (spec.json): {"day": day_count, "rung": N, "hook": "CASHED", "hook_sub": "<stake> into <pays>", "hook_line": "Rung N of 10. N for N this climb.", "bar": "RUNG N CASHED", "title": "THE LADDER", "tag": "RUNG N CASHED", "stake", "pays", "combined", "final_big": "<stake> into <pays>", "final_sub": "Next rung: <pays> to <next>.", "question": "RUNG <N+1> NEXT", "images": "nba_images.json" or a merged NFL images file, "legs": [{"name", "pick", "game", "img"}]}.
 For each leg, 'pick' is the posted pick plus the real result, for example '40+ rec yds. Had 72.' or for a team leg the final score, for example 'Won 27-17'. Keep 'pick' under 26 characters. Never change the posted line. At most 6 legs. Rung 10 uses question 'WE DID IT' and final_sub '$10 into $10,240.'.
6. BUILD, VERIFY and POST exactly as ceo/jobs/host_reel.md steps 6 to 8 (same script, same checks, thumb_offset 4000). In the 5.0 second frame confirm every result on the card matches the box score.
 CAPTION:
 'Cashed. Rung N: <stake> into <pays>.' then one line per leg as '<leg as posted>: <real result>', then 'N for N this climb. Next rung: <pays> to <next>.', then 'Riding or fading?', then "Model's read, not a lock. 21+. 1-800-GAMBLER.", then '#ladderchallenge #sportsbetting' plus #NBAprops or #NFLprops. No percent sign. No person named for the brand. Never the words guaranteed or can't lose.
7. STATE: set result 'cashed', 'graded' (the numbers) and 'cashed_reel' (the permalink) in ladder_state.json and commit.

FINISH: one line in ceo/LOG.md and a push with the permalink, saying the reel is silent and needs the owner's trending sound.
