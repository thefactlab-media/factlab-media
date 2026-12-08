#!/usr/bin/env python3
"""Horror story Short builder: Kokoro voice (or vo_ext/) + scene.html frames + horror drone score and sfx
(built-in names, or <story>/sfx/<name>.wav files made with Earshot).
Usage: python3 build_horror.py story_dir   (STORY_TEST_FRAMES=N renders only N frames)
"""
import asyncio, json, os, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from speech import say_like_a_person  # noqa: E402

CACHE = Path.home() / ".cache" / "data-shorts"
SR, FPS = 44100, 30


def chunks(cap):
    toks = re.findall(r"\[[^\]]+\]\S*|\S+", cap); out, cur = [], []
    for tk in toks:
        if tk.startswith("["):
            if cur: out.append((" ".join(cur), False)); cur = []
            j = tk.rindex("]"); out.append((tk[1:j] + tk[j + 1:], True))
            continue
        cur.append(tk)
        if len(cur) == 3 or len(" ".join(cur)) > 14 or tk[-1] in ".,?": out.append((" ".join(cur), False)); cur = []
    if cur: out.append((" ".join(cur), False))
    return out


def ensure():
    try:
        import kokoro_onnx, playwright  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "kokoro-onnx", "soundfile", "playwright"], check=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
    for name, remote in (("kokoro.onnx", "kokoro-v1.0.int8.onnx"), ("voices.bin", "voices-v1.0.bin")):
        if not (CACHE / name).exists():
            import urllib.request; urllib.request.urlretrieve(base + remote, CACHE / name)


