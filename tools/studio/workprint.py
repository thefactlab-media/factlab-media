#!/usr/bin/env python3
"""Workprint: the whole film, first frame to last, at low quality WITH its sound, before the full render.

Usage: python3 tools/studio/workprint.py <story dir> [--fps 6] [--scale 0.5] [--tail-ok 2]

Run it after a STORY_TEST_FRAMES=1 build pass (which writes scene_built.html, timings.json and audio.wav on the
final clock; run that pass again after compose.py so the music is in it too). It takes about 1-3 minutes, against
15-25 for the full render, and it catches before the full render:
  - draw(t) throwing a JavaScript error at some moment (the full render would crash or draw a broken scene there),
  - blank frames (a scene that drew nothing), a line whose picture never changes,
  - text drawn on top of other text (a message over a list, a counter over a name): FAIL when it lasts a third of a
    second or more,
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

# Records the box of every word drawn on the canvas, so two pieces of text drawn on top of each other (a message over a
# list, a counter over a caption) are caught here instead of in the posted film. Same-string draws (outline + fill,
# glow passes) are ignored, and so is text drawn faint (alpha under 0.3).
TEXT_JS = r"""
(() => {
  const P = CanvasRenderingContext2D.prototype, tx = [];
  window.__tx = tx;
  const alphaOf = (c, st) => { let a = c.globalAlpha; const v = c[st];
    if (typeof v === 'string') { const m = v.match(/rgba?\(([^)]+)\)/); if (m) { const q = m[1].split(',');
      if (q.length === 4) a *= parseFloat(q[3]); } else if (/^#[0-9a-f]{8}$/i.test(v)) a *= parseInt(v.slice(7), 16) / 255; }
    return a; };
  const rec = (c, s, x, y, st) => { try {
      s = String(s); if (!s.trim()) return; const a = alphaOf(c, st); if (a < 0.3) return;
      const m = c.measureText(s), T = c.getTransform();
      const l = x - (m.actualBoundingBoxLeft || 0), r = x + (m.actualBoundingBoxRight || m.width);
      const u = y - (m.actualBoundingBoxAscent || 0), d = y + (m.actualBoundingBoxDescent || 0);
      const xs = [], ys = [];
      for (const [px, py] of [[l, u], [r, u], [l, d], [r, d]]) { xs.push(T.a * px + T.c * py + T.e); ys.push(T.b * px + T.d * py + T.f); }
      const b = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
      if (b[2] < 0 || b[3] < 0 || b[0] > c.canvas.width || b[1] > c.canvas.height) return;
      tx.push({ s: s.trim().slice(0, 40), b });
    } catch (e) {} };
  const f = P.fillText, k = P.strokeText;
  P.fillText = function (s, x, y, ...r) { rec(this, s, x, y, 'fillStyle'); return f.call(this, s, x, y, ...r); };
  P.strokeText = function (s, x, y, ...r) { rec(this, s, x, y, 'strokeStyle'); return k.call(this, s, x, y, ...r); };
  window.__overlaps = () => { const out = [];
    for (let i = 0; i < tx.length; i++) for (let j = i + 1; j < tx.length; j++) {
      const A = tx[i], B = tx[j]; if (A.s === B.s) continue;
      const w = Math.min(A.b[2], B.b[2]) - Math.max(A.b[0], B.b[0]), h = Math.min(A.b[3], B.b[3]) - Math.max(A.b[1], B.b[1]);
      if (w <= 0 || h <= 0) continue;
      const hA = A.b[3] - A.b[1], hB = B.b[3] - B.b[1], wA = A.b[2] - A.b[0], wB = B.b[2] - B.b[0];
      if (h < 0.3 * Math.min(hA, hB) || w < 0.15 * Math.min(wA, wB)) continue;
      out.push([A.s, B.s]); }
    tx.length = 0; return out.slice(0, 3); };
})();
"""


async def render(d, fps, scale, total, fd):
    from playwright.async_api import async_playwright
    errors, overlaps = [], []
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox", "--allow-file-access-from-files"]}
        for c in ("/usr/bin/google-chrome", "/usr/bin/chromium"):
            if Path(c).exists(): kw["executable_path"] = c; break
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=scale)
        await pg.add_init_script(TEXT_JS)
        pg.on("pageerror", lambda e: errors.append((None, str(e).splitlines()[0][:120])))
        await pg.goto((d / "scene_built.html").as_uri())
        try: await pg.evaluate("document.fonts.ready")
        except Exception: pass
        await pg.wait_for_timeout(800)
        n = int(total * fps)
        for i in range(n):
            t = i / fps
            try:
                await pg.evaluate("window.__tx && (window.__tx.length = 0)")
                await pg.evaluate(f"draw({t})")
                ov = await pg.evaluate("window.__overlaps ? window.__overlaps() : []")
                if ov: overlaps.append((round(t, 2), ov))
            except Exception as e: errors.append((round(t, 2), str(e).splitlines()[0][:120]))
            await pg.screenshot(path=str(fd / f"f{i:05d}.jpg"), type="jpeg", quality=70)
        await b.close()
    return errors, overlaps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story"); ap.add_argument("--fps", type=float, default=6); ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--tail-ok", type=float, default=2.0)
    ap.add_argument("--safe-zone", action="store_true", help="shade the YouTube Shorts button/title zones on the check sheet")
    a = ap.parse_args(); d = Path(a.story).resolve()
    need = [x for x in ("scene_built.html", "timings.json", "audio.wav") if not (d / x).exists()]
    if need:
        print(f"WORKPRINT: FAIL: missing {', '.join(need)}; run the builder once with STORY_TEST_FRAMES=1 first"); sys.exit(1)
    T = json.loads((d / "timings.json").read_text()); total = float(T["total"]); L = T["lines"]
    fd = d / "_workprint"; shutil.rmtree(fd, ignore_errors=True); fd.mkdir()
    errors, overlaps = asyncio.run(render(d, a.fps, a.scale, total, fd))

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
    # text drawn over other text: a run of 2+ frames (about a third of a second at 6 fps) is a FAIL, one frame a WARN
    runs, step = [], 1.5 / a.fps
    for t, ov in overlaps:
        if t >= total - a.tail_ok: continue
        if runs and t - runs[-1][1] <= step: runs[-1][1] = t; runs[-1][3] += 1
        else: runs.append([t, t, ov[0], 1])
    for t0, t1, (s1, s2), cnt in runs[:4]:
        msg = f"text overlap at {t0:.1f}-{t1 + 1 / a.fps:.1f}s: '{s1}' drawn over '{s2}' (move, shrink or fade one of them)"
        (fails if cnt >= 2 else warns).append(msg)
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
                        "--size", f"{w}x{h}", "--tail-ok", str(a.tail_ok), "--sheet", str(d / "workprint_check.png")] + (["--safe-zone"] if a.safe_zone else []),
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
