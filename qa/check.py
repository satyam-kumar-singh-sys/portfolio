"""Browser check for the built pages in site/.
Loads index.html and heatmap.html at desktop and mobile widths, and reports
JavaScript errors and horizontal overflow. Screenshots go to qa/out/.

Setup once:  pip install -r qa/requirements.txt && python3 -m playwright install chromium
Run:         python3 qa/check.py
"""
import asyncio, pathlib
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = pathlib.Path(__file__).resolve().parent / "out"
PAGES = ["index.html", "heatmap.html"]
VIEWPORTS = [({"width": 1280, "height": 860}, "desktop"), ({"width": 390, "height": 844}, "mobile")]


async def main():
    OUT.mkdir(exist_ok=True)
    problems = 0
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for name in PAGES:
            for vp, tag in VIEWPORTS:
                page = await browser.new_page(viewport=vp)
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                await page.goto((SITE / name).as_uri())
                await page.wait_for_timeout(400)
                overflow = await page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                shot = OUT / f"{name.replace('.html', '')}-{tag}.png"
                await page.screenshot(path=str(shot), full_page=True)
                status = "ok" if not errors and not overflow else "CHECK"
                problems += status != "ok"
                print(f"{status:5} {name:14} {tag:8} errors={len(errors)} overflow={overflow} -> {shot.name}")
                for e in errors:
                    print("      ", e)
                await page.close()
        await browser.close()
    print("done:", "all clear" if not problems else f"{problems} page(s) to check")


asyncio.run(main())
