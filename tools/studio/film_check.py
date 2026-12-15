#!/usr/bin/env python3
"""Check a rendered Short before it is scheduled: by measurement, and by eye on ONE contact sheet.

Usage:
  python3 tools/studio/film_check.py <video.mp4> [--story DIR] [--min 40] [--max 55]
         [--lufs -16 -13] [--tail-ok 2] [--no-loudness] [--sheet out.png]

Measurement (FAIL stops scheduling, WARN is a place to look):
  FAIL  the file does not decode in full, has no picture or no sound, is not 1080x1920, is outside --min/--max seconds,
        picture and sound lengths differ by more than 0.15 s, or the sound is shifted against the story clock
        (cross-correlated with STORY/audio.wav, the mix the frames were timed to) by more than 0.08 s,
        true peak above -1.0 dBTP, or loudness more than 1 LU outside --lufs.
  WARN  loudness just outside --lufs, frame 0 black (the hook must show at t=0), sound starts late (dead air),
        black stretches before the last --tail-ok seconds, nothing on screen moving for 3 s or more.
By eye: <sheet> tiles frames DECODED FROM THIS FILE at the places films break: the first frame, both sides of every
join (line changes from STORY/timings.json, or detected cuts), the two fastest-motion moments and the last frame.
Look at it once: text cut off or overlapping, captions hidden, a scene that did not draw, a join that jumps, the hook
giving the answer away.

The last line printed is always "FILM CHECK: PASS ..." or "FILM CHECK: FAIL: <reasons>". Exit code 1 on FAIL.
STORY/film_check.json keeps the numbers. Needs ffmpeg/ffprobe, numpy, pillow.
The draft-and-check process follows the ideas of the make-the-film skill (github.com/JamesDimachkie/make-the-film,
Apache-2.0); no code or text was copied from it.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(f):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "stream=index,codec_type,width,height,r_frame_rate,duration,start_time:format=duration", "-of", "json", str(f)])
    return json.loads(r.stdout or "{}")


def pcm(f, sr, start=0.0, dur=None, extra=()):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(f)]
    if dur: cmd += ["-t", str(dur)]
    cmd += ["-vn", "-ac", "1", "-ar", str(sr), *extra, "-f", "f32le", "-"]
    out = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(out, np.float32)


def envelope(a, sr, hop=0.01):
    n = int(sr * hop); k = len(a) // n
    return np.sqrt((a[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12) if k else np.zeros(0)


def sync_offset(video, ref_wav, sr=8000, span=20.0):
    """Lag (s) of the delivered sound against the story mix; positive = delivered sound is late."""
    a = envelope(pcm(video, sr, dur=span), sr); b = envelope(pcm(ref_wav, sr, dur=span), sr)
    n = min(len(a), len(b))
    if n < 200: return None
    a, b = np.log(a[:n]), np.log(b[:n]); a -= a.mean(); b -= b.mean()
    max_lag = 100  # +-1 s in 10 ms steps
    best, lag = -1e9, 0
    for L in range(-max_lag, max_lag + 1):
        x, y = (a[L:], b[:n - L]) if L >= 0 else (a[:n + L], b[-L:])
        c = float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9))
        if c > best: best, lag = c, L
    return lag * 0.01, best


def loudness(f):
    r = run(["ffmpeg", "-nostats", "-i", str(f), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    txt = r.stderr[r.stderr.rfind("Summary:"):]
    g = lambda pat: float(re.search(pat, txt).group(1)) if re.search(pat, txt) else None
    return g(r"I:\s+(-?[\d.]+) LUFS"), g(r"Peak:\s+(-?[\d.]+|-inf) dBFS"), g(r"LRA:\s+(-?[\d.]+) LU")


def intervals(f, vf, key_start, key_end):
    r = run(["ffmpeg", "-nostats", "-i", str(f), "-an", "-vf", vf, "-f", "null", "-"])
    s = [float(x) for x in re.findall(key_start + r"[:=]\s*(-?[\d.]+)", r.stderr)]
    e = [float(x) for x in re.findall(key_end + r"[:=]\s*(-?[\d.]+)", r.stderr)]
    return list(zip(s, e + [None] * (len(s) - len(e))))


def gray_frames(f, fps, w=108, h=192):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-an", "-vf", f"fps={fps},scale={w}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(out, np.uint8).reshape(-1, h, w).astype(np.float32)


def detected_cuts(f, thr=0.2, cap=14):
    r = run(["ffmpeg", "-nostats", "-i", str(f), "-an", "-vf", f"select='gt(scene,{thr})',showinfo", "-f", "null", "-"])
    cuts = []
    for c in (float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)):
        if not cuts or c - cuts[-1] > 0.5: cuts.append(c)
    return cuts[:cap]


def grab(f, t, w, h):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(f), "-frames:v", "1", "-an",
                          "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if len(out) < w * h * 3: return Image.new("RGB", (w, h), (255, 0, 255))
    return Image.frombytes("RGB", (w, h), out[:w * h * 3])


# YouTube Shorts covers these parts of a 1080x1920 frame with its own buttons and title: the bottom strip (title,
# channel name, subscribe) and the right column (like, comment, share). Boxes are (x0, y0, x1, y1) in 1080x1920.
SHORTS_UI = [(0, 1480, 1080, 1920), (940, 900, 1080, 1700)]


def shade(tile, boxes, w, h):
    """Draws the given 1080x1920 boxes on a w x h tile as translucent red, so text under the platform's buttons shows."""
    over = Image.new("RGBA", tile.size, (0, 0, 0, 0)); d = ImageDraw.Draw(over); sx, sy = w / 1080, h / 1920
    for x0, y0, x1, y1 in boxes: d.rectangle([x0 * sx, y0 * sy, x1 * sx - 1, y1 * sy - 1], fill=(255, 0, 0, 70))
    return Image.alpha_composite(tile.convert("RGBA"), over).convert("RGB")


