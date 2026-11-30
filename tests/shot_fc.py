# FC-01 visual check: the envoy over the people that heard the greeting first (strip, at night) beside the galaxy view with the
# community's home marked and its right-click info open
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'contact.png'
T = pathlib.Path(__file__).with_name('fc01.py').read_text()
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
READY = T.split("READY = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 13); await pg.evaluate(READY)
    await pg.evaluate("() => { const A = window.__aoh, W = A.W, V = A.V; A.startFate('contact', 'event'); scrollTo(0, 0); V.focus = null; A.setZoom(1.2); A.render(); const by = W.civs.find(c => c.id === W.fc.by); V.cam = by.x - 120 - V.vw / 2; A.render(); }")
    await pg.wait_for_timeout(1500)
    r = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    await pg.screenshot(path=OUT.replace('.png', '_strip.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await pg.evaluate("() => { const A = window.__aoh; A.setZoom(.00002); A.render(); }")
    await pg.wait_for_timeout(3500)
    await pg.evaluate("""() => { const A = window.__aoh, V = A.V; A.render(); const q = V.orbPicks.find(q => q.kind === 'fchome'), cv = document.querySelector('#world'), rc = cv.getBoundingClientRect();
      cv.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true, clientX: rc.left + q.x, clientY: rc.top + q.y, button: 2 })); }""")
    await pg.wait_for_timeout(300)
    await pg.screenshot(path=OUT.replace('.png', '_gal.png'), clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]})
    await b.close()
asyncio.run(m())
