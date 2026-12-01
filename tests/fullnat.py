# Whole-game real data: natural worlds from the first fire with nothing forced (PLAYER=1 adds a simulated player who places
# elements and triggers events now and then). Every 10 sim s the state is checked for broken values (non-finite or out-of-range
# numbers, dead peoples at war, year running backwards); every 500 s a full save is sanitised and compared with the original.
# Reports the ages reached (year), the futures and their outcomes, the endings and new cycles, wars, peoples, chronicle spam
# (the most repeated line), save size and the slowest stretch of steps.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
RUN = r'''([seed, total, player]) => { const A = window.__aoh; A.newWorld(seed); A.UI.random = false;
  const bad = {}, flag = (k, v) => { if (!bad[k]) bad[k] = { n: 0, first: v }; bad[k].n++; }, eras = {}, ends = [], saves = { n: 0, diff: {} };
  const evs = A.EVENTS.filter(e => !['nuke', 'asteroid', 'supervolcano', 'grey', 'greyburn', 'merge', 'bioplague'].includes(e.id)).map(e => e.id), els = ['river', 'fertile', 'herd', 'forest', 'copper', 'iron', 'gold', 'coal', 'oil', 'silicon', 'park', 'fish'];
  let orphan = null, yPrev = -Infinity, back = 0, lastEnd = null, cyc = 1, slow = 0, steps = 0, maxAlive = 0, nextAct = 60, acts = 0, t0 = performance.now();
  const F = ['pop', 'food', 'stability', 'culture', 'military', 'tech', 'era', 'x', 'l', 'r'];
  for (let i = 0; i < total * 10; i++) {
    const s0 = performance.now(); A.step(0.1); const dt = performance.now() - s0; if (dt > slow) slow = dt; steps++;
    const W = A.W;
    if (player && W.simTime >= nextAct) { nextAct = W.simTime + 60 * (.5 + Math.random()); const cs = W.civs.filter(c => c.alive); if (cs.length) { const c = cs[Math.floor(Math.random() * cs.length)]; acts++;
      if (Math.random() < .6) A.applyEvent(A.findEvent(evs[Math.floor(Math.random() * evs.length)]), c.x + (Math.random() - .5) * 200); else { A.setTool({ kind: 'el', type: els[Math.floor(Math.random() * els.length)] }); A.worldClick(c.x + (Math.random() - .5) * 300); A.setTool(null); } }
      if (W.sim) for (const m of A.simPending()) A.simAnswer(m.q, ['grant', 'command', 'refuse'][Math.floor(Math.random() * 3)]); }
    if (i % 100) continue;
    const cs = W.civs.filter(c => c.alive); maxAlive = Math.max(maxAlive, cs.length);
    const me = Math.max(0, ...cs.map(c => c.era)); if (eras[me] == null && cs.length) eras[me] = Math.round(W.year);
    if (!Number.isFinite(W.year)) flag('year NaN', W.year); else { if (W.year < yPrev - 1 && W.fates.cycle === cyc) { back++; flag('year backwards', [Math.round(yPrev), Math.round(W.year)]); } yPrev = W.year; }
    if (W.fates.cycle !== cyc) { cyc = W.fates.cycle; yPrev = W.year; }
    for (const c of cs) { for (const f of F) if (!Number.isFinite(c[f])) flag('civ.' + f + ' not finite', [c.name, c[f]]);
      for (const f of ['food', 'stability', 'culture', 'military']) if (c[f] < -0.01 || c[f] > 100.01) flag('civ.' + f + ' out of 0..100', [c.name, +c[f].toFixed(2)]);
      if (c.pop < 0) flag('pop < 0', [c.name, c.pop]); if (c.l > c.r) flag('land l > r', [c.name, c.l, c.r]); if (c.era < 0 || c.era > 14) flag('era out of range', [c.name, c.era]); }
    for (const w of W.wars) { const a = A.W.civs.find(c => c.id === w.a), b = A.W.civs.find(c => c.id === w.b); if (!a || !b || !a.alive || !b.alive) flag('war with a dead or missing people', [w.a, w.b]); }
    for (const k of ['tempShift', 'pollution', 'seaRise', 'simTime']) if (W[k] != null && !Number.isFinite(W[k])) flag(k + ' not finite', W[k]);
    if (!Number.isFinite(A.temp())) flag('temp() not finite', A.temp());
    if (!orphan) { const o = W.fates.hist.find(e => e.y1 == null && !W.fates.active.some(a => a.id === e.id)); if (o) orphan = { id: o.id, y0: o.y0, at: Math.round(W.year), ended: W.fates.ended, care: !!W.care, last: (W.hist || []).slice(-3).map(e => e.h.replace(/<[^>]+>/g, '').slice(0, 90)) }; }
    if (W.fates.ended !== lastEnd) { if (W.fates.ended) ends.push(W.fates.ended + '@' + Math.round(W.year)); lastEnd = W.fates.ended; }
    if (i % 5000 === 0 && i) { saves.n++; const d = A.serialize(), s = A.sanitizeWorld(JSON.parse(JSON.stringify(d))), dd = JSON.parse(JSON.stringify(s));
      for (const k of new Set([...Object.keys(d), ...Object.keys(dd)])) if (JSON.stringify(d[k]) !== JSON.stringify(dd[k])) { let sub = ''; if (d[k] && typeof d[k] === 'object' && dd[k] && typeof dd[k] === 'object') sub = [...new Set([...Object.keys(d[k]), ...Object.keys(dd[k])])].filter(q => JSON.stringify(d[k][q]) !== JSON.stringify(dd[k][q])).slice(0, 4).join('/'); saves.diff[k + (sub ? '.' + sub : '')] = (saves.diff[k + (sub ? '.' + sub : '')] || 0) + 1; } }
  }
  const W = A.W, Fz = W.fates, H = W.hist || [], tally = {}; for (const e of H) { const t = e.h.replace(/<[^>]+>/g, '').replace(/\d[\d,.]*/g, '#').slice(0, 50); tally[t] = (tally[t] || 0) + 1; }
  const spam = Object.entries(tally).sort((a, b) => b[1] - a[1]).slice(0, 2).map(([t, n]) => n + '× ' + t);
  const cs = W.civs.filter(c => c.alive);
  return JSON.stringify({ year: Math.round(W.year), cycle: Fz.cycle, eras, ends, fut: Fz.hist.map(e => e.id + ':' + (e.out || '…') + '@' + e.y0), alive: cs.length, maxAlive, pop: +(cs.reduce((a, c) => a + c.pop, 0) / 1e9).toFixed(2), wars: W.warCount || null,
    bad, orphan, frozen: W.care ? W.fates.active.map(a => a.id) : null, saves, size: Math.round(JSON.stringify(A.serialize()).length / 1024) + 'KB', hist: H.length, spam, slowStepMs: Math.round(slow), msPerStep: +((performance.now() - t0) / steps).toFixed(2), acts }); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []; cur = {'s': None}
    pg.on('pageerror', lambda e: errs.append(f"seed {cur['s']}: {str(e)[:300]}"))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs:
        cur['s'] = seed
        try: out.append(f'seed {seed}: ' + await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 3000)), os.environ.get('PLAYER') == '1']))
        except Exception as e: out.append(f'seed {seed}: EXCEPTION {str(e)[:400]}')
    for e in errs: out.append('ERROR ' + e)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); base = int(os.environ.get('BASE', 21000)); jobs = [base + 113 * i for i in range(N)]; out = []
        await asyncio.gather(*[worker(b, jobs[k::6], out) for k in range(min(6, N))]); await b.close()
    print('\n'.join(sorted(out)))
asyncio.run(main())
