---
name: what-if
description: Make a "Wait, What If?" funny-but-true Short as a ready-to-run Windows kit. Use whenever the user says "what if skill", "what if video", "what if kit" or asks for a what-if topic. First suggest topics, wait for the pick, then deliver captions, a zip and run steps. The kit always lives in C:\what if video kit.
---

# What If skill (topic picker, captions, zip kit, run steps)

The channel is "Wait, What If?": a silly, often gross, question with a real answer. 40-50 s vertical Shorts (1080x1920),
bright flat cartoon look, at least 3 checked science facts, jokes from the situation and never from made-up facts.
The full channel rules live in `what-if/DAILY_ROUTINE.md` (script structure, director mode, visuals, sound, voice); this skill
wraps them into an interactive flow that ends in a zip the owner runs on their own PC.

**Main folder, always:** `C:\what if video kit`. Every path, every step and every .bat in the kit assumes it.

## Flow (never skip a stop)

### 1. Suggest topics (then STOP and wait)
- Read `what-if/topics.md` (Queue and Done) and `what-if/posted.md` so nothing repeats and categories are mixed.
- Reply with 8 numbered ideas, mixed tags ([gross], [body], [animals], [space], [earth], [food], [daily], [vanish]), about half silly or
  gross. Each idea is ONE line: the question, the hook tease, and the real science it rests on. No emojis, no em dashes.
- End with: "Pick a number (or give me your own idea) and I will build the kit." Do not research, write or build anything yet.

### 2. After the pick: build the story
Follow `what-if/DAILY_ROUTINE.md` sections 2 to 5, with these changes for the kit:
- Research 3-5 searches, at least 3 confirmed facts, note 2-3 sources. Never show an unconfirmed number.
- Script 40-50 s, 10-12 lines, hook, setup, escalation (one fact per line), "But wait" re-hook at about 60%, payoff, punchline,
  silent "+ FOLLOW FOR MORE" badge. Never ask for likes or follows out loud.
- Write `director.md` first, then `scene.html`, `story.json` (voice, "gemini_voice" and "gemini_style" per `tools/GEMINI_VOICE.md`, `music` block).
- 2D only unless the owner asks for a 3D shot (Blender is not part of the Windows kit). Props from `what-if/tools/free_assets.py`,
  sound effects as .wav files inside the story's `sfx/` folder (the kit packs them). No stock footage ever.
- Work in `what-if/stories/YYYY-MM-DD-slug/`. Keep the owner anonymous (no name, job or workplace anywhere).
- Check it: `STORY_TEST_FRAMES=1 python3 tools/studio/story/build_story.py <dir>` then `preview.py` stills, ONE contact sheet, fix overlaps.
  The first full video is built on the owner's PC by the kit, not here.

### 3. Write `captions.txt` in the story folder
Exact format (same as `what-if/stories/sample-fart-in-space/captions.txt`):
```
TITLE: <the question, curious and fun, under 70 characters, no #shorts>
DESCRIPTION:
<2-3 plain sentences that tease the answer and use the search words>

<one question for the comments>

Sources:
<2-3 links>
Credits: <only when a CC BY / CC BY-SA picture or sound was used>

#whatif #science <1-3 specific hashtags>
PINNED COMMENT: <one question that makes people reply>
```
Plain conversational English. No emojis, no em dashes, no "Buckle up" or "Did you know" openers, no posting-schedule promises.

### 4. Make the zip
```
python3 what-if/kit/make_kit.py what-if/stories/<dir> what-if/kit/<dir>-kit.zip
```
It packs the build tools, the story, the fonts (scene font URLs are rewritten to local files), `SETUP_ONCE.bat`, `BUILD_VIDEO.bat`,
`README_STEPS.txt` and `CAPTIONS.txt` under one top-level folder named `what if video kit`. It prints a WARNING if the story uses
a sound file that is missing: fix that before sending. No API key is ever packed. Commit the story folder (not the zip's
heavy build files) and the zip, push to the working branch, and send the zip to the owner with SendUserFile.

### 5. Deliver (one message)
1. The title, description, pinned comment and hashtags pasted in full (copy of `captions.txt`).
2. The zip file.
3. The run steps, short, exactly these (the same text is in `README_STEPS.txt` inside the zip):
   1. Unzip so the folder is `C:\what if video kit`.
   2. First time only: double-click `SETUP_ONCE.bat` (needs Python 3.11, ffmpeg, git; it says the one-line fix if one is missing).
   3. First time only, optional: `setx GEMINI_API_KEY "your-key"` in Command Prompt, then close it. No key means the built-in voice.
   4. Double-click `BUILD_VIDEO.bat`, wait 10 to 15 minutes. The `output` folder opens with the finished .mp4 and the captions.
   5. Upload the .mp4 as a YouTube Short and paste the title and description; add the pinned comment once it is live.
4. If something fails: send the last 10 lines of `build.log`.

## Rules
- Fun and true: every fact checked; nothing about real tragedies, no real people mocked, add "don't try this" where it applies.
- Never print, log or commit the GEMINI_API_KEY. Never post or schedule anything from this skill; it only produces the kit.
- Keep runs light: long output to a log file, at most 3 image views.
