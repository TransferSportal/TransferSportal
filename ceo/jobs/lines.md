# Job: lines (the DraftKings line desk)

Goal: every pick job has real, fresh DraftKings prices, and the owner knows right away when it does not. This job posts nothing to Instagram and never invents a price.

HOW PRICES ARRIVE: nba_lines.py runs inside the GitHub workflow daily.yml with a licensed odds feed (the key lives in GitHub secrets; never read, print or ask for it). It writes nba_lines.json on main: {date, fetched, book, lines{player{pts,reb,fg3,pra{line,over,under}}}}. It fetches once a day at or after 1 PM Eastern. Do NOT call DraftKings directly: its site refuses servers, and working around that is not allowed.

STEPS
1. Read nba_lines.json (large file: proxy_execute GET /repos/TransferSportal/TransferSportal/contents/nba_lines.json with Accept application/vnd.github.raw+json).
2. FRESH? It is fresh if date is today (Eastern) and lines has at least 20 players. Note the fetched time and the player count.
3. IF NOT FRESH and it is after 1:05 PM Eastern: start the workflow once with GITHUB_CREATE_A_WORKFLOW_DISPATCH_EVENT {owner TransferSportal, repo TransferSportal, workflow_id daily.yml, ref main}, wait up to 6 minutes checking every 2 minutes, then read the file again. Never dispatch more than once per run.
4. COVERAGE: count tonight's games (from the 'game' field) and list any game with no players priced.
4b. ALT LINES: every stat entry has an 'alts' map: every Over rung DraftKings posts for that player, as {"11.5": -840, "14.5": -350, ...}. 'N or more' is the same bet as Over N minus 0.5 (12+ points is the 11.5 rung). Count how many alt prices the file holds. These are the real prices for any Ladder or Best 5 leg. A leg whose exact rung is not in 'alts' has NO real price and cannot be posted with one.
4c. MISSING PLAYERS: read nba_all.json (large file method). List every player who plays tonight, is not Out, averages 28 or more minutes over his last 10 (min_l10) and has NO entry in nba_lines.json. These are the gaps. Name up to 8 in the log line.
4d. PRICE SHEET: write ceo/PRICES.md (replace it each run) and commit it: the fetched time, then one line per player in tonight's games who has alts, sorted by game: '<Player> (<TEAM>) | pts: 12+ -840, 15+ -350, 18+ -172 | reb: ... | 3s: ... | pra: ...' using the N+ form (rung + 0.5). This is the sheet the owner and every pick job read, so nobody has to read prices off a phone.
5. NOTIFY (the separate line desk task sends one push every run; inside the CEO send one only when something is wrong). Include the player count, the alt price count and the missing players. When something is wrong: 'Lines desk: no DraftKings prices for today (<reason>)' or 'Lines desk: prices in, but <N> games missing'. When prices are fresh and complete, send nothing and let the next job run.
6. If prices are missing after step 3, the pick jobs in this tick (ladder, best5) must skip with the reason 'no DraftKings prices', not post with model lines.

LIMITS: one feed pull a day costs about 40 credits. Extra pulls (11 AM, 4 PM) are OFF until the owner approves the credit use.
