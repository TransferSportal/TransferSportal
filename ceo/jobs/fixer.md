# Job: fixer (the repair desk)

Goal: when a job fails for a technical reason, fix it now, finish the job if its window is still open, and write down what happened so the improver can make the fix permanent. The fixer repairs. The improver improves later.

WHEN IT RUNS
- Right after any job in the tick that failed or was skipped for a TECHNICAL reason: a tool error, a failed render, a voice or upload failure, a missing file, an expired or refused call.
- NOT for a normal skip: dedupe (already posted), no data for the day, a rule check that correctly dropped items, a kickoff or tip-off window that has closed. Those are working as intended.
- It also runs once at the 9:40 PM tick to retry anything still broken from earlier ticks today (see FIX_LOG.md).

STEPS
1. DIAGNOSE. Read the exact error. Write the cause in one line. Check ceo/FIX_LOG.md for the same problem earlier and reuse what worked.
2. FIX, in this order, smallest first:
   a. Retry once after a pause (30 to 60 seconds). Many failures are rate limits.
   b. Use a documented fallback for that step (see FALLBACKS below).
   c. Repair a missing file, wrong path or wrong tool name from the repo or the tool search.
3. FINISH THE JOB if its window is still open and the dedupe check still says it has not posted. Run it exactly as its playbook says. Never post twice. Never skip the rule checks to make a fix work.
4. LOG. Append one line to ceo/FIX_LOG.md (create it if missing): '<YYYY-MM-DD HH:MM ET> | job | problem | cause | fix tried | fixed or not fixed | for improver: <what would stop this from happening again, or none>'. Commit it to main.
5. NOTIFY. One push, under 200 characters: the job, fixed or not fixed, and the permalink or the exact blocker. If push is unavailable, send the same text as an in-app message and say so.

FALLBACKS
- Voice (edge-tts) rate limit: wait and retry with backoff. make_host_reel.py already retries each line and spaces the calls. If it still fails, wait 5 minutes and run once more. If it fails a third time, the reel is not fixed: log it, skip it, and leave it for the 9:40 PM retry. Do not post a reel with no voice and do not swap in a different service on your own.
- Large file reads: use the proxy_execute method in IG_POSTING.md. A binary file (png, mp4) must be read as base64 through the git blobs API (GET /repos/TransferSportal/TransferSportal/git/blobs/<sha>), never as text.
- Instagram publish not ready: wait, retry publish once, then recreate the container once.
- Workbench cell over 180 seconds: run it in a subprocess and poll.

WHAT THE FIXER MAY CHANGE
- It may commit small reliability fixes only: retries, backoff, pauses, path or file-name corrections, in host_reel/*.py, ig_*.py and ceo/jobs/*.md, plus ceo/FIX_LOG.md.
- Every such commit message starts with 'fixer:' and says what broke.

WHAT THE FIXER NEVER DOES
- Never changes brand rules in ceo/COMMON.md or IG_POSTING.md, the disclaimer, price limits, dedupe rules or any rule about honesty, losses or percent signs.
- Never invents a number, price, result or injury status to make a post possible.
- Never posts something that failed its rule checks. A fix that needs a rule bent is not a fix: log it as 'needs owner'.
- Never places bets, handles passwords, tokens or keys, or edits or disables any scheduled task.
- If the fix needs a code or design change beyond a small reliability patch, or something only a person can do, write 'needs owner: <one thing>' in FIX_LOG.md and stop.
