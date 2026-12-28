#!/usr/bin/env python3
"""Split one Muse voiceover file into per-line WAVs for build_story.py.

Usage: python3 tools/muse_split.py voice.mp3 story_dir
Reads story_dir/story.json (lines[].say), finds the pauses in the audio, picks the
pause that best fits each line boundary (expected from syllable counts, longer pauses
preferred), shortens pauses inside a line to 0.3 s, matches loudness, and writes
story_dir/vo_ext/l<n>.wav. build_story.py uses those files instead of Kokoro.
If story_dir/vo/l<n>.wav exist (from a Kokoro build of the same story), the split is aligned
against that reading, which is the most reliable method; otherwise it uses pauses and sentence counts.
Prints each line's time range so you can check the split.
"""
import json, re, sys
from pathlib import Path
import numpy as np, librosa, soundfile as sf

SR, HOP = 44100, 256
sys.path.insert(0, str(Path(__file__).resolve().parent / "studio"))
from speech import say_like_a_person  # noqa: E402


def syllables(text):
    words = re.findall(r"[a-zA-Z']+", say_like_a_person(text).replace("-", " "))
    return sum(max(1, len(re.findall(r"[aeiouy]+", w.lower())) - (w.lower().endswith("e") and len(w) > 3)) for w in words)


def main():
    src, d = sys.argv[1], Path(sys.argv[2])
    S = json.loads((d / "story.json").read_text()); n = len(S["lines"])
    y, _ = librosa.load(src, sr=SR)
    db = 20 * np.log10(librosa.feature.rms(y=y, frame_length=1024, hop_length=HOP)[0] + 1e-9)
    import os
    THR = float(os.environ.get('MUSE_SPLIT_THR', 38)); MINP = float(os.environ.get('MUSE_SPLIT_MIN', .15))
    quiet = db < db.max() - THR
    pauses, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            a, b = i * HOP / SR, j * HOP / SR
            if b - a >= MINP: pauses.append((a, b))
            i = j
        else: i += 1
    t0 = next((b for a, b in pauses if a < .05), 0.0)
    t1 = pauses[-1][0] if pauses and pauses[-1][1] > len(y) / SR - .05 else len(y) / SR
    refs = [d / "vo" / f"l{k}.wav" for k in range(n)]
    if all(r.exists() for r in refs):
        # align against the Kokoro reading of the same lines (vo/l<k>.wav from a Kokoro build)
        sr2, hop2, gap = 16000, 320, .3
        ra, rb, t = [], [], 0.0
        for r in refs:
            a, _ = librosa.load(r, sr=sr2); ra.append(np.concatenate([a, np.zeros(int(gap * sr2))]))
            rb.append(t + len(a) / sr2 + gap / 2); t += len(a) / sr2 + gap
        ref = np.concatenate(ra); y16 = librosa.resample(y, orig_sr=SR, target_sr=sr2)
        feat = lambda z: (lambda M: (M - M.mean(1, keepdims=True)) / (M.std(1, keepdims=True) + 1e-6))(librosa.feature.mfcc(y=z, sr=sr2, n_mfcc=20, hop_length=hop2)[1:])
        _, wp = librosa.sequence.dtw(X=feat(ref), Y=feat(y16), metric="cosine")
        wp = wp[::-1]; fr = hop2 / sr2
        cand = [p for p in pauses if p[0] > t0 + .1 and p[1] < t1 - .1]
        cut, used = [], -1
        for k in range(n - 1):
            mt = np.median(wp[np.abs(wp[:, 0] * fr - rb[k]) < fr * 1.5, 1]) * fr
            opts = [(abs((a + b) / 2 - mt) - .8 * (b - a), i) for i, (a, b) in enumerate(cand) if i > used and abs((a + b) / 2 - mt) < 1.5]
            if not opts: sys.exit(f"no pause near line break {k + 1} (~{mt:.1f}s); check the file")
            used = min(opts)[1]; cut.append(used)
        inner = cand
    else:
        inner = [p for p in pauses if p[0] > t0 + .1 and p[1] < t1 - .1 and p[1] - p[0] >= .33]
        syl = np.array([syllables(l["say"]) for l in S["lines"]], float)
        exp = t0 + (t1 - t0) * np.cumsum(syl)[:-1] / syl.sum()
        sent = [max(1, len(re.findall(r"[.?!]+(?=\s|$)", l["say"].strip()))) for l in S["lines"]]
        m = len(inner)
        if m < n - 1: sys.exit(f"only {m} pauses found for {n - 1} line breaks; check the file")
        mid = lambda c: (inner[c][0] + inner[c][1]) / 2
        tc = lambda k, c: ((mid(c) - exp[k]) / 2.5) ** 2 - 1.5 * (inner[c][1] - inner[c][0])
        INF = 1e18; dp = np.full((n - 1, m), INF); bk = np.zeros((n - 1, m), int)
        for c in range(m): dp[0, c] = tc(0, c) + (c - (sent[0] - 1)) ** 2
        for k in range(1, n - 1):
            for c in range(k, m):
                for c2 in range(k - 1, c):
                    v = dp[k - 1, c2] + (c - c2 - 1 - (sent[k] - 1)) ** 2 + tc(k, c)
                    if v < dp[k, c]: dp[k, c], bk[k, c] = v, c2
        last = [dp[-1, c] + (m - c - 1 - (sent[-1] - 1)) ** 2 for c in range(m)]
        c = int(np.argmin(last)); cut = [c]
        for k in range(n - 2, 0, -1): c = bk[k, c]; cut.append(c)
        cut = cut[::-1]
    bounds = [t0] + [x for c in cut for x in inner[c]] + [t1]
    segs = [(bounds[2 * k], bounds[2 * k + 1]) for k in range(n)]
    out_dir = d / "vo_ext"; out_dir.mkdir(exist_ok=True)
    target = .08
    for k, (a, b) in enumerate(segs):
        s = y[int(max(0, a - .05) * SR):int(min(len(y) / SR, b + .08) * SR)]
        q = 20 * np.log10(librosa.feature.rms(y=s, frame_length=1024, hop_length=HOP)[0] + 1e-9) < db.max() - THR
        keep, parts, i = int(.3 * SR / HOP), [], 0
        while i < len(q):
            if q[i]:
                j = i
                while j < len(q) and q[j]: j += 1
                ln = (j - i) if (i == 0 or j == len(q) or j - i <= keep) else keep
                parts.append(s[i * HOP:(i + ln) * HOP]); i = j
            else: parts.append(s[i * HOP:(i + 1) * HOP]); i += 1
        s = np.concatenate(parts); idx = np.where(np.abs(s) > .01)[0]; s = s[max(0, idx[0] - 800):idx[-1] + 2000]
        r = np.sqrt(np.mean(s[np.abs(s) > .01] ** 2)); s = np.clip(s * target / r, -1, 1)
        sf.write(out_dir / f"l{k}.wav", s, SR)
        print(f"line {k + 1:2d}: {a:6.2f}-{b:6.2f}s  {S['lines'][k]['say'][:60]}")


if __name__ == "__main__":
    main()
