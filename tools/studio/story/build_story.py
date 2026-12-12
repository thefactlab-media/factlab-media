#!/usr/bin/env python3
"""Build a narrated story Short from story.json + a scene HTML file.

Usage: python3 build_story.py path/to/story_dir   (folder holding story.json and scene.html)

story.json:
{
  "file_name": "How a Unit Mix-up Destroyed a NASA Spacecraft",
  "voice": "am_michael", "speed": 1.12, "bpm": 92, "gap": 0.3,
  "lines": [ {"say": "spoken line", "cap": "On-screen caption, [highlight] words in brackets",
              "sfx": [["boom", 0.3], ["beep3", 1.6], ["riser", 2.0], ["glitch", 1.2], ["sfx/pop.wav", 0.5, 0.4]]} , ... ]
}
An sfx name ending in .wav is a file in the story folder (e.g. made with Earshot), with an optional gain (default 0.5).
Optional: STORY_DIR/music.wav (from tools/music/compose.py) replaces the built-in synth pad; "music_gain" in story.json
sets its level (default 0.45). STORY_AUDIO_ONLY=1 re-mixes the audio onto the existing MP4 without rendering frames.
scene.html must contain __DATA__ and define window.draw(t) that uses D.lines (start,end per line)
and D.caps ([start,end,text,highlight]).  See examples/mars_orbiter/scene.html.
"""
import asyncio, json, os, re, shutil, subprocess, sys, urllib.request
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from speech import say_like_a_person  # noqa: E402

CACHE = Path(os.environ.get("DATASHORTS_CACHE", Path.home() / ".cache" / "data-shorts"))
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
SR, FPS = 44100, 30


def ensure():
    try:
        import kokoro_onnx, playwright  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "kokoro-onnx", "soundfile", "playwright"], check=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, remote in (("kokoro.onnx", "kokoro-v1.0.int8.onnx"), ("voices.bin", "voices-v1.0.bin")):
        if not (CACHE / name).exists():
            urllib.request.urlretrieve(MODEL_URL + remote, CACHE / name)
    font = HERE.parent / "SpaceGrotesk.ttf"
    return font


def chunks(cap):
    toks = re.findall(r"\[[^\]]+\]|\S+", cap); out, cur = [], []
    for tk in toks:
        if tk.startswith("["):
            if cur: out.append((" ".join(cur), False)); cur = []
            out.append((tk[1:-1], True))
        else:
            cur.append(tk)
            if len(cur) == 2 or len(" ".join(cur)) > 12: out.append((" ".join(cur), False)); cur = []
    if cur: out.append((" ".join(cur), False))
    return out


