# GEO-01 visual check: the same view before and after the veil (pale sky) with spray planes over the people dimming the Sun
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'geo.png'
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 12)
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W, V = A.V, c = W.civs.find(c => c.alive && c.trait === 'Mercantile'); W.tempShift = 3; window._c = c.id; A.setZoom(.7); V.camTarget = null; V.cam = c.x - V.vw / 2; for (let i = 0; i < 10; i++) A.step(.05); A.render(); scrollTo(0, 0); }""")
    r = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    await pg.screenshot(path=OUT.replace('.png', '_before.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.id === window._c); A.geoStart(c, 'event'); W.geo.veil = .85; for (let i = 0; i < 10; i++) A.step(.05); W.geo.veil = .85; A.render(); }""")
    await pg.screenshot(path=OUT, clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await b.close()
asyncio.run(m())
