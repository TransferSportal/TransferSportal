# top15 (Saturday about noon; the week's Top 15 anytime-TD scorers)

Common rules in ceo/COMMON.md apply.

DATA (all in the Composio workbench):
1. Find the card: picks/2026-week-N.json on main, one file per week. The listing sorts as text, so 2026-week-9.json lists after 2026-week-14.json. NEVER take the last file in the listing. Take the file with the LARGEST NUMBER N. Read it with GITHUB_GET_REPOSITORY_CONTENT (ref main, base64 in data.content) and save as card.json. The week must be the NFL week being played this weekend. If its updated timestamp is more than 3 days old, or td_picks has fewer than 12 rows, SKIP: notify that the TD card is not current.
2. Download into /home/user/t15 (use the GitHub contents API; the large files data.json and nfl_images.json via the LARGE FILES method): data.json, nfl_dvp.json, ig_top15.py, ig_slides.py, ig_render.py, nfl_images.json, nba_images.json.

INJURY RECHECK (mandatory, before building): for every player on the card and every likely fill-in, check current injury and lineup news (official reports, ESPN, team news). Make a comma separated list of anyone out, doubtful, inactive or unconfirmed. If it is more than 3 players, or anything looks off, SKIP and notify.

BUILD: run python ig_top15.py card.json data.json nfl_dvp.json spec.json caption.txt "<comma separated names to drop, or empty>". It enforces ONE player per team (owner preferences: Amon-Ra St. Brown over Jahmyr Gibbs, Jaxon Smith-Njigba over Zach Charbonnet), fills open spots from the board, shows only real DraftKings prices not shorter than -300, writes a reason for every player from real fields and writes the caption (which now ends with an audience question). Render with python ig_slides.py spec.json out.html and python ig_render.py out.html out (in a subprocess). Fix any OVERFLOW line. You get a cover slide (TOP 15) and three slides of five players with reasons, 4 slides in total. Use caption.txt exactly as the caption. No win-probability number anywhere. Never invent a stat or price. Do not edit the reasons; if one looks wrong, SKIP and notify instead.

DEDUPE: before posting, INSTAGRAM_GET_IG_USER_MEDIA {limit 8}. If a post whose caption starts with 'Top 15' was already published today (America/New_York), SKIP and notify.

POST and notify as COMMON.md says; the notification includes the top 5.
