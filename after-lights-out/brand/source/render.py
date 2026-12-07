import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
d = Path(__file__).resolve().parent

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        for name, w, h in (("profile", 800, 800), ("banner", 2560, 1440)):
            pg = await b.new_page(viewport={"width": w, "height": h})
            await pg.goto((d / "brand.html").as_uri()); await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(600); await pg.evaluate(f"render('{name}')")
            await pg.locator("#c").screenshot(path=str(d / f"{name}.png"))
        await b.close()
asyncio.run(main())
