# research_depth (the second look and its data)

Why: owner's order, Dec 15. Hit rate and position matchup are not enough. Every pick also weighs chances, full-minutes record, the floor, game-by-game history against the opponent, and how the opponent defends play types and shot zones.

## Files
- research_depth.py: the script. Usage and rules are in ceo/jobs/ladder.md and ceo/jobs/best5.md under SECOND LOOK.
- nba_defense_depth.json: team defense by play type (points per possession allowed, rank 1 toughest to 30 softest) for ball-handler, isolation, transition, roll-man, post-up, spot-up, cut and hand-off, plus opponent shooting by zone (restricted area, paint, mid-range, corner three, above-the-break three). The 'asof' field is the day it was read.

## Refreshing nba_defense_depth.json (weekly, or when 'asof' is more than 8 days old)
These are season-to-date tables and move slowly. They are read from NBA's public stats pages with the Firecrawl scrape tool (formats markdown, includeTags ['table'], waitFor 6000), one page each:
- https://www.nba.com/stats/teams/<type>?TypeGrouping=defensive&PerMode=PerGame for type in ball-handler, isolation, transition, roll-man, playtype-post-up, spot-up, cut, hand-off. Columns: TEAM, GP, POSS, FREQ%, PPP.
- https://www.nba.com/stats/teams/opponent-shooting?DistanceRange=By+Zone&PerMode=PerGame. Per zone: FGM, FGA, FG%.
Rank each column across the 30 teams and write the same JSON shape. If the scrape tool is not available in the run, leave the file alone and say in the notification that it is N days old. Never fill it from memory.

## Chances pages (per team, read only for players on the final card)
- Assist chances: https://www.nba.com/stats/players/passing?PerMode=PerGame&TeamID=<id>&LastNGames=10 (column Potential AST)
- Rebound chances: https://www.nba.com/stats/players/rebounding?PerMode=PerGame&TeamID=<id>&LastNGames=10 (column REB Chances)
- One game only: add &DateFrom=MM/DD/YYYY&DateTo=MM/DD/YYYY in place of LastNGames. Use includeTags ['tbody'].
- Player shot zones: https://www.nba.com/stats/players/shooting?DistanceRange=By+Zone&PerMode=PerGame&TeamID=<id>
Team ids follow the pattern 16106127xx (CLE 1610612739, SA 1610612759, DEN 1610612743, POR 1610612757); the rest are on any nba.com/stats/team/<id> link in the defense tables.

## What the Dec 15 backtest showed (small sample, keep honest)
On 25 predictions, recent rebound chances times conversion rate did not beat the plain rebound average. Use chances as a floor check (how low can his opportunity go), not as a better forecast. The model's safest-looking legs have hit about 5 points less often than it says.
