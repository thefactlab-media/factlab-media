#!/usr/bin/env python3
"""Workprint: the whole film, first frame to last, at low quality WITH its sound, before the full render.

Usage: python3 tools/studio/workprint.py <story dir> [--fps 6] [--scale 0.5] [--tail-ok 2]

Run it after a STORY_TEST_FRAMES=1 build pass (which writes scene_built.html, timings.json and audio.wav on the
final clock; run that pass again after compose.py so the music is in it too). It takes about 1-3 minutes, against
15-25 for the full render, and it catches before the full render:
  - draw(t) throwing a JavaScript error at some moment (the full render would crash or draw a broken scene there),
  - blank frames (a scene that drew nothing), a line whose picture never changes,
  - and, through film_check.py, picture and sound on the same clock, plus ONE review sheet of the places films break
    (first frame, both sides of every join, fastest motion, last frame) at <story>/workprint_check.png.
Writes <story>/workprint.mp4 (540x960 at 6 fps by default; keep it to compare with the final). The last line printed
is "WORKPRINT: PASS ..." or "WORKPRINT: FAIL: ..."; exit code 1 on FAIL. Do not commit workprint.* or film_check.*.
"""
import argparse, asyncio, json, shutil, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


async def render(d, fps, scale, total, fd):
    from playwright.async_api import async_playwright
    errors = []
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox", "--allow-file-access-from-files"]}
        for c in ("/usr/bin/google-chrome", "/usr/bin/chromium"):
            if Path(c).exists(): kw["executable_path"] = c; break
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=scale)
        pg.on("pageerror", lambda e: errors.append((None, str(e).splitlines()[0][:120])))
        await pg.goto((d / "scene_built.html").as_uri())
        try: await pg.evaluate("document.fonts.ready")
        except Exception: pass
        await pg.wait_for_timeout(800)
        n = int(total * fps)
        for i in range(n):
            t = i / fps
            try: await pg.evaluate(f"draw({t})")
            except Exception as e: errors.append((round(t, 2), str(e).splitlines()[0][:120]))
            await pg.screenshot(path=str(fd / f"f{i:05d}.jpg"), type="jpeg", quality=70)
        await b.close()
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story"); ap.add_argument("--fps", type=float, default=6); ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--tail-ok", type=float, default=2.0)
    a = ap.parse_args(); d = Path(a.story).resolve()
    need = [x for x in ("scene_built.html", "timings.json", "audio.wav") if not (d / x).exists()]
    if need:
        print(f"WORKPRINT: FAIL: missing {', '.join(need)}; run the builder once with STORY_TEST_FRAMES=1 first"); sys.exit(1)
    T = json.loads((d / "timings.json").read_text()); total = float(T["total"]); L = T["lines"]
    fd = d / "_workprint"; shutil.rmtree(fd, ignore_errors=True); fd.mkdir()
    errors = asyncio.run(render(d, a.fps, a.scale, total, fd))

    fails, warns = [], []
    frames = sorted(fd.glob("f*.jpg"))
    sig = []
    for f in frames:
        g = np.asarray(Image.open(f).convert("L").resize((54, 96)), np.float32); sig.append(g)
        if g.std() < 2.0 and (frames.index(f) / a.fps) < total - a.tail_ok: warns.append(f"blank frame at {frames.index(f) / a.fps:.1f}s")
    warns = warns[:1] + ([f"(+{len(warns) - 1} more blank frames)"] if len(warns) > 1 else [])
    if sig:
        S = np.stack(sig)
        for n, (s, e) in enumerate(L):  # a line whose picture never changes reads as a still, not a film
            idx = [i for i in range(len(S)) if s <= i / a.fps <= e]
            if len(idx) > 3 and np.abs(np.diff(S[idx], axis=0)).mean() < 0.15: warns.append(f"line {n} ({s:.1f}-{e:.1f}s): nothing moves")
    if errors:
        timed = [x for x in errors if x[0] is not None]
        fails.append(f"draw() threw {len(timed) or len(errors)} time(s), first at "
                     f"{timed[0][0] if timed else '?'}s: {(timed or errors)[0][1]}")

    out = d / "workprint.mp4"; w, h = int(1080 * a.scale) // 2 * 2, int(1920 * a.scale) // 2 * 2
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(a.fps), "-i", str(fd / "f%05d.jpg"), "-i", str(d / "audio.wav"),
                        "-vf", f"scale={w}:{h}", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "96k", "-shortest", str(out)], capture_output=True, text=True)
    shutil.rmtree(fd, ignore_errors=True)
    if r.returncode: print(f"WORKPRINT: FAIL: ffmpeg could not join the frames: {r.stderr.strip()[:200]}"); sys.exit(1)

    c = subprocess.run([sys.executable, str(HERE / "film_check.py"), str(out), "--story", str(d), "--no-loudness",
                        "--size", f"{w}x{h}", "--tail-ok", str(a.tail_ok), "--sheet", str(d / "workprint_check.png")],
                       capture_output=True, text=True)
    lines = [x for x in c.stdout.splitlines() if x.strip()]
    for x in lines[:-1]: print(x)
    for x in warns: print("WARN", x)
    for x in fails: print("FAIL", x)
    if c.returncode: fails.append(lines[-1].split("FAIL:", 1)[-1].split("|")[0].strip() if lines else "film_check failed")
    if fails:
        print(f"WORKPRINT: FAIL: {'; '.join(fails)} | look at {d / 'workprint_check.png'}"); sys.exit(1)
    print(f"WORKPRINT: PASS ({len(warns)} warning{'s' * (len(warns) != 1)}) | {out.name}, look at {d / 'workprint_check.png'} once")


if __name__ == "__main__":
    main()
