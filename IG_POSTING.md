# TransferSportal Instagram posting standard

Every scheduled Instagram post reads this file first (Composio GITHUB_GET_REPOSITORY_CONTENT, path IG_POSTING.md, ref main; base64 in data.content). It is the single place for the slide layout and the posting steps. Change the look here and every post follows.

## FIRST: the owner's orders
Before anything else, read ceo/ORDERS.md from this repo (GITHUB_GET_REPOSITORY_CONTENT, path ceo/ORDERS.md, ref main). It holds the owner's standing orders and today's orders. They override everything in this file and in your own instructions. If you cannot follow one, skip and notify.

## SHARED LOG (how the agents talk to each other)
ceo/LOG.md is the team's shared memory. At the START of every run read its last 40 lines: it tells you what every other job did today, what posted, what was skipped and what the owner changed. At the END of every run append ONE line and commit it: '<YYYY-MM-DD HH:MM ET> | <job name> | <posted / skipped / checked> | <what, with the permalink if any> | <anything the next job must know>'. If the log shows your post already went up, or shows the owner deleted or replaced it, do not post. Also read ceo/SCOUT.md when you write a caption or a reel script and use one of today's hooks. Keep the file to the last 300 lines.

## Brand rules (all posts)
- Brand only. Never mention any person's name or identity.
- Footer on every slide: "Model's read, not a lock." and "21+ · 1-800-GAMBLER" (the builder adds it).
- Never show a win-probability or percent-chance number. No negative framing ("long shot", "coin flip", "1 in 850"). Never say guaranteed, lock (as a promise) or can't lose.
- Never invent prices or numbers. Show a price only when it is a real, sourced DraftKings price. No SAMPLE badges on real posts.
- Overs only for NBA. Never Donovan Mitchell.

## Layout (current look: plain title slide, headshots after)
- Slide 1 is a plain brand title slide with NO photos.
- Every slide after it shows round headshots next to each player.
- Built with the repo's ig_slides.py (HTML builder) and ig_render.py (Playwright to JPEG, 1080x1350, quality 90, prints OVERFLOW if text spills).
- Headshots come from nba_images.json (key = ESPN athlete id, as a string) and nfl_images.json (key = "Full Name|TEAM", e.g. "Jahmyr Gibbs|DET"). NBA ids: look up the player's `id` in nba_all.json (players[]). If a headshot is missing, leave `img` out; the builder shows initials.

## Spec file (JSON) passed to ig_slides.py
{"slides":[
 {"type":"title","k":"SMALL CAPS KICKER","big":"BIG TEXT (HTML ok, wrap accent in <span class=\"g\">..</span>)","size":235,"sub":"line under it (HTML ok, <br/> allowed)"},
 {"type":"rows","k":"KICKER","heading":"Heading","rows":[{"rank":"1","name":"Player","sub":"small line","right":"-150" or "chip":"10/10","img":{"src":"nba","key":"4065648"}}],"bigline":"optional green line","note":"optional small grey note","closer":"optional closing line (HTML ok)"}
]}
- Size guide: title big text 235px for 4 to 6 characters, 190px for 7 to 8, 165px for 9 or more. Never let a title run off the edge.
- Rows slide fits up to 8 rows; for a longer list, split across slides (ranks sorted automatically when every row has `rank`).

## Render and post steps (proven pipeline)
1. COMPOSIO_SEARCH_TOOLS with a new session id.
2. In COMPOSIO_REMOTE_WORKBENCH: pip install playwright and python -m playwright install --with-deps chromium if missing (Playwright is usually already there).
3. Download into /home/user/igm with requests (add ?cb=<timestamp> to each URL): ig_slides.py, ig_render.py, nba_images.json, nfl_images.json, nba_all.json from https://raw.githubusercontent.com/TransferSportal/TransferSportal/main/ (these files rarely change, so cache is fine; data cards are read through the GitHub contents API, not raw).
4. Write spec.json, then run through subprocess (the Playwright sync API fails inside the notebook loop): python ig_slides.py spec.json out.html && python ig_render.py out.html out
5. If it prints OVERFLOW, shorten text or split rows and rerun. Look at no more than the output; do not skip this check.
6. upload_local_file for each out/slideN.jpg (one call per file, returns s3key).
7. INSTAGRAM_CREATE_CAROUSEL_CONTAINER {ig_user_id 29175904412082107, caption, child_image_files [{name, mimetype "image/jpeg", s3key}]}, then INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH {ig_user_id, creation_id, max_wait_seconds 90}, then INSTAGRAM_GET_IG_MEDIA {ig_media_id, fields "id,permalink,media_type,timestamp"} to verify.
8. Use the Composio Instagram connection alias "transfersportal". Never handle passwords or tokens. If the connection is expired, notify and stop.

## Always finish with a push notification
The permalink and what was posted, or the exact skip reason. A run that ends in seconds with no post and no notification is a failure. If a tool is missing or errors, say so in the notification. Never place bets.


## LARGE FILES (over 1 MB): the contents API returns an EMPTY body for these
data.json, nfl_images.json, nba_images.json and nba_all.json are over 1 MB. GITHUB_GET_REPOSITORY_CONTENT returns an empty content field for them, so a download that way is 0 bytes and every builder fails. This is the one exception to "contents API only". Read each of them in the workbench like this:
  r, e = proxy_execute('GET', '/repos/TransferSportal/TransferSportal/contents/data.json', 'github', query_params={'ref': 'main'}, headers={'Accept': 'application/vnd.github.raw+json'})
The result is already parsed JSON (a dict). Save it with json.dump(r, open('data.json', 'w')). Check the file is over 1000 bytes and has the keys you need (data.json: meta, players, matchup; nfl_images.json: heads; nba_all.json: players). If it is empty or errors, retry once, then SKIP and notify with the exact error. Small files (picks/2026-week-N.json, nfl_dvp.json, daily.json, ig_*.py, IG_POSTING.md) still use the normal contents API.
