# Wait, What If?: routine

Goal: every day, make ONE new funny-but-true "what if" Short (30-40 s, vertical 1080x1920), push it to this repo,
and schedule it in Buffer for the next free day at 6:30 PM America/Toronto. Never publish
immediately (no shareNow, no publishPostNow); always schedule, so the owner can watch, edit or delete it in Buffer
first. The Buffer channel is "Wait, What If?", channel id `6b183d535ead0a865d5c9f48` (organization `6b149bb01b96fdd2e6db47ae`); never post, draft or change anything on any
other Buffer channel. Everything lives in this folder: `what-if/`. Keep the channel anonymous: never mention the
owner's name, job or workplace.

The format: a silly question with a real answer, about ANY part of life: the body, food, animals,
bugs, the ocean, weather, plants, home, tech, cities and money, travel, sports, history, and only now and then space
(`variety.md` caps it). The hook makes people need the answer; every video
carries AT LEAST 3 real science facts, each checked, one per beat; the jokes come from the situation, the drawings
and the sound effects, never from made-up facts. The owner prefers silly topics to serious ones, wants NO fart, burp or smell topics,
jokes or sound effects, and wants a wide variety of topics: follow the category rotation in `variety.md` (no category from the last 4 videos,
space at most 1 in 7, no repeat subject). NO STOCK FOOTAGE, ever (no video clips of any
kind): everything moving is drawn in scene.html or rendered in Blender; free pictures and sounds come from the free
libraries in section 4.

## 0. Setup
- Work in a clone of this repo (shallow is fine). `pip install --break-system-packages kokoro-onnx soundfile playwright pillow numpy`.
  ffmpeg must exist. The builder downloads its voice model on first run.
