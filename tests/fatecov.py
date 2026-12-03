# FND-08 fate coverage: many natural worlds from the first fire, nothing forced (PLAYER=1 adds the simulated player of fullnat.py,
# which the Watcher needs). For each future: in how many worlds it began, how it closed (ending, faded, halted…), the endings
# reached (every cycle), how many began while history was still open (no ending yet: only those can reach their own), and its highest pressure in worlds where it never began. Prints a table and the futures never seen.
import asyncio, json, os, pathlib, sys
from collections import Counter, defaultdict
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
RUN = r'''([seed, total, player]) => { const A = window.__aoh; A.newWorld(seed); A.UI.random = false;
  const evs = A.EVENTS.filter(e => !['nuke', 'asteroid', 'supervolcano', 'grey', 'greyburn', 'merge', 'bioplague'].includes(e.id)).map(e => e.id), els = ['river', 'fertile', 'herd', 'forest', 'copper', 'iron', 'gold', 'coal', 'oil', 'silicon', 'park', 'fish'];
  const ids = Object.keys(A.FATES), pmax = {}, ends = [], hist = []; let lastEnd = null, cyc = 1, nextAct = 60;
  const grab = () => { for (const e of A.W.fates.hist) hist.push({ id: e.id, out: e.y1 == null ? 'open' : e.out || 'faded', y: e.y0, why: (A.W.fates.active.find(a => a.id === e.id) || {}).why }); };
  for (let i = 0; i < total * 10; i++) { A.step(0.1); const W = A.W;
    if (player && W.simTime >= nextAct) { nextAct = W.simTime + 60 * (.5 + Math.random()); const cs = W.civs.filter(c => c.alive); if (cs.length) { const c = cs[Math.floor(Math.random() * cs.length)];
      if (Math.random() < .6) A.applyEvent(A.findEvent(evs[Math.floor(Math.random() * evs.length)]), c.x + (Math.random() - .5) * 200); else { A.setTool({ kind: 'el', type: els[Math.floor(Math.random() * els.length)] }); A.worldClick(c.x + (Math.random() - .5) * 300); A.setTool(null); } }
      if (W.sim) for (const m of A.simPending()) A.simAnswer(m.q, ['grant', 'command', 'refuse'][Math.floor(Math.random() * 3)]); }
    if (i % 50) continue;
    if (W.fates.cycle !== cyc) { cyc = W.fates.cycle; }
    for (const id of ids) pmax[id] = Math.max(pmax[id] || 0, W.fates.p[id] || 0);
    if (W.fates.ended !== lastEnd) { if (W.fates.ended) ends.push([W.fates.ended, Math.round(W.year)]); lastEnd = W.fates.ended; }
    // a future that begins after the world has reached an ending cannot reach its own: note which began while history was still open
    for (const e of W.fates.hist) if (e.open == null) e.open = W.fates.ended ? 0 : 1; }
  // F.hist survives new cycles (riseAgain keeps it), so it holds every future of the world
  const W = A.W; return JSON.stringify({ fut: W.fates.hist.map(e => [e.id, e.y1 == null ? 'open' : e.out || 'faded', e.open | 0]), ends, pmax: Object.fromEntries(ids.map(k => [k, +pmax[k].toFixed(2)])), cycle: W.fates.cycle, year: Math.round(W.year), top: Math.max(...W.civs.map(c => c.era)) }); }'''
async def worker(b, jobs, out, errs):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850})
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs:
        try: out.append((seed, json.loads(await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 4000)), os.environ.get('PLAYER') == '1']))))
        except Exception as e: errs.append(f'seed {seed}: {str(e)[:200]}')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); base = int(os.environ.get('BASE', 31000)); jobs = [base + 127 * i for i in range(N)]; out = []; errs = []
        await asyncio.gather(*[worker(b, jobs[k::6], out, errs) for k in range(min(6, N))]); await b.close()
    ids = list(out[0][1]['pmax'].keys()) if out else []
    began, early, outs, pm = Counter(), Counter(), defaultdict(Counter), defaultdict(list)
    for seed, r in out:
        seen = set()
        for i, o, op in r['fut']: outs[i][o] += 1; seen.add(i); early[i] += op
        for i in seen: began[i] += 1
        for i in ids:
            if i not in seen: pm[i].append(r['pmax'][i])
    ends = Counter(e for _, r in out for e, y in r['ends']); first = sorted(r['ends'][0][1] for _, r in out if r['ends'])
    if os.environ.get('RAW'): [print(s, json.dumps(r)) for s, r in sorted(out)]
    print(f'{len(out)} worlds ({"player" if os.environ.get("PLAYER") == "1" else "natural"}), {os.environ.get("TOTAL", 4000)} sim s each; median top era {sorted(r["top"] for _, r in out)[len(out) // 2] if out else "-"}')
    print(f'first ending: {len(first)} of {len(out)} worlds, median year {first[len(first) // 2] if first else "-"}')
    print(f'{"future":12} {"worlds":>6} {"open":>5}  outcomes                          best pressure where it never began (median/max)')
    for i in ids:
        q = sorted(pm[i]); med = q[len(q) // 2] if q else None
        print(f'{i:12} {began[i]:6} {early[i]:5}  {", ".join(f"{k} {v}" for k, v in outs[i].most_common()):34}  {"" if med is None else f"{med:.2f} / {q[-1]:.2f}"}')
    print('endings:', ', '.join(f'{k} {v}' for k, v in ends.most_common()))
    miss = [i for i in ids if not began[i]]
    print('never began:', ', '.join(miss) if miss else 'none')
    print('errors:', errs[:5] if errs else 'none')
asyncio.run(main())
