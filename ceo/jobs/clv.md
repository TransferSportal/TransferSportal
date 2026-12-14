# Job: clv (the closing line tracker)

Goal: know whether our picks beat the market, not just whether they won. Posts nothing.

1. Read today's 'Rung' post and 'Best ' post captions (INSTAGRAM_GET_IG_USER_MEDIA, limit 15). List every leg: player, stat, line, posted price (blank if the caption shows none).
2. Read nba_lines.json (large file method in ceo/jobs/lines.md). For each leg note the book's main line and over price for that player and stat, and the file's fetched time. This is the post-time market, not the close.
3. CLOSE PRICE: only if a second price file from after 6 PM Eastern exists (nba_lines_close.json on main, same shape). If it does not exist, write 'close n/a'. Never estimate a closing price.
4. Append to ceo/CLV_LOG.md (create if missing), one line per leg: '<YYYY-MM-DD> | <Ladder or Best> | <player> <stat> <line> | posted <price or n/a> | market <main line> at <over price>, <fetched time ET> | close <price or n/a>'. Commit with GITHUB_COMMIT_MULTIPLE_FILES.
5. NOTIFY only on error. The improve job reads this log.

NOTE: the closing pull (a second feed pull near tip-off, about 40 credits a day) is OFF until the owner approves the credit use. Until then this job logs post-time prices only.
