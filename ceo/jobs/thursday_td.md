# thursday_td (Thursday before kickoff; Thursday night TD picks)

Common rules in ceo/COMMON.md apply. The picks are frozen at kickoff, so post once and never edit.

1. DEDUPE: if a post today has a caption starting 'Thursday TD picks', SKIP and notify.
2. FIND THE THURSDAY GAME: check the NFL schedule (ESPN) for a game kicking off Thursday evening America/New_York. If none, SKIP and notify 'no Thursday game'. Note the kickoff time. If kickoff is less than 45 minutes away or has passed, SKIP and notify.
3. PICKS: read the current card (largest week number N), then data.json for the two teams. Take the model's top anytime TD scorers from the two teams, at most one per team for the first two, up to 4 players total, who are not Out or Doubtful. Recheck every player on the latest injury report and inactives news. Use only real DraftKings prices not shorter than -300 (leave the price off otherwise). If fewer than 3 clean picks remain, SKIP and notify.
4. REASONS: one real line per player from data fields (scoring games of games played, last 5, red zone and goal line touches per game, the opponent's rank for yards allowed to the position from nfl_dvp.json). Lead with the strongest true fact. Do not show a weak stat.
5. SLIDES (spec format in IG_POSTING.md): Slide 1 title: k 'THURSDAY NIGHT · [AWAY] AT [HOME]', big 'THURSDAY<br/><span class="g">TD PICKS</span>' sized per the guide, sub 'Posted before kickoff. Every pick graded.' Then a rows slide with headshots (nfl_images.json key 'Full Name|TEAM'): name, sub the reason, right the real price or the rank.
6. CAPTION must start with 'Thursday TD picks.' then the matchup and kickoff time, one line per player with price if real, then the disclaimer and 3 hashtags (#TNF #anytimeTD #NFLprops). No percentages.
7. POST and notify as COMMON.md says. The Monday and Tuesday NFL results post grades these.
