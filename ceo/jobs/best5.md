# best5: READ THIS FIRST (added Dec 14 after the model's card came out unpostable)

The model's own card in nba_picks.json picks the safest line and ignores the price, so its picks land at prices like -900 with no DraftKings price attached. Do NOT post from that card.
BUILD THE CARD WITH best5_priced.py: in the workbench download best5_priced.py, nba_all.json (over 1 MB: use the LARGE FILES method in IG_POSTING.md), nba_lines.json and dnb_manual.json from the repo, then run
  python3 best5_priced.py nba_all.json nba_lines.json dnb_manual.json card.json --exclude-teams <teams from today's orders, comma separated> --exclude-players "<names from today's orders>"
It prints the card and writes card.json. Every pick in it has a real DraftKings price between -300 and +100 and a record at THAT line of at least 8 of the last 10 and 16 of the last 20. Check that nba_lines.json is dated today first; if it is not, SKIP and notify 'no DraftKings prices'.
Post the picks in card.json exactly: the pick, the price, nothing changed. If it returns 3 or 4 picks, post that many and title it 'Best 3' or 'Best 4'. If it returns fewer than 3, SKIP and notify with the 'dropped' counts. Never pad the card. Never move a line yourself.
Then recheck each player on the latest injury report and drop anyone Out, Doubtful or Questionable (do not replace from memory; use the 'bench' list in card.json, in order, one per game).
The rest of this file covers slides, caption and posting.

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
