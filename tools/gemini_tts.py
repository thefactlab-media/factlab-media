#!/usr/bin/env python3
"""Narrate a story with the Gemini API (text-to-speech) instead of Kokoro. Used by Forgelore and After Lights Out.

Usage:
  python3 tools/gemini_tts.py <story_dir> [--voice NAME] [--style TEXT] [--model NAME] [--per-line]
  python3 tools/gemini_tts.py --voices          # print the voice guide (which voice suits which story)

The key is read only from the GEMINI_API_KEY environment variable. Never print, log or commit it.

story.json sets the voice for that video: "gemini_voice" (pick from the guide for THIS story) and optionally
"gemini_style" (a one-sentence reading instruction written for this story). --voice / --style override them.

Default mode: ONE request for the whole story (the free tier allows about 10 requests a day per model and
3 a minute), written to <story_dir>/gemini_voice.wav, then split into <story_dir>/vo_ext/l<n>.wav with
tools/muse_split.py, aligned against the Kokoro reading in <story_dir>/vo/ (so run the builder once with
STORY_TEST_FRAMES=1 first). The builders use vo_ext/ instead of Kokoro when it exists.
--per-line: one request per line (exact boundaries, but uses a request per line: only if quota allows).

HOW THE PROMPT IS BUILT (Gemini TTS is not ElevenLabs): Gemini reads the prompt text literally, and its TTS models
refuse a separate system instruction ("Developer instruction is not enabled"). A style sentence placed before the
script, even one ending in a colon, was read out loud (a test on 2026-12-09: 13 s of story became 29.5 s of audio).
So the prompt uses Google's director's-notes layout, which marks where the spoken part starts:
     # AUDIO PROFILE: <who is narrating>
     ### DIRECTOR'S NOTES
     Style: <gemini_style, cleaned>.
     Only the transcript below is spoken.
     #### TRANSCRIPT
     <the script lines>
  (same test: 13.9 s, story only). The style is cleaned first: brackets, parentheses, quote marks, colons and
  "read only the text" sentences are dropped. Every [..], (..), {..}, <..> and *..* cue is stripped from the script
  lines too, and the lines that had cues are printed (remove them from story.json too, so the Kokoro timing
  reference matches).
Pauses come from punctuation only: full stops, commas, "..." and the blank line between lines.
--show-prompt prints the exact text that would be sent (no key needed, no request made).

Models are tried in order (GEMINI_TTS_MODEL or --model first). A model whose daily quota is used up is
skipped; a per-minute limit is waited out. Exit code 2 = no key, or every model refused: keep Kokoro.
"""
import base64, json, os, re, subprocess, sys, time, urllib.error, urllib.request, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "studio"))
from speech import say_like_a_person  # noqa: E402

API = "https://generativelanguage.googleapis.com/v1beta"
MODELS = ["gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview",
          "gemini-2.5-pro-preview-tts", "gemini-3.8-flash-lite-tts"]

# Prebuilt Gemini voices, with Google's one-word character, grouped by where they fit.
VOICES = {
    "after-lights-out (horror)": {
        "Enceladus": "breathy, close to the mic: confessions, whispered dread, someone alone at night",
        "Achernar": "soft: lonely or sad stories, quiet slow-burn dread",
        "Algenib": "gravelly: rural places, barns, back roads, cabins, folk horror",
        "Gacrux": "mature: old houses, churches, lighthouses, a story told as a memory",
        "Schedar": "even, flat: hospitals, motels, clinical or 'too calm' stories",
        "Vindemiatrix": "gentle: children, schools, lullaby-style creepiness",
    },
    "forgelore failure stories": {
        "Charon": "informative: classic documentary narrator",
        "Sadaltager": "knowledgeable: technical causes, investigations",
        "Gacrux": "mature: old historical disasters (1800s to 1950s)",
        "Alnilam": "firm: tense, fast build-ups, aviation and industrial accidents",
        "Algieba": "smooth: calm, respectful tone for stories with many deaths",
        "Rasalgethi": "informative: bridges, dams, buildings, public works",
    },
    "what if (funny)": {
        "Puck": "upbeat: the default funny-explainer voice",
        "Fenrir": "excitable: chaotic, escalating 'and then it gets worse' stories",
        "Sadachbia": "lively: silly everyday what-ifs (food, pets, school)",
        "Zubenelgenubi": "casual: deadpan, dry jokes, 'technically yes' answers",
        "Leda": "youthful: playful space and animal what-ifs",
        "Autonoe": "bright: cheerful 'good news, bad news' stories",
    },
    "forgelore everyday secrets": {
        "Puck": "upbeat: playful surprises",
        "Achird": "friendly: kitchen, home and everyday objects",
        "Despina": "smooth: products, brands, 'the same factory' stories",
        "Sulafat": "warm: food, comfort objects, nostalgia",
        "Iapetus": "clear: physics and how-it-works explanations",
        "Laomedeia": "upbeat: gadgets, cars, tech",
    },
}

