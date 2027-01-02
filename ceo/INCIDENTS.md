# Incidents (what went wrong and what the owner said; the improve job reads this every night)

Rule for the improve job: every open incident below must end up as a lesson in ceo/LESSONS.md or a 'needs owner' item, then be marked [closed <date>: what was done]. Never delete an incident.

## 2026-12-14 (Rung 4 day). The owner was very frustrated. Treat these as the top priority.

1. [closed 2026-12-14: ORDERS standing orders 1 and 8, the Ladder one-a-day lesson with ladder_state.json, and the LOG rule in COMMON.md that stops any job re-posting once its post is logged or deleted] FOUR Ladder posts in 35 minutes. An early run posted Towns + Lendeborg at 1:16 PM, a hand-started run posted Bane/Kessler/Lendeborg at 1:36, the regular 1:30 task posted Towns/Dybantsa/Bane at about 1:42 and AGAIN at 1:47 after the owner deleted it, and the owner's real ticket only went up at 1:49 by hand. Cause: three things could post the Ladder (the old task, the CEO backup, hand-started runs) and none knew about the others; dedupe only looked at live posts, so a deleted post looked like an empty slot. Fix in place: ladder_state.json (one Ladder a day, a deleted post is never replaced). Still to do: one poster per post for EVERY job, not just the Ladder.
2. [closed 2026-12-14: ORDERS standing order 8 (a post that disappears was deleted, never put back) and the LOG rule in COMMON.md] A run re-published a post the owner had deleted. A post that disappears after publishing was deleted on purpose. Never publish the same post twice in one run. Verify once, then stop.
3. [closed 2026-12-14: lesson added tonight to re-read ORDERS.md and the run text right before publishing] A run used Karl-Anthony Towns after being told in its run text not to. Run-text rules from the owner are binding and must be checked again right before publishing.
4. [closed 2026-12-14: ORDERS standing order 2 and the lesson to post exactly the legs the owner names; the ORDERS header says skip and notify, never skip silently] The run given the owner's exact ticket refused to post it (it objected to the -108 price and saw another Rung post). When the owner names exact legs and a price, that overrides the price rules. Post it or tell him at once why not; never silently skip.
5. [closed 2026-12-18: LESSONS Ladder hard-filter rule for back-to-back, matchup and spread, plus ORDERS 6 and 12] Research quality graded F by the owner. The Ladder file ranked Towns third against a 0.905 rebounding matchup and ranked back-to-back players Randle and Durant first and second. Matchup, back-to-back and spread were stored but not used. Fix in place at posting time (hard filters in ceo/jobs/ladder.md). Still to do: fix the ranking in nba_picks.py itself so the file is right at the source, and apply the same filters to the Best 5. Needs owner (code review): fix the ranking in nba_picks.py and apply the same filters to the Best 5.
6. [open] No DraftKings prices until about 1:10 PM, and nobody showed the owner the prices: he had to read them off his phone. CORRECTION: the price file DOES carry alt lines (803 alt prices for 53 players on Dec 14, including Bane 12+ at -840); the assistant misread it and said it did not. Real gaps: the pull is late, some players are missing (Alexander-Walker had no line), and there was no price sheet. Fix in place: the line desk now writes ceo/PRICES.md. Needs owner: approve an earlier or second price pull. Needs owner: approve a second price pull. The separate closing pull for the CLV log is also off until then. Update 2026-12-15: the pull still lands at about 1:07 PM ET (fetched 18:07 UTC) and ceo/PRICES.md was rewritten at 1:18, 2:45 and 4:16 PM, so every posted leg had a real rung on the sheet. The earlier or second pull still needs the owner's approval. Update 2026-12-17: the pull again landed at 1:12 PM ET (fetched 18:12 UTC), still no earlier price file.
7. [closed 2026-12-14: ORDERS standing order 2, the posted rung is the owner's ticket] The owner's own ticket (Bane 12+) differed from the posted rung (Bane over 14.5). Before the Ladder posts, the legs and lines must be the ones the owner will actually bet. Until he says otherwise, the posted rung is the owner's ticket.
8. [open] Too many agents and too many chats. The owner wants it condensed: one poster per post, one run sheet, fewer moving parts. Do not add seats; remove duplicates. Needs owner: turn off the separate scheduled tasks. The RUNSHEET is still in backup mode, so the old tasks and the CEO both run.
9. [open] The assistant said it would keep working overnight and stopped at 1:03 AM. Never promise continuous work. Scheduled checks only. Update 2026-12-14: this was the owner's chat assistant, not a scheduled job, so no job rule can prevent it. Left open for the owner.
10. [closed 2026-12-14: the 9:40 AM CEO tick backs up results; lesson added tonight to check Playwright chromium before rendering, since a missing browser delayed the Dec 14 Results post to 10:04 AM] The 9:24 AM results task missed its slot and had to be rerun by hand.
11. [open] Every post still shows zero reach. More posts will not fix that. Needs owner: daily commenting by hand, trending sound on reels, link in bio. Update 2026-12-14 9:40 PM: reach is no longer zero. Today's six posts reached 380 accounts in total (Rung 4 carousel 102, Host reel 97, Results reel 84). Still small. Needs owner: comment by hand, trending sound, link in bio. Update 2026-12-15 9:40 PM: today's four posts reached 45 accounts (96 views) when measured, and the two reels were under 5 hours old. Still small. Needs owner: comment by hand, trending sound, link in bio. Update 2026-12-17 9:40 PM: today's four posts reached 78 accounts (215 views) when measured; the Thursday TD post is under 4 hours old. Still small. Needs owner: comment by hand, trending sound, link in bio.

Update 2026-12-18 9:40 PM: today's three posts reached 42 accounts (133 views) when measured; the cheat sheet and Rung 2 reel were under 5 hours old. Still small. Needs owner: comment by hand, trending sound, link in bio.

Banned players added today: Devin Booker (owner: too inconsistent). Donovan Mitchell stays banned.

12. [open] The Results reel went up at 12:54 PM ET as a second post in the Results slot. The owner found it robotic and too long (ORDERS 11), and the audit graded the Results slot C for it. Lesson added tonight for extra reels. Needs owner: retire results_reel from RUNSHEET.md or fold it into the one daily reel. Update 2026-12-15: the 12:40 PM tick skipped results_reel because of ORDERS 11 and the extra-reel lesson, so the lesson works, but the job is still on the run sheet.
13. [open] The Best 5 reel at 4:38 PM ET showed Dybantsa 6+ at -304, past the -300 cap, and no price on Quickley or Simons. The log calls it the owner's own five, so ORDERS 2 applies, but the audit graded it D. Needs owner: say whether owner-named Best 5 legs are exempt from the -300 cap when the audit grades them. Update 2026-12-15: the audit graded the Best 3 reel D (-369 and -413 past the cap, reel not a carousel) and the Rung 5 ticket reel D (3h10m late, legs not in ladder_picks, reel not a carousel), though both were the owner's own orders and the log shows he overrode the floor. Needs owner: tell the audit to grade owner-ordered posts against ORDERS.md. Update 2026-12-17: the owner's Best 5 reel showed Siakam -301 and the 76ers moneyline -334, Nembhard had no price, and the audit graded it C. Third day running. Needs owner: say whether owner-ordered posts are exempt from the -300 cap.
14. [open] No push channel is connected (Pushbullet and Pushover have no active connection), so every job status goes to the in-app message only and nothing reaches the owner's phone. Needs owner: connect a push channel. Update 2026-12-15: still true, and the PushNotification tool is not in this session either, so status goes to the in-app message. Update 2026-12-16: the PushNotification tool loaded this run, but no phone channel can be confirmed from here.
15. [closed 2026-12-28: the DAILY CARD section of ceo/jobs/best5.md picks from real DraftKings prices first, drops back-to-backs and runs at 2:40 PM. First live run is Dec 29, reopen if it skips for prices] The Best card locks with model floor lines and no prices. Dec 14: 4 of 5 legs were past the -300 cap or had no price. Dec 15: Avdija 20+ is -369, Castle's 26+ has no DraftKings rung (25+ is -413), Wembanyama 2+ threes is -246, so 1 of 3 passed the cap. The Best job skipped at 4:32 PM on Dec 14 and 4:33 PM on Dec 15 citing an SGPLab quota error, although the line desk sheet already held the prices, and the owner posted Best by hand both days. Lesson added tonight: confirm Best prices from nba_lines.json or ceo/PRICES.md. Needs owner (code review): pick the Best card rung from the nba_lines.json alts at lock time so it is -300 or longer. Update 2026-12-16: same again, the card locked with 5 picks and no prices, all five shorter than -300 on the sheet, the Best job skipped at 4:32 PM and the owner posted by hand at 4:37 PM. Update 2026-12-17: the card locked with 4 picks (Zubac, Clingan, Alexander-Walker, Flagg), all model lines and all shorter than -300 on the sheet, so the Best job skipped at 4:31 PM and the owner posted his own five.
16. [open] The 9:46 AM Results post says 'Day 5 is Wednesday', as ORDERS asked at the time. The owner changed his call and Rung 5 went up Tuesday at 4:40 PM ET, so that caption line is now wrong. It was not knowable at post time, so no lesson. Needs owner: edit the caption by hand if he wants it fixed.

17. [open] The Dec 16 Best 5 carousel (https://www.instagram.com/p/DhBlXEDmTPZ/, owner's order from chat) shows prices that are SGPLab consensus, not DraftKings: Williamson 20.5 points -120 has no 20.5 rung in nba_lines.json (main is 21.5), Lendeborg -200 vs -185 on the file, Randle -194 vs -198, Hachimura -165 vs -174, Siakam -143 vs -135. The Rung 6 ticket also named Powell 12+ (no 11.5 rung in the file) and Giannis points + rebounds (no market in the file). Both were the owner's own calls (ORDERS 2) and the LESSONS rule on Best prices already covers non-owner runs. Needs owner: say whether owner-ordered posts must use nba_lines.json prices, and whether the Best caption should say which book the price is from.
18. [closed 2026-12-17: the Dec 17 Results post shows the loss plainly and the owner restarted the climb as Attempt 2, Day 1, https://www.instagram.com/reel/DhDyPPWgvl2/] Rung 6 lost on Dec 16 (Siakam 14 vs 18+, per the owner's log line at 9:25 PM). The climb ended at 5 wins and 1 loss. The Dec 17 Results post must show the loss plainly and must not say the climb is alive. Needs owner: say what happens to the Day count and the caption wording next.
19. [closed 2026-12-17: lesson added tonight to run playwright install chromium and install-deps chromium in a Popen subprocess before any render, retrying a first-cell 403 after 45 seconds] The Thursday TD post went up at 5:48 PM ET, about 61 minutes late. The render failed twice at 4:55 PM (workbench 403, then no Chromium or shared libraries); the fixer installed both and the post went up at the 5:40 PM tick. Same class as incident 10 on Dec 14. Needs owner (code review, optional): add the install-deps step to IG_POSTING.md and ceo/jobs/thursday_td.md.

20. [open] Weekly Weather was not posted on Friday Dec 18 (audit grade F) and the 9:55 AM Results render failed, so Results went up at 10:38 AM from the owner chat, 58 minutes after the slot. Cause: the workbench Chromium is missing system libraries and the install returns 403 Forbidden, at 9:55 AM (denied), 12:50 PM (twice) and again at 9:40 PM. The 5:01 PM cheat sheet did render, so the block is intermittent. Same wall as Dec 17 and incident 19. A lesson tonight retries Weather at the 5:40 PM tick. Needs owner: allow the playwright install in the workbench, or approve a no-browser slide renderer for scheduled runs.

21. [closed 2026-12-19: LESSONS STATUS FIRST and the new dk_odds lesson] The Dec 19 Best 5 carousel (https://www.instagram.com/p/DhJYU9Fnb2v/, owner's order, cap waived) named Cook, Gibbs and Hubbard on repo injury data only, with no same-day report, and NFL TD prices from data.json dk_odds that were not checked against the market. The audit graded it B. Update on 13: the owner waived the -300 cap in the log line for this post, so the audit did not count Flagg -312 as a miss. Weather also stays open under 20: Chromium install still blocked, Dec 19 posts were drawn with PIL.

## 2026-12-20 (sent by the owner: 'Send all of this to the improvement agent')

22. [open] GROWTH READ. Full numbers are in ceo/GROWTH_REPORT.md. Short version: 18 followers after 9 days, 438 profile visits in 7 days, daily reach down from 149 (Dec 14) to 21 (Dec 19) while posting 3 to 4 times a day. Reels average 103 views against 52 for carousels. All five top posts are Ladder posts and the live streak ('4 for 4', '5 for 5') is the hook. Results carousels, cheat sheets and weekly posts earn the least. Turn this into lessons the posting jobs can act on without the owner (for example: Ladder reel caption always leads with the day count and the streak; keep 'Riding or fading?'; no lesson may add a post type, see standing order 9). Needs owner: bio and three pinned posts, whether to cut results carousels and weekly posts, a same-night 'cashed' reel, trending audio by hand, 20 minutes of manual comments a day.

23. [closed 2026-12-20: LESSONS 'Today only' stop rule; playbook edit still needs owner] HOLD MISSED. At 8:55 AM ET Dec 20 the owner chat wrote a Today-only order in ceo/ORDERS.md telling the 10:00 AM TD lottery run to post nothing because the owner was building the lottery himself. The lottery run posted its own six-leg carousel at 10:06 AM anyway. The lottery playbook dedupes on Instagram and reads lottery_override.json but never reads the Today-only section. Lesson needed: every posting job reads ceo/ORDERS.md 'Today only' first and stops if a line there names its job. The owner was told the hold was in place and it was not.

24. [closed 2026-12-20: LESSONS both-starters rule] BOTH QUARTERBACKS. On Dec 20 the owner chat rated Texans +6.5 as the riskiest leg on the owner's ticket using Jacksonville's season margins, without checking that Trevor Lawrence was ruled out (concussion) and Quinn Ewers was starting. The owner caught it. STATUS FIRST covers named players only. Lesson needed: before any spread, moneyline or team total is judged or posted, confirm both starting quarterbacks (NFL) or the top two scorers on both teams (NBA) on the same-day report.

Owner update, 10:30 AM ET Dec 20, on incident 22: he approved two of the five ('I like 3 & 4'): the same-night cashed reel (now standing order 13 and ceo/jobs/cashed.md) and trending audio by hand on every reel (already in order 11). Still needs owner: bio and pins, cutting results carousels and weekly posts, daily manual comments.

## 2026-12-20 (improve, 9:40 PM)

22 update: lesson added for the caption lead (day count, streak, 'Riding or fading?'). Still needs owner: bio and three pinned posts, whether to cut results carousels and weekly posts, 20 minutes of manual comments a day. Today's six posts reached 140 accounts in total.

25. [open] The results_reel step in ceo/RUNSHEET.md still calls for spoken lines through the retired host builder. ORDERS 11 and LESSONS forbid narration and no silent results-reel builder exists, so the step has skipped on Dec 18, 19 and 20. Needs owner: build a silent builder or retire the step.

26. [open] No Best 5 went up on Dec 20. The owner's Today-only order held the 4:30 PM run so he could build it, and no Best post followed; the audit graded the slot F. Not a rule gap, so no lesson. Needs owner: say if a Best 5 is wanted on days he holds the run and does not post.

## 2026-12-21 (improve, 9:40 PM)

25 update: results_reel skipped again at the 12:40 PM tick (Dec 21). Still needs owner: build a silent builder or retire the step.

26 update and 27. [27 closed 2026-12-28: same fix as 15, and standing order 14 covers days with under 3 picks. 26 stays open above] No Best 5 went up on Dec 21 either (audit graded the slot F). The locked card had 0 of 5 valid (Coward 5+ reb -840 and Reid 6+ reb -574 shorter than -300; White 22+ pra, Antetokounmpo 21+ pts and J. Green 12+ pts had no DraftKings rung or line; Coward, Green and Antetokounmpo on back-to-backs) and the research board held 3 props with only 1 postable (Buzelis 2+ threes -210), minimum 3. Not a rule gap, the filters worked. Same root as 15: the Best card locks with model lines. Needs owner: say if a Best 5 is wanted on days fewer than 3 priced picks clear the filters, or pick the card rungs from nba_lines.json at lock time.

22 update: Dec 21 reach was 22 across 2 posts (Attempt 4 Rung 1 reel and the Results carousel) when measured at 9:40 PM, the reel is about 11 hours old. Still needs owner: bio and pins, manual comments, trending sound on the reel.

## 2026-12-22 (improve, 9:40 PM)

28. [open] No Ladder on Dec 22 (audit grade F). Three games, and the hard filters left 3 legs at -106 combined, short of +100 for Attempt 5 Rung 1. The filters worked, so no lesson. Needs owner: on a small slate, set the rung by hand, or say if a first rung slightly under +100 is fine.

29. [closed 2026-12-22: lesson on listing priced props in the skip push] The Best 5 went up at 6:41 PM ET from the owner chat, 2 hours 11 minutes after its slot (audit grade C). The 4:30 PM and 5:40 PM runs skipped with 1 valid card pick and an empty board list. The owner chat then found five props at -300 or longer in the same 1:10 PM prices. Three of the five were from one game, which the scheduled rules do not allow.

30. [closed 2026-12-22: lesson on naming the position] The Soft defenses caption said Dallas allows the most rushing yards per game. The file ranks yards allowed to running backs, not team rushing yards (audit note).

26 and 27 update: a Best 5 did go up on Dec 22, from the owner chat. The card lock still picks rungs with no usable price (1 of 5 valid). Still needs owner.

25 update: results_reel skipped again on Dec 22. Still needs owner: build a silent builder or retire the step.

22 update: Dec 22 reach summed to 38 across 4 posts at 9:41 PM (one account can count on more than one post). Still needs owner: bio and pins, manual comments, trending sound on reels.

## 2026-12-23 (improve, 9:40 PM)

28 update: no Ladder on Dec 23 either (audit grade F, second day in a row), this time on a 15 game slate. The board held two Ladder legs (Tatum 6+ reb -411, Harden 25+ pra -415), about -184 combined, short of +100 for Attempt 5 Rung 1. The filters worked, so no lesson. It is not only a small slate problem. Needs owner: set the rung by hand, or change the leg filters or the +100 floor.

31. [closed 2026-12-23: lesson on not committing to main while daily.yml runs] The daily.yml run started at 18:16 UTC failed on git push at 18:19 UTC because the line desk committed its log line at 18:17 UTC while it was running. The Ladder pool was late and the injury refresh was lost until a later run. The pool was on main by the 2:40 PM tick, so no post was lost.

26 and 27 update: a Best 5 went up on Dec 23 at 5:50 PM ET from the owner chat, 1 hour 20 minutes after its slot (audit grade C). The 4:30 PM run skipped with 0 of 5 locked card picks postable and the 5:40 PM board had 0 postable. The owner chat found five props at -249 or longer in the same 1:04 PM price file. The playbook only allows picks from the board, so a scheduled run may not do that on its own. Needs owner: say if scheduled runs may search the full price file when the board has fewer than 3, or fix the card rung pick at lock time (incident 15).

25 update: results_reel skipped again on Dec 23. Still needs owner: build a silent builder or retire the step.

22 update: Dec 23 reach summed to 16 across 2 posts (43 views) at about 9:45 PM, the Best 5 reel is about 4 hours old. Still needs owner: bio and pins, manual comments, trending sound on reels.

## 2026-12-24 (improve, 9:40 PM)

32. [open] The Christmas parlay reel for Dec 25 (https://www.instagram.com/reel/DhWWyDOCB6R/, the owner's placed ticket, posted 6:13 PM ET) has a Luka Doncic 30+ points leg. ESPN listed him OUT for the 76ers game at 8:17 PM ET (right quad contusion). He was Day-To-Day at posting and the caption did not say so. A lesson tonight covers Day-To-Day tags on scheduled posts. The post was left alone: no scheduled run edits or replaces an owner post. Needs owner: leave it, delete it or comment, and check how DraftKings settles the leg.

33. [closed 2027-01-01: the feed is back, 366 of 630 players priced in the 14:11 UTC build and 370 of 630 in the 21:07 UTC build; reopen if a later build returns none] The odds feed has returned no DraftKings prices since Dec 23 at 1:04 PM ET. Every build checked on Dec 24 logged an OddsPapi RuntimeError, the last at 9:42 PM ET. The cause is not confirmed: the log hides the HTTP code. The Dec 25 Ladder and Best 5 will skip if it does not clear. Needs owner: check OddsPapi credits and plan, or add the backup ODDS_API_KEY secret.

34. [open] The cashed reel cannot run the same night for an NFL night game. HOU at PHI kicked off at 8:15 PM ET and was at halftime at the 9:40 PM tick, which is the last tick of the day, and the 9:40 AM tick does not list the cashed job. Attempt 5 Rung 1 stays pending until the morning Results job grades it. Needs owner: approve a later cashed check on night-game days, or fire the CEO by hand with 'cashed' after the final.

28 update: a Ladder went up on Dec 24 because the owner set the rung by hand at 5:53 PM ET (audit grade C, timing only; there were no NBA games and the 1:33 PM skip was correct). The question about the filters and the +100 floor is still open.

25 update: results_reel skipped again on Dec 24. Still needs owner: build a silent builder or retire the step.

22 update: Dec 24 reach summed to 35 across 4 posts (87 views) at about 9:41 PM, the two reels are under 4 hours old. Still needs owner: bio and pins, manual comments, trending sound on reels.

## 2026-12-25 (improve, 9:40 PM)

33 update: partly cleared. NBA prices came back on Dec 25 (51 players, fetched 1:04 PM ET). NFL touchdown prices still fail in every build, last at 4:08 PM ET, last good pull Dec 21. The NFL step fails about 12 seconds in each time, which fits the rate-limit retries in oddspapi.py, but the log hides the HTTP code so it is not confirmed. Still needs owner: check OddsPapi credits and plan, or add the backup ODDS_API_KEY secret.

28 update: no Ladder again on Dec 25 (audit grade F, third in four days: Dec 22, 23, 25). The board held 2 legs, Tatum 6+ reb -350 and White 10+ pts -438, short of +100. The filters worked, so no lesson. Still needs owner: set the rung by hand on short boards, or change the filters or the +100 floor.

35. [closed 2026-12-28: the DAILY CARD section of ceo/jobs/best5.md picks from real DraftKings prices first, drops back-to-backs and runs at 2:40 PM. First live run is Dec 29, reopen if it skips for prices] No Best 5 on Dec 25 (audit grade F). Same root as 15 and 27: the card locked with 5 model lines and no prices, and 1 of 5 passed (Podziemski 2+ threes -299), minimum 3. The 4 PM lock also came after SA at NY and MIA at BOS had tipped, so those games could not be used. On Saturday Dec 26 POR at WSH (1:00 PM ET) and CHA at ATL (3:30 PM ET) tip before the lock too, 6 games tip after it. Needs owner: yes or no on an earlier lock on days with afternoon games.

25 update: results_reel skipped again on Dec 25. Still needs owner: build a silent builder or retire the step.

22 update: Dec 25 reach summed to 15 across 3 carousels (31 views) at about 9:45 PM. Still needs owner: bio and pins, manual comments, trending sound on reels.

## 2026-12-26 (improve, 9:40 PM)

36. [open] WRONG STAT ON A SLIDE. The Week 16 Top 15 post (https://www.instagram.com/p/Dha1ZdTIVs1/) backs Brock Bowers with 'TEN gives up the most receiving yards to wideouts'. He is a tight end. Tennessee ranks 26th in yards allowed to tight ends (44.1 a game, nfl_dvp.json), so the matchup is not a plus for him. Cause: reason() in ig_top15.py uses the 'wr' column for every player who is not a back, and ig_lottery.py uses the same function. Lesson added tonight: drop a tight end whose reason says 'wideouts'. The post was left alone. Needs owner (code review): use the 'te' column for tight ends in ig_top15.py, and say if the post stays up.

28 update: no Ladder again on Dec 26 (audit grade F, fourth in five days: Dec 22, 23, 25, 26), on an 8 game slate. The board held Siakam 18+ pts -352 and Randle 30+ pts+reb+ast -255, about -127 combined, short of +100. The filters worked, so no lesson. Still needs owner: set the rung by hand on short boards, or change the filters or the +100 floor.

15, 27 and 35 update: no Best 5 on Dec 26 (audit grade F, second day in a row). The card locked with 4 model lines and no prices: Brown -417, Randle -599 and Zubac -950 are past the cap and Siakam 19+ has no exact rung. The prices were on file at 1:04 PM ET, three hours before the lock. Still needs owner: build the card from DraftKings prices, and yes or no on an earlier lock for afternoon games.

33 update: NFL touchdown prices still fail, last good pull Dec 21. The Top 15 went up with no prices and the audit graded it B for that. The Sunday lottery needs real touchdown prices and will skip without them. Still needs owner: check OddsPapi credits and plan, or add the backup ODDS_API_KEY secret.

22 update: Dec 26 reach was 8 on 1 carousel (24 views) at about 9:41 PM, 22 followers. The bio still says 'Day 6 (1)', which is out of date since no climb is live. Still needs owner: bio and pins, manual comments, trending sound on reels.

## 2026-12-27 (improve, 9:40 PM)

37. [closed 2026-12-28: prop_finder.py now strips Jr., Sr., II, III and IV from names, commit 7ec7eb0, tests passed] prop_finder.py does not match names ending in Jr. or III to the price feed. On Dec 27 seven priced players showed as having no price: Acuff Jr., Murphy III, Jabari Smith Jr., Wendell Carter Jr., Mikel Brown Jr., Oubre Jr. and Derrick Jones Jr. The CEO tested a fix on a copy: it added one prop, Acuff Jr. 3+ reb -213, which failed the Ladder filters, so the Dec 27 skips stand. Lesson added tonight: look those names up in ceo/PRICES.md. Board #11. Needs owner (code review): approve the one line name fix.

38. [closed 2026-12-27: the disclaimer rule in COMMON.md already covers it] The Sunday TD lottery reel (https://www.instagram.com/reel/DhdPMlvssFK/, the owner's placed ticket, posted 10:21 AM ET from the owner chat) ends with 'Lottery ticket, not a lock' instead of 'Model's read, not a lock'. The audit graded the slot C. It also noted that $5 at +37788 would pay about $1,894, while the posted $1,841 matches a $4.86 stake. The post was left alone.

28 update: no Ladder on Dec 27 (audit grade F, third day in a row and fifth in six days), on a 12 game slate. The second look dropped two of four props and left Eason 4+ reb -356 and Cameron Johnson 3+ reb -361, about -157 combined, short of +100. The filters worked, so no lesson. Still needs owner: set the rung by hand on short boards, or change the filters or the +100 floor.

15, 27 and 35 update: no Best 5 on Dec 27 (audit grade F, third day in a row). The card locked with 5 model lines, all shorter than -300 on DraftKings: Bane -1280, Acuff Jr. -358, Reaves -1240, Daniels -441, Bailey -313. New: Bane, Daniels and Bailey were on a back-to-back, so the lock does not check ORDERS 6 either. Still needs owner: build the card from DraftKings prices and drop back-to-back players before the lock.

33 update: NFL touchdown prices still fail, last good pull Dec 21. The 10:05 AM scheduled lottery run skipped for it and the owner posted his own ticket. Still needs owner: check OddsPapi credits and plan, or add the backup ODDS_API_KEY secret.

22 update: 17 posts from Dec 21 to Dec 27 reached 184 summed, against 1,213 for 30 posts the week before. Followers are flat at 22. The bio still says 'Day 6 (1)' and no climb is live. Still needs owner: bio and pins, manual comments, trending sound on reels.

## 2026-12-28

39. [closed 2026-12-28: standing order 14 and ceo/jobs/daily_floor.md] No post until 7:47 PM ET. The Ladder and Best 5 both skipped (audit grade F for each) and every tick through 5:40 PM posted nothing. The owner: "How come there hasn't been a post since yesterday" and "This whole system I set up to be fully automated". The Monday TD reel went up from the owner chat, and the daily floor job now posts one real item on any game day the other jobs skip.

40. [closed 2026-12-28: lesson added tonight] The locked card held Donte DiVincenzo 2+ threes with 1 game played this season, back from a torn Achilles. His 8 of 10 was mostly last season, and his minutes were being managed. Nothing was posted. daily_card.py has the same gap: it counts his history across both seasons and never reads games_this_season, so he could reach the new card. Needs owner (code review, optional): add a games_this_season check to daily_card.py so the lesson is not the only guard.

28 update: no Ladder on Dec 28 (audit grade F, fourth day in a row and sixth in seven days), on a 4 game slate. The board held 1 leg, Poeltl 8+ pts -387. The filters worked, so no lesson. Still needs owner: set the rung by hand on short boards, or change the filters or the +100 floor.

33 update: NFL touchdown prices still fail in all three Dec 28 builds. data.json is on Week 17 and holds no touchdown prices, so Thursday TD, Top 15 and the lottery have none this week. Still needs owner: check OddsPapi credits and plan, or add the backup ODDS_API_KEY secret.

## 2026-12-29 (improve, 9:40 PM)

41. [closed 2026-12-29: lesson added tonight, and board #13 covers this rung] The Dec 29 Ladder run wrote result null in ladder_state.json. ceo/jobs/cashed.md only continues on 'pending', so a rung that hit would get no cashed reel. The cause is step 5 of ceo/jobs/ladder.md, which does not list a result field. No win was missed. Needs owner (optional): add result 'pending' to that step.

42. [open] The Dec 29 Soft defenses caption (https://www.instagram.com/p/DhijBTTlBF7/) says Dallas 'allows the most rushing yards per game' under 'Backs'. The file ranks yards allowed to running backs, not team totals. Same wording as incident 30, and the lesson from Dec 22 was not followed. The post was left alone. Board #14 gives the wording to the Jan 5 run. Needs owner (optional): put the wording in step 5 of ceo/jobs/soft_defenses.md.

34 update: same gap tonight for the NBA. BKN at POR, the last Ladder leg, tips at 10:00 PM ET, after the last tick of the day, so no cashed reel can go up tonight even if Rung 1 hits. The Wednesday morning Results job grades it. Still needs owner: approve a later cashed check on late-game nights, or fire the CEO by hand with 'cashed' after the final.

28 update: a Ladder posted from the scheduled run on Dec 29 at +109, no filter changed (audit grade A). Four missed days in a row ended. The question for short boards is still open.

15, 27 and 35 update: the first live daily_card.py run posted a Best 5 at 2:42 PM ET with five real DraftKings prices, -152 to -286 (audit grade B, one minor miss for being a reel and not a carousel). They stay closed.

13 update: the audit still marks a Best 5 reel down for not being a carousel. Needs owner: say if the reel is the format now.

25 update: results_reel had no Results post to work from on Dec 29. Still needs owner: build a silent builder or retire the step.

33 update: NFL touchdown prices still fail, 0 of 630 players priced after the 21:07 UTC build. Thursday TD picks are due Dec 31. Still needs owner: check OddsPapi credits and plan, or add the backup ODDS_API_KEY secret.

22 update: Dec 29 reach summed to 24 across 5 posts (44 views) at about 9:45 PM. Followers 21, down from 22. The bio still says 'Day 6 (1)', which is out of date. Still needs owner: bio and pins, manual comments, trending sound on reels.

## 2026-12-30 (improve, 9:40 PM)

43. [open] The Dec 30 NBA card on the site never locked. The 4 PM build (run 52841652650) started at 4:16:29 PM ET, the line desk committed to main 9 seconds later, and the build's save was rejected. A lesson already said to check for a running build, but the two started almost together, so tonight's lesson adds a 4:00 to 4:25 PM ET hold on commits. Instagram was not affected. Needs owner: add git pull --rebase before the push in daily.yml, and allow one retry when only the save step fails (board #15).

28 update: no Ladder on Dec 30 (audit grade F). Rung 2 had one prop on the board, Shamet 2+ threes -163, and could not reach +100. The filters worked, so no lesson. The climb is alive at Rung 2. Still needs owner: what to do on short boards.

13 update: the audit marked the Dec 30 Best 3 reel down (B) for not being a carousel, same as Dec 29. Still needs owner: say if the reel is the format now.

25 update: results_reel skipped on Dec 30, no silent builder exists. Still needs owner: build one or retire the step.

33 update: NFL touchdown prices still fail, 0 of 630 players priced on main. Thursday TD picks are due Dec 31 at 5:40 PM ET. Still needs owner: check OddsPapi credits and plan, or add the backup ODDS_API_KEY secret.

34 update: Rung 1 cashed on Dec 29 after the last tick, so it got no cashed reel. The Dec 30 Results post shows it. Still needs owner: approve a late cashed check.

22 update: Dec 30 reach summed to 12 across 2 posts (46 views) at about 9:42 PM. Followers 23, up from 21. The bio still says 'Day 6 (1)', which is out of date. Still needs owner: bio and pins, manual comments, trending sound on reels.

28 update: no Ladder on Dec 31 (audit grade F, second day in a row), on a 9 game slate. Only Carter Jr. 6+ reb -331 and da Silva 3+ reb -380 cleared every filter, and they were the same game. The filters worked, so no lesson. The climb is alive at Rung 2. Still needs owner: set the rung by hand, change the filters, or change the +100 floor.

15, 27 and 35 update: no Best 5 on Dec 31 (audit grade F). Five of nine games tipped by 4:00 PM ET, Kessler was listed questionable, and the 2:40 PM run was left with 2 picks, minimum 3. The 4 PM card locked 4 picks, all shorter than -300 on DraftKings. Dropping Kessler followed the rules, so no lesson.

25 update: results_reel skipped again on Dec 31, no silent builder exists. Still needs owner: build one or retire the step.

33 update: NFL touchdown prices still fail, 0 of 630 players priced after the 21:07 UTC build. The Thursday TD post went up at 4:52 PM ET with DraftKings prices read by hand off the Covers odds board; the audit confirmed two, saw a small move on Gesicki and could not confirm Higgins -110. Top 15 is due Saturday and the lottery Sunday. Still needs owner: check OddsPapi credits and plan, or add the backup ODDS_API_KEY secret.

22 update: Dec 31 reach summed to 11 across 2 carousels (34 views) at about 9:45 PM. Followers 23, no change. The bio still says 'Day 6 (1)', which is out of date. Still needs owner: bio and pins, manual comments, trending sound on reels.

44. [closed 2027-01-01: Weather lesson now says compare two forecasts and name the source and time] The Jan 1 Weather post (https://www.instagram.com/p/DhqR0gGoRzl/) calls Texans at Packers the windiest game, from Open-Meteo. The National Weather Service tonight has Packers at 12 mph and Lions at Bears at 15 mph, so the sources disagree. The Open-Meteo numbers were read correctly. The post was left alone.

33 update: NFL touchdown prices held for a second build on Jan 1. The cause of the outage was never confirmed and no backup key is set, so it can happen again. Optional for the owner: add the backup ODDS_API_KEY secret.

28 update: no Ladder on Jan 1 (audit grade F, third day in a row), 6 games. The finder board had 0 props and no usable leg cleared the filters. The filters worked, so no lesson. The climb is alive at Rung 2. Still needs owner: set the rung by hand, change the filters, or change the +100 floor.

15, 27 and 35 update: no Best 5 on Jan 1 (audit grade F, second day in a row). The daily card gave 1 pick, Sengun 8+ rebounds -214, minimum 3. The 4 PM card locked 4 picks with no prices and none was usable. Skipping followed the rules, so no lesson. Needs owner: say if fewer than 3 picks may post on a thin board.

22 update: Jan 1 reach summed to 8 across 2 carousels (34 views) at about 9:45 PM. Followers 23, no change. The bio still says 'Day 6 (1)', which is out of date. Still needs owner: bio and pins, manual comments, trending sound on reels.
