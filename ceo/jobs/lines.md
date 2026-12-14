# Job: lines (the DraftKings line desk)

Goal: every pick job has real, fresh DraftKings prices, and the owner knows right away when it does not. This job posts nothing to Instagram and never invents a price.

HOW PRICES ARRIVE: nba_lines.py runs inside the GitHub workflow daily.yml with a licensed odds feed (the key lives in GitHub secrets; never read, print or ask for it). It writes nba_lines.json on main: {date, fetched, book, lines{player{pts,reb,fg3,pra{line,over,under}}}}. It fetches once a day at or after 1 PM Eastern. Do NOT call DraftKings directly: its site refuses servers, and working around that is not allowed.

STEPS
1. Read nba_lines.json (large file: proxy_execute GET /repos/TransferSportal/TransferSportal/contents/nba_lines.json with Accept application/vnd.github.raw+json).
2. FRESH? It is fresh if date is today (Eastern) and lines has at least 20 players. Note the fetched time and the player count.
3. IF NOT FRESH and it is after 1:05 PM Eastern: start the workflow once with GITHUB_CREATE_A_WORKFLOW_DISPATCH_EVENT {owner TransferSportal, repo TransferSportal, workflow_id daily.yml, ref main}, wait up to 6 minutes checking every 2 minutes, then read the file again. Never dispatch more than once per run.
4. COVERAGE: count tonight's games (from the 'game' field) and list any game with no players priced.
5. NOTIFY only when something is wrong: 'Lines desk: no DraftKings prices for today (<reason>)' or 'Lines desk: prices in, but <N> games missing'. When prices are fresh and complete, send nothing and let the next job run.
6. If prices are missing after step 3, the pick jobs in this tick (ladder, best5) must skip with the reason 'no DraftKings prices', not post with model lines.

LIMITS: one feed pull a day costs about 40 credits. Extra pulls (11 AM, 4 PM) are OFF until the owner approves the credit use.
