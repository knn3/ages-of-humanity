# IMM-02 visual check: the young revolt against the ageless (banner, floater), with the Futures panel counting stagnant peoples and
# revolts, and a people's card showing slower progress
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'revolt.png'
SETUP = open(pathlib.Path(__file__).with_name('imm01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
ON = open(pathlib.Path(__file__).with_name('imm02.py')).read().split("ON = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP); await pg.evaluate(ON, .75)
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W, V = A.V, cs = W.civs.filter(c => c.alive); A.immRevolt(cs[1], 'empire'); W.imm.y[cs[2].id] = .6; scrollTo(0, 0); V.focus = null; A.setZoom(1.6); V.cam = cs[0].x - V.vw / 2;
      A.immRevolt(cs[0], 'reform'); A.updateUI(); A.render(); }""")
    await pg.wait_for_timeout(700)
    await pg.screenshot(path=OUT, full_page=False)
    await b.close()
asyncio.run(m())