def main():
    d = Path(sys.argv[1]).resolve(); S = json.loads((d / "story.json").read_text())
    font = ensure()
    from kokoro_onnx import Kokoro
    k = Kokoro(str(CACHE / "kokoro.onnx"), str(CACHE / "voices.bin"))
    vo_dir = d / "vo"; vo_dir.mkdir(exist_ok=True); durs = []
    for n, ln in enumerate(S["lines"]):
        ext = d / "vo_ext" / f"l{n}.wav"
        if ext.exists():
            a, sr = sf.read(ext)
        else:
            a, sr = k.create(say_like_a_person(ln["say"]), voice=S.get("voice", "am_michael"), speed=S.get("speed", 1.12), lang="en-us")
        m = int(len(a) * SR / sr); a = np.interp(np.linspace(0, len(a) - 1, m), np.arange(len(a)), a)
        idx = np.where(np.abs(a) > .01)[0]; a = a[max(0, idx[0] - 800): idx[-1] + 2000]
        sf.write(vo_dir / f"l{n}.wav", a, SR); durs.append(len(a) / SR)
    t, lines = S.get("start", .4), []
    for du in durs:
        lines.append([round(t, 3), round(t + du, 3)]); t += du + S.get("gap", .3)
    total = round(t + 1.6, 2)
    (d / "timings.json").write_text(json.dumps({"lines": lines, "total": total}))  # for tools/music/compose.py
    audio_only = os.environ.get("STORY_AUDIO_ONLY") == "1"  # re-mix audio onto the existing MP4 (no frame render)
    caps = []
    for (s, e), ln in zip(lines, S["lines"]):
        ch = chunks(ln.get("cap", ln["say"])); w = [len(x[0]) + 3 for x in ch]; tt = s
        for (txt, hl), wi in zip(ch, w):
            du = (e - s) * wi / sum(w); caps.append([round(tt, 3), round(tt + du, 3), txt.upper(), hl]); tt += du
    html = (d / "scene.html").read_text().replace("__DATA__", json.dumps({"lines": lines, "caps": caps}))
    html = html.replace("file:///home/claude/render/SpaceGrotesk.ttf", font.as_uri())
    (d / "scene_built.html").write_text(html)

    async def render():
        from playwright.async_api import async_playwright
        fd = d / "frames"; fd.mkdir(exist_ok=True)
        async with async_playwright() as p:
            kw = {"args": ["--no-sandbox", "--allow-file-access-from-files"]}
            for c in ("/usr/bin/google-chrome", "/usr/bin/chromium"):
                if Path(c).exists(): kw["executable_path"] = c; break
            b = await p.chromium.launch(**kw); pg = await b.new_page(viewport={"width": 1080, "height": 1920})
            await pg.goto((d / "scene_built.html").as_uri()); await pg.wait_for_timeout(500)
            nfr = int(os.environ.get('STORY_TEST_FRAMES', 0)) or int(total * FPS)
            for i in range(nfr):
                await pg.evaluate(f"draw({i / FPS})"); await pg.screenshot(path=str(fd / f"f{i:05d}.png"))
            await b.close()
    if not audio_only: asyncio.run(render())

    # ---- audio ----
    rng = np.random.default_rng(7); N = int(SR * total); mus, fx, vo = np.zeros(N), np.zeros(N), np.zeros(N)

    def add(dst, s, t0):
        i = int(t0 * SR)
        if 0 <= i < N: j = min(N, i + len(s)); dst[i:j] += s[:j - i]

    def env(n, a=.01, r=.3):
        e = np.ones(n); ai, ri = max(1, int(a * SR)), max(1, int(r * SR)); e[:ai] = np.linspace(0, 1, ai); e[-ri:] = np.linspace(1, 0, ri); return e
    note = lambda m: 440 * 2 ** ((m - 69) / 12)

    def pad(ms, du, a):
        tt = np.linspace(0, du, int(SR * du), False)
        return sum(np.sin(2 * np.pi * note(m) * tt) + .25 * np.sin(3 * np.pi * note(m) * tt) for m in ms) * a * env(len(tt), 1, 1)
    beat = 60 / S.get("bpm", 92); prog = [tuple(x) for x in S.get("prog", [(45, 52, 57, 60), (41, 48, 53, 57), (43, 50, 55, 58), (40, 47, 52, 55)])]
    t0, i = 0, 0
    if (d / "music.wav").exists():  # the story's own score from tools/music/compose.py replaces the synth pad + kick
        m, msr = sf.read(d / "music.wav")
        if m.ndim > 1: m = m.mean(1)
        if msr != SR: m = np.interp(np.linspace(0, len(m) - 1, int(len(m) * SR / msr)), np.arange(len(m)), m)
        k = min(N, len(m)); mus[:k] = m[:k] * S.get("music_gain", 0.45); t0 = total  # skip the old pad loop
    while t0 < total:
        add(mus, pad(prog[i % 4], beat * 4 + 1, .045), t0)
        for b in range(4):
            tt = np.linspace(0, .3, int(.3 * SR), False)
            add(mus, np.sin(2 * np.pi * (45 + 70 * np.exp(-25 * tt)) * tt) * np.exp(-9 * tt) * .55, t0 + b * beat)
            if t0 > total * .45:
                h = int(.04 * SR); add(mus, rng.normal(0, 1, h) * np.exp(-70 * np.linspace(0, .04, h)) * .07, t0 + b * beat + beat / 2)
        t0 += beat * 4; i += 1
    whoosh = lambda du=.5, a=.25: np.convolve(rng.normal(0, 1, int(du * SR)), np.ones(25) / 25, "same") * np.hanning(int(du * SR)) * a

    def boom(a=.7, du=1.6):
        n = int(du * SR); tt = np.linspace(0, du, n, False)
        return (np.sin(2 * np.pi * (38 + 40 * np.exp(-6 * tt)) * tt) * .8 + np.convolve(rng.normal(0, 1, n), np.ones(60) / 60, "same") * .6) * np.exp(-2.5 * tt) * a

    def beep(f=880, du=.12, a=.08):
        tt = np.linspace(0, du, int(du * SR), False); return np.sign(np.sin(2 * np.pi * f * tt)) * a * env(len(tt), .005, .02)
    SFX = {"boom": lambda: boom(), "beep": lambda: beep(), "whoosh": lambda: whoosh(.6, .3),
           "riser": lambda: np.sin(2 * np.pi * np.cumsum(np.linspace(150, 600, int(2.5 * SR))) / SR) * .08 * env(int(2.5 * SR), .1, .3)}
    for n, ((s, e), ln) in enumerate(zip(lines, S["lines"])):
        if n: add(fx, whoosh(), s - .3)
        for name, off, *gain in ln.get("sfx", []):
            if name.endswith(".wav"):  # a story-specific effect file in the story folder (e.g. made with Earshot): [path, offset, gain]
                w, wsr = sf.read(d / name)
                if w.ndim > 1: w = w.mean(1)
                if wsr != SR: w = np.interp(np.linspace(0, len(w) - 1, int(len(w) * SR / wsr)), np.arange(len(w)), w)
                add(fx, w * (gain[0] if gain else 0.5), s + off)
            elif name == "beep3":
                for q in range(3): add(fx, beep(), s + off + q * .33)
            elif name == "glitch":
                for q in range(4): add(fx, whoosh(.15, .4), s + off + q * .12)
            elif name in SFX: add(fx, SFX[name](), s + off)
        add(vo, sf.read(vo_dir / f"l{n}.wav")[0], s)
    duck = np.clip(np.convolve(np.abs(vo) > .02, np.ones(int(.25 * SR)) / (.25 * SR), "same") * 3, 0, 1)
    mix = mus * (.65 - .35 * duck) + fx + vo * 1.15; f = int(1.5 * SR); mix[-f:] *= np.linspace(1, 0, f)
    sf.write(d / "audio.wav", mix / np.max(np.abs(mix)) * .92, SR)
    out = d / f"{S.get('file_name', 'story')}.mp4"
    if audio_only:
        tmp = d / "_remux.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-i", str(d / "audio.wav"), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(tmp)], check=True)
        tmp.replace(out)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(d / "frames" / "f%05d.png"), "-i", str(d / "audio.wav"),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], check=True)
        shutil.rmtree(d / "frames")
    film_check_hint(d, out, audio_only)
    print(f"done: {out} ({total:.1f}s)")


def film_check_hint(d, out, audio_only):
    """Draft-and-check loop (tools/studio/workprint.py, tools/studio/film_check.py). Never stops the build."""
    try:
        studio = HERE.parent
        if os.environ.get("STORY_TEST_FRAMES"):
            print(f"next: python3 {studio / 'workprint.py'} {d}   (low-res draft with sound, 1-2 min: catches draw errors, "
                  "blank or frozen scenes and bad joins before the full render)")
        elif not audio_only and not os.environ.get("STORY_NO_CHECK"):
            r = subprocess.run([sys.executable, str(studio / "film_check.py"), str(out), "--story", str(d), "--no-loudness"],
                               capture_output=True, text=True, timeout=300)
            for ln in [x for x in r.stdout.splitlines() if x.startswith(("WARN", "FAIL", "FILM CHECK"))][-6:]: print(ln)
            print(f"after levelling the audio, check the final file: python3 {studio / 'film_check.py'} <final.mp4> --story {d} "
                  "--max <seconds> (on FAIL fix and re-render once; never schedule a file that fails)")
    except Exception as e:  # the check must never break a build
        print(f"film check skipped: {e}")


if __name__ == "__main__":
    main()