STYLES = {
    "horror": ("Read aloud as a short horror story told late at night, quiet, calm and close to the microphone, "
               "slow and unhurried, with a real pause between paragraphs"),
    "forgelore": ("Read aloud as a short documentary narration, clear, confident and natural, like a person telling "
                  "a true story they find fascinating, with a short pause between paragraphs"),
}

CUE = re.compile(r"\[[^\]]*\]|\([^)]*\)|\{[^}]*\}|<[^>]*>")


def strip_cues(text):
    """Remove ElevenLabs-style stage directions: [whispering], (pause), {laughs}, <break/>, *sighs*."""
    out = CUE.sub(" ", text)
    out = re.sub(r"\*+[^*]*\*+", " ", out)
    out = re.sub(r"\s+([,.!?;:])", r"\1", out)
    return re.sub(r"\s{2,}", " ", out).strip()


def style_notes(style):
    """The reading direction as one plain sentence for the DIRECTOR'S NOTES (no brackets, quotes or colons)."""
    s = strip_cues(style)
    s = re.sub(r"[\"\u201c\u201d\u2018\u2019]|(?<![A-Za-z])'|'(?![A-Za-z])", "", s)  # quote marks, keep apostrophes
    keep = [x for x in re.split(r"(?<=[.!?])\s+", s)
            if x.strip() and not re.match(r"(?i)\s*(read|say|speak) only\b|\s*(do not|don't|never) read\b", x)]
    s = " ".join(keep).replace(":", ",").replace(";", ",")
    s = re.sub(r"[.!?]+\s+", ", ", s).strip().rstrip(" .,!?")
    s = re.sub(r"(?i)^(read|say|speak|narrate)( this| the)?( story| script| text| narration)?( out)?( aloud)?( like| as| in)?\s*",
               "", s)  # "Read aloud as a horror story, slow" -> "a horror story, slow"
    return s[:1].upper() + s[1:] if s else ""


PROFILES = {  # the AUDIO PROFILE line: who is narrating, per channel
    "horror": "a narrator telling a short horror story late at night",
    "whatif": "a lively, funny narrator telling a short what-if science story",
    "forgelore": "a documentary narrator telling a short true story",
}


def channel(d):
    s = str(d)
    return "horror" if "after-lights-out" in s else "whatif" if "what-if" in s else "forgelore"


def build_prompt(style, lines, chan="forgelore"):
    """Google's director's-notes layout: the model reads only what follows #### TRANSCRIPT."""
    notes = style_notes(style)
    head = f"# AUDIO PROFILE: {PROFILES[chan]}\n\n### DIRECTOR'S NOTES\n"
    if notes: head += f"Style: {notes}.\n"
    head += "Only the transcript below is spoken.\n\n#### TRANSCRIPT\n"
    return head + "\n\n".join(lines)


def call(url, key, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def available(key):
    try:
        return {m["name"].split("/")[-1] for m in call(f"{API}/models?pageSize=200", key).get("models", [])
                if "generateContent" in m.get("supportedGenerationMethods", []) and "tts" in m["name"]}
    except Exception as e:  # listing failed: just try the known names
        print(f"could not list models ({e}); trying the known ones")
        return set(MODELS)


def tts(key, models, voice, text):
    """Try each model in turn. Returns (pcm, rate, model) or exits with code 2."""
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    for model in list(models):
        for attempt in range(3):
            try:
                r = call(f"{API}/models/{model}:generateContent", key, body)
                part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
                raw = base64.b64decode(part["data"])
                if raw[:4] == b"RIFF":  # some models return a WAV file, others raw 16-bit PCM
                    import io
                    with wave.open(io.BytesIO(raw)) as w:
                        return w.readframes(w.getnframes()), w.getframerate(), model
                rate = int(part.get("mimeType", "rate=24000").split("rate=")[-1].split(";")[0] or 24000)
                return raw, rate, model
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="replace")
                if e.code == 429 and "per minute" in msg and attempt < 2:
                    print(f"{model}: per-minute limit, waiting 45 s"); time.sleep(45); continue
                why = "daily quota used up" if e.code == 429 else f"error {e.code}"
                print(f"{model}: {why}; trying the next model"); break
            except (KeyError, IndexError, urllib.error.URLError, TimeoutError) as e:
                print(f"{model}: no audio ({type(e).__name__}); trying the next model"); break
        models.remove(model)
    print("Every Gemini voice model refused (quota or API error): keep the Kokoro voice."); sys.exit(2)


