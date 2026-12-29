# DAILY CARD (owner, Dec 28: read this first, it replaces the way picks are chosen below)

The old way locked a card first and checked prices after, so it skipped day after day. Now prices come first.
1. Orders and dedupe as always: if a post starting 'Best ' went up today, stop. A skip by an earlier run today does NOT count as done.
2. Download daily_card.py, nba_depth.py, nba_all.json (LARGE FILES method), nba_lines.json, dnb_manual.json and nba_depth.json from main. nba_lines.json must be dated today.
3. Run: python3 daily_card.py nba_all.json nba_lines.json dnb_manual.json nba_depth.json card.json
4. Use 'picks' exactly as listed: the pick and the real DraftKings price. The filters and the second look are already inside it. Do not run nba_picks.json, prop_finder.py or research_depth.py for this post. Do not swap or add picks.
5. Recheck each player on the ESPN injury report right before posting. Drop anyone Out, Doubtful, Questionable or Day-To-Day.
6. 3 or more left: post them with the reel FORMAT below, titled 'Best 5', 'Best 4' or 'Best 3'. The data line is '<hit10> of his last 10. <hit20> of his last 20.' Fewer than 3: no Best post, log it, and the daily_floor job covers the day.
This picker makes sure real, priced props get posted. It has not shown a profit in testing, so never claim an edge or a winning record for it.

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

# best5: READ THIS FIRST (research desk, Dec 14)

If ceo/ORDERS.md or today's ceo/LOG.md says the Best 5 is done today, or the owner gave his own picks, post nothing new.
RUN THE RESEARCH DESK FIRST. In the workbench download prop_finder.py, nba_all.json (over 1 MB: use the LARGE FILES method in IG_POSTING.md), nba_lines.json and dnb_manual.json from the repo. Check nba_lines.json is dated today (if not, SKIP and notify 'no DraftKings prices'). Then run
  python3 prop_finder.py nba_all.json nba_lines.json dnb_manual.json board.json --exclude-teams <teams from today's orders, comma separated> --exclude-players "<names from today's orders>"
It finds props the way the owner picks them: a strong record over the last 5, 10, 20 and 40 games at the line DraftKings actually sells, plus a matchup to exploit, on rested healthy players. board.json holds: board (every qualifying prop, best first, each with a 'why' line), best5, ladder, watchlist (props that pass but have no price in the file) and dropped (why the rest failed).
Never pick a prop that is not on the board. Never move a line yourself. Never invent a price. Recheck every player you use on the latest injury report and drop anyone Out, Doubtful or Questionable; replace only from the board, in order.
POST the 'best5' list from board.json exactly: the pick, the real price, and the 'why' numbers for the data line. Each is priced -300 or longer and from a different game. If it holds 3 or 4 picks, post that many and title it 'Best 3' or 'Best 4'. If it holds fewer than 3, SKIP, and notify with the board, the watchlist and the dropped counts so the owner can pick by hand. Never pad the card.
FORMAT: a reel built with ticket_reel/make_ticket_reel.py in Best 5 mode (spec keys: title 'BEST 5 PROPS', tag and hook as the date like 'DEC 14', hook_sub 'Best 5 Props', hook_line 'Pick by pick. The data behind each.', bar 'DEC 14  ·  BEST 5 PROPS', final_big 'Best 5 Props', final_sub 'Which of the five are you on?', question 'WHO YOU GOT?', per 1.6, and each leg with name, pick, price, game, img, and data as one short line such as '9 of his last 10. 10 of 10 at home.'). No percent sign anywhere. Caption starts 'Best 5 Props, <Mon D>.' then one line per pick with its price, then the question, the disclaimer and 3 hashtags. After posting, append to ceo/LOG.md that the Best 5 is done for today.
The older carousel instructions below apply only if the reel cannot be built.

# best5 (daily; post the NBA Best picks)

You post the day's NBA Best picks. Common rules in ceo/COMMON.md apply.

INPUT (this fixed a real failure): do NOT use raw.githubusercontent.com for data. Read nba_picks.json with GITHUB_GET_REPOSITORY_CONTENT {owner TransferSportal, repo TransferSportal, path nba_picks.json, ref main} (base64 in data.content). Use the card for today's date in America/New_York. The lock_data job locks it (usually about 4:10 PM). If the card is null or its date is not today, wait up to 10 minutes re-reading every 2 minutes; if still not today, SKIP and notify that the Best card is not locked. The card holds 3 to 5 picks (a thin slate gives fewer; some are marked lean). Each pick has name, team, opp, stat, line, hit10/hit20 or floor, side (overs only), proj, price (may be null) and line_src ('model' or 'book').

REAL DRAFTKINGS LINES ONLY (owner rule; a past post said 'lines are the model's own' and that must never happen again): for every pick confirm the DraftKings line and price with SGPLab (lines, alt_lines, projections, slate; load them with ToolSearch). Use the real DraftKings number for that exact player, stat and side over. If DraftKings has the same line, keep it with its price. If DraftKings has a different main line, use an alternate line from alt_lines only when DraftKings really offers it and its price is not shorter than -300. A pick with no real DraftKings market, or priced -300 or shorter (for example -350), is DROPPED. Never write the words 'model line', never invent a price. Overs only. If fewer than 3 picks remain, SKIP and notify exactly which picks failed.

DEDUPE: INSTAGRAM_GET_IG_USER_MEDIA {limit 5}. If a post whose caption starts with 'Best ' was already published today (America/New_York), SKIP and notify. Do not double post.

RESEARCH BEFORE KEEPING A PICK: last 10 hit rate 8 of 10 or better (prefer 15 of 20 over the last 20), steady minutes (28 or more in 7 of the last 10 for starters), home or away split not against it, rest or back-to-back, the opponent's defense against that stat, and blowout risk from the spread and total (SGPLab slate, game_flow): drop a minutes-dependent over when the spread is 10 or more unless game_flow shows he plays in garbage time. Never two picks from the same game unless they are different teams' players and neither depends on the other's minutes.

SAFETY RECHECK (mandatory): for each pick check current injury and lineup news. If any player is out, doubtful or unconfirmed, or his game already tipped, drop that pick and post the rest if at least 3 remain; if fewer, or anything looks off, SKIP and notify. Never recommend Donovan Mitchell. Overs only.

SLIDES (3, spec format in IG_POSTING.md): Slide 1 type title: k the game name and date (for example 'NBA CUP FINAL · DEC 11', or 'NBA · <date>' for a full slate), big 'BEST <span class="g">N</span>' (N = number of picks), sub 'NBA props. Model picks.<br/>Tonight, <game and tip ET>'. Slide 2 type rows: k "TONIGHT'S PICKS", heading 'All overs.', one row per pick (name, sub 'Over L stat · price' with the real DraftKings price, chip 'X/10', img headshot). Slide 3 type rows: k 'WHY THE MODEL LIKES THEM', heading 'The numbers', one row per pick (name like 'Tatum PRA', sub 'Projected P vs L · M min', img), closer 'Every pick graded. Win or loss.' No win-probability number anywhere.

CAPTION: 'Best N for tonight.' (add the game name if one game), then one line per pick 'Player over line stat (X of 10) price' with the real DraftKings price, then 'Which of the five are you on?' (use the real count), then the disclaimer and 3 hashtags like #NBAprops #bestbets #propbets. No percentages.

FINISH: push notification with the permalink and picks, or the exact skip reason. A run that ends in seconds with no post and no notification is a failure.
