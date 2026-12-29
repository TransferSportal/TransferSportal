# CEO run sheet (v2, BACKUP MODE)

One scheduled task (the CEO) wakes five times a day at :40 past the hour, Eastern: 9:40 AM, 12:40 PM, 2:40 PM, 5:40 PM, 9:40 PM. It runs the same jobs the separate tasks run. Until the owner turns the separate tasks off, the CEO is the backup: every job first checks whether it already happened and skips it if so. That way nothing posts twice, and any job a separate task missed gets done.

First: read ceo/COMMON.md and ceo/LESSONS.md. Work out the tick from the Eastern time (mcp__claude_ai__current_time) and the weekday. If the task was fired by hand with text naming one job, run only that job. Then run the due jobs, one at a time, opening each playbook ceo/jobs/<name>.md. A failed job never blocks the next.

LEAD AGENT (every tick, before the jobs): you are the lead. Read ceo/BOARD.md and the new lines in ceo/LOG.md. Add a row for every 'NEED' note and give it to one job. For every 'DONE' note, check the proof yourself (the file, the post or the box score), then move the row to Closed. When you run a job that has an open row, do that row too. Put rows only the owner can decide in your push, one short line. After the jobs, commit BOARD.md once. This never adds a post, an agent or a schedule, and backup mode still applies.

NOTIFICATIONS IN BACKUP MODE: send a push notification only for a job the CEO actually ran (posted or skipped with a reason). If every job in the tick was already done by a separate task, send ONE line: 'CEO <tick>: all jobs already done'.

TICK 9:40 AM (before 11 AM)
1. results (daily). Dedupe 'Results'.
2. nfl_results (Monday and Tuesday only). Dedupe 'NFL results'.
3. morning_data (daily). Skip if daily.json on main already has today's date (Eastern).
4. scout (daily, posts nothing). The competitor scout. Dedupe: ceo/SCOUT_LOG.md already has today's date.

TICK 12:40 PM (11 AM to 1:59 PM)
1. soft_defenses (Tuesday). Dedupe 'Weekly: Soft defenses'.
2. role_watch (Wednesday). Dedupe 'Weekly: Role watch'.
3. weather (Friday). Dedupe 'Weekly: Weather'.
4. top15 (Saturday). Dedupe 'Top 15'.
5. lottery (Sunday). Dedupe 'Sunday TD lottery'. Remove any leg whose game has kicked off.
6. results_reel (daily). The reel editor. Dedupe: a REELS post today whose caption starts 'Results reel'. Needs today's 'Results' post.
7. community (daily, ALWAYS runs). Replies to new comments on our own posts.

TICK 2:40 PM (2 PM to 3:59 PM)
0. lines (daily, ALWAYS runs, posts nothing). The DraftKings line desk.
1. ladder_data (daily). Skip if ladder_picks/<today>.json already exists on main.
2. ladder (daily). Dedupe 'Rung'.
3. host_reel (daily). Dedupe 'Host:'. Needs today's Ladder post.
4. best5 (daily, MAIN RUN since Dec 28: prices are in by about 1:10 PM, so afternoon games count too). Dedupe 'Best '. Needs nba_lines.json dated today.

TICK 5:40 PM (4 PM to 7:59 PM)
0. lines (daily, ALWAYS runs, posts nothing). The DraftKings line desk.
1. lock_data (daily). Skip if nba_picks.json on main has today's date and at least 3 picks.
2. best5 (daily, second try if the 2:40 PM run posted nothing). Dedupe 'Best '. A skip by another run does not count as done. If no Best 5 post is possible after the games have tipped, skip.
3. thursday_td (Thursday only). Dedupe 'Thursday TD picks'. Skip if the kickoff is less than 45 minutes away.
4. cheat_sheet (Friday only). Dedupe: caption contains 'cheat sheet'.
5. cashed (daily, standing order 13). The cashed reel if today's rung is graded a full hit. Dedupe 'Cashed'. Quiet skip while games are live.
6. daily_floor (daily, ALWAYS checked, last). If nothing at all was posted today, it posts one real item. Standing order 14.

TICK 9:40 PM (8 PM or later)
1. audit (daily). Skip if the Notion Agent Log already has rows dated today from the audit.
2. improve (daily, ALWAYS runs, never skipped by backup mode). Dedupe: skip only if ceo/IMPROVE_LOG.md already has a line starting with today's date (Eastern).
3. clv (daily, ALWAYS runs, posts nothing). The closing line tracker. Dedupe: ceo/CLV_LOG.md already has today's date.
4. community (daily, ALWAYS runs). Replies to new comments on our own posts.
5. cashed (daily, standing order 13). Same job as the 5:40 PM tick, for night games. Dedupe 'Cashed'.
6. growth (Sunday only, posts nothing). The growth analyst. Dedupe: ceo/GROWTH_LOG.md already has a line starting with today's date.

FIXER (every tick): after each job, if it failed or was skipped for a technical reason (tool error, failed render, voice or upload failure, missing file), open ceo/jobs/fixer.md and run it for that job before moving to the next job. A normal skip (dedupe, no data, a closed window, a rule check) is not a failure and does not call the fixer. At the 9:40 PM tick, run the fixer once more for any job still broken today. The fixer logs to ceo/FIX_LOG.md and the improve job reads it.

CONTEXT RULE: a tick runs several jobs in one session. Keep tool output small: print only what you need, save big files to disk, never paste a whole file into the conversation. If you are running low on room, finish the current job, notify, and for each job left send a push notification saying it did not run and why.

NOT IN THE CEO: the 5:47 PM engagement reminder stays its own tiny task. The owner's Morning brief, Heartbeat and the Indiana CRE briefing are not part of this model and are never touched.
