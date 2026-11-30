# NGT-01 visual check: the Forecast's banner, the countdown in the header and the Futures panel, and the chronicle lines
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'forecast.png'
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 12)
    await pg.evaluate("() => { const A = window.__aoh; A.startFate('longnight', 'event'); A.fateTick(1); A.updateUI(); scrollTo(0, 0); }")
    await pg.wait_for_timeout(700); await pg.screenshot(path=OUT, clip={'x': 0, 'y': 0, 'width': 1400, 'height': 520})
    await pg.evaluate("() => document.querySelector('#log').scrollIntoView()"); await pg.wait_for_timeout(200)
    r = await pg.evaluate("(() => { const r = document.querySelector('#log').getBoundingClientRect(); return [r.left, r.top, r.width, Math.min(r.height, 420)]; })()")
    await pg.screenshot(path=OUT.replace('.png', '_log.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await b.close()
asyncio.run(m())
