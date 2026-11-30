# SPE-02 visual check: trade arcs between branches and their suppliers on the strip, in the colour of the goods
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'trade.png'
SRC = open(pathlib.Path(__file__).with_name('spe02.py')).read()
SETUP0 = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
BR = SRC.split("BR = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP0, 12); await pg.evaluate(BR)
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W, V = A.V, B = window._b, c = id => W.civs.find(c => c.id === id), w = c(B.war), e = c(B.e);
      W.elements.push({ id: 99903, type: 'oil', x: w.x }); for (let i = 0; i < 5; i++) A.speNeedTick(1); const xs = [B.o, B.e, B.u, B.war].map(id => c(id).x);
      A.setZoom(.5); V.camTarget = null; V.cam = (e.x + c(A.speNd(e).s).x) / 2 - V.vw / 2; for (let i = 0; i < 10; i++) A.step(.05); A.render(); scrollTo(0, 0); }""")
    r = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    await pg.screenshot(path=OUT, clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await b.close()
asyncio.run(m())
