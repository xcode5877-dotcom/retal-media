import asyncio
from playwright.async_api import async_playwright
FPS=30; DUR=15.0
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file:///tmp/rhe/reel.html'); await pg.wait_for_timeout(1200)
        n=int(FPS*DUR)
        for i in range(n):
            await pg.evaluate(f'render({i/FPS})')
            await pg.screenshot(path=f'frames/f{i:04d}.jpg',type='jpeg',quality=92)
        await b.close()
asyncio.run(main())
