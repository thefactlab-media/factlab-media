#!/usr/bin/env python3
"""Finish a built story: add the fixed bulb-goes-out ending, make the cover frame.
Usage: python3 finish.py story_dir out_dir slug
Writes out_dir/<slug>.mp4 and out_dir/<slug>-cover.png.  story.json may hold
"cover": {"lines": ["TITLE LINE 1", "TITLE LINE 2"], "red_line": 1, "line": 4, "offset": 3.9}
"""
import asyncio, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
story, out, slug = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3]
out.mkdir(parents=True, exist_ok=True)
S = json.loads((story / "story.json").read_text()); T = json.loads((story / "timings.json").read_text())["lines"]
mp4 = story / f"{S['file_name']}.mp4"
final = out / f"{slug}.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-i", str(HERE / "outro.mp4"), "-filter_complex",
    "[0:a]aformat=sample_rates=44100:channel_layouts=mono[a0];[1:a]aformat=sample_rates=44100:channel_layouts=mono[a1];"
    "[0:v][a0][1:v][a1]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-maxrate", "5M", "-bufsize", "10M",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)], check=True)

C = S.get("cover", {}); t = T[C.get("line", 0)][0] + C.get("offset", 1.0)
async def shot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto((story / "scene_built.html").as_uri()); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(800)
        await pg.evaluate(f"D.caps=[];draw({t})"); await pg.screenshot(path=str(story / "cover_base.png")); await b.close()
asyncio.run(shot())
im = Image.open(story / "cover_base.png").convert("RGB"); dr = ImageDraw.Draw(im)
g = Image.new("L", im.size, 0); gd = ImageDraw.Draw(g)
for y in range(1150, 1920): gd.line((0, y, 1080, y), fill=int(235 * min(1, (y - 1150) / 350)))
im.paste(Image.new("RGB", im.size, (4, 5, 6)), mask=g)
A = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"; P = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
y = 1380
for k, line in enumerate(C.get("lines", [S["file_name"].upper()])):
    size = 150
    while ImageFont.truetype(A, size).getlength(line) > 960 and size > 40: size -= 4
    f = ImageFont.truetype(A, size); dr.text(((1080 - f.getlength(line)) / 2, y), line, font=f, fill=(215, 38, 61) if k == C.get("red_line", -1) else (233, 234, 223)); y += int(size * 1.07)
f = ImageFont.truetype(P, 40); dr.text(((1080 - f.getlength("AFTER LIGHTS OUT")) / 2, 1750), "AFTER LIGHTS OUT", font=f, fill=(184, 191, 162))
im.save(out / f"{slug}-cover.png")
print("finished", final, out / f"{slug}-cover.png")
