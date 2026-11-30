# NGT-02 visual check: archives on the strip (zoomed in) and the Long Night epilogue with the archives and the dark age's length
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'archives.png'
T = open(pathlib.Path(__file__).with_name('ngt02.py')).read()
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
NIGHT, FALL = T.split("NIGHT = r'''")[1].split("'''")[0], T.split("FALL = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 12); await pg.evaluate(NIGHT)
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W, V = A.V, N = W.ngt, cs = W.civs.filter(c => c.alive); for (const c of cs) N.bel[c.id] = 1; for (let i = 0; i < 300; i++) A.ngtBuild(1);
      let gx = null; for (let x = 0; x < 30000; x += 20) if (V.lands.some(L => x >= L.l + 60 && x <= L.r - 60) && !cs.some(c => x >= c.l - 200 && x <= c.r + 200)) { gx = x; break; } if (gx != null) W.elements.push({ id: 99990, type: 'archive', x: gx }); const e = W.elements.find(e => e.id === 99990) || W.elements.find(e => e.type === 'archive'); A.setZoom(2.6); V.camTarget = null; V.cam = e.x - V.vw / 2; for (let i = 0; i < 20; i++) A.step(.05); A.render(); scrollTo(0, 0); }""")
    r = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    await pg.screenshot(path=OUT.replace('.png', '_map.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await pg.evaluate(FALL); await pg.wait_for_timeout(2600); await pg.screenshot(path=OUT)
    await b.close()
asyncio.run(m())
