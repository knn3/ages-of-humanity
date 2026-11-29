# SIM-01/02 visual check: peoples suspecting a hand behind history (floater, banner, Watcher panel) and writing to you (chronicle, banner)
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'sim.png'
SETUP = open(pathlib.Path(__file__).with_name('sil01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP)
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive);
      for (let i = 0; i < 30; i++) A.applyEvent(A.findEvent(['drought', 'inventor', 'flood', 'golden'][i % 4]), cs[i % cs.length].x);
      W.sim.seen[cs[0].id] = 30; A.simTick(.01); W.sim.banT = -1e9; A.simSay(cs[0]); A.simRec(cs[0]).dn = 2; A.simRec(cs[0]).dis = 'flood'; A.simSay(cs[0]); A.simRec(cs[0]).gn = 2; A.simRec(cs[0]).gift = 'inventor'; A.simSay(cs[0]);  A.selectCiv && A.selectCiv(cs[0].id);
      A.setZoom(1.6); A.V.cam = cs[0].x - 400; A.updateUI(); A.render(); }""")
    await pg.wait_for_timeout(4500)
    await pg.screenshot(path=OUT, full_page=True)
    await b.close()
asyncio.run(m())
