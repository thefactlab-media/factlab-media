#!/usr/bin/env python3
"""Download free CC0 3D assets for the Blender shot templates. No account or key needed.

Usage:
  python3 tools/blender_shots/assets.py <ref>              download (cached) and print the local file path
  python3 tools/blender_shots/assets.py --list <source>    list what is available

Refs (all CC0: free for monetized videos, no credit required):
  ph-model:<id>           Poly Haven realistic model (glTF)          list: --list ph-model[:word]
  ph-hdri:<id>            Poly Haven sky / lighting (.hdr)           list: --list ph-hdri[:word]
  ph-tex:<id>             Poly Haven surface texture (diff/rough/nor) list: --list ph-tex[:word]
  kenney:<pack>/<model>   Kenney cartoon low-poly model (.glb)       list: --list kenney:<pack>
  quaternius:<pack>/<file> Quaternius model, many with walk/run/wave animations (glTF/FBX)
                                                                     list: --list quaternius[:<pack>]
  a plain file path is passed through unchanged.

Files are cached in $SHOT_CACHE (default ~/.cache/shot_assets), so a second use costs nothing.
Poly Haven asks for a descriptive User-Agent; Kenney needs a browser-like session (handled here).
"""
import http.cookiejar, json, os, re, sys, urllib.request, zipfile
from pathlib import Path

CACHE = Path(os.environ.get("SHOT_CACHE", Path.home() / ".cache" / "shot_assets"))
PH_API = "https://api.polyhaven.com"
UA_PH = {"User-Agent": "factlab-shots/1.0"}
UA_WEB = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
_jar = http.cookiejar.CookieJar()
_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_jar))


def get(url, headers=UA_PH, ref=None):
    h = dict(headers)
    if ref: h["Referer"] = ref
    with _op.open(urllib.request.Request(url, headers=h), timeout=300) as r:
        return r.read()


def save(url, path, **kw):
    path = Path(path)
    if path.exists() and path.stat().st_size > 0: return path
    path.parent.mkdir(parents=True, exist_ok=True)
    data = get(url, **kw); tmp = path.with_suffix(path.suffix + ".part"); tmp.write_bytes(data); tmp.rename(path)
    return path


# ---------- Poly Haven ----------
def ph_list(kind, word=""):
    t = {"ph-model": "models", "ph-hdri": "hdris", "ph-tex": "textures"}[kind]
    d = json.loads(get(f"{PH_API}/assets?t={t}"))
    w = word.lower()
    for k, v in sorted(d.items()):
        txt = " ".join([k, v.get("name", "")] + v.get("tags", []) + v.get("categories", [])).lower()
        if w in txt: print(f"{kind}:{k}    {', '.join(v.get('categories', [])[:3])}")


def ph_model(i, res="1k"):
    f = json.loads(get(f"{PH_API}/files/{i}"))["gltf"]; res = res if res in f else sorted(f)[0]
    g = f[res]["gltf"]; d = CACHE / "ph" / "models" / i
    for rel, inc in g.get("include", {}).items(): save(inc["url"], d / rel)
    return save(g["url"], d / Path(g["url"]).name)


def ph_hdri(i, res="2k"):
    f = json.loads(get(f"{PH_API}/files/{i}"))["hdri"]; res = res if res in f else "1k"
    return save(f[res]["hdr"]["url"], CACHE / "ph" / f"{i}_{res}.hdr")


def ph_tex(i, res="2k"):
    """Saves <id>_diff.jpg, <id>_rough.jpg, <id>_nor.jpg (the names shot.py and the old common.py pbr() expect)."""
    f = json.loads(get(f"{PH_API}/files/{i}")); d = CACHE / "ph"
    for key, short in (("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor")):
        if key in f:
            r = res if res in f[key] else sorted(f[key])[0]
            fmt = "jpg" if "jpg" in f[key][r] else sorted(f[key][r])[0]
            save(f[key][r][fmt]["url"], d / f"{i}_{short}.jpg")
    return d / f"{i}_diff.jpg"


# ---------- Kenney ----------
def kenney_zip(pack):
    z = CACHE / "kenney" / f"{pack}.zip"
    if not z.exists():
        page = f"https://kenney.nl/assets/{pack}"
        get(page, UA_WEB)  # sets the session cookie the download link needs
        link = json.loads(get(f"https://kenney.nl/download-link/{('assets/' + pack).encode().hex()}", UA_WEB, page))["url"]
        save(link, z, headers=UA_WEB, ref=page)
    return z


def kenney_unpack(pack):
    d = CACHE / "kenney" / pack
    if not d.exists():
        with zipfile.ZipFile(kenney_zip(pack)) as zf: zf.extractall(d)
    return d


