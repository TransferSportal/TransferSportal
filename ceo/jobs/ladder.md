# SECOND LOOK (owner's order, Dec 15): every pick passes this before it posts

After prop_finder.py builds board.json, run the second look on it. Download research_depth.py and nba_defense_depth.json from the repo, then
  python3 research_depth.py nba_all.json board.json depth.json nba_defense_depth.json
It pulls each player's game log and adds, for every prop on the board:
- chances: shots, threes and free throws attempted and his per-30-minute rate, last 5, 10, 20 and season
- full minutes: his record only in games where he played close to his normal minutes
- the floor: his worst result in his last 10 full-minutes games, against the line (cushion)
- head to head: every game against tonight's opponent this season and last, game by game
- defense: how tonight's opponent defends each play type and shot zone (rank 1 is toughest, 30 is softest), with its soft and tough spots listed
- flags and a verdict: clean, caution or drop
Rules:
1. A prop with verdict 'drop' is never posted. Replace it with the next prop on the board that is not 'drop'.
2. For the Ladder, prefer 'clean' legs. Use a 'caution' leg only if no clean leg is left, and say which flag it carries in the notification.
3. Count hits at the real line. Never describe a streak at a lower number than the pick.
4. The data line on each pick's card comes from this file: his record, his floor or his history against this opponent, whichever is strongest and true.
5. If research_depth.py fails or returns 'no game log' for a player, do not post that player. If it fails for the whole board, SKIP and notify.
6. For assist and rebound props on the final card only, if the Firecrawl scrape tool is available, read the player's team page for chances (ceo/jobs/research_depth.md has the links) and put the last-10 average in the notification. If the tool is not available, say so in the notification and carry on.
The owner's own legs are still posted exactly as given. Run the second look on them anyway and put the flags in the notification, but change nothing.

# ladder: RESEARCH DESK (added Dec 14, read before the rest)

RUN THE RESEARCH DESK FIRST. In the workbench download prop_finder.py, nba_all.json (over 1 MB: use the LARGE FILES method in IG_POSTING.md), nba_lines.json and dnb_manual.json from the repo. Check nba_lines.json is dated today (if not, SKIP and notify 'no DraftKings prices'). Then run
  python3 prop_finder.py nba_all.json nba_lines.json dnb_manual.json board.json --exclude-teams <teams from today's orders, comma separated> --exclude-players "<names from today's orders>"
It finds props the way the owner picks them: a strong record over the last 5, 10, 20 and 40 games at the line DraftKings actually sells, plus a matchup to exploit, on rested healthy players. board.json holds: board (every qualifying prop, best first, each with a 'why' line), best5, ladder, watchlist (props that pass but have no price in the file) and dropped (why the rest failed).
Never pick a prop that is not on the board. Never move a line yourself. Never invent a price. Recheck every player you use on the latest injury report and drop anyone Out, Doubtful or Questionable; replace only from the board, in order.
If the owner gave today's legs, post those exactly and ignore the board. Otherwise use the 'ladder' entry in board.json: 2 to 5 legs from different games that combine to +100 or longer with the best chance by record and matchup. If 'ladder' is null, SKIP and notify with the board and the watchlist so the owner can set the rung by hand. All the rules below (one Ladder a day, never restart a live climb, hard filters) still apply.

# ladder (daily; post the NBA Ladder rung)

You post the day's NBA Ladder rung. Common rules in ceo/COMMON.md apply. Read ceo/LESSONS.md first.

## ONE LADDER A DAY (hard rule, check this before anything else)
1. Read ladder_state.json on main (GITHUB_GET_REPOSITORY_CONTENT). If its date is today (America/New_York) and posted is true: STOP. Do not post, even if no 'Rung' post shows on Instagram. The owner may have deleted a post on purpose, and a deleted post is never replaced. Notify 'Ladder: already posted today, nothing to do' only if this run was started by hand; otherwise stay silent.
2. The ONLY exception: this run was started by hand and its text contains the words OWNER OVERRIDE. Then follow that text exactly.
3. Never start a new attempt (back to Rung 1 at $10) unless the previous rung is graded a LOSS from final box scores. If the previous rung's games are not final or cannot be graded, STOP and notify. A live climb is never restarted.
4. If the run text from the owner names exact legs, post exactly those legs. Never add, drop or swap a leg. If one of his players is Out, Doubtful or Questionable, do not post: notify him and stop.
5. Right after publishing, write ladder_state.json on main with GITHUB_COMMIT_MULTIPLE_FILES: {"date": "<today>", "posted": true, "rung": N, "attempt": K, "legs": [the legs as posted], "combined": "<price>", "permalink": "<link>", "posted_at": "<time ET>"}. If the write fails, notify the owner that the state file was not saved.

## HARD FILTERS on the frozen file (apply before any ranking; these are not suggestions)
Drop a leg if ANY of these is true:
- b2b is true (his team played yesterday).
- matchup is below 0.96 (the opponent allows clearly less of that stat to his position).
- the player is in dnb_manual.json on main (the do-not-bet list). Read that file every run.
- hit10 is below 0.9 or hit20 is below 0.8.
- spread is 9 or more and the stat is points, threes or a points combo.
- price is shorter than -450, or there is no real price.
- the owner's run text rules him out. Rules in the run text are binding.
Then no two legs from the same game. If the legs that remain cannot reach +100 combined in 3 to 5 legs, SKIP and notify what was missing. Never loosen a filter to make a rung.

INPUT: Use the GitHub contents API for ladder_picks/<TODAY in America/New_York, YYYY-MM-DD>.json (ref main). It holds the frozen legs (name, team, opp, home, tip, stat, line, price, book, hit10, hit20, proj, p, flag...). The ladder_data job creates it. If the file is missing, retry every 3 minutes for up to 15 minutes. If still missing, or locked is false, or it has no legs: SKIP and notify that the Ladder had no legs today.

