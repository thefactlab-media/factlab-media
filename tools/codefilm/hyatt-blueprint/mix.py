"""Mix: foley (paper, pen, steel) + narration + score (ducked under narration) → out/mix.wav"""
import sys, os, json, numpy as np, soundfile as sf, soxr
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.environ.get('LIB', '/home/claude/repos/lemo-opuscar')
sys.path.insert(0, os.path.join(LIB, 'core/audio'))
import sfx
from sfx import SR, bp, lp, hp, norm, add, compress, limit
rng = np.random.default_rng(5)
ev = json.load(open(os.path.join(HERE, 'events.json')))
DUR = ev['dur'] + .9; N = int(DUR * SR)
FX = np.zeros((N, 2)); VO = np.zeros((N, 2)); AMB = np.zeros((N, 2))
def nz(d): return rng.standard_normal(int(round(d * SR)))
def tt(d): return np.arange(int(round(d * SR))) / SR
def ex(d, tau): return np.exp(-tt(d) / tau)
def fit(x, d): n = int(round(d * SR)); return np.pad(x, (0, max(0, n - len(x))))[:n]
def pen(d, v=1.0):
    d = max(d, .05); x = bp(nz(d), 1800, 6500, 2)
    grain = np.clip(lp(rng.standard_normal(len(x)), 60) * 6 + 1, .2, 2)
    e = np.minimum(1, tt(d) / .015) * np.minimum(1, (d - tt(d)) / .03)
    return norm(x * grain * e) * .5 * v
def slap():
    d = .4; return norm(fit(sfx.thump(1, 95) * .9, d) + hp(nz(d), 1200) * ex(d, .012) * .9) * .9
def erase(d=.5):
    q = tt(d); x = bp(nz(d), 300, 2500) * (np.abs(np.sin(2 * np.pi * 7 * q)) ** .5); return norm(x) * .4
def stamp():
    d = .5; return norm(fit(sfx.thump(1, 60), d) + hp(nz(d), 800) * ex(d, .01) * .7 + lp(nz(d), 1500) * ex(d, .04) * .3)
def steelcreak(a=1.0):
    """Loaded steel: a low groaning resonance with a stick-slip buzz"""
    d = .55; q = tt(d); f0 = 85 + 40 * a
    ss = np.sign(np.sin(2 * np.pi * (f0 + 30 * q) * q)) * .3 + np.sin(2 * np.pi * f0 * 2.01 * q) * .5
    x = bp(ss * (1 + .5 * nz(d)), 120, 1400) * np.sin(np.pi * q / d) ** 1.5
    return norm(x) * .55 * a
def pop():
    d = .35; q = tt(d)
    ring = sum(a * np.sin(2 * np.pi * f * q) * ex(d, tau) for f, a, tau in [(1830, .6, .05), (2970, .4, .03), (640, .5, .08)])
    return norm(hp(nz(d), 1500) * ex(d, .004) * 1.2 + ring)
def tick():
    d = .07; q = tt(d); return norm(np.sin(2 * np.pi * 1200 * q) * ex(d, .008) + hp(nz(d), 3000) * ex(d, .002))
def rumble(d=3.5):
    q = tt(d); return norm(lp(sfx.brown(d), 180)) * np.minimum(1, q / .05) * np.exp(-q / 1.3)
def debris(d=2.0):
    out = np.zeros(int(d * SR)); p = 0.0; g = .03
    while p < d - .1:
        s = lp(nz(.06), rng.uniform(1500, 5000)) * ex(.06, .01); i = int(p * SR); out[i:i + len(s)] += s[:len(out) - i] * np.exp(-p / .7); p += g; g *= 1.12
    return norm(out) * .6
def murmur(d):
    q = tt(d); x = bp(nz(d), 250, 1600) * (1 + .4 * lp(rng.standard_normal(len(q)), 3) * 4)
    return norm(x) * .09 * np.minimum(1, q / 1.5) * np.minimum(1, (d - q) / 1.0)
def roomtone(d): return norm(lp(sfx.brown(d), 300)) * .02
for e in ev['ev']:
    t, ty, d, a = e['t'], e['type'], e.get('d', .5), e.get('a', 1.0)
    if ty == 'pen': add(FX, pen(d), t, .5, rng.uniform(-.2, .2))
    elif ty == 'slap': add(FX, slap(), t, .9)
    elif ty == 'erase': add(FX, erase(), t, .8)
    elif ty == 'whoosh': add(FX, lp(sfx.whoosh(.3, .8), 2500), t, .35)
    elif ty == 'stamp': add(FX, stamp(), t, 1.0)
    elif ty == 'tick': add(FX, tick(), t, .3)
    elif ty == 'thump': add(FX, fit(sfx.thump(.8, 70), .4), t, .6)
    elif ty == 'creak': add(FX, steelcreak(a), t, .8, -.1)
    elif ty == 'pop': add(FX, pop(), t, 1.0)
    elif ty == 'thud': add(FX, fit(sfx.thump(1, 50), .6), t, 1.0)
    elif ty == 'crash': add(FX, fit(sfx.crash(1.0), 1.6), t, .9); add(FX, debris(), t + .05, .7)
    elif ty == 'rumble': add(FX, rumble(), t, .9)
    elif ty == 'cap': add(FX, tick(), t, .5)
# ambience: room tone everywhere; a crowd murmur bed only while the lobby is on screen before the fall
add(AMB, roomtone(DUR - .1), 0, 1.0)
add(AMB, murmur(11.0), 5.0, 1.0)
# narration
spans = []
for e in ev['ev']:
    if e['type'] != 'vo': continue
    y, sr = sf.read(os.path.join(HERE, 'voices', e['id'] + '.wav'))
    if y.ndim > 1: y = y.mean(1)
    y = soxr.resample(y, sr, SR); y = hp(y, 80); y = compress(norm(y, .9), thr=.3, ratio=3)
    add(VO, y, e['t'], 1.0); spans.append((e['t'], e['t'] + len(y) / SR))
mus, msr = sf.read(os.path.join(HERE, 'music', 'score.wav'))
if msr != SR: mus = soxr.resample(mus, msr, SR)
M = np.zeros((N, 2)); M[:min(N, len(mus))] = mus[:N]
duck = np.ones(N)
for a, b in spans: duck[max(0, int((a - .15) * SR)):int((b + .25) * SR)] = .36
from scipy.ndimage import uniform_filter1d
duck = uniform_filter1d(duck, int(.25 * SR))
M *= duck[:, None]; fxd = 1 - (1 - duck) * .5
mix = M * 1.0 + FX * .6 * fxd[:, None] + AMB * fxd[:, None] + VO * .72
for c in range(2): mix[:, c] = limit(mix[:, c], .95)
mix = mix / max(1e-9, np.abs(mix).max()) * .89
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix.astype(np.float32), SR)
def rms(x): return round(float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)), 1)
print('mix', mix.shape, 'music', rms(M), 'fx', rms(FX * .6), 'vo', rms(VO * .72))
