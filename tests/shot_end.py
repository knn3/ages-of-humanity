# OCC-06 visual check: Liberation (fallen wall stumps, healed land, its scene), Assimilation (the Halveri among mixed spires),
# The Zoo (the dome and visitors), Exodus (the hidden ark yard, then the ark's lens)
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
from PIL import Image
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'endings.png'
SRC = open(pathlib.Path(__file__).with_name('occ01.py')).read()
SETUP, ARRIVE = [SRC.split(k + " = r'''")[1].split("'''")[0] for k in ('SETUP', 'ARRIVE')]
STAGE = open(pathlib.Path(__file__).with_name('occ06.py')).read().split("STAGE = r'''")[1].split("'''")[0]
SHOT = r'''([x, z, day]) => { const A = window.__aoh, V = A.V; document.querySelectorAll('#modal').forEach(m => m.classList.remove('open')); document.querySelectorAll('#banner').forEach(b => b.style.display = 'none');
  V.focus = null; V.lensShip = null; A.setZoom(z); V.cam = x - V.vw / 2; V.camY = null; V.dayT = day; V.t = 4; A.updateUI(); for (let i = 0; i < 20; i++) { V.vdt = .05; A.render(); } }'''
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    cv = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    shots = []
    CLOSE = "() => { const m = document.querySelector('#modal'); if (m.classList.contains('open')) { const b = m.querySelector('[data-close]'); if (b) b.click(); } for (let i = 0; i < 3; i++) window.__aoh.render(); }"
    async def snap(x, z, day=.5, wait=4300):
      await pg.wait_for_timeout(2600); await pg.evaluate(SHOT, [x, z, day]); await pg.wait_for_timeout(wait)
      await pg.evaluate(CLOSE); await pg.wait_for_timeout(200); fn = f'{OUT}.{len(shots)}.png'; await pg.screenshot(path=fn, clip={'x': cv[0], 'y': cv[1], 'width': cv[2], 'height': cv[3]}); shots.append(fn)
    for k in ['liberation', 'assimilation', 'zoo', 'yard', 'ark']:
      await pg.evaluate(SETUP, 7311); await pg.evaluate(ARRIVE); await pg.evaluate(STAGE)
      x = await pg.evaluate("""(k) => { const A = window.__aoh, W = A.W, R = W.occ.res, F = W.occ.fin;
        if (k === 'liberation') { for (const t of W.occ.towers) A.occBurn(t, 2, 0); A.occEndTick(.1); for (let i = 0; i < 120; i++) A.occEndTick(1); return F.fallen.l; }
        if (k === 'assimilation') { F.asim = 1; A.occEndTick(.1); return W.civs.find(c => c.id === F.halv).x; }
        if (k === 'zoo') { F.zoo = 1; A.occEndTick(.1); return (R.l + R.r) / 2; }
        const c = W.civs.find(c => c.alive && c.trait === 'Curious'); W.occ.kn = { [c.id]: 2.5 }; W.occ.tech = 10; for (let i = 0; i < 80; i++) A.occEndTick(1);
        if (k === 'yard') return c.x - 90;
        F.ark = 1; A.occEndTick(.1); const sh = W.ships.find(s => s.id === F.ship); sh.t0 = W.simTime - sh.dur * .4; return sh.id; }""", k)
      if k == 'ark':
        await pg.wait_for_timeout(2600); await pg.evaluate(CLOSE)
        await pg.evaluate("(id) => { const A = window.__aoh; document.querySelectorAll('#modal').forEach(m => m.classList.remove('open')); A.shipFocus(id, true); for (let i = 0; i < 30; i++) { A.V.vdt = .05; A.render(); } }", x); await pg.wait_for_timeout(400)
        L = await pg.evaluate("() => { const L = window.__aoh.V.lens; return [L.x, L.y, L.r]; }")
        fn = f'{OUT}.{len(shots)}.png'; await pg.screenshot(path=fn, clip={'x': cv[0] + L[0] - L[2] - 60, 'y': cv[1] + L[1] - L[2] - 40, 'width': 2 * L[2] + 120, 'height': 2 * L[2] + 70}); shots.append(fn)
      else: await snap(x, .55 if k == 'zoo' else 1.5, .5)
    await b.close()
  ims = [Image.open(s) for s in shots]; w = 700; ims = [im.resize((w, int(w * im.height / im.width))) for im in ims]; h = max(im.height for im in ims[:4]); ims[4] = ims[4].resize((int(ims[4].width * h / ims[4].height), h))
  out = Image.new('RGB', (w * 2, h * 3))
  for i, im in enumerate(ims): out.paste(im, ((i % 2) * w, (i // 2) * h))
  out.save(OUT)
  import os
  if not os.environ.get('KEEP'):
    for s in shots: pathlib.Path(s).unlink()
asyncio.run(m())
