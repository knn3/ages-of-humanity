# SIM-01 real data: natural worlds with a simulated player who acts now and then (events and elements by hand, at random peoples),
# at three paces: quiet, normal, busy. Nothing else is forced. Reports the signs counted, the stages reached, when the first
# people suspected a hand, whether the Watcher started, and save round-trips.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
PACE = {'quiet': 200, 'normal': 60, 'busy': 20}
RUN = r'''([seed, every, total, reply]) => { const A = window.__aoh; A.newWorld(seed); const W = A.W;
  const evs = A.EVENTS.filter(e => !['nuke', 'asteroid', 'supervolcano', 'landing', 'broadcast', 'grey', 'greyburn', 'merge', 'uprising', 'bioplague', 'meteor', 'sabotage', 'uproot'].includes(e.id)).map(e => e.id);
  const els = ['river', 'fertile', 'herd', 'forest', 'copper', 'iron', 'gold', 'coal', 'oil', 'silicon', 'park', 'fish'];
  let next = every * (.5 + Math.random()), firstHand = null, tries = 0;
  for (let i = 0; i < total * 10; i++) { A.step(0.1); const w = A.W;
    if (w.simTime >= next) { next = w.simTime + every * (.5 + Math.random()); const cs = w.civs.filter(c => c.alive); if (cs.length) { const c = cs[Math.floor(Math.random() * cs.length)]; tries++;
      if (Math.random() < .6) A.applyEvent(A.findEvent(evs[Math.floor(Math.random() * evs.length)]), c.x + (Math.random() - .5) * 200);
      else { A.setTool({ kind: 'el', type: els[Math.floor(Math.random() * els.length)] }); A.worldClick(c.x + (Math.random() - .5) * 300); A.setTool(null); } }
      // SIM-03: the player answers the waiting messages when it acts (none: never; grant: always grants; random: any reply)
      if (reply !== 'none' && w.sim) for (const m of A.simPending()) A.simAnswer(m.q, reply === 'grant' ? 'grant' : ['grant', 'command', 'refuse'][Math.floor(Math.random() * 3)]); }
    if (firstHand == null && w.sim && w.civs.some(c => (w.sim.st[c.id] | 0) >= 2)) firstHand = Math.round(w.year); }
  const w = A.W, S = w.sim, F = w.fates, H = w.hist || [], cnt = re => H.filter(e => re.test(e.h)).length, back = A.sanitizeWorld(JSON.parse(JSON.stringify(A.serialize())));
  const keep = w.civs.filter(c => c.alive && A.simKeeps(c));
  return JSON.stringify({ tries, n: S ? S.n : 0, k: S ? S.k : null, keep: keep.length, st: keep.map(c => c.trait.slice(0, 3) + ':' + A.simStage(c) + ':' + Math.round(A.simSeen(c))), mean: +A.simMean().toFixed(2), firstHand,
    pat: cnt(/keep a strange list/), hand: cnt(/suspect a hand behind history\.|a god moves their history|someone is meddling/), fade: cnt(/talk of a hand behind history fades/),
    watcher: F.hist.filter(e => e.id === 'simulation').map(e => e.y0 + (e.y1 ? '-' + e.y1 + ':' + e.out : '…')), ended: F.ended, top: Math.max(...w.civs.map(c => c.era)),
    // SIM-02: messages written to you, by kind (kept list) and in the chronicle; pleas that name a disaster; banners
    said: cnt(/^<b[^>]*>To you<\/b>/), kinds: S && S.msgs ? S.msgs.reduce((o, m) => (o[m.k] = (o[m.k] || 0) + 1, o), {}) : {}, named: S && S.msgs ? S.msgs.filter(m => m.k === 'plea' || m.k === 'threat').filter(m => /the (floods|droughts|cold|fire|earthquakes|plagues|fires|locusts|comets|storms|dying|poisoned|strikes|failing|falling)/.test(m.t)).length : 0,
    // SIM-03: replies by kind, trust and attitude per people, tools torn out, promises broken and kept
    ans: S && S.msgs ? S.msgs.reduce((o, m) => (o[m.a || 'open'] = (o[m.a || 'open'] || 0) + 1, o), {}) : {}, tr: keep.map(c => c.trait.slice(0, 3) + ':' + Math.round(A.simTr(c) * 100) + (A.simAtt(c) > 0 ? '+' : A.simAtt(c) < 0 ? '-' : '')), hid: S ? S.hid | 0 : 0,
    broke: cnt(/You promised to spare/), kept: cnt(/kept its word/), resist: cnt(/turn against the hand/), trust: cnt(/come to trust the hand/), silent: cnt(/silence as one/),
    // SIM-04: sides at the glass, both progresses, and whether the ending's code loads back as this world
    sides: S && S.out ? Object.values(S.out).reduce((o, k) => (o[k] = (o[k] || 0) + 1, o), {}) : {}, bp: S ? +(S.bp || 0).toFixed(2) : 0, sp: S ? +(S.sp || 0).toFixed(2) : 0,
    code: ['simulation', 'saved'].includes(F.ended) ? (() => { try { return Math.round(A.sanitizeWorld(A.parseCode(A.simCode()).world).year) === Math.round(w.year); } catch (e) { return 'bad'; } })() : null,
    saved: JSON.stringify(back.sim) === JSON.stringify(A.serialize().sim) }); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed, pace in jobs:
        out.append(f'{pace} seed {seed}: ' + await pg.evaluate(RUN, [seed, PACE[pace], float(os.environ.get('TOTAL', 3000)), os.environ.get('REPLY', 'none')]))
    if errs: out.append('ERRORS ' + ' | '.join(errs[:3]))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        jobs = [(5000 + 71 * i, pace) for pace in os.environ.get('PACES', 'quiet,normal,busy').split(',') for i in range(N)]; out = []
        await asyncio.gather(*[worker(b, jobs[k::6], out) for k in range(6)])
        await b.close()
    print('\n'.join(sorted(out)))
asyncio.run(main())
