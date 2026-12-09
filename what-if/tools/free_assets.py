#!/usr/bin/env python3
"""Free pictures and sound effects for the "Wait, What If?" channel (no accounts, no stock footage).

PICTURES: flat cartoon icons from open emoji/icon sets, saved as SVG for scene.html.
  python3 what-if/tools/free_assets.py find-icon astronaut rocket        # search all sets
  python3 what-if/tools/free_assets.py icon openmoji:astronaut <story>/img/astronaut.svg
Sets (licence -> what to do):
  openmoji            CC BY-SA 4.0  outlined, closest to the channel look. Credit "Emoji: OpenMoji (CC BY-SA 4.0)"
  fluent-emoji-flat   MIT           Microsoft Fluent Emoji, flat colour. No credit needed (list it in credits.txt)
  noto                Apache-2.0    Google Noto Emoji. No credit needed (list it in credits.txt)
  twemoji             CC BY 4.0     Twitter emoji. Credit "Emoji: Twemoji (CC BY 4.0)"

SOUNDS: real recorded and designed effects, CC0 (no credit needed; list them in credits.txt).
  python3 what-if/tools/free_assets.py find-sfx boing crowd laugh
  python3 what-if/tools/free_assets.py sfx sfxmint:cartoon-boing-01 <story>/sfx/boing.wav
  python3 what-if/tools/free_assets.py sfx fastmotion:move-spring <story>/sfx/spring.wav
Packs:
  sfxmint     CC0  ~295 downloadable effects (cartoon boing/bonk/pop/slide whistle/splat/squeak/tiptoe, clown horn,
                   crowd laughter/ooh/groan/boo/applause/cheer, hiccup, laugh, pre-sneeze, dun-dun-dun, tada,
                   game-show win, crying, angelic choir...) from huggingface.co/datasets/flreey/sfxmint-cc0-sound-effects
  fastmotion  CC0  320 motion-design effects (whooshes, pops, impacts, boing, bonk, womp, risers, shimmers)
                   from npm @fastmotion/sfx
Anything missing (fart, burp, sad trombone, record scratch...): search Openverse audio (CC0 / CC BY only, see
DAILY_ROUTINE.md), make it with Earshot, or use what-if/tools/cartoon_sfx.py.
Outputs are converted to 44.1 kHz mono WAV with ffmpeg.
"""
import io, json, re, subprocess, sys, tarfile, urllib.request
from pathlib import Path

CACHE = Path("/tmp/whatif-assets"); CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "wait-what-if/1.0"}
ICON_SETS = ["openmoji", "fluent-emoji-flat", "noto", "twemoji"]
HF = "https://huggingface.co/datasets/flreey/sfxmint-cc0-sound-effects"


def get(url, timeout=120):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def npm_tar(pkg):
    """Download and unpack an npm package once; returns its folder."""
    d = CACHE / pkg.replace("/", "_")
    if not (d / "package").exists():
        meta = json.loads(get(f"https://registry.npmjs.org/{pkg}/latest"))
        with tarfile.open(fileobj=io.BytesIO(get(meta["dist"]["tarball"], 600)), mode="r:gz") as t:
            t.extractall(d, filter="data")
    return d / "package"


def icon_set(name):
    return json.loads((npm_tar(f"@iconify-json/{name}") / "icons.json").read_text())


def find_icon(words):
    for s in ICON_SETS:
        data = icon_set(s); names = list(data["icons"]) + list(data.get("aliases", {}))
        hits = [n for n in names if all(w.lower() in n for w in words)]
        print(f"{s} ({len(hits)}): " + " ".join(f"{s}:{h}" for h in hits[:25]))


def icon(ref, out):
    s, name = ref.split(":", 1); data = icon_set(s)
    name = data.get("aliases", {}).get(name, {}).get("parent", name)
    ic = data["icons"][name]
    w, h = ic.get("width", data.get("width", 16)), ic.get("height", data.get("height", 16))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="512" height="{512 * h // w}">{ic["body"]}</svg>'
    Path(out).parent.mkdir(parents=True, exist_ok=True); Path(out).write_text(svg); print("wrote", out)


def sfxmint_files():
    f = CACHE / "sfxmint.json"
    if not f.exists():
        sib = json.loads(get("https://huggingface.co/api/datasets/flreey/sfxmint-cc0-sound-effects"))["siblings"]
        f.write_text(json.dumps([s["rfilename"][7:-4] for s in sib if s["rfilename"].startswith("sample/")]))
    return json.loads(f.read_text())


def fastmotion():
    p = npm_tar("@fastmotion/sfx"); d = json.loads((p / "sounds.json").read_text())
    return p, (d["sounds"] if "sounds" in d else list(d.values())[-1])


def find_sfx(words):
    rx = [w.lower() for w in words]
    print("sfxmint:", " ".join("sfxmint:" + n for n in sfxmint_files() if any(w in n for w in rx)))
    _, snd = fastmotion()
    for x in snd:
        txt = " ".join([x["id"], x["description"]] + x["tags"]).lower()
        if any(w in txt for w in rx): print(f"fastmotion:{x['id']}  ({x['duration']:.2f}s) {x['description'][:70]}")


def sfx(ref, out):
    pack, name = ref.split(":", 1); out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    if pack == "sfxmint":
        src = CACHE / f"sfxmint-{name}.mp3"
        if not src.exists(): src.write_bytes(get(f"{HF}/resolve/main/sample/{name}.mp3"))
    elif pack == "fastmotion":
        p, snd = fastmotion(); src = p / next(x["file"] for x in snd if x["id"] == name)
    else: sys.exit(f"unknown pack {pack}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", "44100", str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    {"find-icon": lambda: find_icon(a[1:]), "icon": lambda: icon(a[1], a[2]),
     "find-sfx": lambda: find_sfx(a[1:]), "sfx": lambda: sfx(a[1], a[2])}[a[0]]()
