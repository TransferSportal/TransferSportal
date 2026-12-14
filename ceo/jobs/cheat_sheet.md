# cheat_sheet (Friday; NFL cheat sheets)

Common rules in ceo/COMMON.md apply.

INPUT: the public repo TransferSportal/TransferSportal on main. The NFL cheat sheet view is defined in App.nflsheets.jsx (one row per player for a stat: the highest alt number he cleared often enough over his last 10, plus matchup and splits). Its data comes from the repo's NFL data files (data.json is a build output and may not be on main; look at daily.json, nfl_dvp.json and the picks/ folder for the current week, and the repo's python scripts for how rows are built). Read files through the GitHub contents API. Build the top cheat sheet rows for this week's slate from real data only: for each of 4 to 6 standout players give the stat, the alt number, last-10 hit rate and the matchup note (yards allowed rank to the position when available). Check injuries and inactives for every player used; drop anyone out, doubtful or unconfirmed. If the data cannot be built reliably, or fewer than 4 clean rows remain, SKIP and notify why. Never invent prices or numbers; show no sportsbook prices unless they are real and sourced.

DEDUPE: if a post this week has a caption containing 'cheat sheet', SKIP and notify.

SLIDES (3, spec format in IG_POSTING.md): Slide 1 type title: k 'WEEK N · SATURDAY BOARD', big 'NFL<br/><span class="g">CHEAT SHEET</span>' with size 165, sub 'Last 10 games. Matchup. One number each.' Slide 2 type rows: k 'THE BOARD', heading 'Cheat sheet', one row per player (name, sub 'stat and number, hit X of last 10', right the alt number, img nfl key 'Full Name|TEAM'). If more than 6 rows, split across slide 2 and a slide 3 with the same format. Final slide type rows or text: the matchup notes per player (name, sub 'matchup note'), closer 'Posted before kickoff.<br/>Every result graded.' No win-probability number anywhere. No negative framing.

CAPTION: 'Week N cheat sheet.' a short list of the top 3 rows, then the disclaimer and 3 hashtags like #NFLprops #cheatsheet #playerprops.

POST and notify as COMMON.md says. If the data does not line up, skip rather than post anything doubtful.
