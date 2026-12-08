# Wait, What If?: routine

Goal: every day, make ONE new funny-but-true "what if" Short (35-45 s, vertical 1080x1920), push it to this repo,
and schedule it in Buffer for the next free day at 6:30 PM America/Toronto. Never publish
immediately (no shareNow, no publishPostNow); always schedule, so the owner can watch, edit or delete it in Buffer
first. The Buffer channel is "Wait, What If?", channel id `6b183d535ead0a865d5c9f48` (organization `6b149bb01b96fdd2e6db47ae`); never post, draft or change anything on any
other Buffer channel. Everything lives in this folder: `what-if/`. Keep the channel anonymous: never mention the
owner's name, job or workplace.

The format: a silly question with a real answer. The hook makes people need the answer; the facts are true and
checked; the jokes come from the situation, the drawings and the sound effects, never from made-up facts.

## 0. Setup
- Work in a clone of this repo (shallow is fine). `pip install --break-system-packages kokoro-onnx soundfile playwright pillow numpy`.
  ffmpeg must exist. The builder downloads its voice model on first run.
- Read `posted.md` and the newest 2 folders in `stories/` (story.json + scene.html): reuse their drawing helpers, NOT their
  topic, setting or jokes.

## 1. Pick the day and the topic
- One video a day. Call Buffer `get_account` for the current time, then `list_posts` for the channel (status scheduled or sent).
  Find the earliest day D, starting tomorrow (America/Toronto), with no post at 18:30 Toronto time. If the next 3 days already have
  posts, stop and say so. The Buffer organization allows only 10 scheduled posts in total across all channels: never schedule
  more than one post ahead for this channel.
- Open `topics.md` and take the FIRST line starting with "- [ ]" (any section; prefer a different section from the previous video).
  If research shows its answer is false or can't be confirmed, tick it "- [x] YYYY-MM-DD skipped (unconfirmed)" and take the next.
  If fewer than 8 unchecked topics are left, add 10 new ones in the same style at the end of the right sections (funny question,
  hook, real payoff), and say so in the report.

## 2. Research (short, but every fact checked)
- 2-4 focused searches. Use reliable sources (NASA, ESA, universities, museums, science journals, reputable science news,
  Guinness World Records for records). Note the 2-3 sources for the description. Drop anything you can't confirm.
- Never show a made-up number on screen. If you don't have a confirmed number, say it without one ("way too small to notice").
- Keep it light: no real tragedies, no real people mocked, no dangerous dares (add "don't try this" where a viewer might).

## 3. Script: 35-45 seconds, 9-11 lines
- Each line is 1-2 short sentences, said like a funny friend, not a teacher.
- Structure:
  a) HOOK (line 0): the question plus a tease that stops before the answer ("It's worse than you think.", "One man actually did it.").
  b) SETUP (1-2 lines): how it works normally, on Earth or in real life.
  c) ESCALATION (3-4 lines): what actually happens, one real fact per line, each a bit more surprising or gross.
  d) RE-HOOK at about 60%: "But wait..." with the twist that makes them stay.
  e) PAYOFF (1-2 lines): the answer, then the funniest true detail.
  f) PUNCHLINE (last line): a short joke callback to the hook. Then the silent "+ FOLLOW FOR MORE" badge (drawn, never said).
- Never ask for likes or follows out loud.

## 4. Visuals: cartoon, 2D first, 3D only where it helps
- Write a NEW scene.html for this topic (see `stories/sample-fart-in-space/scene.html` for the structure and helpers:
  module, astro, cloud, tag, arrow, headline, caption, chrome). Draw new characters and settings for THIS topic (a kitchen,
  a beach, the Moon, inside a stomach...), with the same channel look: bright flat colours, thick dark #1d1a2e outlines,
  big two-line headline at the top (white line + yellow #ffd23f line, Anton), the caption chunk near y=1500 (Poppins Bold,
  key words yellow), the yellow progress bar and the "WAIT, WHAT IF?" pill at the top. Every line gets its own scene and a
  small label tag. Something on screen moves in every frame (bobbing, wobbling, spinning, popping in).
