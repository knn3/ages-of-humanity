# TRV-02 to TRV-05 real data: natural worlds with nothing forced; run it on an older build too with GAME=path. Reports, per build: wars,
# peoples alive at the end, when the leader entered each age, the mean gap in ages (leader to each other people), food, stability,
# time in each border state; and for the new build traffic, foreign-born share, shock, learning, and how often each thing was told.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(os.environ.get('GAME', pathlib.Path(__file__).resolve().parents[1] / 'index.html')).resolve().as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 24
TELL = {'cut': 'The war cuts the busy roads', 'workers': 'Workers leave', 'festival': 'A festival of the songs', 'refugees': 'Refugees from', 'shock': 'foreign ways of|strangers from .* in their streets|old ways are drowning', 'envoy': 'An envoy of .* murdered|Strangers of .* killed at|ambassador of .* assassinated', 'spy': 'A spy of', 'steal': 'secret of an invention', 'sick': 'A sickness travels', 'open': 'open their (roads|borders)|walk their paths in peace', 'ally': 'as one kin|swear friendship|lasting alliance'}
RUN = r'''([seed, total, TELL]) => { const A = window.__aoh; A.newWorld(seed); const st = [0, 0, 0, 0], age = {}, T = { f: 0, n: 0, fo: 0, foMax: 0, sh: 0, shMax: 0, m: 0, learn: 0, gap: 0, gn: 0, food: 0, stab: 0, hi: 0, same: 0, sn: 0, ext: 0, bad: 0 }; const told = {}, seenH = new Set();
  for (let i = 1; i <= total * 10; i++) { A.step(0.1); if (i % 20) continue; const W = A.W, cs = W.civs.filter(c => c.alive && !c.machine); if (!cs.length) continue; const top = Math.max(...cs.map(c => c.era));
    if (W.fates.cycle === 1) for (let e = 1; e <= top; e++) if (age[e] == null) age[e] = Math.round(W.simTime);
    if (W.fates.cycle === 1 && top < 14) { for (const c of cs) { T.gap += top - c.era; T.gn++; } if (cs.length > 1 && top > 2) { T.sn++; if (cs.every(c => c.era === top)) T.same++; } }
    for (const c of cs) { T.m++; T.food += c.food; T.stab += c.stability; if (!(c.pop > 0) || !isFinite(c.pop) || !isFinite(c.food) || !isFinite(c.tech)) T.bad++; if (A.trvFor) { const fo = A.trvFor(c), sh = A.trvShock(c); T.fo += fo; T.foMax = Math.max(T.foMax, fo); T.sh += sh; T.shMax = Math.max(T.shMax, sh); if (c._.trv) T.learn += c._.trv.learn; } }
    for (let x = 0; x < cs.length; x++) for (let y = x + 1; y < cs.length; y++) { const s = A.brdOf(cs[x], cs[y]); if (s == null) continue; st[s]++; if (A.trvF) { const f = A.trvF(cs[x], cs[y]); T.f += f; T.n++; if (f > .5) T.hi++; } } }
  const W = A.W; for (const k in TELL) told[k] = (W.hist || []).filter(e => new RegExp(TELL[k]).test(e.h)).length;
  const d = A.serialize(), b = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
  return JSON.stringify({ st, age, T, told, wars: W.warCount || 0, civs: W.civs.filter(c => c.alive).length, fell: W.civs.filter(c => !c.alive).length, top: W.topEra, ended: W.fates.hist.filter(h => h.out).length, saved: !d.trv || (JSON.stringify(d.trv) === JSON.stringify(b.trv) && JSON.stringify(d.brd) === JSON.stringify(b.brd)) }); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); pg.on('pageerror', lambda e: print('ERROR', str(e)[:300]))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs: out.append(json.loads(await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 2500)), TELL])))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); jobs = [7100 + 83 * i for i in range(N)]; R = []
        await asyncio.gather(*[worker(b, jobs[k::6], R) for k in range(min(6, N))]); await b.close()
    S = lambda k: sum(r['T'][k] for r in R); st = [sum(r['st'][i] for r in R) for i in range(4)]; t = sum(st) or 1
    print('worlds', len(R), '| wars', sum(r['wars'] for r in R), '| alive', sum(r['civs'] for r in R), '| fallen', sum(r['fell'] for r in R), '| futures ended', sum(r['ended'] for r in R), '| saves', sum(r['saved'] for r in R), '| bad numbers', S('bad'))
    print('borders %', [round(x / t * 100) for x in st], '| gap in ages', round(S('gap') / max(1, S('gn')), 2), '| all in the same age', f"{S('same') / max(1, S('sn')):.0%}", '| food', round(S('food') / S('m'), 1), '| stability', round(S('stab') / S('m'), 1))
    print('leader reaches age (sim s):', {e: round(sum(r['age'][str(e)] for r in R if str(e) in r['age']) / max(1, sum(str(e) in r['age'] for r in R))) for e in (3, 5, 7, 9, 11, 12, 13, 14)}, '| reached 14:', sum('14' in r['age'] for r in R))
    if S('n'): print('traffic', round(S('f') / S('n'), 3), 'busy', f"{S('hi') / S('n'):.0%}", '| foreign-born', f"{S('fo') / S('m'):.1%}", 'most', f"{max(r['T']['foMax'] for r in R):.0%}", '| shock', round(S('sh') / S('m'), 4), 'most', round(max(r['T']['shMax'] for r in R), 2), '| learning', f"{S('learn') / S('m'):.1%}")
    print('told (total / worlds):', {k: (sum(r['told'][k] for r in R), sum(r['told'][k] > 0 for r in R)) for k in TELL})
asyncio.run(main())
