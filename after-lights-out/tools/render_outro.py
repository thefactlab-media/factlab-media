import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
d=Path(__file__).resolve().parent
async def main():
    (d/"f").mkdir(exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--allow-file-access-from-files"])
        pg=await b.new_page(viewport={"width":1080,"height":1920})
        await pg.goto((d/"outro.html").as_uri()); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(600)
        for i in range(120):
            await pg.evaluate(f"draw({i/30})"); await pg.screenshot(path=str(d/"f"/f"f{i:04d}.png"))
        await b.close()
asyncio.run(main())
