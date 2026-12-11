#!/usr/bin/env python3
"""Pack one finished what-if story into a zip that runs on Windows from  C:\\what if video kit\\

usage: python3 what-if/kit/make_kit.py what-if/stories/<dir> [out.zip]

The zip holds one top-level folder, "what if video kit", with: the build tools, this story (story.json, scene.html,
director.md, captions.txt, music.json, credits.txt, shots, sfx, img), the three fonts (the scene's font URLs are
rewritten to the local fonts/ folder), SETUP_ONCE.bat, BUILD_VIDEO.bat and README_STEPS.txt.
No API key is ever included.
"""
import re, shutil, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = "what if video kit"
FONTS = ["Poppins-Bold.ttf", "Anton-Regular.ttf", "DejaVuSansMono-Bold.ttf"]   # kept in what-if/kit/fonts (SIL OFL / Bitstream Vera licences)
TOOLS = ["tools/studio/story/build_story.py", "tools/studio/story/preview.py", "tools/studio/speech.py",
         "tools/studio/SpaceGrotesk.ttf", "tools/music/compose.py", "tools/gemini_tts.py", "tools/GEMINI_VOICE.md"]
SKIP_DIRS = {"vo", "vo_ext", "frames", "__pycache__"}
SKIP_EXT = {".mp4", ".wav", ".mp3"}
KEEP_WAV_DIRS = {"sfx"}          # sound effects the story needs stay in (small)


def bat_setup():
    return r"""@echo off
rem Run this ONCE. It installs the programs the video builder needs.
cd /d "%~dp0"
echo.
echo === 1/4 Checking Python ===
python --version || (echo Install Python 3.11 from python.org first, tick "Add python.exe to PATH", then run this again. & pause & exit /b 1)
echo.
echo === 2/4 Checking ffmpeg and git ===
ffmpeg -version >nul 2>&1 || (echo ffmpeg is missing. Install it: open a new Command Prompt and run   winget install Gyan.FFmpeg   then close and reopen this window and run this again. & pause & exit /b 1)
git --version >nul 2>&1 || (echo git is missing. Run   winget install Git.Git   then close and reopen this window and run this again. & pause & exit /b 1)
echo.
echo === 3/4 Installing Python packages (a few minutes) ===
python -m pip install --upgrade pip
python -m pip install kokoro-onnx soundfile playwright pillow numpy tinysoundfont requests
echo.
echo === 4/4 Installing the browser the builder draws with ===
python -m playwright install chromium
echo.
echo Setup finished. Next: put your Gemini key in (see README_STEPS.txt step 3), then run BUILD_VIDEO.bat
pause
"""


def bat_build(story):
    s = story
    return rf"""@echo off
rem Builds the whole video. Safe to run again: it just rebuilds.
cd /d "%~dp0"
set STORY=what-if\stories\{s}
set OUT=%~dp0output
if not exist "%OUT%" mkdir "%OUT%"
set PYTHONUTF8=1

echo.
echo === 1/6 Timing pass with the built-in voice ===
set STORY_TEST_FRAMES=1
python tools\studio\story\build_story.py "%STORY%" > build.log 2>&1 || (echo FAILED, see build.log & type build.log & pause & exit /b 1)

echo === 2/6 Gemini voice (one request) ===
if "%GEMINI_API_KEY%"=="" (
  echo No GEMINI_API_KEY set, so the built-in voice will be used.
) else (
  python tools\gemini_tts.py "%STORY%" > gemini.log 2>&1
  if errorlevel 2 (echo Gemini refused, using the built-in voice instead. & if exist "%STORY%\vo_ext" rmdir /s /q "%STORY%\vo_ext")
  python tools\studio\story\build_story.py "%STORY%" > build.log 2>&1
)

echo === 3/6 Music ===
python tools\music\compose.py "%STORY%" > music.log 2>&1 || echo Music step failed, see music.log (the video will still build)

echo === 4/6 Full video render (about 5 to 10 minutes) ===
set STORY_TEST_FRAMES=
python tools\studio\story\build_story.py "%STORY%" > build.log 2>&1 || (echo FAILED, see build.log & pause & exit /b 1)

echo === 5/6 Leveling the sound ===
for %%F in ("%STORY%\*.mp4") do set RAW=%%F
ffmpeg -y -v error -i "%RAW%" -af "loudnorm=I=-13.5:TP=-2:LRA=11,alimiter=limit=0.7:level=false" -ar 48000 -c:v copy "%OUT%\{s}.mp4"

echo === 6/6 Copying the captions ===
copy /y "%STORY%\captions.txt" "%OUT%\{s}-captions.txt" >nul

echo.
echo DONE. Your video: %OUT%\{s}.mp4
echo Your captions:   %OUT%\{s}-captions.txt
start "" "%OUT%"
pause
"""


