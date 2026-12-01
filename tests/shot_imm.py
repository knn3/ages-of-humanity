# IMM-01 visual check: a people a third of the way to ageless (gold halos over the ageless walkers) close up, and the page with the
# Futures panel showing the share of humanity that no longer ages
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'ageless.png'
SETUP = open(pathlib.Path(__file__).with_name('imm01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP)
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W, V = A.V; A.startFate('immortal', 'event'); A.immTick(1); const cs = W.civs.filter(c => c.alive); cs.forEach((c, i) => { W.imm.no[c.id] = 0; W.imm.k[c.id] = [.35, .9, .1, .6][i % 4]; });
      for (let i = 0; i < 4; i++) A.immTick(1); scrollTo(0, 0); V.focus = null; A.setZoom(2.2); V.cam = cs[0].x - V.vw / 2; A.updateUI(); A.render(); }""")
    await pg.wait_for_timeout(900)
    r = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    await pg.screenshot(path=OUT.replace('.png', '_close.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await pg.screenshot(path=OUT.replace('.png', '_page.png'), full_page=False)
    await b.close()
asyncio.run(m())
