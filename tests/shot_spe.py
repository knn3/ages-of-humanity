# SPE-01 visual check: ocean folk with floating towns off their coast, and engineered and uploaded people on the strip, zoomed in
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'branches.png'
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 12)
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W, V = A.V, cs = W.civs.filter(c => c.alive); const a = cs.find(c => c.trait === 'Mercantile'), L = V.lands.find(L => a.x >= L.l && a.x <= L.r); a.r = L.r - 20;
      window._o = A.speSplit(a, 'ocean'); window._e = A.speSplit(cs.find(c => c.trait === 'Curious'), 'eng'); const d = cs.find(c => c.trait === 'Devout'); d.merged = true; d.trait = 'Merged'; window._u = A.speSplit(d, 'up');
      for (let i = 0; i < 60; i++) A.step(.05); }""")
    for nm, who, z in [('ocean', '_o', 1.3), ('eng', '_e', 2.4), ('up', '_u', 2.4)]:
      await pg.evaluate(f"() => {{ const A = window.__aoh, V = A.V, c = window.{who}; A.setZoom({z}); V.camTarget = null; V.cam = ({'c.r' if nm == 'ocean' else 'c.x'}) - V.vw / 2; for (let i = 0; i < 20; i++) A.step(.05); A.render(); scrollTo(0, 0); }}")
      r = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
      await pg.screenshot(path=OUT.replace('.png', '_' + nm + '.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await b.close()
asyncio.run(m())
