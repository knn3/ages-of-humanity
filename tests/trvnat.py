# TRV-01 real data: natural worlds with nothing forced. Reports the share of pair time in each border state, by character of the pair,
# changes per pair per 100 s, quick flips (a change undone within 40 s, war and plague aside), chronicle lines, wars and the save round trip.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(os.environ.get('GAME', pathlib.Path(__file__).resolve().parents[1] / 'index.html')).resolve().as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
RUN = r'''([seed, total]) => { const A = window.__aoh; A.newWorld(seed); const has = !!A.brdOf, st = [0, 0, 0, 0], tr = {}, rel = {}, prev = {}, seen = [0, 0, 0, 0], byEra = {}; let ch = 0, flips = 0, secs = 0, bad = 0;
  for (let i = 1; i <= total * 10; i++) { A.step(0.1); if (i % 20 || !has) continue; const W = A.W, cs = W.civs.filter(c => c.alive);
    for (let x = 0; x < cs.length; x++) for (let y = x + 1; y < cs.length; y++) { const a = cs[x], b = cs[y], s = A.brdOf(a, b); if (s == null) continue; secs += 2; st[s]++; seen[s] = 1;
      const war = W.wars.some(w => (w.a === a.id && w.b === b.id) || (w.a === b.id && w.b === a.id)); if (war && s) bad++;
      const R = Math.round(A.relGet(a, b) / 20) * 20; rel[R] = (rel[R] || 0) + 1; const e = Math.floor(Math.max(a.era, b.era) / 3) * 3; (byEra[e] = byEra[e] || [0, 0, 0, 0])[s]++;
      for (const c of [a, b]) { const o = c === a ? b : a, l = A.brdLevel(A.brdWish(c, o), s); (tr[c.trait] = tr[c.trait] || [0, 0, 0, 0])[l]++; }
      const k = a.id + '-' + b.id, p = prev[k], calm = !war && !A.brdIll(a) && !A.brdIll(b) && a.closed < W.simTime && b.closed < W.simTime;
      if (p && p.s !== s) { ch++; if (calm && p.calm && p.from === s && W.simTime - p.t < 40) flips++; prev[k] = { s, from: p.s, t: W.simTime, calm }; } else if (!p) prev[k] = { s, from: null, t: W.simTime, calm }; else p.calm = p.calm && calm; } }
  const W = A.W, H = W.hist || [], pc = a => { const t = a.reduce((x, y) => x + y, 0) || 1; return a.map(v => Math.round(v / t * 100)); };
  const lines = H.filter(e => /turn back every traveller|shut their gates to|drive .* from their paths|open their roads to|open their borders to each other|walk their paths in peace|as one kin|swear friendship|lasting alliance/.test(e.h)).length;
  for (const k in tr) tr[k] = pc(tr[k]); for (const k in byEra) byEra[k] = pc(byEra[k]);
  const back = has ? JSON.stringify(A.sanitizeWorld(JSON.parse(JSON.stringify(A.serialize()))).brd) === JSON.stringify(A.serialize().brd) : null;
  return JSON.stringify({ pct: pc(st), seen: seen.join(''), tr, byEra, per100: +(ch / Math.max(1, secs) * 100).toFixed(2), flips, bad, lines, hist: H.length, wars: W.warCount, top: W.topEra, civs: W.civs.filter(c => c.alive).length, year: Math.round(W.year), rel, saved: back }); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs: out.append((seed, json.loads(await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 2500))]))))
    for e in errs[:3]: print('ERROR', e)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); jobs = [5100 + 71 * i for i in range(N)]; out = []
        await asyncio.gather(*[worker(b, jobs[k::6], out) for k in range(min(6, N))]); await b.close()
    R = [r for _, r in sorted(out, key=lambda x: x[0])]
    for s, r in sorted(out, key=lambda x: x[0]): print(s, {k: v for k, v in r.items() if k not in ('rel', 'tr', 'byEra')})
    av = lambda L: [round(sum(x[i] for x in L) / len(L)) for i in range(4)] if L else None
    print('mean pct', av([r['pct'] for r in R]), '| wars', sum(r['wars'] for r in R), '| flips', sum(r['flips'] for r in R), '| all four states in', sum(r['seen'] == '1111' for r in R), 'of', len(R), '| saves ok', sum(r['saved'] is True for r in R))
    for k in sorted({k for r in R for k in r['tr']}): print('wish of', k, av([r['tr'][k] for r in R if k in r['tr']]))
    for k in sorted({int(k) for r in R for k in r['byEra']}): print('age', k, av([r['byEra'][str(k)] for r in R if str(k) in r['byEra']]))
    h = {}
    for r in R:
        for k, v in r['rel'].items(): h[int(k)] = h.get(int(k), 0) + v
    print('relations', {k: h[k] for k in sorted(h)})
    print('no errors' if len(R) == N else 'MISSING')
asyncio.run(main())
