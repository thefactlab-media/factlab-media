#!/usr/bin/env python3
"""Compose a new score for one story, timed to its lines, played with real instrument samples.

Usage:  python3 tools/music/compose.py STORY_DIR
Needs:  STORY_DIR/story.json (with an optional "music" block) and STORY_DIR/timings.json
        (written by build_story.py; run it once with STORY_TEST_FRAMES=1 first).
Writes: STORY_DIR/music.wav (the builder mixes it under the voice instead of its old synth pad).

story.json "music" block (all optional):
  "mood":      "tense" (failure stories, default) | "curious" (everyday secrets) | "wonder" (inventions)
  "hit_line":  index of the line where the big hit lands (the reveal / the failure moment)
  "calm_from": index of the line where the music settles (aftermath)
  "seed":      any number; changes key, tempo, chords and patterns so no two videos match
  "kit":       instrument set index (tense: 0 = approved style 1, default; 1-3 = variations)
  "bpm", "key": override tempo or key (key = MIDI root, e.g. 50 = D)

Instruments: GeneralUser GS SoundFont (free; its licence allows commercial use). Cloned on first use from
https://github.com/mrbumpy409/GeneralUser-GS into ~/.cache/forgelore/.
"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

SR = 44100
CACHE = Path.home() / ".cache" / "forgelore"
SF2 = CACHE / "GeneralUser-GS" / "GeneralUser-GS.sf2"


def ensure():
    try:
        import tinysoundfont  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "--no-deps", "tinysoundfont"], check=True)
    if not SF2.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/mrbumpy409/GeneralUser-GS", str(CACHE / "GeneralUser-GS")], check=True)


# chord shapes (semitones from the key root): minor-ish for tense, major-ish for curious / wonder
PROGS = {
    "tense": [[(0, 3, 7), (-4, 0, 3), (-7, -4, 0), (-5, -1, 2)],     # i  VI  iv  V
              [(0, 3, 7), (-2, 2, 5), (-4, 0, 3), (-5, -1, 2)],      # i  VII VI  V
              [(0, 3, 7), (-7, -4, 0), (-4, 0, 3), (-2, 2, 5)],      # i  iv  VI  VII
              [(0, 3, 7), (1, 5, 8), (-4, 0, 3), (-5, -1, 2)]],      # i  bII VI  V
    "curious": [[(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)],   # I vi IV V
                [(0, 4, 7), (-5, -1, 2), (-3, 0, 4), (-7, -3, 0)],   # I V vi IV
                [(0, 4, 7), (2, 5, 9), (-7, -3, 0), (-5, -1, 2)]],   # I ii IV V
}
PROGS["wonder"] = PROGS["curious"]
# instrument sets (GM program numbers): pad, ostinato, motif, timpani/perc, swell, hit
KITS = {
    "tense": [dict(pad=48, ost=42, motif=0, perc=47, swell=60, hit=55),
              dict(pad=49, ost=43, motif=0, perc=47, swell=61, hit=55),
              dict(pad=48, ost=42, motif=46, perc=116, swell=60, hit=55),   # harp motif, taiko
              dict(pad=50, ost=43, motif=11, perc=47, swell=57, hit=55)],   # vibraphone motif, trombone swell
    "curious": [dict(pad=45, ost=12, motif=8, perc=None, swell=48, hit=None),
                dict(pad=45, ost=13, motif=10, perc=None, swell=48, hit=None),
                dict(pad=24, ost=12, motif=9, perc=None, swell=49, hit=None)],
    "wonder": [dict(pad=48, ost=46, motif=8, perc=None, swell=60, hit=None),
               dict(pad=49, ost=0, motif=10, perc=47, swell=61, hit=None)],
}
KEYS = {"tense": [50, 48, 45, 52, 47], "curious": [60, 62, 57, 65], "wonder": [60, 55, 62]}
BPM = {"tense": (72, 84), "curious": (104, 118), "wonder": (88, 100)}


def compose(story_dir):
    d = Path(story_dir)
    S = json.loads((d / "story.json").read_text())
    T = json.loads((d / "timings.json").read_text())
    lines, total = T["lines"], T["total"]
    M = S.get("music", {})
    mood = M.get("mood", "tense")
    rng = np.random.default_rng(M.get("seed", abs(hash(S.get("file_name", "x"))) % 10_000))
    key = M.get("key", int(rng.choice(KEYS[mood])))
    bpm = M.get("bpm", int(rng.integers(*BPM[mood])))
    prog = PROGS[mood][int(rng.integers(len(PROGS[mood])))]
    # tense defaults to the approved "style 1" instruments (strings, cello, piano, timpani, horns, orchestra hit);
    # set "kit" in the music block to pick another set. Key, tempo, chords, ostinato and motif still vary per story.
    kit = KITS[mood][M.get("kit", 0 if mood == "tense" else int(rng.integers(len(KITS[mood]))))]
    n = len(lines)
    hit_line = M.get("hit_line", max(1, int(n * .6)))
    calm_from = M.get("calm_from", min(n - 1, hit_line + 2))
    hit_t = lines[hit_line][0] + (0.9 if M.get("hit_offset") is None else M["hit_offset"])
    calm_t = lines[calm_from][0]
    end_t = lines[-1][0]
    b = 60 / bpm; bar = 4 * b
    motif_shape = [int(x) for x in rng.permutation([0, 1, 2, 3])]
    ost_pattern = [[0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 12, 0, 0, 0, 12, 0], [0, 7, 0, 7, 0, 7, 0, 7], [0, 0, 0, 7, 0, 0, 0, 12]][int(rng.integers(4))]
    E = []  # (time, channel, note, velocity, duration)

    def chord_at(i):
        return [key + x for x in prog[i % 4]]

    # ---- tension (hook + build-up), from 0 to the hit ----
    t, i = 0.0, 0
    while t < hit_t - 0.05:
        c = chord_at(i); prog_k = min(1, t / max(1, hit_t)); v = int(42 + 45 * prog_k)
        span = min(bar, hit_t - t)
        for x in c: E.append((t, 0, x, v, span))
        E.append((t, 0, c[0] - 12, v, span))
        if mood == "tense" or t > lines[min(1, n - 1)][0]:
            for q in range(8):                                   # ostinato
                tq = t + q * b / 2
                if tq < hit_t - .05: E.append((tq, 1, c[0] - (12 if mood == "tense" else -12) + ost_pattern[q], int(60 + 40 * prog_k) + (q % 2) * 8, b / 2.3))
        if kit["perc"] is not None and i % 2 == 0: E.append((t, 3, key - 12, int(60 + 50 * prog_k), 2 * b))
        if t > lines[min(2, n - 1)][0]:                         # motif after the setting
            for k in range(4):
                tk = t + k * b
                if tk < hit_t - .05: E.append((tk, 2, c[motif_shape[k] % 3] + 12 + (12 if k == 2 else 0), 52 + int(20 * prog_k), b * .9))
        if prog_k > .55: E.append((t, 4, c[0], int(50 + 60 * prog_k), span))  # brass swell near the end
        if mood != "tense":                                      # light kit for curious / wonder
            for q in range(4):
                E.append((t + q * b, 9, 42, 45, .1))
                if q % 2: E.append((t + q * b, 9, 39, 55, .1))
                if q == 0: E.append((t, 9, 36, 65, .1))
        t += bar; i += 1
    # riser into the hit: fast tremolo notes
    for q in range(16):
        tq = hit_t - 1.6 + q * .1
        if tq > 0: E.append((tq, 1, key + q % 3 * 3, 60 + q * 4, .09))
    # ---- the hit ----
    if kit["hit"] is not None:
        for x in (key - 12, key, key + 7): E.append((hit_t, 5, x, 125, 2.5))
    if kit["perc"] is not None: E.append((hit_t, 3, key - 14, 127, 3))
    for x in (key - 12, key, key + 3 if mood == "tense" else key + 4): E.append((hit_t, 0, x, 95, 3))
    # ---- after the hit: sparse, somber or reflective ----
    t = hit_t + 2.5; i = 0
    while t < end_t:
        settle = t >= calm_t
        c = [key + x for x in (prog[0] if not settle else ((0, 4, 7) if mood != "tense" else (-4, 0, 3)))]
        span = min(bar, end_t - t)
        for x in c: E.append((t, 0, x, 55 if not settle else 62, span))
        E.append((t, 2, c[i % 3] + 12, 48, b * 1.8)); E.append((t + 2 * b, 2, c[(i + 1) % 3] + 12, 44, b * 1.8))
        t += bar; i += 1
    # ---- final chord on the end line ----
    fin = (0, 3, 7) if mood == "tense" else (0, 4, 7)
    for x in fin: E.append((end_t, 0, key + x, 80, total - end_t)); E.append((end_t, 4, key + x - 12, 70, total - end_t))
    if kit["perc"] is not None: E.append((end_t, 3, key - 12, 100, 2))
    progs = {0: (kit["pad"], False), 1: (kit["ost"], False), 2: (kit["motif"], False), 4: (kit["swell"], False)}
    if kit["perc"] is not None: progs[3] = (kit["perc"], False)
    if kit["hit"] is not None: progs[5] = (kit["hit"], False)
    if mood != "tense": progs[9] = (0, True)
    audio = render(E, progs, total)
    sf.write(d / "music.wav", audio, SR)
    info = dict(mood=mood, key=key, bpm=bpm, kit=kit, hit_t=round(hit_t, 2), calm_t=round(calm_t, 2))
    (d / "music.json").write_text(json.dumps(info, indent=1))
    print("music.wav", info)


def render(events, programs, seconds, reverb=.25):
    import tinysoundfont
    s = tinysoundfont.Synth(gain=-3, samplerate=SR)
    sfid = s.sfload(str(SF2))
    for ch, (prog, drums) in programs.items():
        s.program_select(ch, sfid, 128 if drums else 0, prog, is_drums=drums)
    ev = []
    for t, ch, note, vel, dur in events:
        if t < 0 or t > seconds: continue
        note = int(max(0, min(127, note))); vel = int(max(1, min(127, vel)))
        ev.append((t, 1, ch, note, vel)); ev.append((min(seconds, t + max(.05, dur)), 0, ch, note, 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    parts, cur = [], 0
    for t, on, ch, note, vel in ev:
        k = int(t * SR) - cur
        if k > 0: parts.append(np.array(s.generate(k)).copy()); cur += k
        if on: s.noteon(ch, note, vel)
        else: s.noteoff(ch, note)
    k = int(seconds * SR) - cur
    if k > 0: parts.append(np.array(s.generate(k)).copy())
    a = np.frombuffer(b"".join(p.tobytes() for p in parts), dtype=np.float32).reshape(-1, 2).astype(np.float64)
    rng = np.random.default_rng(1); L = int(2.2 * SR)
    ir = rng.normal(0, 1, (L, 2)) * np.exp(-np.linspace(0, 6, L))[:, None]; ir /= np.abs(ir).sum(0) / 6
    from numpy.fft import rfft, irfft
    nfft = 1 << int(np.ceil(np.log2(len(a) + L)))
    wet = np.stack([irfft(rfft(a[:, c], nfft) * rfft(ir[:, c], nfft), nfft)[:len(a)] for c in range(2)], 1)
    a = a * (1 - reverb) + wet * reverb
    f = int(1.5 * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a / (np.max(np.abs(a)) or 1) * .9


if __name__ == "__main__":
    ensure()
    compose(sys.argv[1])
