# daily_floor: no day without a post (owner, Dec 28)

Runs at the 5:40 PM tick, after best5. It posts ONLY if nothing at all has been posted on the account today (America/New_York). If anything went up today, quiet skip. One post, never two.

Pick the first option that works:
A. FOOTBALL TONIGHT (Monday night, or any NFL game kicking off tonight at least 45 minutes away): a reel named 'Monday TD picks' (use the real day). 4 players from the two teams with the most games with a rushing or receiving touchdown this season, from ESPN game logs, at least 1 from each team when he has scored in 4 or more games. Check official inactives or the ESPN injury report first. Each leg: name, 'Anytime TD', team, 'Scored in X of Y games'. No price unless it is a real DraftKings price from today.
B. NBA TONIGHT: run daily_card.py (see ceo/jobs/best5.md) and use 'streaks' from card.json. Needs at least 3. Reel title 'HOT STREAKS', each leg: name, the streak such as '25+ points', then 'X of his last 10'. Caption starts 'Hot streaks tonight.' These are streaks, not picks: do not call them bets, picks or a card, and show no price. Recheck injuries first.
C. No games at all: quiet skip and one push that says there were no games.

FORMAT: ticket_reel/make_ticket_reel.py with no 'stake' key. Spec keys: hook, hook_sub, hook_line, bar, title, tag, final_big, final_sub, question, images, legs[name, pick, game, time, img]. The example that worked is https://www.instagram.com/reel/Dhg0s7vx3dv/ . Headshots can be fetched from the ESPN headshot address when the images file does not have the player. Check a preview before posting. Silent reel, caption ends with the disclaimer and 3 hashtags.

FINISH: log line and one push with the link. If this job fails, the push must start with 'NO POST TODAY' and say exactly why.
