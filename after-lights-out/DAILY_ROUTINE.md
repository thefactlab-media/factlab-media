# After Lights Out: daily routine

Goal: every day make ONE new original short horror story video (about 60-75 s, vertical 1080x1920),
push it to this repo, and schedule it in Buffer for the channel "afterlightsouttales." at 6:30 PM
America/Toronto. Never publish immediately (shareNow); always schedule, so the owner can review or delete
the post in Buffer before it goes out. Everything lives in this folder: `after-lights-out/`.

## 0. Setup
- Work in a clone of this repo (clone with git, shallow is fine). Do everything inside `after-lights-out/`.
- `pip install --break-system-packages kokoro-onnx soundfile playwright pillow numpy` (the builder also downloads the
  voice model by itself on first run). Chrome must be at /usr/bin/google-chrome; ffmpeg must exist.
- Read ALL of `posted.md` and ALL of `variety.md` (both are short tables) so the new story repeats no setting, twist or story shape
  from any earlier story, not just the last few. Then read the last 2 folders in `stories/` (scene.html for the code helpers;
  story.json only for its format). Do NOT copy their wording, rhythm or structure: they are examples of the file format, not of the story.

## 1. Pick the day
- Call Buffer `get_account` for the current time, then `list_posts` for channel id `6b15ede75ead0a865d3aa5a5`
  (status scheduled or sent). Find the earliest date D (starting today; if today's 6:30 PM has passed, start tomorrow)
  that has no post at 18:30 Toronto time. Make the story for D. If the next 3 days already have posts, stop and say so.

## 1b. Standalone story or series part (decided by D's weekday, America/Toronto)
- Wednesday = SERIES PART 1, Thursday = SERIES PART 2. Every other day = STANDALONE story.
- If a `stories/series-<Part 1 date>-*/plan.md` already exists for that week (the owner may write one in advance), use it as written and do not write a new one.
- One 2-part series per week. On the Part 1 day, plan the WHOLE series first and save it to
  `stories/series-YYYY-MM-DD-slug/plan.md` (the date is Part 1's date): the full story beat by beat, where Part 1 stops,
  the twist, the setting, the look, and the series title. Part 2 reads that plan and follows it, so the story stays
  consistent. Each part is its own folder `stories/YYYY-MM-DD-slug-part-N/` and its own video.
- If D is Thursday but no plan.md exists for that week's series (for example Part 1 failed), make a STANDALONE
  story instead and say so. Never post Part 2 without Part 1 already scheduled or sent.
- Series rules (see 2b below).

## 2. Write the story (original fiction only)
- FIRST pick today's story shape from `variety.md` (engine, narrator, scare, ending, hook, title shape, closing) following its rules,
  and add the row to its table. The story must fit those picks. This is what keeps the stories from feeling the same.
- 50-80 seconds spoken, 8-14 lines (vary it), plain spoken sentences, in the narrator voice `variety.md` picked (first person,
  second person, a child, a couple...). Never retell creepypasta, news or someone's story.
- Line 0 is the hook, of the hook type you picked, NOT the twist. The cause/reveal comes in the last third.
- One ordinary place, something wrong, escalation, a turn, and the closing type you picked. Follow the writing rules in `variety.md`
  (no counting ladders unless the engine is counting; not every story is an unseen "something" that targets a lone narrator).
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
- FLOW (tools/SCRIPT_FLOW.md, added 2026-12-19): write the story first as ONE paragraph, told the way a person tells it out loud,
  then cut it into lines. One narrator, one tense, one chain of cause and effect; every line follows from the one before
  (then, but, so, until, because). Mostly full sentences; at most 2 short fragments ("No monster.") in the whole story.
  Nothing set up is left hanging, and nothing appears at the end that was never set up.
- Read-through (every story, before the voice): run `python3 tools/script_flow_check.py <story dir>`, fix every WARN or keep
  it for a clear reason, then read the printed paragraph as one story and answer the questions in tools/SCRIPT_FLOW.md.
  Rewrite until it reads as one continuous story. The gemini_style asks for one continuous telling that pauses where the
  story turns, never "a full stop of silence between lines".
- SOUND HUMAN (tools/SCRIPT_FLOW.md "Sound like a person, not AI slop"): tell it like a real person remembering a night,
  with contractions, plain words and concrete details, not vague drama ("something terrifying", "nothing would ever be the same").
  None of its stock AI lines ("little did I know", "plot twist"...) and none of its formula shapes ("Cold. Dark. Silent.",
  "Not X. Not Y.").

## 2b. Series parts (2-part stories)
- Each part is 50-75 seconds, 9-13 lines, and works as a watchable short on its own.
- PART 1: sets up the place and the wrong thing, escalates, and STOPS on the biggest anticipation moment: right before the reveal
  (the door starts to open, a voice answers from inside, the headlights show someone standing in the road). No twist, no answer.
  The last line ends on the cliffhanger itself, then a red Anton end card "PART 2 NEXT" over the fade to black.
- PART 2: line 0 is a 2-3 second recap hook of the Part 1 cliffhanger ("Last time, something knocked back."), then it picks up
  right there, escalates, and gives the full reveal and the twist, with the closing line that talks to the viewer. Normal ending.
  No further cliffhanger.
- Pick the story shape from `variety.md` once for the whole series (one row) before writing plan.md.
- Same narrator, same setting and the same visual look in both parts (reuse the plan's look and helpers; draw new scenes per part).
- A small "PART N/2" tag stays in the top-left corner of every frame of each part.
- Titles: "<Series Title> (Part N)", e.g. "The Church on Route 9 (Part 1)". Descriptions start with one teaser sentence; Part 2 adds
  "Watch Part 1 first." No schedule wording such as "tomorrow" or "every day"; "Part 2 next." is fine.
- Pinned-comment question for Part 1 asks what viewers think happens next.
- In the delivery message remind him to add both parts to a playlist named after the series (Buffer cannot do playlists).

## 3. Design the scene (new look every day)
- Write a NEW `scene.html` for this story (canvas 2D, 1080x1920, `window.draw(t)`, `D.lines` and `D.caps` as in earlier stories).
  Design a fresh setting; do not reuse a previous drawing. Reuse only the helpers: flick(), grain, fitText(), hookText(), counter(), caption(), vignette.
- Fixed brand elements in EVERY video: Poppins Bold captions (white, key words red #D7263D, dark stroke) near y=1640-1680; a drawn
  anticipation hook for line 0 with two hook-text lines at the top (Poppins Bold line, red Anton line); a 2-frame white flash on the cut to line 1;
  film grain and a dark vignette; dark palette with the pale green-yellow light (#CBD5A0) and red accent; the final line fades to black.
- The hook must not reveal the twist. Cut before the scare.

## 3b. Optional effects from free code libraries (only when the story calls for them)
- PixelFX (github.com/patch-gg/pixelfx, MIT): 244 coded pixel-art effects. Useful here: weather/snow, rain, fog, storm,
  lightning/lightning-strike, weather/fireflies, fire/candle, torch, campfire, critters/ghost, wisp, bat, shadow/shadow-tendrils,
  grasping-hands, curse, transitions/crt-off. Use one or two per story at most, for the place's weather or light, never as decoration.
- How: `git clone --depth 1 https://github.com/patch-gg/pixelfx /tmp/pixelfx` (if the clone fails, draw the effect by hand as
  before; never let this block the run). Copy `src/core` and the effect files you use into the story folder (`fx/`) and import them
  as ES modules in scene.html. Draw into a small frame (e.g. 270x480) and scale it up over the scene. Pass a `palette` of brand
  colours only (night blue-blacks, the light #CBD5A0, red #D7263D only for the scare beat) and a fixed `seed`.
- Frames may render out of order, so the effect must depend only on t: re-run it from its start time with a fixed dt of 1/24
  up to t on every frame (cheap for short effects). Check it in the preview stills like any other scene element.
- Add the effect names and "PixelFX by patch-gg, MIT" to the story folder's credits (not the YouTube description).
- Lemo-Opuscar (github.com/lemomo-ai/lemo-opuscar): its drawing code (core/ and each style's demo code) is MIT and may be borrowed
  for a texture or technique (scratchboard, woodcut, ink wash, shadow puppet, one-bit dither, found-footage glitches). Its style
  guides and other .md files are CC BY-NC (non-commercial): read them only, never copy their text into this repo. The fixed brand
  look above always wins.

## 3c. One 3D shot, real textures and sound design (use them every day where they make the story better)
The fixed brand look (section 3) always wins: everything below is graded into the dark palette with the pale light #CBD5A0,
grain and vignette, and captions stay on top. These are the same free tools the Forgelore channel uses.
- SHOT TEMPLATES FIRST (saves most of the cost of a 3D shot): read `tools/blender_shots/README.md` and use one of its five templates
  (push_in, orbit, collapse, flyover, walk_in) with `"look": "real"`, a night HDRI and `"hdri_strength": 0.4`. Write
  `shots/<name>.json`, run `--preview` once, look at that ONE preview.png, adjust, then render in the background. Write a custom
  `shots/<name>.py` (below) only when no template can show the moment (e.g. a flashlight beam or fog).
- BLENDER 3D SHOT: `pip install --break-system-packages bpy` (Blender as a Python module). Make AT MOST ONE short 3D shot per story
  (up to about 6 s, rendering under about 30 minutes in total) for the moment where depth and real light sell the fear better than a drawing: a slow push toward a door
  left ajar, a flashlight beam sweeping a barn, fog rolling over a frozen lake, headlights finding something in the road, a bell
  tower seen from below. Never show the twist or the creature in full; keep it in shadow, out of focus or cut away. Realistic
  materials, a dark Poly Haven HDRI (night, overcast or dusk) turned well down, one motivated light source in #CBD5A0, volumetric
  fog where it fits, a slow camera move or a small handheld shake. Cycles CPU, 10-16 samples, denoising, 50% resolution, 24 fps,
  rendered in chunks under 9 minutes per command (run long renders with nohup and poll); each shot about 1.5 s longer than its line.
  Put the frames in `shots/<name>/f0001.png...` and draw them as that line's background in scene.html (scene_built.html sits in the
  story folder, so relative paths work), with grain, vignette and captions on top. Save the Blender script as `shots/<name>.py`.
  For a 2-part series, Part 2 may reuse Part 1's .py scripts with a new camera move. If Blender fails, draw the scene in 2D as before.
- POLY HAVEN (CC0): api.polyhaven.com (asset lists and file links) and dl.polyhaven.org (downloads), always with a User-Agent header
  (e.g. 'afterlightsout/1.0') or the API answers 403. Use HDRIs, models (old furniture, barrels, rocks, tree stumps, crates,
  lanterns) and textures (rotten wood, rusted metal, concrete, dirt, snow) at 1k-2k. List every asset in the story's credits.txt.
- EARSHOT (sound effects and audio checks; install from its creator's GitHub only, never the unrelated PyPI package of the same name):
  `git clone --depth 1 https://github.com/Leonxlnx/earshot /tmp/earshot-src && python3 -m venv /tmp/earshot-venv &&
  /tmp/earshot-venv/bin/pip install -q "/tmp/earshot-src[listen]" && /tmp/earshot-venv/bin/earshot doctor --fetch`.
  Make 2-4 sound effects made for THIS story's place and scare with `earshot make "<description>" -o <story>/sfx/<name>.wav`
  (e.g. "wooden barn door creaking slowly in wind", "ice cracking under a boot on a frozen lake", "distant church bell, one strike,
  long decay"; see `earshot sounds` for the catalogue) and check each with `earshot match <file> "<description>"`. Use them in a
  line's `sfx` list by file name (["barn-door", 1.2]): the builder loads `sfx/<name>.wav` for any name that is not built in
  (boom, hit, heart, creak, step, slam, riser, ding, thud, toll). Keep the built-in "hit" on the scare beat. After the build, run
  `earshot critique` on the final MP4 (step 4) and `earshot measure` on gemini_voice.wav. If Earshot fails to install or run,
  use the built-in effects and say so in the report.
- No stock or archive footage for this channel: it is fiction, and searching for footage costs time. Draw or render every scene.
- Do not commit rendered frames, downloaded assets or sfx .wav files; commit the .py scripts, story.json, scene.html, director.md and credits.txt.

## 3d. Director mode (every story, before writing scene.html)
Direct it like a horror film, not a slideshow. Write `director.md` in the story folder (commit it with the story) with one
block per line:
- SHOT: framing (wide with lots of dark negative space / medium / close-up / extreme close-up on a hand, a door handle, an
  eye) and the camera move (slow creeping push-in, slow pull-back that reveals more room, handheld drift, a sudden snap on the
  scare, a long static hold that makes the viewer search the frame).
- ACTION: what moves, beat by beat, timed to the words (a door opening an inch on "behind", the light flickering on "stopped").
- LIGHT: what the light shows and what it hides; where the darkness sits in the frame.
- PLANT: one small wrong detail a viewer may only catch on a second watch (a shape in the treeline, one extra footprint, a
  reflection that doesn't match), never the twist itself.
- SOUND: the effect and the exact word it lands on; where the room tone drops to near silence before the scare.
- CUT: hard cut, cut to black, white flash, or a slow fade.
Rules: fear comes from what is NOT shown, so never show the creature or the twist in full; vary the framing every line
(never two identical shots in a row); line 0 is a close-up with motion at t=0; the scare or reveal line gets the biggest
shot of the video and a beat of silence right before it; the 3D shot (if any) is planned here too. Build scene.html from
director.md, and when you view the preview contact sheet, review it as the director: does each still feel uneasy with the
sound off, and is anything giving the twist away? Fix the shot before the full build.

## 4. Build
```
python3 after-lights-out/tools/build_horror.py after-lights-out/stories/<dir>     # STORY_TEST_FRAMES=1 first for a quick preview
python3 after-lights-out/tools/preview.py <story dir> <times...>                 # look at stills: hook, middle, scare, last line
```
- VOICE (Gemini): if the GEMINI_API_KEY environment variable is set, narrate with a Gemini voice chosen for THIS story.
  Run `python3 tools/gemini_tts.py --voices`, pick the voice from the "after-lights-out (horror)" list that best fits today's
  setting and mood, and do not use the same voice as the previous story unless it clearly fits better. Put it in story.json as
  "gemini_voice", and add "gemini_style" (follow tools/GEMINI_VOICE.md: describe tone, pace and pauses, no brackets, no quotes, no "read only the text"; no [tags] or (cues) in the lines, pauses come from punctuation; check with --show-prompt): one sentence on how to read this story (mood, pace, where to hold back), keeping a steady
  natural pace. After the STORY_TEST_FRAMES=1 pass (which writes the Kokoro reference in vo/), run
  `python3 tools/gemini_tts.py <story dir>` (ONE request for the whole story, split into vo_ext/), read the split printout
  (each line's time range should fit its text), then run STORY_TEST_FRAMES=1 again so the timings follow the Gemini voice.
  The free tier allows only about 10 requests a day per model and 3 a minute, shared with Forgelore: never use --per-line unless
  the split is clearly wrong. If the variable is not set or the script exits with code 2 (every model refused), delete vo_ext/ and
  keep the Kokoro voice; mention it in the report. Note the voice used in posted.md (e.g. "voice: Algenib").
  Never print, log or commit the key.
- PROOF THE RISKIEST SHOT FIRST: in director.md, mark the ONE shot you are least sure will work (the 3D shot, a PixelFX
  effect, the scare frame, the busiest scene). After the first STORY_TEST_FRAMES=1 pass, look at only that moment (the 3D
  `--preview`, or `preview.py` at its time) and change how it is staged until it reads, before drawing the rest in detail.
- WORKPRINT (the whole film, low-res, with sound, before the 20-25 minute render; about 1-2 minutes). After the last
  STORY_TEST_FRAMES=1 pass (Gemini timings in place):
  `python3 tools/studio/workprint.py after-lights-out/stories/<dir> --tail-ok 3 > wp.log 2>&1; tail -6 wp.log`.
  It renders every scene at 6 fps, fails on any draw() error, picture/sound mismatch or text drawn on top of other text
  (for example a red message over the chalkboard names, as on 2026-12-12), warns on blank frames and lines where
  nothing moves at all, and writes ONE review sheet, `workprint_check.png` (it replaces the 4-still preview sheet). View it
  once, as the director, at the places films break: the first frame (close-up, moving, twist not given away), both sides of
  every join (each cut reads, the white flash on the cut to line 1, no half-drawn scene, no caption clash), the two
  fastest-motion frames, small text (signs, notes, labels), the last frame (fade to black). For each problem, name what a
  viewer would miss or misread there, change the part that causes it, run the workprint again and keep what already works.
  Fix every FAIL before the full render. When you write scene.html, never draw a message, counter or reveal word over a
  prop that already holds text (a list, a sign, a note, a screen): put it in clear space above or below the prop, or fade
  the prop's text out first.
- Full render takes 20-25 minutes. Run it in the background (nohup) and poll; it resumes and skips finished frames.
- Then: `python3 after-lights-out/tools/finish.py <story dir> after-lights-out/videos <date>-<slug>` (adds the bulb-goes-out ending and the cover frame).
- FINAL CHECK on the delivered file (after finish.py), by measurement and by eye, before anything is scheduled:
  `python3 tools/studio/film_check.py after-lights-out/videos/<date>-<slug>.mp4 --story after-lights-out/stories/<dir> --min 45 --max 90 --lufs -16 -14 --tail-ok 8`.
  It checks the file decodes in full, its length, picture and sound lengths, sync against the story clock, loudness and true
  peak, a black first frame, dead air, black or frozen stretches before the ending, and writes `film_check.png`: frames decoded
  from the delivered file at the same places as the workprint sheet (this replaces the old 4-frame contact sheet). View it
  once: no overlapping or cut-off text, nothing spoils the twist in the hook, captions readable, and what you fixed survived the
  render. Also run `earshot critique` on the final MP4 (fix clipping, dead air at the start, or effects loud enough to bury the voice).
  On FAIL: fix the cause, re-render (the render resumes) or re-finish ONCE and check again. If it still fails, do NOT schedule;
  log it in posted.md with the failing line and say so in the final message. A WARN is a place to look; you decide, and name any
  warning you left in the final message, with the "measured:" line (length, sync, loudness, true peak).

## 5. Push
- Write `stories/<dir>/captions.txt` (YouTube title, description, pinned-comment question, 3-5 hashtags).
- Commit the story folder, the final mp4 and the cover to `main` and push. The public video URL is
  `https://raw.githubusercontent.com/thefactlab-media/factlab-media/main/after-lights-out/videos/<date>-<slug>.mp4` (check it returns 200).

## 6. Schedule in Buffer
- `create_post` with channelId `6b15ede75ead0a865d3aa5a5`, schedulingType `automatic`, mode `customScheduled`, `dueAt` = D at 18:30:00
  with the correct Toronto UTC offset (-05:00 in winter, -04:00 in daylight time; take it from get_account's currentTime), the mp4 URL as the video asset,
  `text` = the description, metadata.youtube = { type: "short", title, categoryId: "24", madeForKids: false, privacy: "public", isAiGenerated: false }.
- Title: curiosity, no spoiler, under 100 characters, in the title shape picked in `variety.md`. Description: 1-2 sentences about the story, "An original short horror story." (never mention the voice or AI in the description),
  the line "Short horror stories. Best heard in the dark.", then 3-5 hashtags (#horrorstories #scarystories #creepy #horrorshorts plus one specific).
- Buffer cannot set a pinned comment or a custom Shorts thumbnail; put the pinned-comment question in captions.txt.

## 7. Log
- Add a row to `posted.md` (date, title, setting, twist or "series part N", scheduled), make sure today's row is in `variety.md`, and push both. Finish with a short message: title, date/time, video URL, and anything that went wrong.

## Keep runs light (saves usage)
- Send long command output to a log file and read only the end: `... > build.log 2>&1; tail -5 build.log`. Never print whole render
  logs, pip installs or file listings.
- Poll background renders every 3-5 minutes with one short command (`tail -2 build.log; ls frames | wc -l`), not continuously.
- Look at images sparingly, at most 4 image views per run: the riskiest shot (the 3D preview or one still), workprint_check.png,
  one re-look after a visual fix (only if needed), film_check.png of the final video.
- Read only the files and sections you need (posted.md, variety.md, the last 2 story folders); do not re-read files you already read.
