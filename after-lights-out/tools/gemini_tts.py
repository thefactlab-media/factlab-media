#!/usr/bin/env python3
"""Narrate a story with the Gemini API (text-to-speech) instead of Kokoro.

Usage:
  GEMINI_API_KEY=... python3 gemini_tts.py <story_dir> [--per-line] [--voice NAME] [--model NAME]

The key is read only from the GEMINI_API_KEY environment variable. Never write it to a file or the repo.

Default mode: one request for the whole story (saves free-tier quota), written to <story_dir>/gemini_voice.wav,
then split into <story_dir>/vo_ext/l<n>.wav with the repo's tools/muse_split.py (aligned against the Kokoro
reading in <story_dir>/vo/ when it exists, so run build_horror.py with STORY_TEST_FRAMES=1 first).
--per-line: one request per line, written straight to vo_ext/ (more requests, exact line boundaries).
build_horror.py then uses vo_ext/ instead of Kokoro. Exit code 2 = no key or API refused; the build falls back to Kokoro.

story.json may set "gemini_voice" (default "Achernar", a soft voice) and "gemini_style" (the reading instruction).
"""
import base64, json, os, subprocess, sys, time, urllib.error, urllib.request, wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from speech import say_like_a_person  # noqa: E402

API = "https://generativelanguage.googleapis.com/v1beta"
STYLE = ("Read this as a short horror story told late at night: a soft, quiet, slightly breathy female voice, "
         "calm and close to the microphone, slow and unhurried, with a real pause between paragraphs. "
         "Read only the story text, nothing else.")


def call(url, key, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def pick_model(key, wanted):
    if wanted: return wanted
    names = [m["name"].split("/")[-1] for m in call(f"{API}/models?pageSize=200", key).get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", []) and "tts" in m["name"]]
    if not names: sys.exit("No text-to-speech model is available for this key.")
    names.sort(key=lambda n: ("flash" not in n, "preview" in n, n))   # prefer flash, stable over preview
    return names[0]


def tts(key, model, voice, text):
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    for attempt in range(4):
        try:
            r = call(f"{API}/models/{model}:generateContent", key, body)
            part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
            rate = int(part.get("mimeType", "rate=24000").split("rate=")[-1].split(";")[0] or 24000)
            return base64.b64decode(part["data"]), rate
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:400]
            if e.code == 429 and attempt < 3:
                print("rate limited, waiting 30 s"); time.sleep(30); continue
            print(f"Gemini API error {e.code}: {msg}"); sys.exit(2)


def write_wav(path, pcm, rate):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)


def main():
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    d = Path(args[0]).resolve(); S = json.loads((d / "story.json").read_text())
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: print("GEMINI_API_KEY is not set; keep Kokoro."); sys.exit(2)
    opt = lambda flag: args[args.index(flag) + 1] if flag in args else None
    voice = opt("--voice") or S.get("gemini_voice", "Achernar")
    model = pick_model(key, opt("--model") or os.environ.get("GEMINI_TTS_MODEL"))
    style = S.get("gemini_style", STYLE)
    lines = [say_like_a_person(l["say"]) for l in S["lines"]]
    print(f"model {model}, voice {voice}")
    if "--per-line" in args:
        for n, t in enumerate(lines):
            pcm, rate = tts(key, model, voice, f"{style}\n\n{t}")
            write_wav(d / "vo_ext" / f"l{n}.wav", pcm, rate); print(f"line {n} ok")
            time.sleep(1)
        return
    pcm, rate = tts(key, model, voice, style + "\n\n" + "\n\n".join(lines))
    out = d / "gemini_voice.wav"; write_wav(out, pcm, rate)
    print(f"wrote {out} ({len(pcm) / 2 / rate:.1f} s); splitting into lines")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "librosa"], check=True)
    subprocess.run([sys.executable, str(HERE.parent.parent / "tools" / "muse_split.py"), str(out), str(d)], check=True)


if __name__ == "__main__":
    main()