DEDUPE: if a post whose caption starts with 'Rung' was already published today (America/New_York), SKIP and notify. Never double post.

RUNG STATE: The Ladder is 10 rungs: $10, 20, 40, 80, 160, 320, 640, 1280, 2560, 5120 (finish $10,240). History, attempt 1: Rung 1 (2026-12-11, $10 to $20): Tatum over 5.5 rebounds and Derrick White over 11.5 points, CASHED. Rung 2 (2026-12-12, $20 to $40): Towns over 9.5 rebounds, Avdija over 19.5 points, Harden over 1.5 threes, CASHED. Rung 3 (2026-12-13, $40 to $80): Randle, Kenrich Williams and Bey, +110 combined, CASHED (confirmed by the Dec 13 results post). To find today's rung: read the most recent prior post whose caption starts with 'Rung', take its rung number and legs, then grade each leg from the final box score (ESPN game page). All legs cleared = win: today is the next rung at double the stake (after Rung 3, today is Rung 4, $80 to $160). Any leg missed = loss: today is Rung 1 at $10 and the attempt number goes up by one. A leg whose player did not play is void: if the other legs cleared, treat it as a win. If you cannot get final box scores or the result is unclear, do NOT guess: SKIP and notify that the previous rung could not be graded. Include the grading, with each leg's real stat, in the notification and the caption.

RESEARCH BEFORE PICKING (this decides whether the rung wins; rungs get bigger so be stricter each day). For every candidate leg in the frozen file:
 a) Hit rate: last 10 of 8 or better, prefer last 20 of 15 or better. Check with SGPLab (hit_rates window l10, player_card). Drop a leg whose line moved up recently or whose recent games sit right at the line.
 b) Price: real DraftKings price only, never shorter than -450, never invented. Overs only. Never Donovan Mitchell.
 c) Role and minutes: confirmed starter or top-8 rotation player with 28 or more minutes in at least 7 of his last 10. Check his last 3 games for a minutes drop, foul trouble or an injury return on a limit. Drop him if minutes are trending down.
 d) Blowout risk: tonight's spread and total (SGPLab slate or the frozen file). If the spread is 10 or more, drop minutes-dependent overs (points, threes, PRA) for starters on either team unless game_flow shows he plays through garbage time; rebounds and assists on a tight line are acceptable. Prefer games with a spread under 9.
 e) Matchup and rest: does the opponent allow a lot of that stat to the position (SGPLab play_style or the frozen file), is it the second night of a back-to-back (a negative for a veteran starter), home or road split.
 f) Teammate absences: SGPLab onoff_tonight or minutes_overlap; only count a teammate who is confirmed Out.
 g) Independence: never two legs from the same game, and not two legs that need the same game script.
Rank by confidence: highest combined floor first, not highest price. Say which checks each leg passed in the notification.

PICK THE RUNG: 1 to 5 legs (overs only, never more than 5) from the vetted legs so the combined decimal odds are at least 2.0, preferring the fewest legs, then the highest last-10 hit rates, then the best projection over the line. Use the order the Ladder page uses if App.ladder.jsx defines one. Combined price = product of the legs' decimal odds, shown as American odds. If the vetted legs cannot reach 2.0 without breaking a rule, do not loosen the rules: SKIP and notify what was missing.

SAFETY RECHECK (two passes): First pass when you pick: for every leg check current injury and lineup news (official report, ESPN, team news, beat reporters). Second pass right before you publish, within 10 minutes of the post: check every leg's player again. If any player is out, doubtful, questionable or unconfirmed, or a leg's game has already tipped, rebuild the rung without that player. If no valid rung remains, SKIP and notify why. Never post a rung with a player who may not play.

SLIDES (3, spec format in IG_POSTING.md): Slide 1 type title: k 'THE LADDER · RUNG N OF 10', big '$X<br/><span class="g">→</span> $2X' with size 237, sub 'the game and tip time in ET'. Slide 2 type rows: k 'N LEGS. ALL OVERS.', heading "Tonight's rung", one row per leg (name, sub 'Over L stat', right = American price, img = headshot), bigline '+XXX combined', note 'Prices from DraftKings.' Slide 3 type rows: k 'WHY THE MODEL LIKES THEM', heading 'The numbers', one row per leg (name, sub 'Projected P vs a L line', chip 'X of 10', img), closer 'X of the last 20 games cleared.<br/>Every rung posted. Win or loss.' (drop the first line if the data does not support it). No win-probability number anywhere.

CAPTION: short, no explaining what the Ladder is.
Rung N. <game/context>.

<Player over line stat (price)> one per line

<+XXX> combined. <One line with the real hit rates, e.g. 'Tatum is 10 for 10 on this number.'>

Win and we go to $<2X>.

Riding or fading?

Model's read, not a lock. 21+. 1-800-GAMBLER.

#NBAprops #ladderchallenge #<relevant tag>
If the previous rung won, open with one short line like 'Rung N-1 cashed.' followed by the real finishing stats of each leg. If it lost, open with 'Rung N-1 missed. Attempt K starts at $10.' and say which leg missed and what he finished with. Be straight about losses. No percentage chance.

FINISH: push notification with the permalink, the rung, the legs, the checks each passed and how the previous rung graded, or the exact skip reason.

OPS PAGE LOG (best effort, never delay the post): after posting, if ArtifactData is available, on https://claude.ai/artifact/QfabeK3cagpgUxWunycg7d write one doc per leg in collection 'legs' and one 'feed' doc with the permalink. Ignore any failure.
