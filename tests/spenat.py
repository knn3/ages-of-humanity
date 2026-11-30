# SPE-01 real data: natural worlds with nothing forced (random history on, no player). Reports the branches that split off (kind,
# name, from whom, year), the Branching future's runs, colony peoples that became their world's branch, how the world ended, and
# whether the branches survive a save.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
RUN = r'''([seed, total]) => { const A = window.__aoh; A.newWorld(seed); for (let i = 0; i < total * 10; i++) A.step(0.1);
  const W = A.W, S = W.spe, F = W.fates, H = W.hist || [], back = A.sanitizeWorld(JSON.parse(JSON.stringify(A.serialize())));
  const br = S ? Object.entries(S.br).map(([id, k]) => { const c = W.civs.find(c => c.id === +id), p = W.civs.find(c => c.id === S.from[id]); return k + ':' + (c ? c.name + (c.alive ? '' : '†') : '?') + '<' + (p ? p.name : '?'); }) : [];
  const when = H.filter(e => /call themselves the|found a people of their own, the|stop answering to those who still have bodies/.test(e.h)).map(e => e.y);
  return JSON.stringify({ top: Math.max(...W.civs.map(c => c.era)), br, when, branching: F.hist.filter(e => e.id === 'speciation').map(e => e.y0 + (e.y1 ? '-' + e.y1 + ':' + e.out : '…')),
    cols: (W.colonies || []).map(k => k.name + '@' + k.body + (S && S.col[k.id] ? ':' + A.speColName(k) : '')), coast: W.civs.filter(c => c.alive && A.speCoast(c) !== 0).length, ended: F.ended,
    saved: JSON.stringify(back.spe) === JSON.stringify(A.serialize().spe) }); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs: out.append(f'seed {seed}: ' + await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 3000))]))
    if errs: out.append('ERRORS ' + ' | '.join(errs[:3]))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); jobs = [7000 + 53 * i for i in range(N)]; out = []
        await asyncio.gather(*[worker(b, jobs[k::6], out) for k in range(6)]); await b.close()
    print('\n'.join(sorted(out)))
asyncio.run(main())
