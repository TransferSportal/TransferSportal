# Job: growth (the growth analyst, Sundays)

Goal: one honest weekly read on whether the account is being seen. Posts nothing.

1. ACCOUNT: get followers_count and media_count for ig_user_id 29175904412082107 (COMPOSIO_SEARCH_TOOLS for 'get Instagram user info'). If it fails, write 'not available'.
2. POSTS: list the last 7 days of posts (limit 50, fields 'id,permalink,timestamp,media_type,caption,like_count,comments_count'). For each, try insights (reach, views, saved, shares). Failed insights are 'not available', never a guess.
3. GROUP by post type using the caption prefix (Rung, Best, Results, Host:, Results reel, NFL results, Top 15, Sunday TD lottery, Thursday TD picks, Weekly:, cheat sheet). For each type: posts, total reach, total likes, comments, saves, shares. Note reels against carousels.
3b. WHAT'S WORKING (owner, Dec 22: track which posts and picks bring people in, not views). In the workbench download growth_score.py and posted_picks.json from main. Use one window for everything: from 28 days ago, or 2026-12-11 if later, to today. Write posts.json (every post in the window: caption, media_product_type, reach, views, shares, saved; a missing number is null, never 0) and account.json (since, until, followers, posts, profile_visits from the profile_views insight, link_taps from the website_clicks insight, signups and signup_sources only if a real sign-up count is available, otherwise null). First fill in any null result in posted_picks.json that a posted Results caption has already graded. Run python3 growth_score.py posts.json account.json, then commit growth.json and posted_picks.json. It feeds the What's working page in the private model. Never change the posting schedule from it: name the top and bottom post type in the notification and let the owner decide.
4. FIND: the best post of the week by reach (then by likes), the weakest type, and any day with a missed post.
5. Append ONE line to ceo/GROWTH_LOG.md (create if missing): '<YYYY-MM-DD> | followers F (change from last line, or first read) | posts N | reach R | reels reach X, carousels reach Y | best: <type and permalink> | weakest: <type> | one thing to change next week: <text>'. Commit.
6. NOTIFY, under 200 characters: 'Growth: F followers (+/-), reach R this week. Best: <type>. Change: <one thing>.'

Be blunt. If reach is zero, say so, and say the fix is the owner's daily commenting by hand and reels with a trending sound added in the app, not more posts.
