"""Original score, "One Changed Drawing": tense two-part invention in D minor, 96 BPM.
Harpsichord + bassoon + spiccato strings + sustained low strings (the Blueprint chamber palette, played dark).
Run with the library's venv: LIB=<lib> $LIB/.venv/bin/python music/score.py"""
import sys, os, json
LIB = os.environ.get('LIB', '/home/claude/repos/lemo-opuscar'); sys.path.insert(0, LIB)
import numpy as np, soundfile as sf
from core.audio import sampler as S
from core.audio.sfx import SR
HERE = os.path.dirname(os.path.abspath(__file__))
S.seed(11)
BPM = 96; BEAT = 60 / BPM; BAR = 4 * BEAT; S16 = BEAT / 4; E8 = BEAT / 2
DUR = 54.4
def B(n, b=0.0): return (n - 1) * BAR + b * BEAT
HS, BS, ST, SUS = [], [], [], []
def seq(ev, inst, t0, notes, step, vel=.7, pan=0., dur=None, accent=True, g=1.0):
    for i, n in enumerate(notes):
        if n is None: continue
        v = vel * (1.08 if accent and i % 4 == 0 else .92)
        ev.append((t0 + i * step, inst, n, dur or step * 1.1, min(1, v), pan, g))
def tr(notes, s): return [None if n is None else S.name(S.midi(n) + s) for n in notes]
# the "gear" motive: a turning figure that won't settle
TH = ['D4', 'E4', 'F4', 'E4', 'D4', 'C#4', 'D4', 'A4', 'Bb4', 'A4', 'G4', 'F4', 'E4', 'F4', 'G4', 'A4']
AN = tr(TH, 7)
# hook 0–5: low drone only
SUS.append(dict(t=.4, inst='cellos', pitch='D2', dur=4.4, vel=.5, pan=-.2, attack=1.6, release=.3))
SUS.append(dict(t=2.0, inst='violas', pitch='A2', dur=2.8, vel=.38, pan=.1, attack=1.4, release=.3))
# 5.0 (bar 3) → 16.25: theme, quiet, then the bassoon imitates
for k, t0 in enumerate([B(3), B(4), B(5), B(6)]):
    seq(HS, 'harpsichord', t0, TH if k % 2 == 0 else AN, S16, vel=.55 + .03 * k, pan=.15)
seq(BS, 'bassoon_stac', B(5), tr(TH, -24), S16, vel=.55, pan=-.25)
seq(BS, 'bassoon_stac', B(6), tr(AN, -24), S16, vel=.57, pan=-.25)
for t0 in [B(3), B(5)]: SUS.append(dict(t=t0, inst='cellos', pitch='D2', dur=2 * BAR, vel=.38, pan=-.3, attack=.6, release=.4))
# 16.25 → 22.5 (FIG. 1): spiccato pulse joins
for k, t0 in enumerate([B(7), B(8), B(9)]):
    seq(HS, 'harpsichord', t0, [TH, AN, tr(TH, 5)][k], S16, vel=.6, pan=.15)
    seq(ST, 'cellos_spic', t0, ['D2', 'D3', 'D2', 'D3', 'A2', 'A2', 'D3', 'D3'], E8, vel=.55, pan=-.3, dur=.18, g=.85)
    seq(ST, 'violins_spic', t0, ['F4', 'A4', 'D5', 'A4', 'E4', 'A4', 'C#5', 'A4'], E8, vel=.48, pan=.35, dur=.18, g=.7)
# 22.5 → 30.0 (FIG. 2, the change): rising sequence, tension builds toward the stamp
seqs = [tr(TH, 0), tr(TH, 1), tr(TH, 3), tr(TH, 5)]
for k, t0 in enumerate([B(10), B(11), B(12)]):
    seq(HS, 'harpsichord', t0, seqs[k], S16, vel=.6 + .04 * k, pan=.15)
    seq(BS, 'bassoon_stac', t0, tr(seqs[k], -24)[::2], E8, vel=.58 + .03 * k, pan=-.25)
    seq(ST, 'cellos_spic', t0, [['D2'] * 8, ['Eb2'] * 8, ['F2'] * 8][k], E8, vel=.58, pan=-.3, dur=.18, g=.9)
# stamp at 30.0 = B(13): a hard tutti chord, then a hollow hold
T_ST = B(13)
for n in ['D2', 'A2', 'D3', 'F3', 'A3', 'D4']: HS.append((T_ST, 'harpsichord', n, .4, .85, .05, 1))
BS.append((T_ST, 'bassoon_stac', 'D2', .3, .8, -.25, 1.1)); ST.append((T_ST, 'cellos_spic', 'D2', .3, .8, -.3, 1))
for n in ['A4', 'D5', 'F5']: ST.append((T_ST, 'violins_spic', n, .3, .74, .35, .9))
SUS.append(dict(t=T_ST + .05, inst='cellos', pitch='D2', dur=BAR * .5 + .5, vel=.45, pan=-.3, attack=.05, release=.4))
# 31.25 → 38.75 (load path): cello ostinato accelerates, violins climb by semitones
OST = ['D2', 'D3', 'C#3', 'D3']
t = B(13, 2); step = E8
while t < 38.6:
    for n in OST:
        if t >= 38.6: break
        ST.append((t, 'cellos_spic', n, .16, .6 + .25 * (t - 31.25) / 7.4, -.3, .95)); t += step
    step = max(S16, step * .93)