def sheet(f, marks, path, cols=8, w=192, h=341, safe=False):
    """marks: list of (time, label). Writes one contact sheet, at most 32 tiles. safe=True shades the Shorts UI zones."""
    marks = marks[:32]; rows = (len(marks) + cols - 1) // cols; lab = 22
    im = Image.new("RGB", (cols * w, rows * (h + lab)), (24, 24, 24)); dr = ImageDraw.Draw(im)
    try: font = ImageFont.load_default(size=15)
    except TypeError: font = ImageFont.load_default()
    for i, (t, label) in enumerate(marks):
        x, y = (i % cols) * w, (i // cols) * (h + lab)
        tile = grab(f, t, w, h)
        im.paste(shade(tile, SHORTS_UI, w, h) if safe else tile, (x, y + lab)); dr.text((x + 4, y + 3), label, fill=(255, 230, 90), font=font)
        dr.rectangle([x, y + lab, x + w - 1, y + lab + h - 1], outline=(70, 70, 70))
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--story")
    ap.add_argument("--min", type=float, default=0); ap.add_argument("--max", type=float, default=600)
    ap.add_argument("--lufs", type=float, nargs=2, default=[-16.0, -13.5])
    ap.add_argument("--tail-ok", type=float, default=2.0, help="seconds at the end where black is expected")
    ap.add_argument("--no-loudness", action="store_true", help="skip loudness (file not levelled yet)")
    ap.add_argument("--size", default="1080x1920"); ap.add_argument("--sheet")
    ap.add_argument("--safe-zone", action="store_true", help="shade the YouTube Shorts button/title zones red on the sheet")
    a = ap.parse_args()
    f = Path(a.video).resolve(); story = Path(a.story).resolve() if a.story else None
    fails, warns, info = [], [], {}

    p = probe(f); st = p.get("streams", [])
    v = next((s for s in st if s.get("codec_type") == "video"), None)
    au = next((s for s in st if s.get("codec_type") == "audio"), None)
    if not v: fails.append("no picture stream")
    if not au: fails.append("no sound stream")
    dur = float(p.get("format", {}).get("duration", 0) or 0); info["duration"] = round(dur, 2)
    if v:
        size = f"{v.get('width')}x{v.get('height')}"; info["size"] = size
        if size != a.size: fails.append(f"size {size}, expected {a.size}")
    if not (a.min <= dur <= a.max): fails.append(f"length {dur:.1f}s outside {a.min:g}-{a.max:g}s")

    # decodes in full
    r = run(["ffmpeg", "-nostats", "-v", "error", "-i", str(f), "-map", "0", "-f", "null", "-"])
    errs = [x for x in r.stderr.splitlines() if x.strip()]
    if r.returncode or errs: fails.append(f"decode errors ({len(errs)}): {errs[0][:90] if errs else 'exit ' + str(r.returncode)}")

    if v and au:
        vd, ad = float(v.get("duration", dur) or dur), float(au.get("duration", dur) or dur)
        info["video_s"], info["audio_s"] = round(vd, 3), round(ad, 3)
        if abs(vd - ad) > 0.15: fails.append(f"picture {vd:.2f}s vs sound {ad:.2f}s")
        elif abs(vd - ad) > 0.06: warns.append(f"picture {vd:.2f}s vs sound {ad:.2f}s")
        sv, sa = float(v.get("start_time", 0) or 0), float(au.get("start_time", 0) or 0)
        if abs(sv - sa) > 0.05: fails.append(f"sound starts {sa - sv:+.2f}s from picture")

    # sync against the clock the frames were drawn to
    ref = story / "audio.wav" if story else None
    if ref and ref.exists() and au:
        so = sync_offset(f, ref)
        if so:
            lag, corr = so; info["sync_lag_s"], info["sync_corr"] = round(lag, 3), round(corr, 2)
            if corr < 0.5: warns.append(f"sound barely matches story audio.wav (corr {corr:.2f}); was the mix changed after the build?")
            elif abs(lag) > 0.08: fails.append(f"sound {lag * 1000:+.0f} ms off the story clock")
            elif abs(lag) > 0.04: warns.append(f"sound {lag * 1000:+.0f} ms off the story clock")
    else:
        info["sync_lag_s"] = "not checked (no story audio.wav)"

    if au and not a.no_loudness:
        I, TP, LRA = loudness(f); info.update(lufs=I, true_peak=TP, lra=LRA)
        lo, hi = a.lufs
        if I is None: fails.append("loudness unreadable")
        else:
            if I < lo - 1 or I > hi + 1: fails.append(f"loudness {I:.1f} LUFS (aim {lo:g} to {hi:g})")
            elif I < lo or I > hi: warns.append(f"loudness {I:.1f} LUFS (aim {lo:g} to {hi:g})")
        if TP is not None and TP > -1.0: fails.append(f"true peak {TP:.1f} dBTP (must be -1.0 or lower)")

    # head of the film: picture at t=0, no dead air
    if v:
        g0 = gray_frames(f, 30)[:1]
        if len(g0) and g0[0].mean() < 14: warns.append("frame 0 is black (the hook should show at t=0)")
    if au:
        s = envelope(pcm(f, 8000, dur=3), 8000)
        on = np.argmax(s > 10 ** (-45 / 20)) * 0.01 if (s > 10 ** (-45 / 20)).any() else 3.0
        info["sound_starts_s"] = round(float(on), 2)
        if on > 0.6: warns.append(f"dead air: sound starts at {on:.1f}s")

    # black stretches and frozen picture
    if v:
        for s0, e0 in intervals(f, "blackdetect=d=0.5:pix_th=0.05", "black_start", "black_end"):
            if s0 < dur - a.tail_ok: warns.append(f"black from {s0:.1f}s to {e0 if e0 is not None else dur:.1f}s")
        for s0, e0 in intervals(f, "freezedetect=n=0.001:d=3", "freeze_start", "freeze_end"):
            if s0 < dur - a.tail_ok: warns.append(f"nothing moves from {s0:.1f}s to {e0 if e0 is not None else dur:.1f}s")

    # places to look: first frame, both sides of every join, fastest motion, last frame
    marks, joins = [(0.0, "0.00 first")], []
    tj = story / "timings.json" if story else None
    if tj and tj.exists():
        L = json.loads(tj.read_text())["lines"]
        joins = [(L[n][1], L[n + 1][0], n) for n in range(len(L) - 1)]
    elif v:
        joins = [(c - 0.1, c, n) for n, c in enumerate(detected_cuts(f))]
    joins = joins[:14]
    for e0, s1, n in joins:
        marks += [(max(0.0, e0 - 0.05), f"{e0 - 0.05:.2f} end L{n}"), (s1 + 0.12, f"{s1 + 0.12:.2f} L{n + 1}")]
    if v and dur > 1:
        fps = 10; g = gray_frames(f, fps)
        if len(g) > 2:
            d = np.abs(np.diff(g, axis=0)).mean((1, 2)); tt = (np.arange(len(d)) + 1) / fps
            near = np.zeros(len(d), bool)
            for e0, s1, _ in joins: near |= (tt > e0 - 0.3) & (tt < s1 + 0.4)
            d[near] = 0; d[tt > dur - a.tail_ok] = 0; d[d > 40] = 0  # cuts, not motion
            for i in np.argsort(d)[::-1][:6]:
                if d[i] > 0 and all(abs(tt[i] - t0) > 1.5 for t0, lab in marks if "motion" in lab):
                    marks.append((float(tt[i]), f"{tt[i]:.2f} motion"))
                if sum("motion" in lab for _, lab in marks) == 2: break
        num, den = (v.get("r_frame_rate") or "30/1").split("/"); vfps = float(num) / float(den or 1) or 30
        marks.append((max(0.0, dur - 1.5 / vfps), f"{dur:.2f} last"))
    if len(marks) > 32: marks = marks[:29] + [m for m in marks if "motion" in m[1] or "last" in m[1]][-3:]
    out = Path(a.sheet) if a.sheet else ((story / "film_check.png") if story else f.with_name(f.stem + "-check.png"))
    if v: sheet(f, marks, out, safe=a.safe_zone); info["sheet"] = str(out)

    info.update(fails=fails, warnings=warns)
    if story: (story / "film_check.json").write_text(json.dumps(info, indent=1))
    for w in warns: print("WARN", w)
    for x in fails: print("FAIL", x)
    keys = ("duration", "video_s", "audio_s", "sync_lag_s", "lufs", "true_peak", "sound_starts_s")
    print("measured:", ", ".join(f"{k}={info[k]}" for k in keys if k in info))
    if fails:
        print(f"FILM CHECK: FAIL: {'; '.join(fails)} | look at {out}")
        sys.exit(1)
    print(f"FILM CHECK: PASS ({len(warns)} warning{'s' * (len(warns) != 1)}) | look at {out} once")


if __name__ == "__main__":
    main()
