# Occupied Earth real data: natural worlds until the Three-Sun Signal begins, then the rest unforced, ~300 sim s after the
# reservation (or the Signal's end), then a summary. python occnat.py N SUMMARY.js  (seeds 9000 + 37 i; SEEDS=a,b re-runs chosen ones;
# AFTER=steps of 0.1 s to run on after the reservation, default 3000; it stops early once an OCC-06 ending is reached)
import asyncio, os, pathlib, sys
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parents[1]; GAME = ROOT.joinpath('index.html').as_uri(); SUM = open(sys.argv[2]).read()
_CH = os.environ.get('CHROME'); LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
RUN = r'''([seed, after]) => { const A = window.__aoh; A.newWorld(seed); A.UI.random = true; for (let i = 0; i < 12000 && A.W.fates.edgeT == null; i++) A.step(0.1);
  const W = A.W; let t = 0; for (let i = 0; i < 30000; i++) { A.step(0.1); if (W.fates.active.some(a => a.id === 'threebody')) { t = 1; break; } if (W.fates.ended) break; }
  if (!t) return 'no signal';
  for (let i = 0; i < 40000 && !(W.occ && W.occ.res) && W.fates.active.some(a => a.id === 'threebody'); i++) A.step(0.1);
  for (let i = 0; i < after; i++) { A.step(0.1); if (W.occ && W.occ.fin && W.occ.fin.out && i % 50 === 0) break; } A.render(); return 'ok'; }'''
async def worker(b, seeds, out):
    pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for s in seeds:
        r = await pg.evaluate(RUN, [s, int(os.environ.get('AFTER', 3000))]); out.append(f'seed {s}: {r} {await pg.evaluate(SUM) if r == "ok" else ""}')
    if errs: out.append('ERRORS ' + ' | '.join(errs[:3]))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); out = []
        seeds = [int(x) for x in os.environ['SEEDS'].split(',')] if os.environ.get('SEEDS') else [9000 + 37 * i for i in range(int(sys.argv[1]))]
        await asyncio.gather(*[worker(b, seeds[k::6], out) for k in range(min(6, len(seeds)))]); await b.close()
    print('\n'.join(out))
asyncio.run(main())