- Read `variety.md` (the topic rotation rules), `posted.md` and the newest 2 folders in `stories/` (story.json + scene.html): reuse their drawing helpers, NOT their
  topic, setting or jokes. Do NOT copy their caption(), headline(), tag(), stamp(), chrome() or badge(): those come from
  `cast/kit.js` (older folders still have the caption at y=1500 and a FOLLOW badge, both under YouTube's buttons).
- Read `cast/CAST.md`: the channel has a recurring cast (Q the host, Gus the test subject, Dr. Fizz the scientist,
  Blip the hamster) drawn by `cast/cast.js`. Every video uses them; never redraw them.

## 1. Pick the day and the topic
- One video a day. Call Buffer `get_account` for the current time, then `list_posts` for the channel (status scheduled or sent).
  Find the earliest day D, starting tomorrow (America/Toronto), with no post at 18:30 Toronto time. If the next 3 days already have
  posts, stop and say so. The Buffer organization allows only 10 scheduled posts in total across all channels: never schedule
  more than one post ahead for this channel.
- SPACING (2026-12-14): "What If Your Pet Could Text You?" went out 13 seconds after another video and got 2 views; YouTube
  pushes one of two Shorts that land together. Buffer also sends at its own time (anywhere from 12 minutes early to hours
  late), so look at the real `sentAt` / `dueAt` of every sent and scheduled post on this channel: D's 18:30 must be at
  least 20 hours after the last one and 20 hours before the next. Never schedule two posts on the same day.
- Open `topics.md` and pick the topic with the rules in `variety.md`: go down "## Queue" and take the FIRST "- [ ]" line
  whose category tag is not in the last 4 rows of `posted.md`, that keeps space to at most 1 in 7 (counting anything set
  in space, whatever its tag), is not about farts, burps or smells (those are dropped; skip any such line),
  and whose subject and question don't repeat earlier videos. Prefer the least-used category among the first
  10 that pass. If research shows its answer is false or can't be confirmed, tick it "- [x] YYYY-MM-DD skipped (unconfirmed)"
  and pick again. If fewer than 15 unchecked topics are left, add 15 new ones as `variety.md` says (at least 10 different
  categories, at most 1 space, each with a hook and a real science starting point), and say so in the report.

## 1b. Learn from the last videos (YouTube numbers, through Windsor)
- Windsor connector `youtube`: call `get_connectors` and use only the account whose channel is "Wait, What If?" (the same
  login also holds the owner's other channels: never read or write those). If that channel is not connected, skip this
  step and say so in the report.
- One `get_data` call, `date_preset` "last_14d", fields video, video_title, views, engaged_views, average_view_duration,
  average_view_percentage, likes, comments, subscribers_gained. For every video at least 48 hours old that has no row yet
  in `stats.md`, add one: date, title, length, views, engaged views, average view %, likes, comments, subs gained.
- For the newest of those videos only, one more call: fields elapsed_video_time_ratio, audience_watch_ratio with the
  filter video eq <id>. Find the 2-second stretch with the steepest drop, work out which script line was playing (from
  that story's timings.json) and write it in the row's "biggest drop" column ("0:05, line 1: the number line").
- Before writing today's script, read the last 10 rows of `stats.md`: copy what the two best videos by average view %
  did in their first 5 seconds, and avoid what was playing at the biggest drops. Name the one lesson you used in the report.
  Windsor cannot give Shorts "stayed to watch"; the owner reads that one in YouTube Studio.

## 2. Research (short, but every fact checked)
- 3-5 focused searches. Collect AT LEAST 3 confirmed science facts for the video (the line's "Science:" note is a starting
  point, not a checked fact). Use reliable sources (NASA, ESA, universities, museums, science journals, reputable science news,
  Guinness World Records for records). Note the 2-3 sources for the description. Drop anything you can't confirm.
- Never show a made-up number on screen. If you don't have a confirmed number, say it without one ("way too small to notice").
- Keep it light: no real tragedies, no real people mocked, no dangerous dares (add "don't try this" where a viewer might).

## 3. Script: 30-40 seconds, 8-9 lines
WHY (YouTube Studio data, 2026-12-14): "What If Farts Were Visible?" (44 s) kept viewers to 0:04, then lost about a third
of them by 0:10, during line 1 (a plain stat: "the average person passes gas 8 to 14 times a day"), and only about 15%
reached the end (average view 0:24, 54%). The hook line had already finished its own joke ("your dog would finally have
proof"), so nothing was left to wait for. "What If You Lived One Day in Ancient Rome?" was swiped away by 47% on the first
frame. Most videos stall at 1-1.4K views. So: shorter, no setup, an open question that is only answered at the end.
- FLOW FIRST (tools/SCRIPT_FLOW.md, added 2026-12-19): write the whole script as ONE paragraph a funny friend would say in one
  go, then cut it into lines. Every line carries on from the one before (so, but, because, which means). Full sentences, no
  strings of one-word jokes ("Wobbly. Weak. Phew."): at most 2 fragments in the whole script. The jokes come out of the fact
  being explained. At most one running gag, set up in line 0, kept consistent in every line, and paid off at the end.
- Each line is 1-2 sentences (at most about 15 words), said like a funny friend, not a teacher. No line may be pure
  background: every line shows something happening to Gus.
- Structure:
  a) HOOK (line 0, at most 10 words, under 3 s): the question plus a tease that stops before the answer ("It's worse than
     you think.", "One man actually did it."). The hook must leave a question OPEN; never put a finished joke in line 0.
  b) NO SETUP LINE. Line 1 starts at about 0:03 with the most surprising visual consequence, already happening to Gus.
     Fold "how it works normally" into half a sentence of a later line only if the joke needs it.
  c) ESCALATION (3-4 lines): one real science fact per line (at least 3 in the video), each a bit more surprising than
     the last, said as a joke but true. Put a number in a line only when it is surprising on its own.
  d) RE-HOOK at about 50-60%: the twist that makes them stay, said the way a person would turn the story ("But wait..."
     is allowed, not every time).
  e) PAYOFF (1 line): the answer the hook promised, then the funniest true detail.
  f) PUNCHLINE (last line, inside the last 3 s): a short joke callback that answers the hook and runs straight back into
     line 0 so the Short loops. On every other video (alternate with the last row of posted.md), make the punchline a
     short either/or question about the topic that people can answer in one word ("Grape or blueberry: which sparks
     bigger?"), still said as a joke; it gives viewers a reason to comment. No "+ FOLLOW FOR MORE" badge any more:
     YouTube's own Subscribe button sits in that spot. End within 1 s of the last word; no dead air.
- Never ask for likes or follows out loud.
- Line 1 must never repeat a word or fact the hook already said, and is never a list or a plain number: it is a turn
  ("Sadly, it's a scar."). Line 0 is something physical happening to Gus that people can picture (stats.md lessons).
- Self-check before director.md: read line 0 alone. Would a stranger stay to hear the answer? Read lines 0-2 aloud with
  a timer: line 1 must begin by 3 s and the first fact must land by about 8 s. Total read time 30-40 s.
- Read-through (every video, before the voice): run `python3 tools/script_flow_check.py <story dir>`, fix every WARN, then
  read the printed paragraph as one story and answer the questions in tools/SCRIPT_FLOW.md (one-sentence story, does each line
  follow the last, anything set up and not paid off or contradicting itself, any bare list, does the ending fit). Rewrite
  until all pass. The gemini_style asks for one continuous telling, not a pause after every line.
- SOUND HUMAN (tools/SCRIPT_FLOW.md "Sound like a person, not AI slop"): contractions, plain words, reactions said once in a
  full sentence. None of its stock AI lines ("turns out", "plot twist", "science is weird", "nature said no"...) and none of
  its formula shapes ("So X? Wobbly.", "Not X. Not Y.", one-word reactions like "Rude." or "Phew.").

## 3b. Director mode (every video, before any drawing)
**MANDATORY ORDER (never skip): write `director.md` FIRST, with a full block for EVERY line (SHOT, ACTION, GAG, SOUND, CUT), and only then create scene.html. Do not write scene.html or run any build until director.md exists. Write it in the story folder before drawing, never afterwards as a summary. Before building, check it against the rules below: hook is a close-up, framing varies every line, payoff has the biggest shot, a beat of silence or music drop right before the punchline. Then build scene.html line by line from the blocks.**
Work like a comedy director, not a slideshow maker. Before writing scene.html, write `director.md` in the story folder
(it is committed with the story) with one block per line:
- SHOT: which cast member(s) are in it (Q, Gus, Dr. Fizz, Blip; see cast/CAST.md casting rules), what the viewer sees, framing (wide / medium / close-up / extreme close-up on a face or object) and the camera
  move (push in, pull out, whip pan, shake, zoom punch on the joke, slow drift).
- ACTION: what the character and props do, beat by beat, timed to the words (e.g. "eyes go wide on 'hangs', cloud drifts
  into frame on 'there'"). Characters act: reactions, double-takes, sweat drops, eyes darting, a beat of silence.
- GAG: the visual joke in this shot (a NOPE stamp, a label tag, a tiny sign, a background detail, an exaggeration).
- SOUND: the sound effect and the exact word it lands on, plus any music change (drop out for a beat before a punchline,
  hit on the reveal).
- CUT: how it leaves the shot (hard cut, whoosh, smash cut on the punchline, match cut).
Rules: vary framing every line (never two identical shots in a row); the hook frame is a close-up with motion at t=0;
the FIRST FRAME already shows the what-if happening (the strange consequence on Gus, not Q standing in front of a plain
background), and the topic is clear from the picture alone, without reading any text; the headline on it is 3-5 big
words; in the first 12 s the shot changes (cut, zoom punch or new prop) every 2-3 s;
every fact or diagram line moves the whole frame (slow push-in, drift or a zoom punch on the key word) or cuts to a
second angle halfway, so no framing is held still for more than 3 s; SEAMLESS LOOP: the last shot ends on the same set,
framing and character positions as the first frame (Gus back at the same spot, the same prop in view), so the jump from
the last frame to frame 0 looks like one continuous shot;
the payoff gets the biggest shot of the video; the punchline gets a beat of silence or a music drop right before it;
comic timing beats > speed. Then build scene.html from director.md, and when you view the preview contact sheet, review it
as the director: does each still read as a joke with the sound off? If not, fix the shot before the full build.

## 4. Visuals: cartoon, 2D first, 3D only where it helps
- Write a NEW scene.html for this topic (see `stories/sample-fart-in-space/scene.html` for the structure and helpers only, not its topic:
  module, astro, cloud, tag, arrow, headline, caption, chrome). Put `<script src="../../cast/cast.js"></script>` and then
  `<script src="../../cast/kit.js"></script>` before the scene script, and take ALL on-screen text from the kit:
  `const caption=t=>KIT.caption(t,D.caps), chrome=t=>KIT.chrome(t,TOTAL), headline=KIT.headline, tag=KIT.tag, stamp=KIT.stamp;`
  (kit.js keeps captions at y=1060 and under 780 px wide, and pulls tags and stamps out of the covered zones by itself;
  use `KIT.fit(x,y,w,h)` for any other text you place; there is no badge). Use the recurring cast and use the recurring cast for the characters: Q opens the hook and lands the punchline, Gus is the
  one the what-if happens to, Dr. Fizz is on the fact lines, Blip reacts in a corner (optional). Pass `t`, change moods
  and poses every line, use `hat`/`tint` for topic costumes. Draw new settings, props and any animal or object for THIS
  topic (a kitchen, a beach, the Moon, inside a stomach...), with the same channel look: bright flat colours, thick dark #1d1a2e outlines,
  big two-line headline at the top on the HOOK ONLY (white line + yellow #ffd23f line, Anton), the caption chunk centred
  at y=1060 (Poppins Bold, key words yellow; `KIT.caption` does this), the yellow progress bar
  and the "WAIT, WHAT IF?" pill at the top. Every line gets its own scene and one small label tag.
- SHORTS SAFE ZONE: the YouTube Shorts player covers the bottom of the frame with the title, channel name and Subscribe
  button, and the right edge with the like, comment and share buttons. Keep every caption, tag, stamp and face out of
  y > 1480 and out of x > 940 between y = 900 and y = 1700; legs, floors and background can go there.
  FACES vs CAPTION: the caption band is y 970-1120. No face of the cast in it: stage people standing on the floor with
  their faces between y 1120 and 1480 (feet about 1640-1710, sizes in cast/CAST.md "Faces"), props and diagrams above the
  band. Text over a prop or a body is fine; over a face it is not. A camera push (scale) moves faces too: zoom about a
  point low in the frame (e.g. translate(540 1400)) and check the frame at the end of the push. The workprint and film_check sheets shade
  these zones red (`--safe-zone`): no word or face may sit in the red. Something on screen moves in every frame (bobbing, wobbling, spinning, popping in).
- At most ONE 3D shot per video, and only where 3D shows the moment better than a drawing (something exploding, collapsing,
  flying, falling, a character walking in). Use the templates in `tools/blender_shots/` (read its README.md): `"look": "cartoon"`,
  Kenney models (`kenney:mini-characters/...` for characters, space-kit, food-kit, nature-kit, city-kit, car-kit...), often
  `"transparent": true` so the 2D drawing goes around it (stars, a "BOOM!", labels). Run `--preview` once, view that ONE
  preview.png, then render in the background. If no template fits, draw it in 2D instead (never force a shot that doesn't fit).
  NO STOCK FOOTAGE on this channel: no video clips from any library or site, ever.
- FREE PICTURES (props, food, animals, body parts, planets, faces). Draw the main character and the scene yourself, then drop in
  free cartoon pictures as props so every scene looks full and specific:
  * `python3 what-if/tools/free_assets.py find-icon <words>` then `icon <set>:<name> <story>/img/<name>.svg` and draw the SVG in
    scene.html (as an Image, scaled, bobbing/popping like the rest). Sets: openmoji (outlined, closest to the channel look,
    CC BY-SA 4.0: credit it), fluent-emoji-flat (MIT), noto (Apache 2.0), twemoji (CC BY 4.0: credit it).
  * Extra people (only when a scene needs a crowd beyond the cast): Open Peeps hand-drawn characters (npm @dicebear/open-peeps, MIT; originals CC0) when a scene needs a crowd or a
    second person.
  * Openverse (api.openverse.org/v1/images/?q=...&license=cc0,by&category=illustration, with a User-Agent header) and
    Wikimedia Commons for a specific illustration or diagram no icon set has. CC0 or CC BY only (never NC, ND or unclear),
    check the licence on the file's own page, credit CC BY authors.
  * Space topics: the NASA Image Library (images-api.nasa.gov, public domain) for ONE real still photo as proof (an astronaut, the
    ISS inside), shown small in a cartoon frame with a slow zoom and a "NASA PHOTO" tag, at most about 3 s. Stills only.
  * Kenney (CC0) and Poly Haven (CC0) through tools/blender_shots/assets.py for the 3D shot.
- FREE SOUND EFFECTS (the jokes land on them). Use 1-2 per line at most, on the joke, at gain 0.3-0.55; the builder's "boom"
  and "riser" also work. Never let an effect cover a word. In order of preference:
  1. Real recorded/designed CC0 effects: `python3 what-if/tools/free_assets.py find-sfx <words>` then
     `sfx <pack>:<id> <story>/sfx/<name>.wav`. sfxmint has cartoon boing/bonk/pop/slide whistle/splat/squeak/tiptoe, clown
     horn, crowd laughter/ooh/groan/boo/applause, hiccup, laugh, pre-sneeze, dun-dun-dun, tada, game-show win and more;
     fastmotion has 320 whooshes, pops, impacts, boing, bonk and womp.
  2. Openverse audio for anything missing (sad trombone, record scratch, animal sounds):
     api.openverse.org/v1/audio/?q=<words>&license=cc0,by (User-Agent header). It is rate-limited: at most 3 searches per run.
     CC0 or CC BY only; download the file from its "url"; credit CC BY authors. If the download host is blocked, move on.
  3. Earshot: `earshot make "<description>" -o <story>/sfx/<name>.wav` (install as in after-lights-out/DAILY_ROUTINE.md 3c),
     checked with `earshot match`.
  4. `python3 what-if/tools/cartoon_sfx.py <story dir>` (pop, boing, slide_down, slide_up, ding,
     squeak, whoosh, tada, drumroll, made from scratch) as the fallback.
- CREDITS: write credits.txt in the story folder listing every picture and sound used (pack or source, id or link, licence), and
  put a "Credits:" line in the YouTube description for anything CC BY or CC BY-SA (e.g. "Emoji: OpenMoji (CC BY-SA 4.0); boing
  sound: <author> via Freesound (CC BY 4.0)").
- Music: add {"mood": "curious", "hit_line": <the payoff line>, "calm_from": <the punchline line>, "seed": <new number>} as story.json
  "music" (use "wonder" for big space or Earth topics), and "music_gain" 0.3-0.4 so the voice stays on top.

## 5. Voice (Gemini) and build
```
python3 tools/studio/story/build_story.py what-if/stories/<dir>       # with STORY_TEST_FRAMES=1 first
python3 tools/studio/story/preview.py what-if/stories/<dir> <times>   # stills to check
```
- story.json: "voice": "am_puck", "speed": 1.1, "gap": 0.28, "start": 0.6 (Kokoro is the timing reference and the fallback).
  COLD OPEN: the first 0.6 s has no voice: it opens on the strangest moment of the video already in motion (the spark,
  the splash, the fall) with one sound effect at t=0.05, then the hook question starts. The 3 s hook limit counts from
  the first word.
- Run `python3 tools/gemini_tts.py --voices` and pick from the "what if (funny)" list the voice that suits THIS topic; vary it
  between videos. Put it in story.json as "gemini_voice", plus "gemini_style" (follow tools/GEMINI_VOICE.md: describe tone, pace and pauses, no brackets, no quotes, no "read only the text"; no [tags] or (cues) in the lines, pauses come from punctuation; check with --show-prompt): one sentence on how to read it (playful, quick,
  comic timing, a tiny pause before each punchline, never shouting). ORDER: STORY_TEST_FRAMES=1 build, then
  `python3 tools/gemini_tts.py <story dir>` (ONE request), read its split printout (each line's time should fit its text; if it
  prints a WARNING about trimming line 1, check that line's length makes sense), then STORY_TEST_FRAMES=1 again. The free tier
  allows about 10 requests a day per model, shared with Forgelore and After Lights Out: never use --per-line, never loop. Exit
  code 2 = keep Kokoro (delete vo_ext/) and say so. Keep the Gemini voice at its natural speed: never speed it up with atempo (the owner found 1.12x too fast, 2026-12-14);
  to make the video shorter, cut words from the script instead. Never print, log or commit the GEMINI_API_KEY.
- PROOF THE RISKIEST SHOT FIRST: in director.md, mark the ONE shot you are least sure will work (the 3D shot, a new drawing
  trick, the busiest scene with the most text). Right after the first STORY_TEST_FRAMES=1 build, look at only that moment (the
  3D `--preview`, or `preview.py` at its time) and change how it is staged until it reads, before drawing the rest in detail.
- Compose the music (`python3 tools/music/compose.py <story dir>`), then run STORY_TEST_FRAMES=1 once more so audio.wav has it.
- WORKPRINT (the whole film, low-res, with sound, before the full render; about 1-2 minutes):
  `python3 tools/studio/workprint.py what-if/stories/<dir> --safe-zone > wp.log 2>&1; tail -6 wp.log`. It renders every scene at 6 fps,
  fails on any draw() error or picture/sound mismatch, warns on blank frames and lines where nothing moves, and writes ONE
  review sheet, `workprint_check.png` (it replaces the old stills contact sheet). View it once, as the director, at the places
  films break: the first frame (hook close-up, moving, answer not given away), both sides of every join (each cut reads, no
  half-drawn scene, no headline or caption clash), the two fastest-motion frames, small text (label tags), the last frame
  (it should match the first frame for the loop), and no caption, tag, stamp or face inside the red safe-zone shading. For each problem, name what a viewer would miss or misread there, change the part that causes it, run the
  workprint again and keep what already works. Fix every FAIL before the full render.
- Full build in the background (nohup) and poll. The builder prints a quick check at the end; the final check below is the
  one that counts.
- Level the audio: `ffmpeg -i in.mp4 -af "loudnorm=I=-13.5:TP=-2.5:LRA=11,alimiter=limit=0.6:level=false" -ar 48000 -c:v copy out.mp4`,
  aiming at -14 to -16 LUFS and a true peak at or below -1.5 dBTP. If film_check still fails the true peak, run loudnorm in
  two passes (first pass with print_format=json, second with the measured_* values and linear=true), same targets. Duration 30-42 s. Write the levelled file straight to
  `what-if/videos/YYYY-MM-DD-slug.mp4`.
- FINAL CHECK on the delivered file, by measurement and by eye:
  `python3 tools/studio/film_check.py what-if/videos/<file>.mp4 --story what-if/stories/<dir> --min 28 --max 42 --lufs -16 -14 --safe-zone`.
  It checks the file decodes in full, its length, picture and sound lengths, sync against the story clock, loudness and true
  peak, a black first frame, dead air, black or frozen stretches, and writes `film_check.png`: frames decoded from the
  delivered file at the same places as the workprint sheet. View it once and confirm what you fixed survived the render.
  On FAIL: fix the cause, re-render (or re-level) ONCE and check again. If it still fails, do NOT schedule; log it in
  posted.md with the failing line and say so in the report. A WARN is a place to look; you decide, and name any warning you
  left in the report. Put the "measured:" line (length, sync, loudness, true peak) in the report.
- If you can't get a good video, do NOT schedule; log it in posted.md and say why.

## 6. Push
- Folder: `what-if/stories/YYYY-MM-DD-slug/` (D's date) with story.json, scene.html, music.json, shots/*.json (or .py), and
  captions.txt (title, description, pinned-comment question, hashtags), director.md and credits.txt. Not vo/, vo_ext/, sfx/, frames, wav or the story's MP4
  (the .gitignore skips them).
- The final video goes to `what-if/videos/YYYY-MM-DD-slug.mp4`. In topics.md tick the topic "- [x] YYYY-MM-DD".
- Commit as user "thefactlab-media" <thescalelab.media@gmail.com> and push to main (`git -c push.negotiate=true push origin main`;
  if rejected, `git fetch --depth=5 origin main && git rebase origin/main` and push once more). Check that
  `https://raw.githubusercontent.com/thefactlab-media/factlab-media/main/what-if/videos/<file>.mp4` returns 200.

## 7. Schedule in Buffer
- `create_post` ONCE with channelId `6b183d535ead0a865d5c9f48`, schedulingType `automatic`, mode `customScheduled`, `dueAt` = D at
  18:30:00 with the correct Toronto UTC offset (-05:00 in winter, -04:00 in daylight time; from get_account's currentTime), the mp4 URL
  as the video asset, metadata.youtube = { type: "short", title, categoryId: "28", madeForKids: false, privacy: "public",
  isAiGenerated: true }. Do not use firstComment (paid plan only). If Buffer refuses, don't retry another way; report it.
- Title: the question itself, curious and fun, under 70 characters, e.g. "What If Octopuses Ruled the World?". No "#shorts".
- Description (plain, no emojis, no em dashes): 2-3 sentences that tease the answer and use the search words, one question for the
  comments, "Sources:" with 2-3 links, a "Credits:" line when any CC BY / CC BY-SA picture or sound was used, then 3-5 hashtags (#whatif #science plus 1-3 specific, e.g. #space #astronaut).

## 8. Log and report
- Add a row to `posted.md` (date, title, category tag, one-word subject, voice, 3D shot or none, scheduled) and push it.
- Report in a short message: the title, the day and time it's scheduled, the category, the voice, the 3D shot (if any), any tool that failed,
  and how many unchecked topics are left. Send the MP4 with SendUserFile, and a PushNotification with a one-line summary.
  End with: "It is scheduled, not public yet. You can watch it and edit or delete it in Buffer before 6:30 PM."

## Keep runs light (saves usage)
- Send long command output to a log file and read only the end (`... > build.log 2>&1; tail -5 build.log`). Never print whole
  render logs, pip installs or file listings.
- Poll background renders every 3-5 minutes with one short command.
- At most 4 image views per run: the riskiest shot (the 3D preview or one still), workprint_check.png, one re-look after a
  visual fix (only if needed), film_check.png of the final video.
- Read only the files you need (variety.md, posted.md, topics.md, the newest 2 story folders); do not re-read files.
