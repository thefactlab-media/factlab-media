#!/usr/bin/env python3
"""Render still frames of a built story scene at chosen seconds, for checking before the full render.

Usage: python3 preview.py story_dir 1.5 12 30 44   -> story_dir/preview_<t>.png
Run build_story.py once with STORY_TEST_FRAMES=1 first so scene_built.html (with real timings) exists.
"""
import asyncio, sys
from pathlib import Path


async def main():
    d = Path(sys.argv[1]).resolve(); times = [float(x) for x in sys.argv[2:]]
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox", "--allow-file-access-from-files"]}
        for c in ("/usr/bin/google-chrome", "/usr/bin/chromium"):
            if Path(c).exists(): kw["executable_path"] = c; break
        b = await p.chromium.launch(**kw); pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto((d / "scene_built.html").as_uri()); await pg.wait_for_timeout(500)
        for t in times:
            await pg.evaluate(f"draw({t})"); await pg.screenshot(path=str(d / f"preview_{t:g}.png"))
        await b.close()

asyncio.run(main())
