# GEO-02 visual check: Snowball Earth on the strip (snow cover, frozen sea) and on the globe (ice toward the equator), against
# the same views with no ice
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'snow.png'
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 12)
    for nm, snow in [('none', 0), ('ice', .85)]:
      for view, z in [('strip', .5), ('globe', .02)]:
        await pg.evaluate(f"""() => {{ const A = window.__aoh, W = A.W, V = A.V; W.tempShift = 0; W.geo = {{ by: {{}}, veil: 0, said: 255, mon: {{}}, snow: {snow}, hold: 0, th: {{}}, deep: 0, done: 0 }}; A.setZoom({z}); V.camTarget = null; V.cam = W.civs.find(c => c.alive).x - V.vw / 2; scrollTo(0, 0); }}""")
        await pg.wait_for_timeout(1900); await pg.evaluate("() => window.__aoh.render()")
        r = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
        await pg.screenshot(path=OUT.replace('.png', f'_{view}_{nm}.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await b.close()
asyncio.run(m())
