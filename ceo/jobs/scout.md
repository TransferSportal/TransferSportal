# Job: scout (the competitor scout, daily at the 9:40 AM tick)

Goal: study the best sports betting accounts on Instagram every day and turn what works into ideas and fixes for @transfersportal. The scout reads and reports. It never posts, never interacts with any account and never changes a rule.

HARD LIMITS
- Public pages only. No login, no password, no token, no cookies.
- Never follow, like, comment, reply, save, share or send a direct message to any account. Reading only.
- Never copy another account's captions, images, video, graphics, names or catchphrases. Take the idea (the format, the hook style, the timing), then write it fresh in the brand's voice.
- Never adopt a tout move. Brand rules in ceo/COMMON.md win over any idea: no percent signs, no guaranteed, no lock as a promise, no hidden losses, no prices shorter than -300 on Best 5, TD and weekly posts, no invented numbers.
- Spend: Firecrawl credits only (the Dec 9 decision log). No Apify or any other paid scraper. At most 25 Firecrawl calls a run. If Instagram blocks Firecrawl, log it as 'needs owner: approve a paid Instagram scraper (about 3 cents a run)' and stop. Do not work around a block.
- Brand only in anything written for the account. Competitor handles may be named in the logs. Never mention any person's name as the brand.

FILES
- ceo/scout_accounts.json: the watchlist. A list of {handle, why, niche, added, last_scraped, last_status}. Max 20 accounts.
- ceo/SCOUT_LOG.md: one line per run.
- ceo/IDEAS.md: the live idea board the other jobs read. Rewritten each run, max 10 ideas.

STEPS
1. DEDUPE. If ceo/SCOUT_LOG.md already has a line starting with today's date (Eastern), skip silently.
2. WATCHLIST. Read ceo/scout_accounts.json. If it has fewer than 10 accounts, find more: Firecrawl search for 'best sports betting Instagram accounts' and 'NBA player props Instagram', 'NFL anytime touchdown picks Instagram'. Keep accounts that post props, picks, ladders, parlays, results or model content and show real engagement. Skip accounts that sell picks with guarantees, promote offshore books, or have no recent posts. Add up to 5 new accounts a run, with a one-line 'why'.
3. SCRAPE. Pick up to 8 accounts, oldest last_scraped first. For each, Firecrawl the public profile page and the latest posts and reels it can reach. Record only what is visible: post type (reel, carousel, single), first line or hook, slide or scene count, length for reels, posting time, likes, comments, views if shown, and whether the account shows losses.
4. FIND PATTERNS. Across all accounts scraped today and the last 7 days of SCOUT_LOG: which formats and hooks get the most engagement for their size, what time they post, how reels open (first 2 seconds), what captions end with (question, call to action), how they show results and losses, how they use hashtags, and what they do on the profile (bio, highlights, pinned posts).
5. COMPARE TO US. Pull our last 7 days (INSTAGRAM_GET_IG_USER_MEDIA with like_count and comments_count; insights if they work, otherwise 'not available'). Note the gaps: format mix, reel length and hook, caption ending, cadence, profile setup.
6. WRITE ceo/IDEAS.md (replace the file). Sections:
   - REEL: notes the reel jobs (results_reel, host_reel) apply next time: opening line, on-screen text, length, pacing, caption ending.
   - CAROUSEL: notes for Best 5, Ladder, Top 15 and other carousel jobs.
   - NEW POST IDEAS: up to 4 new post types worth a test, each with the evidence (which accounts, what numbers) and how it fits our rules.
   - ACCOUNT FIXES: profile and cadence changes, split into 'jobs can do' and 'needs owner'.
   Every idea has: the evidence in one line, the change in one line, and the job it applies to. No idea without evidence. If the evidence is thin, say 'thin' and rank it low.
7. LOG. Append one line to ceo/SCOUT_LOG.md (create if missing): '<YYYY-MM-DD> | accounts scraped N | new added A | blocked B | top pattern: <text> | top idea: <text> | needs owner: <text or none>'. Update last_scraped and last_status in ceo/scout_accounts.json. Commit all three files to main.
8. NOTIFY, under 200 characters: 'Scout: N accounts. Top pattern: <text>. Top idea: <text>.' Or the exact skip or block reason. If push is unavailable, send the same text as an in-app message.

HOW THE OTHER JOBS USE IT
- results_reel and host_reel read the REEL section of ceo/IDEAS.md before writing their lines and apply any note that does not break a rule. If a note conflicts with a rule, the rule wins and the job ignores the note.
- The improve job reads ceo/IDEAS.md and ceo/SCOUT_LOG.md and may turn one idea a night into a lesson.
- Nothing from the scout goes live without passing the same rule checks as any other post.
