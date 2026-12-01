# FND-08 visual check: one late-game world drawn at each step of the zoom chain (bent view with its arc bounded by the screen,
# the planet as a dot from the outer system out), as one composite image.
import asyncio, io, os, pathlib, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'fnd8.png'
VIEWS = [('bending .2', .2), ('bent .12', .12), ('globe .05', .05), ('solar system .0016', .0016), ('outer system .00011', .00011), ('galaxy .00003', .00003)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox', '--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=metal'])
        pg = await b.new_page(viewport={'width': 1200, 'height': 760}); await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        await pg.evaluate("() => { const A = window.__aoh; A.newWorld(41000); A.UI.random = false; for (let i = 0; i < 20000; i++) A.step(.1); const m = document.getElementById('modal'); if (m) m.classList.remove('open'); window.scrollTo(0, 0); }")
        tiles = []
        for name, z in VIEWS:
            # an epilogue can open at any time in a long run, and banners queued during the headless run play back: hide both
            await pg.evaluate(f"() => {{ const A = window.__aoh; A.UI.paused = true; for (const id of ['modal', 'banner']) {{ const e = document.getElementById(id); if (e) {{ e.classList.remove('open', 'show'); e.style.display = 'none'; }} }} A.V.focus = null; A.setZoom({z}); for (let i = 0; i < 6; i++) A.render(); }}")
            png = await pg.locator('#stage').screenshot(); im = Image.open(io.BytesIO(png)).convert('RGB'); im.thumbnail((600, 380))
            ImageDraw.Draw(im).text((8, 8), name, fill=(230, 200, 140)); tiles.append(im)
        await b.close()
    w, h = tiles[0].size; out = Image.new('RGB', (w * 2, h * 3))
    for i, t in enumerate(tiles): out.paste(t, ((i % 2) * w, (i // 2) * h))
    out.save(OUT); print('saved', OUT)
asyncio.run(main())
