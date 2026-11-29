# OCC-05 visual check: a levy ship under the Hevari banner in the lens (violet), one whose banner was torn down by a mutiny,
# the chronicle with banner-ship lines, and a Hevari labour world's close-up
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
from PIL import Image
G = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'client.png'
SRC = open(pathlib.Path(__file__).with_name('occ01.py')).read()
SETUP, ARRIVE = [SRC.split(k + " = r'''")[1].split("'''")[0] for k in ('SETUP', 'ARRIVE')]
PREP = open(pathlib.Path(__file__).with_name('occ05.py')).read().split("PREP = r'''")[1].split("'''")[0]
async def m():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1400, 'height': 900})
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(G); await pg.wait_for_timeout(600); await pg.keyboard.press('Space'); await pg.evaluate(SETUP, 7311); await pg.evaluate(ARRIVE); await pg.evaluate(PREP)
    ids = await pg.evaluate("""() => { const A = window.__aoh, W = A.W; W.occ.towers.forEach(t => t.g = .7); A.cliBegin(); const cs = W.civs.filter(c => c.alive); const out = [];
      for (let i = 0; i < 3; i++) { const c = cs[i % cs.length]; c.pop = 1e7; const e = A.cliLevy(c, 'ship'); const sh = W.ships.find(s => s.id === e.ship); if (i < 2) sh.star = [9, 12][i]; sh.t0 = W.simTime - sh.dur * (.45 + .15 * i); out.push(sh.id); }
      for (const c of cs) A.cliLevy(c, true);
      const f = W.ships.find(s => s.id === out[1]); f.told = 0; const keep = W.ships; W.ships = [f]; const rnd = Math.random; Math.random = () => .1; try { A.shipTick(.001); } finally { Math.random = rnd; W.ships = keep; }
      const a = W.ships.find(s => s.id === out[2]); a.t0 = W.simTime - a.dur - 1; a.told = 3; A.shipTick(.001); const st = W.stars.find(s => s.sid === out[2]); st.pop = 3e7; for (const id of out.slice(0, 2)) { const q = W.ships.find(s => s.id === id); q.t0 -= q.dur * .2; }
      document.querySelectorAll('#banner').forEach(b => b.style.display = 'none'); return out; }""")
    cv = await pg.evaluate("(() => { const r = document.querySelector('#world').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    shots = []
    for i, k in enumerate(['hev', 'freed', 'world', 'log']):
      await pg.evaluate("""([k, ids]) => { const A = window.__aoh, W = A.W, V = A.V; V.focus = null; V.lensShip = null;
        if (k === 'hev') A.shipFocus(ids[0], true); else if (k === 'freed') A.shipFocus(ids[1], true); else if (k === 'world') A.shipFocus(ids[2], true); else { A.setZoom(1.2); }
        V.t = 3; for (let i = 0; i < 40; i++) { V.vdt = .05; A.render(); } }""", [k, ids])
      await pg.wait_for_timeout(1200 if k == 'world' else 300)
      fn = f'{OUT}.{i}.png'
      if k == 'log': await pg.locator('#log').screenshot(path=fn)
      elif k == 'world': await pg.screenshot(path=fn, clip={'x': cv[0], 'y': cv[1], 'width': cv[2], 'height': cv[3]})
      else:
        L = await pg.evaluate("() => { const L = window.__aoh.V.lens; return [L.x, L.y, L.r]; }")
        await pg.screenshot(path=fn, clip={'x': cv[0] + L[0] - L[2] - 60, 'y': cv[1] + L[1] - L[2] - 40, 'width': 2 * L[2] + 120, 'height': 2 * L[2] + 70})
      shots.append(fn)
    await b.close()
  ims = [Image.open(s) for s in shots]; w = 700; ims = [im.resize((w, int(w * im.height / im.width))) for im in ims]; h = max(im.height for im in ims[:3])
  ims[3] = ims[3].crop((0, 0, w, h)); out = Image.new('RGB', (w * 2, h * 2))
  for i, im in enumerate(ims[:3]): out.paste(im, ((i % 2) * w, (i // 2) * h))
  out.paste(ims[3], (w, h)); out.save(OUT)
  for s in shots: pathlib.Path(s).unlink()
asyncio.run(m())
