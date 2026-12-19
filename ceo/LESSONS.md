# Lessons (the audit adds to this every night; every job reads it)

- Best 5 posts must show real DraftKings lines and prices, never 'model line'. Drop any pick with no DraftKings market or priced -300 or shorter.
- Results posts copy the original wording of each line, for example '15+ points', not a reworded line.
- Show every miss on results posts, the same as hits.
- Reel posts: first frame must not be black, thumb_offset 1500.
- Ladder: grade the previous rung from final box scores before building the next one.
- Ladder: one post a day, tracked in ladder_state.json. A deleted Ladder post is never replaced unless the run text says OWNER OVERRIDE. A live climb is never restarted.
- Ladder: b2b, matchup and spread in the frozen file are hard filters. On Dec 14 the file ranked Towns first against a 0.905 rebounding matchup, with back-to-back players Randle and Durant above him, and a run posted Towns after being told not to.
- When the owner names exact legs, post exactly those. Rules in the run text are binding.
- Read dnb_manual.json every run. Devin Booker and Donovan Mitchell are never used.
- Right before publishing any post, re-read ceo/ORDERS.md and the run text, then drop every named player, team or leg they ban for today.
- Any reel besides the ticket reel runs 8 to 12 seconds, opens with a hook, has no narration, and is skipped if it would feel robotic.
- Before rendering anything, check that Playwright chromium is installed and reinstall it first; a missing browser delayed the Dec 14 Results post.
- Best prices come from nba_lines.json alts or ceo/PRICES.md, not SGPLab. An SGPLab quota error never blocks pricing; only a missing rung or a price shorter than -300 does.
- Find today's Ladder post by ladder_state.json or a 'Rung N' line in the caption, not by a caption starting with 'Rung'. Ticket reels start with 'Day N'.
- Before any render, run playwright install chromium and install-deps chromium in a Popen subprocess. A workbench 403 on the first cell is transient, so retry after 45 seconds.
- If Weekly: Weather was skipped for a technical reason on Friday, retry it at the 5:40 PM tick. It is still useful until Saturday kickoff. Check the 'Weekly: Weather' dedupe first.