for k, n in enumerate(['A4', 'Bb4', 'B4', 'C5', 'C#5', 'D5']):
    seq(ST, 'violins_spic', B(14) + k * BAR / 2 if B(14) + k * BAR / 2 < 38.4 else 99, [n] * 4, E8 / 2 * 2, vel=.5 + .06 * k, pan=.35, dur=.14, g=.75)
seq(HS, 'harpsichord', B(14), tr(TH, 7), S16, vel=.62, pan=.15); seq(HS, 'harpsichord', B(15), tr(TH, 8), S16, vel=.66, pan=.15)
seq(BS, 'bassoon_stac', B(14), ['D2'] * 8 + ['Eb2'] * 8, E8, vel=.6, pan=-.25)
# 38.75 → 41.0: instruments drop out, ritardando; then silence until the pop
rit = [0, .2, .42, .68, .98, 1.32, 1.72]
for k, (dt, n) in enumerate(zip(rit, ['A4', 'Bb4', 'A4', 'G#4', 'A4', 'Bb4', 'A4'])): HS.append((38.75 + dt, 'harpsichord', n, .25, .55 - .05 * k, .15, 1))
for k, dt in enumerate([0, .3, .64, 1.02, 1.46]): ST.append((38.75 + dt, 'cellos_spic', 'D2', .2, .6 - .08 * k, -.3, .9))
SUS.append(dict(t=38.75, inst='violins', pitch='Bb4', dur=2.1, vel=.4, pan=.3, attack=.4, release=.3))
SUS.append(dict(t=38.75, inst='violins', pitch='A4', dur=2.1, vel=.4, pan=.35, attack=.4, release=.3))
# after the fall: a low, dark hold under the dust (from 43.5)
SUS.append(dict(t=43.4, inst='cellos', pitch='D1' if False else 'D2', dur=3.0, vel=.42, pan=-.2, attack=.8, release=.8))
SUS.append(dict(t=43.4, inst='violas', pitch='F3', dur=3.0, vel=.3, pan=.1, attack=1.0, release=.8))
# 46.25 → end: a lone questioning figure, unresolved
for k, (dt, n) in enumerate([(0, 'D5'), (.32, 'F5'), (.64, 'E5'), (1.6, 'D5'), (1.92, 'C#5'), (2.24, 'D5'), (3.3, 'A4'), (3.62, 'Bb4')]):
    HS.append(dict(t=46.6 + dt + (1.6 if dt >= 3.3 else 0), inst='harpsichord', pitch=n, dur=.3, vel=.42, pan=.1, release=.1))
SUS.append(dict(t=50.4, inst='cellos', pitch='D2', dur=3.6, vel=.36, pan=-.25, attack=1.2, release=1.2))
SUS.append(dict(t=50.4, inst='violas', pitch='A3', dur=3.6, vel=.28, pan=0, attack=1.4, release=1.2))
SUS.append(dict(t=50.6, inst='violins', pitch='E5', dur=3.3, vel=.24, pan=.3, attack=1.6, release=1.2))
N = int(DUR * SR)
def rend(ev):
    x = S.render(ev, dur=DUR, master=False).astype(np.float32)
    return x[:N] if len(x) >= N else np.pad(x, ((0, N - len(x)), (0, 0)))
stems = {'harpsichord': rend(HS), 'bassoon': rend(BS), 'strings': rend(ST) + rend(SUS)}
for k, (sz, mx) in {'harpsichord': (.4, .18), 'bassoon': (.4, .16), 'strings': (.5, .22)}.items(): stems[k] = S.room(stems[k], size=sz, mix=mx).astype(np.float32)[:N]
def gate(a, b, fade=.08):
    g = np.ones(N, np.float32); ia, ib, fl = int(a * SR), int(b * SR), int(fade * SR)
    g[ia:ib] = 0; g[max(0, ia - fl):ia] = np.linspace(1, 0, ia - max(0, ia - fl)); return g
G = gate(41.0, 43.35, .15)
for k in stems: stems[k] *= G[:, None]
mix = sum(stems.values()); mix *= 10 ** (-3 / 20) / np.abs(mix).max()
assert np.isfinite(mix).all()
sf.write(os.path.join(HERE, 'score.wav'), mix, SR, subtype='PCM_24')
def band(x, lo, hi):
    X = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return float(X[(f >= lo) & (f < hi)].sum())
tot = band(mix, 20, 24000)
print(json.dumps({'dur': DUR, 'stamp': T_ST, 'low<120_frac': round(band(mix, 20, 120) / tot, 3), 'silence_rms': float(np.sqrt(np.mean(mix[int(41.1 * SR):int(43.3 * SR)] ** 2)))}))
