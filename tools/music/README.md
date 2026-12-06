# tools/music - a new score for every story

`compose.py` writes `music.wav` for one story folder: real instrument samples (GeneralUser GS SoundFont,
free for commercial use), timed to the voice lines.

- **tense** (failure stories, default): strings, cello ostinato, piano motif, timpani, horns, orchestra hit on the failure line.
- **curious** (everyday secrets): pizzicato, marimba, celesta, light drums.
- **wonder** (inventions): strings, harp, celesta.

Key, tempo, chords, ostinato and motif change with `seed`, so no two videos sound the same.

## Use
```
STORY_TEST_FRAMES=1 python3 tools/studio/story/build_story.py STORY_DIR   # voice + timings.json
python3 tools/music/compose.py STORY_DIR                                   # music.wav
python3 tools/studio/story/build_story.py STORY_DIR                        # full build, mixes music.wav under the voice
STORY_AUDIO_ONLY=1 python3 tools/studio/story/build_story.py STORY_DIR     # re-mix audio only (new voice or new score)
```
story.json: `"music": {"mood": "tense", "hit_line": 8, "calm_from": 10, "seed": 1907}` and optional `"music_gain": 0.45`.