def kenney_models(pack):
    d = kenney_unpack(pack)
    fs = sorted(d.rglob("*.glb")) or sorted(d.rglob("*.gltf")) or sorted(d.rglob("*.fbx")) or sorted(d.rglob("*.obj"))
    return {f.stem: f for f in fs}


def kenney_packs():
    """3D packs, scraped from the kenney.nl asset pages."""
    seen = []
    for p in range(1, 15):
        try: html = get("https://kenney.nl/assets/category:3D" + (f"/page:{p}" if p > 1 else ""), UA_WEB).decode(errors="ignore")
        except Exception: break
        found = list(dict.fromkeys(s for s in re.findall(r"https://kenney\.nl/assets/([a-z0-9-]+)['\"]", html)
                                   if not s.startswith(("category", "series", "tag", "page")) and s not in seen))
        if not found: break
        seen += found
    return seen


# ---------- Quaternius ----------
def quaternius_packs():
    html = get("https://quaternius.com", UA_WEB).decode(errors="ignore")
    return sorted(set(re.findall(r"/packs/([a-z0-9]+)\.html", html)))


def _gdown():
    try: import gdown
    except ImportError:
        os.system(f"{sys.executable} -m pip install -q --break-system-packages gdown"); import gdown
    return gdown


def quaternius_files(pack):
    """{path inside the pack: google drive file id}, listed once and cached (nothing big is downloaded)."""
    idx = CACHE / "quaternius" / f"{pack}.json"
    if not idx.exists():
        html = get(f"https://quaternius.com/packs/{pack}.html", UA_WEB).decode(errors="ignore")
        m = re.search(r"https://drive\.google\.com/drive/folders/([A-Za-z0-9_-]+)", html)
        if not m: sys.exit(f"quaternius pack {pack} has no free download folder")
        fs = _gdown().download_folder(id=m.group(1), output=str(CACHE / "quaternius" / pack), quiet=True, skip_download=True)
        idx.parent.mkdir(parents=True, exist_ok=True); idx.write_text(json.dumps({f.path: f.id for f in fs}))
    return json.loads(idx.read_text())


def quaternius_models(pack):
    out = {}
    for ext in ("obj", "fbx", "gltf", "glb"):  # later (preferred) formats overwrite earlier ones
        for path in quaternius_files(pack):
            if path.lower().endswith("." + ext): out[Path(path).stem] = path
    return dict(sorted(out.items()))


def quaternius_get(pack, path):
    """Download one model file plus what it needs (glTF buffers/images, or the pack's Textures folder)."""
    files = quaternius_files(pack); d = CACHE / "quaternius" / pack; g = _gdown()
    def one(rel):
        dst = d / rel
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True); g.download(id=files[rel], output=str(dst), quiet=True)
        return dst
    f = one(path)
    if f.suffix == ".gltf":
        js = json.loads(f.read_text())
        for item in js.get("buffers", []) + js.get("images", []):
            uri = item.get("uri", "")
            if uri and not uri.startswith("data:"):
                rel = str((Path(path).parent / urllib.request.url2pathname(uri)).as_posix())
                if rel in files: one(rel)
    else:
        for rel in files:
            if "/textures/" in "/" + rel.lower(): one(rel)
    return f


# ---------- entry ----------
def fetch(ref):
    """Return a local path for a ref (see module doc). Used by shot.py too."""
    if ":" not in ref or ref.startswith("/") or os.path.exists(ref): return Path(ref)
    src, _, name = ref.partition(":")
    if src == "ph-model": return ph_model(name)
    if src == "ph-hdri": return ph_hdri(name)
    if src == "ph-tex": return ph_tex(name)
    if src in ("kenney", "quaternius"):
        pack, _, model = name.partition("/")
        ms = (kenney_models if src == "kenney" else quaternius_models)(pack)
        close = [k for k in ms if model.lower() in k.lower()]
        hit = model if model in ms else (close[0] if len(close) == 1 else None)
        if hit: return ms[hit] if src == "kenney" else quaternius_get(pack, ms[hit])
        sys.exit(f"{ref}: not found. Some models in {pack}: {', '.join(close or list(ms))[:600]}")
    sys.exit(f"unknown source in {ref}")


def main():
    import signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # quiet when piped into head
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--list":
        src, _, rest = (a[1] if len(a) > 1 else "").partition(":")
        if src.startswith("ph-"): ph_list(src, rest)
        elif src == "kenney":
            if rest: print("\n".join(f"kenney:{rest}/{m}" for m in kenney_models(rest)))
            else: print("\n".join(kenney_packs()))
        elif src == "quaternius":
            if rest: print("\n".join(f"quaternius:{rest}/{m}" for m in quaternius_models(rest)))
            else: print("\n".join(quaternius_packs()))
        else: sys.exit("--list ph-model|ph-hdri|ph-tex[:word] | kenney[:pack] | quaternius[:pack]")
        return
    print(fetch(a[0]))


if __name__ == "__main__":
    main()