def main():
    ensure()
    d = Path(sys.argv[1]).resolve(); S = json.loads((d / "story.json").read_text())
    from kokoro_onnx import Kokoro
    k = Kokoro(str(CACHE / "kokoro.onnx"), str(CACHE / "voices.bin"))
    vo_dir = d / "vo"; vo_dir.mkdir(exist_ok=True); durs = []
    for n, ln in enumerate(S["lines"]):
        a, sr = k.create(say_like_a_person(ln["say"]), voice=S.get("voice", "am_onyx"), speed=S.get("speed", 1.0), lang="en-us")
        m = int(len(a) * SR / sr); a = np.interp(np.linspace(0, len(a) - 1, m), np.arange(len(a)), a)
        idx = np.where(np.abs(a) > .01)[0]; a = a[max(0, idx[0] - 800): idx[-1] + 2000]
        sf.write(vo_dir / f"l{n}.wav", a, SR)
        ext = d / "vo_ext" / f"l{n}.wav"   # external voice (Gemini, Muse...) replaces Kokoro when present
        if ext.exists():
            a, sr2 = sf.read(ext)
            if a.ndim > 1: a = a.mean(axis=1)
            if sr2 != SR: a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr2)), np.arange(len(a)), a)
        (vo_dir / "use").mkdir(exist_ok=True); sf.write(vo_dir / "use" / f"l{n}.wav", a, SR); durs.append(len(a) / SR)
    t, lines = .5, []
    for n, du in enumerate(durs):
        lines.append([round(t, 3), round(t + du, 3)]); t += du + S["lines"][n].get("gap", S.get("gap", .45))
    total = round(t + 2.0, 2)
    caps = []
    for (s, e), ln in zip(lines, S["lines"]):
        ch = chunks(ln.get("cap", ln["say"])); w = [len(x[0]) + 3 for x in ch]; tt = s
        for (txt, hl), wi in zip(ch, w):
            du = (e - s) * wi / sum(w); caps.append([round(tt, 3), round(tt + du, 3), txt.upper(), hl]); tt += du
    (d / "timings.json").write_text(json.dumps({"lines": lines, "total": total}))
    html = (d / "scene.html").read_text().replace("__DATA__", json.dumps({"lines": lines, "caps": caps, "total": total}))
    (d / "scene_built.html").write_text(html)

    if not os.environ.get("STORY_AUDIO_ONLY"):
        async def render():
            from playwright.async_api import async_playwright
            fd = d / "frames"; fd.mkdir(exist_ok=True)
            async with async_playwright() as p:
                b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
                pg = await b.new_page(viewport={"width": 1080, "height": 1920})
                await pg.goto((d / "scene_built.html").as_uri()); await pg.wait_for_timeout(800)
                nfr = int(os.environ.get('STORY_TEST_FRAMES', 0)) or int(total * FPS)
                for i in range(nfr):
                    f = fd / f"f{i:05d}.png"
                    if f.exists(): continue
                    await pg.evaluate(f"draw({i / FPS})"); await pg.screenshot(path=str(f))
                await b.close()
        asyncio.run(render())

    # ---------------- horror audio ----------------
    rng = np.random.default_rng(S.get("seed", 13)); N = int(SR * total)
    mus, fx, vo = np.zeros(N), np.zeros(N), np.zeros(N)
    T = np.arange(N) / SR

    def add(dst, s, t0):
        i = int(t0 * SR)
        if i < 0: s = s[-i:]; i = 0
        if i < N: j = min(N, i + len(s)); dst[i:j] += s[:j - i]

    def lp(x, n): return np.convolve(x, np.ones(n) / n, "same")
    # drone: detuned low fifths, slow beating, plus filtered wind noise
    base = 55.0
    drone = (np.sin(2*np.pi*base*T) + .7*np.sin(2*np.pi*(base*1.003)*T) + .45*np.sin(2*np.pi*base*1.5*T + np.sin(T*.3))
             + .25*np.sin(2*np.pi*base*2.02*T)) * (0.6 + .4*np.sin(2*np.pi*.07*T))
    wind = lp(lp(rng.normal(0, 1, N), 40), 40) * 6 * (0.5 + .5*np.sin(2*np.pi*.05*T + 1))
    # high dissonant shimmer (minor second) that swells in the second half
    hl = S.get("hit_line", 5); ht = lines[hl][0]
    shimmer = (np.sin(2*np.pi*880*T) + np.sin(2*np.pi*932.3*T)) * .05 * np.clip((T - ht) / 4, 0, 1) * (.5 + .5*np.sin(2*np.pi*.2*T))
    build = np.clip(T / total, 0, 1) * .6 + .4
    mus = (drone * .11 + wind * .08) * build + shimmer
    # music box motif under the hook / ending (high, slightly detuned)
    def bell(f, du=1.6, a=.06):
        tt = np.arange(int(du*SR)) / SR
        return (np.sin(2*np.pi*f*tt) + .4*np.sin(2*np.pi*f*2.01*tt) + .2*np.sin(2*np.pi*f*3.98*tt)) * np.exp(-3.2*tt) * a
    motif = [76, 79, 75, 74, 72, 71, 72, 68]
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    for start, stop in ((0.3, lines[1][0] - .2), (lines[-1][0] - .3, total - 1)):
        q, tt = 0, start
        while tt < stop:
            add(mus, bell(note(motif[q % len(motif)]) * 0.997), tt); tt += .55; q += 1
    # sfx
    def boom(a=.75, du=2.4):
        n = int(du*SR); tt = np.arange(n)/SR
        return (np.sin(2*np.pi*(32+45*np.exp(-5*tt))*tt)*.9 + lp(rng.normal(0, 1, n), 80)*.9) * np.exp(-1.8*tt) * a
    def hit():  # orchestral-ish stab: boom + metallic screech
        n = int(1.8*SR); tt = np.arange(n)/SR
        scr = sum(np.sin(2*np.pi*f*tt + 3*np.sin(2*np.pi*7*tt)) for f in (1250, 1324, 1873)) * np.exp(-2.4*tt) * .05
        return boom(.8, 2.4)[:n] + scr
    def heart(beats=6, gapb=.85):
        out = np.zeros(int((beats*gapb+1)*SR))
        for b in range(beats):
            for off, a in ((0, .55), (.22, .38)):
                n = int(.25*SR); tt = np.arange(n)/SR
                add_at = int((b*gapb+off)*SR); s = np.sin(2*np.pi*(48+30*np.exp(-30*tt))*tt)*np.exp(-16*tt)*a
                out[add_at:add_at+n] += s[:len(out)-add_at]
        return out
    def creak(du=1.3):
        n = int(du*SR); tt = np.arange(n)/SR
        f = 180 + 60*np.sin(2*np.pi*.8*tt) + 25*np.sin(2*np.pi*3.1*tt)
        pulses = (np.sin(2*np.pi*np.cumsum(f)/SR) > .6).astype(float)
        return lp(pulses * rng.normal(1, .3, n), 6) * np.hanning(n) * .16
    def step():
        n = int(.45*SR); tt = np.arange(n)/SR
        return (np.sin(2*np.pi*(70+40*np.exp(-25*tt))*tt) + lp(rng.normal(0, 1, n), 12)*.6) * np.exp(-14*tt) * .5
    def slam():
        b = boom(.9, 1.4); b[:int(.12*SR)] += lp(rng.normal(0, 1, int(.12*SR)), 3)*.4; return b
    def riser(du=3.0):
        n = int(du*SR); tt = np.arange(n)/SR
        return (np.sin(2*np.pi*np.cumsum(np.linspace(90, 700, n))/SR)*.05 + lp(rng.normal(0, 1, n), 4)*.05*(tt/du)) * (tt/du)**1.5
    def ding():
        n = int(1.4*SR); tt = np.arange(n)/SR
        a1 = np.sin(2*np.pi*1046.5*tt)*np.exp(-4.5*tt)*.16
        a2 = np.where(tt > .28, np.sin(2*np.pi*784*np.clip(tt-.28, 0, None))*np.exp(-4.5*np.clip(tt-.28, 0, None))*.16, 0)
        return a1 + a2
    def thud():
        n = int(.5*SR); tt = np.arange(n)/SR
        return (np.sin(2*np.pi*(55+25*np.exp(-20*tt))*tt) + lp(rng.normal(0, 1, n), 30)*.5) * np.exp(-9*tt) * .55
    def toll(f0=147.0, du=5.0):  # heavy church bell: inharmonic partials, long decay, strike transient
        n = int(du*SR); tt = np.arange(n)/SR
        parts = ((.5, .9, .35), (1.0, .7, .55), (1.19, .55, .9), (1.5, .4, 1.2), (2.0, .45, 1.5), (2.51, .25, 2.2), (2.99, .18, 2.8), (4.08, .1, 3.6))
        s = sum(a*np.sin(2*np.pi*f0*r*tt + .002*np.sin(2*np.pi*1.3*tt)*r*f0)*np.exp(-dk*tt) for r, a, dk in parts)
        s += lp(rng.normal(0, 1, n), 3) * np.exp(-60*tt) * .5
        return s * .17
    SFX = {"boom": boom, "hit": hit, "heart": heart, "creak": creak, "step": step, "slam": slam, "riser": riser, "ding": ding, "thud": thud, "toll": toll}
    def custom(name):  # a story-made effect (e.g. from Earshot) in <story>/sfx/<name>.wav
        a, sr2 = sf.read(d / "sfx" / f"{name}.wav")
        if a.ndim > 1: a = a.mean(axis=1)
        if sr2 != SR: a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr2)), np.arange(len(a)), a)
        return a / (np.max(np.abs(a)) + 1e-9) * .6
    for n, ((s, e), ln) in enumerate(zip(lines, S["lines"])):
        for name, off in ln.get("sfx", []): add(fx, SFX[name]() if name in SFX else custom(name), s + off)
        add(vo, sf.read(vo_dir / "use" / f"l{n}.wav")[0], s)
    # silence the music a beat before the big hit (dead air = scarier)
    for n, ln in enumerate(S["lines"]):
        if any(x[0] == "hit" for x in ln.get("sfx", [])) and n == hl:
            a0, a1 = int((lines[n][0] - .9) * SR), int(lines[n][0] * SR)
            mus[a0:a1] *= np.linspace(1, .05, a1 - a0)
    duck = np.clip(lp((np.abs(vo) > .02).astype(float), int(.3*SR)) * 3, 0, 1)
    mix = mus * (1 - .45*duck) + fx + vo * 1.2
    f = int(1.8*SR); mix[-f:] *= np.linspace(1, 0, f)
    sf.write(d / "audio_raw.wav", mix / np.max(np.abs(mix)) * .9, SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(d / "audio_raw.wav"), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", str(d / "audio.wav")], check=True)
    out = d / f"{S.get('file_name', 'story')}.mp4"
    if (d / "frames").exists() and not os.environ.get("STORY_TEST_FRAMES"):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(d / "frames" / "f%05d.png"), "-i", str(d / "audio.wav"),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], check=True)
        print(f"done: {out} ({total:.1f}s)")
    else:
        print(f"timings ready, total {total:.1f}s", lines)


if __name__ == "__main__":
    main()
