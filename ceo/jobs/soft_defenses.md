# soft_defenses (Tuesday about noon; which NFL defenses give up the most)

Common rules in ceo/COMMON.md apply. Download nfl_images.json, nba_images.json, data.json and nfl_dvp.json as needed.

1. DEDUPE: if a post in the last 5 days has a caption starting 'Weekly: Soft defenses', SKIP and notify.
2. DATA: read nfl_dvp.json ('cols' and 'rows'; each row has team, 'v' values and 'r' ranks per column; for example rbr is rushing yards allowed to backs and rbc is receptions allowed to backs; read cols to see every key). Use only keys you can name from cols. Pick three positions with clean data (backs, receivers, tight ends; add quarterbacks only if a key exists). For each, find the 5 defenses with the worst rank (most allowed) using the rank field and show the number from the v field.
3. NEXT OPPONENT: from data.json find which team each soft defense faces next (the players' next_opp field) and, for the matchup, the one offensive player at that position with the highest model rank who is not Out or Doubtful (check the injury fields and a current injury report). Drop any matchup that does not line up cleanly. If fewer than 3 clean defenses remain for a position, drop that position; if fewer than 2 positions remain, SKIP and notify.
4. SLIDES (spec format in IG_POSTING.md): Slide 1 title: k 'WEEKLY · SOFT DEFENSES', big 'SOFT<br/><span class="g">DEFENSES</span>' sized per the guide, sub 'Who gives up the most. Who faces them next.' Then one rows slide per position: heading the position, each row = the defense (name its team), sub = what it allows (value and league rank) and the player to watch with his team, right = the rank. Use headshots for the player to watch when the key exists in nfl_images.json.
5. CAPTION must start with 'Weekly: Soft defenses.' then 3 short lines naming the softest defense at each position with the player to watch, then the disclaimer and 3 hashtags (#NFLprops #matchups #playerprops). No percentages.
6. POST and notify as COMMON.md says.