def write_wav(path, pcm, rate):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)


def trim_spoken_instructions(d):
    """Some models read the style instruction aloud before the script; the split then puts it all in line 1.
    If line 1 is far longer than the Kokoro reading of it, cut its start at a pause so the rest fits."""
    import numpy as np, soundfile as sf
    l0, k0 = d / "vo_ext" / "l0.wav", d / "vo" / "l0.wav"
    if not (l0.exists() and k0.exists()): return
    a, sr = sf.read(l0); kd = sf.info(str(k0)).duration; du = len(a) / sr
    if a.ndim > 1: a = a.mean(axis=1)
    if du < max(2.2 * kd, kd + 3): return
    hop = int(sr * .02); rms = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
    quiet = rms < max(rms.max() * .03, 1e-4); pauses, run = [], 0  # (pause length, where speech resumes)
    for i, q in enumerate(quiet):
        if q: run += 1
        else:
            if run >= 12: pauses.append((run, i * hop))  # a pause of 0.24 s or more
            run = 0
    # the switch from instructions to script is the longest pause that leaves a plausible line length
    good = [p for p in pauses if .9 * kd <= (len(a) - p[1]) / sr <= 2.6 * kd]
    if not good: return
    c = max(good)[1]
    sf.write(l0, a[max(0, c - int(.05 * sr)):], sr)
    print(f"WARNING: line 1 was {du:.1f} s (the Kokoro reading is {kd:.1f} s): the model seems to have read the style "
          f"instruction aloud. Cut the first {c / sr:.1f} s; line 1 is now {(len(a) - c) / sr:.1f} s. Check it.")


def main():
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    if args[0] == "--voices":
        for group, vs in VOICES.items():
            print(f"\n{group}:")
            for n, desc in vs.items(): print(f"  {n:13s} {desc}")
        return
    d = Path(args[0]).resolve(); S = json.loads((d / "story.json").read_text())
    opt = lambda flag: args[args.index(flag) + 1] if flag in args else None
    chan = channel(d); horror = chan == "horror"
    voice = opt("--voice") or S.get("gemini_voice") or ("Achernar" if horror else "Charon")
    style = opt("--style") or S.get("gemini_style") or STYLES["horror" if horror else "forgelore"]
    lines = []
    for n, l in enumerate(S["lines"]):
        t = strip_cues(say_like_a_person(l["say"]))
        if t != say_like_a_person(l["say"]).strip():
            print(f"NOTE: removed stage directions from line {n + 1} (Gemini would read them aloud); remove them from story.json too")
        lines.append(t)
    if "--show-prompt" in args:
        print(f"voice {voice}\n---\n{build_prompt(style, lines, chan)}\n---"); return
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: print("GEMINI_API_KEY is not set; keep Kokoro."); sys.exit(2)
    first = [m for m in (opt("--model"), os.environ.get("GEMINI_TTS_MODEL")) if m]
    have = available(key)
    models = list(dict.fromkeys(first + [m for m in MODELS if m in have] + sorted(have - set(MODELS))))
    print(f"style: {style_notes(style)}")
    print(f"voice {voice}; models to try: {', '.join(models)}")
    if "--per-line" in args:
        (d / "vo_ext").mkdir(exist_ok=True)
        for n, t in enumerate(lines):
            pcm, rate, model = tts(key, models, voice, build_prompt(style, [t], chan))
            write_wav(d / "vo_ext" / f"l{n}.wav", pcm, rate); print(f"line {n} ok ({model})")
            time.sleep(21)  # free tier: 3 requests a minute
        return
    pcm, rate, model = tts(key, models, voice, build_prompt(style, lines, chan))
    out = d / "gemini_voice.wav"; write_wav(out, pcm, rate)
    print(f"wrote {out} ({len(pcm) / 2 / rate:.1f} s, model {model}, voice {voice}); splitting into lines")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "librosa"], check=True)
    subprocess.run([sys.executable, str(ROOT / "tools" / "muse_split.py"), str(out), str(d)], check=True)
    trim_spoken_instructions(d)


if __name__ == "__main__":
    main()