- At most ONE 3D shot per video, and only where 3D shows the moment better than a drawing (something exploding, collapsing,
  flying, falling, a character walking in). Use the templates in `tools/blender_shots/` (read its README.md): `"look": "cartoon"`,
  Kenney models (`kenney:mini-characters/...` for characters, space-kit, food-kit, nature-kit, city-kit, car-kit...), often
  `"transparent": true` so the 2D drawing goes around it (stars, a "BOOM!", labels). Run `--preview` once, view that ONE
  preview.png, then render in the background. If no template fits, draw it in 2D instead (never force a shot that doesn't fit).
  No stock footage on this channel.
- Sound effects: `python3 what-if/tools/cartoon_sfx.py <story dir>` writes fart, fart_small, fart_long, pop, boing, slide_down,
  slide_up, ding, squeak, whoosh, tada, drumroll into sfx/ (free, made from scratch). Use 1-2 per line at most, on the joke, at
  gain 0.3-0.55; the builder's "boom" and "riser" also work. Never let an effect cover a word.
- Music: add {"mood": "curious", "hit_line": <the payoff line>, "calm_from": <the punchline line>, "seed": <new number>} as story.json
  "music" (use "wonder" for big space or Earth topics), and "music_gain" 0.3-0.4 so the voice stays on top.

## 5. Voice (Gemini) and build
```
python3 tools/studio/story/build_story.py what-if/stories/<dir>       # with STORY_TEST_FRAMES=1 first
python3 tools/studio/story/preview.py what-if/stories/<dir> <times>   # stills to check
```
- story.json: "voice": "am_puck", "speed": 1.1, "gap": 0.28, "start": 0.15 (Kokoro is the timing reference and the fallback).
- Run `python3 tools/gemini_tts.py --voices` and pick from the "what if (funny)" list the voice that suits THIS topic; vary it
  between videos. Put it in story.json as "gemini_voice", plus "gemini_style": one sentence on how to read it (playful, quick,
  comic timing, a tiny pause before each punchline, never shouting). ORDER: STORY_TEST_FRAMES=1 build, then
  `python3 tools/gemini_tts.py <story dir>` (ONE request), read its split printout (each line's time should fit its text; if it
  prints a WARNING about trimming line 1, check that line's length makes sense), then STORY_TEST_FRAMES=1 again. The free tier
  allows about 10 requests a day per model, shared with Forgelore and After Lights Out: never use --per-line, never loop. Exit
  code 2 = keep Kokoro (delete vo_ext/) and say so. Never print, log or commit the GEMINI_API_KEY.
- Check: render about 8 preview stills (hook, each scene type, the 3D shot, the last line), tile them into ONE contact sheet and
  view it. Fix cut-off or overlapping text, captions hidden by drawings, and anything that gives the answer away in the hook.
- Compose the music (`python3 tools/music/compose.py <story dir>`), then the full build in the background (nohup) and poll.
- Level the audio: `ffmpeg -i in.mp4 -af "loudnorm=I=-13.5:TP=-2:LRA=11,alimiter=limit=0.7:level=false" -ar 48000 -c:v copy out.mp4`,
  aiming at -14 to -16 LUFS and a true peak at or below -1.5 dBTP (`-af ebur128=peak=true`). Duration under 50 s.
- If you can't get a good video, do NOT schedule; log it in posted.md and say why.

## 6. Push
- Folder: `what-if/stories/YYYY-MM-DD-slug/` (D's date) with story.json, scene.html, music.json, shots/*.json (or .py), and
  captions.txt (title, description, pinned-comment question, hashtags). Not vo/, vo_ext/, sfx/, frames, wav or the story's MP4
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
- Title: the question itself, curious and fun, under 70 characters, e.g. "What If You Farted on the Space Station?". No "#shorts".
- Description (plain, no emojis, no em dashes): 2-3 sentences that tease the answer and use the search words, one question for the
  comments, "Sources:" with 2-3 links, then 3-5 hashtags (#whatif #science plus 1-3 specific, e.g. #space #astronaut).

## 8. Log and report
- Add a row to `posted.md` (date, title, topic section, voice, 3D shot or none, scheduled) and push it.
- Report in a short message: the title, the day and time it's scheduled, the voice, the 3D shot (if any), any tool that failed,
  and how many unchecked topics are left. Send the MP4 with SendUserFile, and a PushNotification with a one-line summary.
  End with: "It is scheduled, not public yet. You can watch it and edit or delete it in Buffer before 6:30 PM."

## Keep runs light (saves usage)
- Send long command output to a log file and read only the end (`... > build.log 2>&1; tail -5 build.log`). Never print whole
  render logs, pip installs or file listings.
- Poll background renders every 3-5 minutes with one short command.
- At most 3 image views per run: the 3D preview (if any), ONE contact sheet of stills, ONE check of the final video.
- Read only the files you need (posted.md, topics.md, the newest 2 story folders); do not re-read files.
