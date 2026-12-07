# After Lights Out: daily routine

Goal: every day make ONE new original short horror story video (about 60-75 s, vertical 1080x1920),
push it to this repo, and schedule it in Buffer for the channel "afterlightsouttales." at 6:30 PM
America/Toronto. Never publish immediately (shareNow); always schedule, so the owner can review or delete
the post in Buffer before it goes out. Everything lives in this folder: `after-lights-out/`.

## 0. Setup
- Work in a clone of this repo (clone with git, shallow is fine). Do everything inside `after-lights-out/`.
- `pip install --break-system-packages kokoro-onnx soundfile playwright pillow numpy` (the builder also downloads the
  voice model by itself on first run). Chrome must be at /usr/bin/google-chrome; ffmpeg must exist.
- Read `posted.md` and the last 3 folders in `stories/` (story.json + scene.html) so you reuse the code helpers but NOT the setting or twist.

## 1. Pick the day
- Call Buffer `get_account` for the current time, then `list_posts` for channel id `6b15ede75ead0a865d3aa5a5`
  (status scheduled or sent). Find the earliest date D (starting today; if today's 6:30 PM has passed, start tomorrow)
  that has no post at 18:30 Toronto time. Make the story for D. If the next 3 days already have posts, stop and say so.

## 1b. Standalone story or series part (decided by D's weekday, America/Toronto)
- Wednesday = SERIES PART 1, Thursday = SERIES PART 2, Friday = SERIES PART 3. Every other day = STANDALONE story.
- One 3-part series per week. On the Part 1 day, plan the WHOLE series first and save it to
  `stories/series-YYYY-MM-DD-slug/plan.md` (the date is Part 1's date): the full story beat by beat, how each part ends,
  the twist, the setting, the look, and the series title. Parts 2 and 3 read that plan and follow it, so the story stays
  consistent. Each part is its own folder `stories/YYYY-MM-DD-slug-part-N/` and its own video.
- If D is Thursday or Friday but no plan.md exists for that week's series (for example Part 1 failed), make a STANDALONE
  story instead and say so. Never post Part 2 or 3 without the earlier part already scheduled or sent.
- Series rules (see 2b below).

## 2. Write the story (original fiction only)
- 55-75 seconds spoken, 10-13 lines, first person, plain spoken sentences. Never retell creepypasta, news or someone's story.
- Line 0 is the hook: a specific number or oddity, NOT the twist. The cause/reveal comes in the last third.
- One ordinary place + one small thing that is wrong, escalating, a twist, and a short closing line that talks to the viewer.
- Vary the setting every day and go well beyond indoor hallways. Rotate through outdoor and abandoned places as much as indoor ones:
  backyard at night, the treeline behind a yard, a garden shed, a pool after dark, an abandoned hospital, an abandoned school,
  an empty mall, a closed factory, a back road at 2 AM, a dead-end road, a bridge in fog, a gas station off the highway,
  an old church, a church bell tower, a graveyard beside a church, a cornfield, a farmhouse, a barn, a forest cabin, a frozen lake,
  a campsite, a train crossing, a drive-in, a lighthouse, a motel, a playground, plus indoor ones (stairwell, elevator, night shift,
  laundromat, baby monitor, phone call, basement, attic, hotel). Never use the same kind of place two stories in a row; check posted.md.
  No gore, no real people or brands, nothing sexual, no self-harm.
- No emojis anywhere. Do not advertise a posting schedule in any text.
- Write `stories/YYYY-MM-DD-slug/story.json` like the earlier ones: voice `af_nicole`, speed 1.0, gap 0.4, a new `seed`,
  `hit_line` (the line where the scare lands), per-line `say`, `cap` with [highlighted] words in red, `sfx` offsets in seconds
  (names: boom, hit, heart, creak, step, slam, riser, ding, thud), and a `cover` block (title lines, red_line, line, offset).
- Captions in `cap` must not leave stray punctuation alone; keep `cap` equal to `say` plus highlights.

## 2b. Series parts (3-part stories)
- Each part is 50-70 seconds, 9-12 lines, and stands on its own as a watchable short.
- PART 1: sets up the place and the wrong thing, escalates, and STOPS on the biggest anticipation moment: right before the reveal
  (the door starts to open, a voice answers from inside, the headlights show someone standing in the road). No twist, no answer.
  Last line ends on the cliffhanger itself, then a red Anton end card "PART 2 NEXT" over the fade to black.
- PART 2: line 0 is a 2-3 second recap hook of the Part 1 cliffhanger ("Last time, something knocked back."), then it goes deeper,
  reveals one part of the truth, and ends on a second, bigger cliffhanger with the end card "PART 3 NEXT".
- PART 3: a short recap hook, then the full reveal and the twist, and the closing line that talks to the viewer. Normal ending.
- Same narrator, same setting and the same visual look in all three parts (reuse the plan's look and helpers; draw new scenes per part).
- A small "PART N/3" tag stays in the top-left corner of every frame of each part.
- Titles: "<Series Title> (Part N)", e.g. "The Church on Route 9 (Part 1)". Descriptions start with one teaser sentence; Part 2 and 3 add
  "Watch Part 1 first." No schedule wording such as "tomorrow" or "every day"; "Part 2 next." is fine.
- Pinned-comment question for Part 1 and 2 asks what viewers think happens next.
- In the delivery message remind him to add the parts to a playlist named after the series (Buffer cannot do playlists).

## 3. Design the scene (new look every day)
- Write a NEW `scene.html` for this story (canvas 2D, 1080x1920, `window.draw(t)`, `D.lines` and `D.caps` as in earlier stories).
  Design a fresh setting; do not reuse a previous drawing. Reuse only the helpers: flick(), grain, fitText(), hookText(), counter(), caption(), vignette.
- Fixed brand elements in EVERY video: Poppins Bold captions (white, key words red #D7263D, dark stroke) near y=1640-1680; a drawn
  anticipation hook for line 0 with two hook-text lines at the top (Poppins Bold line, red Anton line); a 2-frame white flash on the cut to line 1;
  film grain and a dark vignette; dark palette with the pale green-yellow light (#CBD5A0) and red accent; the final line fades to black.
- The hook must not reveal the twist. Cut before the scare.

## 4. Build
```
python3 after-lights-out/tools/build_horror.py after-lights-out/stories/<dir>     # STORY_TEST_FRAMES=1 first for a quick preview
python3 after-lights-out/tools/preview.py <story dir> <times...>                 # look at stills: hook, middle, scare, last line
```
- Full render takes 20-25 minutes. Run it in the background (nohup) and poll; it resumes and skips finished frames.
- Then: `python3 after-lights-out/tools/finish.py <story dir> after-lights-out/videos <date>-<slug>` (adds the bulb-goes-out ending and the cover frame).
- CHECK before anything is scheduled: look at 6+ frames (no overlapping or cut-off text, nothing spoils the twist in the hook, captions readable),
  loudness about -14 to -16 LUFS (`ffmpeg -i f.mp4 -af ebur128 -f null -`), duration under 90 s. Fix problems first. If you cannot get a good video, do NOT schedule; log it in posted.md.

## 5. Push
- Write `stories/<dir>/captions.txt` (YouTube title, description, pinned-comment question, 3-5 hashtags).
- Commit the story folder, the final mp4 and the cover to `main` and push. The public video URL is
  `https://raw.githubusercontent.com/thefactlab-media/factlab-media/main/after-lights-out/videos/<date>-<slug>.mp4` (check it returns 200).

## 6. Schedule in Buffer
- `create_post` with channelId `6b15ede75ead0a865d3aa5a5`, schedulingType `automatic`, mode `customScheduled`, `dueAt` = D at 18:30:00
  with the correct Toronto UTC offset (-05:00 in winter, -04:00 in daylight time; take it from get_account's currentTime), the mp4 URL as the video asset,
  `text` = the description, metadata.youtube = { type: "short", title, categoryId: "24", madeForKids: false, privacy: "public", isAiGenerated: false }.
- Title: curiosity, no spoiler, under 100 characters. Description: 1-2 sentences about the story, "An original short horror story. Fiction. Narrated by an AI voice.",
  the line "Short horror stories. Best heard in the dark.", then 3-5 hashtags (#horrorstories #scarystories #creepy #horrorshorts plus one specific).
- Buffer cannot set a pinned comment or a custom Shorts thumbnail; put the pinned-comment question in captions.txt.

## 7. Log
- Add a row to `posted.md` (date, title, setting, twist or "series part N", scheduled) and push it. Finish with a short message: title, date/time, video URL, and anything that went wrong.
