# OCC-06 balance: staged occupations behind the reservation with random characters, then the real simulation runs on (nothing
# forced) until one of the four endings comes. python occrace.py N [MAXSTEPS]; prints each world's ending and the tally.
import asyncio, json, os, pathlib, sys, collections
from playwright.async_api import async_playwright
_src = pathlib.Path(__file__).parent.joinpath('occ01.py').read_text(); exec(_src[:_src.index('async def main')].split('results = []')[0]); exec("SETUP" + _src.split('\nSETUP', 1)[1].split('async def main')[0])
RUN = r'''([seed, max]) => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); const T = ['Devout', 'Warlike', 'Mercantile', 'Curious'];
  let s = (seed * 2654435761) >>> 0; const rnd = () => { s = (s ^ (s << 13)) >>> 0; s = (s ^ (s >>> 17)) >>> 0; s = (s ^ (s << 5)) >>> 0; return s / 4294967296; }; cs.forEach(c => c.trait = T[(rnd() * 4) | 0]);
  W.fates.ended = null; A.reachEnding('occupation'); for (const a of [...W.fates.active]) A.endFate(a.id, 'faded'); W.fates.ended = 'occupation'; W.fates.lastStart = W.simTime + 1e9;
  let i = 0; for (; i < max && !(W.occ.fin && W.occ.fin.out); i++) A.step(0.1); const F = W.occ.fin || {};
  return JSON.stringify({ out: F.out || null, t: Math.round(i / 10), st: cs.map(c => c.trait[0]).join(''), burnt: W.occ.burnt || 0, tech: Math.round(W.occ.tech || 0), asim: +(F.asim || 0).toFixed(2), zoo: +(F.zoo || 0).toFixed(2), ark: +(F.ark || 0).toFixed(2), ended: W.fates.ended }); }'''
async def worker(b, seeds, out):
    pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for s in seeds:
        await pg.evaluate(SETUP, s); await pg.evaluate(ARRIVE); out.append((s, json.loads(await pg.evaluate(RUN, [s, int(sys.argv[2]) if len(sys.argv) > 2 else 20000]))))
    if errs: out.append(('ERR', errs[:3]))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); out = []; seeds = [7000 + 53 * i for i in range(int(sys.argv[1]))]
        await asyncio.gather(*[worker(b, seeds[k::6], out) for k in range(min(6, len(seeds)))]); await b.close()
    for s, r in out: print(s, r)
    print(collections.Counter(r['out'] for s, r in out if isinstance(r, dict)))
asyncio.run(main())
