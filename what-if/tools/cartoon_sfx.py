#!/usr/bin/env python3
"""Cartoon sound effects for the "what if" channel, made from scratch (no licences, no downloads, free).

Usage: python3 what-if/tools/cartoon_sfx.py <story_dir> [name ...]   -> <story_dir>/sfx/<name>.wav
       python3 what-if/tools/cartoon_sfx.py --list
With no names, writes all of them. Use them in story.json like ["sfx/boing.wav", 0.4, 0.5]
(file, seconds into the line, gain). A different "seed" (env SFX_SEED) gives slightly different takes.
"""
import os, sys
from pathlib import Path
import numpy as np, soundfile as sf

SR = 44100
rng = np.random.default_rng(int(os.environ.get("SFX_SEED", 3)))


def t(du): return np.linspace(0, du, int(SR * du), False)


def env(n, a=.01, r=.1):
    e = np.ones(n); ai, ri = max(1, int(a * SR)), max(1, int(r * SR)); e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri); return e


def osc(freq, shape="sine"):
    ph = 2 * np.pi * np.cumsum(freq) / SR
    if shape == "saw": return 2 * ((ph / (2 * np.pi)) % 1) - 1
    if shape == "square": return np.sign(np.sin(ph))
    return np.sin(ph)


def lowpass(x, k=8): return np.convolve(x, np.ones(k) / k, "same")


def fart(du=1.0, base=95):
    tt = t(du); n = len(tt)
    wob = base * (1 + .25 * np.sin(2 * np.pi * 3.1 * tt) + .12 * lowpass(rng.normal(0, 1, n), 2000) * 6)
    wob *= np.linspace(1.15, .8, n)  # pitch sags at the end
    buzz = osc(wob, "saw") * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * tt) ** 2)  # flutter
    noise = lowpass(rng.normal(0, 1, n), 12) * .35
    a = (buzz * .8 + noise) * env(n, .02, .25) * (0.7 + 0.3 * np.abs(np.sin(2 * np.pi * 2.2 * tt)))
    return lowpass(a, 5)


SOUNDS = {
    "fart": lambda: fart(1.0),
    "fart_small": lambda: fart(.45, 140),
    "fart_long": lambda: fart(2.0, 80),
    "pop": lambda: osc(np.linspace(900, 260, int(SR * .09))) * env(int(SR * .09), .002, .05),
    "boing": lambda: osc(220 * (1 + .5 * np.sin(2 * np.pi * 9 * t(.6)) * np.exp(-4 * t(.6)))) * np.exp(-5 * t(.6)),
    "slide_down": lambda: osc(np.linspace(1400, 250, int(SR * .7))) * env(int(SR * .7), .02, .15) * .7,
    "slide_up": lambda: osc(np.linspace(300, 1500, int(SR * .6))) * env(int(SR * .6), .02, .1) * .7,
    "ding": lambda: (osc(np.full(int(SR * 1.2), 1318.5)) + .4 * osc(np.full(int(SR * 1.2), 2637))) * np.exp(-4 * t(1.2)) * .6,
    "squeak": lambda: osc(1700 + 500 * np.sin(2 * np.pi * 14 * t(.25))) * env(int(SR * .25), .01, .08) * .5,
    "whoosh": lambda: lowpass(rng.normal(0, 1, int(SR * .5)), 30) * np.hanning(int(SR * .5)) * 2.5,
    "tada": lambda: sum(osc(np.full(int(SR * .9), f), "square") * .18 * np.exp(-3 * t(.9)) * (t(.9) > d)
                        for f, d in ((523, 0), (659, .08), (784, .16), (1047, .24))),
    "drumroll": lambda: sum(np.roll(np.pad(lowpass(rng.normal(0, 1, 900), 3) * np.exp(-np.arange(900) / 150), (0, int(SR * 1.5) - 900)), int(i * SR * .045))
                            for i in range(32)) * np.linspace(.3, 1, int(SR * 1.5)) * .4,
}


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--list": print(" ".join(SOUNDS)); return
    d = Path(a[0]) / "sfx"; d.mkdir(parents=True, exist_ok=True)
    for name in a[1:] or SOUNDS:
        x = SOUNDS[name](); x = x / (np.max(np.abs(x)) + 1e-9) * .9
        sf.write(d / f"{name}.wav", x.astype(np.float32), SR)
    print("wrote", ", ".join(a[1:] or SOUNDS), "to", d)


if __name__ == "__main__":
    main()
