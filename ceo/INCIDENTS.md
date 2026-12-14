# Incidents (what went wrong and what the owner said; the improve job reads this every night)

Rule for the improve job: every open incident below must end up as a lesson in ceo/LESSONS.md or a 'needs owner' item, then be marked [closed <date>: what was done]. Never delete an incident.

## 2026-12-14 (Rung 4 day). The owner was very frustrated. Treat these as the top priority.

1. [open] FOUR Ladder posts in 35 minutes. An early run posted Towns + Lendeborg at 1:16 PM, a hand-started run posted Bane/Kessler/Lendeborg at 1:36, the regular 1:30 task posted Towns/Dybantsa/Bane at about 1:42 and AGAIN at 1:47 after the owner deleted it, and the owner's real ticket only went up at 1:49 by hand. Cause: three things could post the Ladder (the old task, the CEO backup, hand-started runs) and none knew about the others; dedupe only looked at live posts, so a deleted post looked like an empty slot. Fix in place: ladder_state.json (one Ladder a day, a deleted post is never replaced). Still to do: one poster per post for EVERY job, not just the Ladder.
2. [open] A run re-published a post the owner had deleted. A post that disappears after publishing was deleted on purpose. Never publish the same post twice in one run. Verify once, then stop.
3. [open] A run used Karl-Anthony Towns after being told in its run text not to. Run-text rules from the owner are binding and must be checked again right before publishing.
4. [open] The run given the owner's exact ticket refused to post it (it objected to the -108 price and saw another Rung post). When the owner names exact legs and a price, that overrides the price rules. Post it or tell him at once why not; never silently skip.
5. [open] Research quality graded F by the owner. The Ladder file ranked Towns third against a 0.905 rebounding matchup and ranked back-to-back players Randle and Durant first and second. Matchup, back-to-back and spread were stored but not used. Fix in place at posting time (hard filters in ceo/jobs/ladder.md). Still to do: fix the ranking in nba_picks.py itself so the file is right at the source, and apply the same filters to the Best 5.
6. [open] No DraftKings prices until about 1:10 PM, and nobody showed the owner the prices: he had to read them off his phone. CORRECTION: the price file DOES carry alt lines (803 alt prices for 53 players on Dec 14, including Bane 12+ at -840); the assistant misread it and said it did not. Real gaps: the pull is late, some players are missing (Alexander-Walker had no line), and there was no price sheet. Fix in place: the line desk now writes ceo/PRICES.md. Needs owner: approve an earlier or second price pull.
7. [open] The owner's own ticket (Bane 12+) differed from the posted rung (Bane over 14.5). Before the Ladder posts, the legs and lines must be the ones the owner will actually bet. Until he says otherwise, the posted rung is the owner's ticket.
8. [open] Too many agents and too many chats. The owner wants it condensed: one poster per post, one run sheet, fewer moving parts. Do not add seats; remove duplicates.
9. [open] The assistant said it would keep working overnight and stopped at 1:03 AM. Never promise continuous work. Scheduled checks only.
10. [open] The 9:24 AM results task missed its slot and had to be rerun by hand.
11. [open] Every post still shows zero reach. More posts will not fix that. Needs owner: daily commenting by hand, trending sound on reels, link in bio.

Banned players added today: Devin Booker (owner: too inconsistent). Donovan Mitchell stays banned.
