# lottery (Sunday morning; the TD lottery parlay)

Common rules in ceo/COMMON.md apply. Run any Playwright script in a subprocess. Each workbench cell has a hard limit of about 180 seconds: run the reel script in its own cell.

1. DEDUPE FIRST: INSTAGRAM_GET_IG_USER_MEDIA {limit 15, fields 'id,permalink,timestamp,caption,media_type'}. If a post today (America/New_York) has a caption starting 'Sunday TD lottery', stop and notify with its link. Never post twice.
2. DECIDE THE PATH. Read lottery_override.json from the repo and data.json (large file method). If the override file's week equals data.json meta.predict_week and it lists 5 or 6 legs, use the HAND-PICKED REEL PATH (step 3). Otherwise use the MODEL CAROUSEL PATH (step 4). The override is the owner's own picks, so never swap or reorder his legs.
3. HAND-PICKED REEL PATH.
 a) Download ig_reel_lottery.py and reel_template.html (small files) and nfl_images.json and data.json (large file method) into one workbench folder.
 b) INJURY AND KICKOFF CHECK: for each leg check the latest news for Out, Doubtful, inactive or ruled out, and check whether his game already kicked off (ESPN scoreboard). Remove any such player from the legs list written to legs.json. Do NOT replace him with anyone. If fewer than 5 legs remain, SKIP and notify with the reason.
 c) Write legs.json as {"legs":[{"name":"Full Name","team":"ABBR"}, ...]}, then run in its own cell: python3 ig_reel_lottery.py legs.json data.json nfl_images.json out (a subprocess with timeout 170). It reads each real DraftKings price from data.json, takes home or away from the ESPN schedule, renders the 19 second 9:16 reel with an original calm track and writes out/reel.mp4, out/caption.txt and out/summary.json. If it exits non-zero (NOT FOUND, UNAVAILABLE, NO CLEAN PRICE, NO HEADSHOT, NO SCHEDULE MATCH or TOO FEW LEGS), SKIP and notify with that exact line. A leg priced shorter than -300 is refused by the script; never edit that rule.
 d) Check out/reel.mp4 with imageio_ffmpeg: about 19 seconds, video and audio stream, over 1 MB. Use out/caption.txt EXACTLY as the caption.
 e) Upload the mp4 with upload_local_file (returns an s3key). INSTAGRAM_POST_IG_USER_MEDIA {ig_user_id, media_type 'REELS', video_file {name 'reel.mp4', mimetype 'video/mp4', s3key}, share_to_feed true, caption}. Publish with INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH {ig_user_id, creation_id, max_wait_seconds 120}. Verify and get the permalink. If publishing fails twice, stop and notify what failed.
4. MODEL CAROUSEL PATH (only when there is no current override).
 a) Take picks/2026-week-N.json with the LARGEST week number N as card.json. If its updated time is more than 3 days old, SKIP and notify.
 b) Download data.json, nfl_dvp.json, nfl_images.json (large file method), ig_lottery.py, ig_top15.py, ig_slides.py and ig_render.py.
 c) INJURY AND KICKOFF CHECK: build the first draft (step d) and look at the 6 legs. For each leg check the latest news for Out, Doubtful, inactive or ruled out, and whether his game has kicked off. Collect those names into an EXCLUDED list and rebuild. Repeat up to 2 times. If fewer than 5 legs survive, SKIP and notify.
 d) BUILD: python ig_lottery.py card.json data.json nfl_dvp.json spec.json caption.txt "<EXCLUDED or empty>". It picks 4 chalk legs from the card plus 2 value legs, one player per team, only real DraftKings prices at or above -300, and writes the spec and caption. Do NOT edit the reasons, prices, combined price or caption text.
 e) RENDER: python ig_slides.py spec.json out.html, then python ig_render.py out.html out. OVERFLOW on any slide means SKIP and notify. You get out/slide1.jpg to slide3.jpg (1080x1350).
 f) POST as a 3-slide carousel (cover, the ticket, the reasons) as IG_POSTING.md says, caption.txt exactly.
5. The caption must end with the disclaimer.

FINISH: push notification with the permalink, the post type (reel or carousel), the combined price and the legs, or the exact skip reason.
