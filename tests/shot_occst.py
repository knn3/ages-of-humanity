# OCC-04 visual check: a Collaborators' mixed town, a Rebels' banner, a Smugglers' cart, a Watchers' sky-lens (at night),
# a tower on fire, and a hidden cache
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
from PIL import Image
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'stances.png'
SRC = open(pathlib.Path(__file__).with_name('occ01.py')).read()
SETUP, ARRIVE = [SRC.split(k + " = r'''")[1].split("'''")[0] for k in ('SETUP', 'ARRIVE')]
PREP = open(pathlib.Path(__file__).with_name('occ04.py')).read().split("PREP = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 7311); await pg.evaluate(ARRIVE); await pg.evaluate(PREP)
    await pg.evaluate("""() => { const A = window.__aoh, W = A.W; A.occStTick(1); const d = W.civs.find(c => c.alive && c.trait === 'Devout'); for (let i = 0; i < 3; i++) A.OCC_RUN.kneel(d);
      const w = W.civs.find(c => c.alive && c.trait === 'Warlike'); A.placeElement('cache', w.x + 40); const b = document.querySelector('#banner'); if (b) b.style.display = 'none'; }""")
    cv = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    shots = []
    for i, (who, day) in enumerate([('Devout', .5), ('Warlike', .5), ('Mercantile', .5), ('Curious', .02), ('fire', .5), ('cache', .5)]):
      await pg.evaluate("""([who, day]) => { const A = window.__aoh, W = A.W, V = A.V; let x; if (who === 'fire') { const t = W.occ.towers[0]; t.burn = W.simTime; x = t.x; } else if (who === 'cache') x = W.elements.find(e => e.type === 'cache').x; else { const c = W.civs.find(c => c.alive && c.trait === who); x = who === 'Curious' ? c.x + 70 : c.x; }
        V.focus = null; A.setZoom(who === 'cache' ? 2.2 : 1.6); V.cam = x - V.vw / 2; V.camY = null; V.dayT = day; V.t = 4; for (let i = 0; i < 20; i++) { V.vdt = .05; A.render(); } }""", [who, day])
      await pg.wait_for_timeout(300)
      fn = f'{OUT}.{i}.png'; await pg.screenshot(path=fn, clip={'x': cv[0], 'y': cv[1], 'width': cv[2], 'height': cv[3]}); shots.append(fn)
    await b.close()
  ims = [Image.open(s) for s in shots]; w = 700; ims = [im.resize((w, int(w * im.height / im.width))) for im in ims]
  out = Image.new('RGB', (w * 2, ims[0].height * 3))
  for i, im in enumerate(ims): out.paste(im, ((i % 2) * w, (i // 2) * ims[0].height))
  out.save(OUT)
  for s in shots: pathlib.Path(s).unlink()
asyncio.run(m())
