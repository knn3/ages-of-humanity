# SIM-04 visual check: seams in the sky over a people breaking out, a beacon over one asking to be kept; then the Beyond the Glass
# epilogue with the world's code as the last message
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'glass.png'
SRC = open(pathlib.Path(__file__).with_name('sim04.py')).read()
SETUP = open(pathlib.Path(__file__).with_name('sim02.py')).read().split("SETUP = r'''")[1].split("'''")[0]
HAND = SRC.split("HAND = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP); await pg.evaluate(HAND)
    x = await pg.evaluate("""() => { const A = window.__aoh, W = A.W, S = W.sim; A.simTick(.1); const cs = W.civs.filter(c => c.alive).sort((a, b) => a.x - b.x);
      S.out[cs[0].id] = 'break'; S.out[cs[1].id] = 'save'; S.bp = .85; S.sp = .6; A.setZoom(1); A.V.camTarget = null; A.V.cam = cs[0].x - A.V.vw * .5; A.render(); scrollTo(0, 0); return 1; }""")
    await pg.keyboard.press('Space'); await pg.wait_for_timeout(1200); await pg.keyboard.press('Space')
    r = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    await pg.screenshot(path=OUT.replace('.png', '_map.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await pg.evaluate("() => { const A = window.__aoh, W = A.W, a = W.fates.active.find(a => a.id === 'simulation'); a.t0 = W.simTime - A.FATES.simulation.span - 2; W.sim.bp = 1; A.fateTick(1); }")
    await pg.wait_for_timeout(2600); await pg.screenshot(path=OUT)
    await b.close()
asyncio.run(m())
