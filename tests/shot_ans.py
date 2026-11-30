# SIM-03 visual check: the Futures panel's answer button and the Messages to you dialog with its replies
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'answer.png'
SRC = open(pathlib.Path(__file__).with_name('sim02.py')).read()
SETUP, RUN = SRC.split("SETUP = r'''")[1].split("'''")[0], SRC.split("RUN = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP); await pg.evaluate(RUN, [40, 60])
    await pg.evaluate("() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive); W.sim.rec[c.id].dn = 2; W.sim.rec[c.id].dis = 'flood'; A.simSay(c); A.updateUI(); scrollTo(0, 0); }")
    await pg.screenshot(path=OUT.replace('.png', '_panel.png'), clip={'x': 0, 'y': 0, 'width': 700, 'height': 420})
    await pg.click('#simAns'); await pg.wait_for_timeout(300)
    await pg.screenshot(path=OUT)
    await b.close()
asyncio.run(m())