def readme(story):
    return f"""WHAT IF VIDEO KIT - how to run it
==================================
Main folder (always): C:\\what if video kit
This video: {story}

STEP 1  Unzip
  Right-click the zip, Extract All, and extract it so the result is the folder
      C:\\what if video kit
  (if you get C:\\what if video kit\\what if video kit, move the inner contents up one level).

STEP 2  Install the tools (ONE time only, skip if you did it before)
  Double-click   SETUP_ONCE.bat   and wait until it says "Setup finished".
  It needs Python 3.11, ffmpeg and git. If it says one is missing, it tells you the one-line fix.

STEP 3  Put in your Gemini key (ONE time only, optional)
  Without a key the video still builds, with a plainer built-in voice.
  Open Command Prompt and run (use your own key, keep the quotes):
      setx GEMINI_API_KEY "paste-your-key-here"
  Then CLOSE that window. Never share the key or put it in a file.

STEP 4  Build the video
  Double-click   BUILD_VIDEO.bat   and wait (about 10 to 15 minutes).
  When it finishes, the folder  C:\\what if video kit\\output  opens with:
      {story}.mp4              the finished video
      {story}-captions.txt     title, description, pinned comment, hashtags

STEP 5  Post it
  Upload the .mp4 as a YouTube Short, then paste the TITLE and DESCRIPTION from the captions file.
  Put the PINNED COMMENT in as the first comment after it is live.

IF SOMETHING FAILS
  Open build.log in C:\\what if video kit and send me the last 10 lines.
  To change the script, edit  what-if\\stories\\{story}\\story.json  (the "say" lines), then run BUILD_VIDEO.bat again.
"""


def main():
    story_dir = (ROOT / sys.argv[1]).resolve() if not Path(sys.argv[1]).is_absolute() else Path(sys.argv[1])
    story = story_dir.name
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "what-if" / "kit" / f"{story}-kit.zip"
    stage = Path("/tmp/kit_stage") / KIT
    if stage.parent.exists(): shutil.rmtree(stage.parent)
    stage.mkdir(parents=True)
    for t in TOOLS:
        dst = stage / t; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / t, dst)
    dst_story = stage / "what-if" / "stories" / story
    for p in story_dir.rglob("*"):
        rel = p.relative_to(story_dir)
        if p.is_dir() or set(rel.parts) & SKIP_DIRS: continue
        if p.suffix.lower() in SKIP_EXT and rel.parts[0] not in KEEP_WAV_DIRS: continue
        if p.name in ("scene_built.html", "timings.json", "audio.wav", "gemini_voice.wav", "music.wav") or p.name.startswith("preview_"): continue
        d = dst_story / rel; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, d)
    fdir = dst_story / "fonts"; fdir.mkdir(exist_ok=True)
    for name in FONTS: shutil.copy2(ROOT / "what-if" / "kit" / "fonts" / name, fdir / name)
    sc = dst_story / "scene.html"; html = sc.read_text()
    for name in FONTS: html = re.sub(r"file:///[^')\"]*/" + re.escape(name), "fonts/" + name, html)
    left = re.findall(r"file:///[^')\"]*", html)
    sc.write_text(html)
    (stage / "SETUP_ONCE.bat").write_text(bat_setup().replace("\n", "\r\n"))
    (stage / "BUILD_VIDEO.bat").write_text(bat_build(story).replace("\n", "\r\n"))
    (stage / "README_STEPS.txt").write_text(readme(story).replace("\n", "\r\n"))
    cap = story_dir / "captions.txt"
    if cap.exists(): shutil.copy2(cap, stage / "CAPTIONS.txt")
    import json
    need = {x[0] for l in json.loads((story_dir / "story.json").read_text())["lines"] for x in l.get("sfx", []) if str(x[0]).endswith(".wav")}
    missing = sorted(n for n in need if not (story_dir / n).exists())
    if missing: print("WARNING: story.json uses sound files that are not in the story folder (make them first):", missing)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists(): out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob("*")):
            if p.is_file(): z.write(p, Path(KIT) / p.relative_to(stage))
    n = len(list(stage.rglob("*")))
    print(f"wrote {out} ({out.stat().st_size/1e6:.1f} MB, {n} entries); font urls left: {left or 'none'}")


if __name__ == "__main__":
    main()
