# OCC-03 visual check: the reservation's left wall and fence by day and night, the right wall, villages under a patrol craft,
# the emptied land outside with its ruins, and the globe
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
from PIL import Image
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'reservation.png'
SRC = open(pathlib.Path(__file__).with_name('occ01.py')).read()
SETUP, ARRIVE = [SRC.split(k + " = r'''")[1].split("'''")[0] for k in ('SETUP', 'ARRIVE')]
HOLD = open(pathlib.Path(__file__).with_name('occ03.py')).read().split("HOLD = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 7311); await pg.evaluate(ARRIVE); await pg.evaluate(HOLD)
    await pg.evaluate("() => { const A = window.__aoh; for (let i = 0; i < 50; i++) A.resTick(1); A.W.civs.forEach(c => c._.sig = null); }")
    await pg.wait_for_timeout(2600)
    await pg.evaluate("() => { document.querySelector('#modal').classList.remove('open'); const b = document.querySelector('#banner'); if (b) b.style.display = 'none'; }")
    cv = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    shots = []
    for i, (where, day, z) in enumerate([('l', .5, 1.4), ('l', .02, 1.4), ('r', .5, 1.4), ('mid', .5, 1.0), ('out', .5, 1.0), ('l', .5, .12)]):
      await pg.evaluate("""([where, day, z]) => { const A = window.__aoh, W = A.W, V = A.V, R = W.occ.res; const x = where === 'l' ? R.l : where === 'r' ? R.r : where === 'mid' ? (R.l + R.r) / 2 : (W.ruins.length ? W.ruins[W.ruins.length - 1].x : R.l - 800);
        V.focus = null; A.setZoom(z); V.cam = x - V.vw / 2; V.camY = null; V.dayT = day; V.t = 3; A.render(); A.render(); }""", [where, day, z])
      await pg.wait_for_timeout(300)
      fn = f'{OUT}.{i}.png'; await pg.screenshot(path=fn, clip={'x': cv[0], 'y': cv[1], 'width': cv[2], 'height': cv[3]}); shots.append(fn)
    await b.close()
  ims = [Image.open(s) for s in shots]; w = 700; ims = [im.resize((w, int(w * im.height / im.width))) for im in ims]
  out = Image.new('RGB', (w * 2, ims[0].height * 3))
  for i, im in enumerate(ims): out.paste(im, ((i % 2) * w, (i // 2) * ims[0].height))
  out.save(OUT)
  for s in shots: pathlib.Path(s).unlink()
asyncio.run(m())
