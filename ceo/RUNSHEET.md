# CEO run sheet

One scheduled task (the CEO) wakes up four times a day (ET): about 9:03 AM, 1:03 PM, 4:03 PM and 9:03 PM. Work out which tick this is from the Eastern time and weekday (use mcp__claude_ai__current_time). Time before noon is tick A, noon to 3:29 PM is tick B, 3:30 to 6:59 PM is tick C, 7 PM or later is tick D. If the task was fired by hand with text naming one job, run only that job.

First: read ceo/COMMON.md and ceo/LESSONS.md. Then run the jobs for the tick, one at a time, in this order. Open each playbook in ceo/jobs/<name>.md and follow it. After each job, one push notification, then the next job. A failed job never blocks the next.

TICK A (about 9 AM ET)
1. morning_data (daily). Must run at or after 9:00 AM ET. This is the Sunday final lock for the NFL card.
2. results (daily). Grades yesterday's NBA Ladder and Best 5.
3. nfl_results (Monday and Tuesday only).
4. weekly posts: soft_defenses (Tuesday), role_watch (Wednesday), weather (Friday), top15 (Saturday).
5. lottery (Sunday only, after step 1).

TICK B (about 1 PM ET)
1. ladder_data (daily). Must run at or after 1:00 PM ET.
2. ladder (daily). Posts the Ladder rung. The first goal is to post around 1:30 PM ET.
3. host_reel (daily). Recaps the Ladder rung just posted.

TICK C (about 4 PM ET)
1. lock_data (daily). Must run at or after 4:00 PM ET. It locks the NBA Best 5.
2. best5 (daily).
3. thursday_td (Thursday only), cheat_sheet (Friday only).

TICK D (about 9 PM ET)
1. audit (daily). Grades every slot posted today, logs grades, and writes lessons to ceo/LESSONS.md.

CONTEXT RULE: a tick runs several jobs in one session. Keep tool output small: print only what you need, save big files to disk, and never paste a whole file into the conversation. If you are running low on room, finish the current job, notify, and for each job left send a push notification saying it did not run and why.

NOT IN THE CEO: the 5:47 PM engagement reminder stays its own tiny task.
