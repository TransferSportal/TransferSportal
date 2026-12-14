# Job: improve (nightly, 9:40 PM tick)

Goal: the account gets a little better every day. One real lesson a night, written down so tomorrow's jobs use it. This job changes ONLY ceo/LESSONS.md and ceo/IMPROVE_LOG.md. It reads ceo/FIX_LOG.md but never edits it. It never edits code, other playbooks, scheduled tasks or anything on Instagram.

STEPS
1. TODAY'S POSTS: INSTAGRAM_GET_IG_USER_MEDIA {ig_user_id 29175904412082107, limit 15, fields 'id,permalink,timestamp,media_type,caption,like_count,comments_count'}. Keep the posts dated today (America/New_York). For each, try INSTAGRAM_GET_IG_MEDIA_INSIGHTS for reach, views, saved and shares. If insights fail, write 'not available', never a guess.
2. WHAT WAS DUE: from ceo/RUNSHEET.md and the weekday, list the posts that were due today. Mark each posted, late (more than 20 minutes after its slot) or missing.
2b. FIXES: read today's lines in ceo/FIX_LOG.md. For each problem, note whether it was fixed. If the same problem appears on 2 or more days, or was 'not fixed', make the permanent fix your lesson (or 'needs owner' if it needs code review). Put the count of problems and fixes in the IMPROVE_LOG line as 'fixes F of P'.
3. PICK QUALITY: from today's 'Results' post (it grades yesterday), count hits and misses for the Ladder and the Best picks. For each miss, read the final box score and write the plain reason in one line (minutes, blowout, foul trouble, injury, cold shooting, role change). Only reasons the box score or injury report supports. If you cannot tell, write 'no clear reason'.
4. RULE CHECK on each of today's captions: percent sign, 'guaranteed', 'lock' outside the disclaimer, a missing disclaimer, a price shorter than -300 on a Best or TD post, wording like 'model line', any person's name used for the brand.
5. CHOOSE ONE LESSON: the single change most likely to help tomorrow, from steps 2 to 4 first, then from reach. It must be a concrete instruction a job can follow, one sentence, under 30 words. Do not repeat a lesson already in ceo/LESSONS.md. Do not write a lesson from one bad result alone: a missed pick is a lesson only if the reason was knowable before the post (for example the player was listed questionable, or it was a back-to-back). If nothing qualifies, write no lesson.
6. WRITE: append the lesson as one '- ' line to ceo/LESSONS.md (keep every existing line; if the file passes 25 lessons, merge duplicates, never drop a rule about honesty, losses, prices or the disclaimer). Append one line to ceo/IMPROVE_LOG.md (create it if missing): '<YYYY-MM-DD> | posts due D, posted P, late L, missing M | Ladder <hit or miss or none> | Best <h> of <n> | reach <total or not available> | lesson: <text or none> | needs owner: <one thing only a person can fix, or none>'. Commit both with GITHUB_COMMIT_MULTIPLE_FILES on main.
7. NOTIFY: one push, under 200 characters: 'Improve: <posted P of D>. Lesson: <text or none>. Needs you: <text or none>.'

LIMITS
- Never invent a stat, price, reach number or reason.
- Things only the owner can do go in 'needs owner', never in LESSONS: trending sound, link in bio, daily commenting, a code or design change that needs review.
- If a step fails, finish the rest and say what failed in the push.
