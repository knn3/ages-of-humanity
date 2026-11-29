# SIM-01 peoples notice you: every act of the player is a sign from nowhere, counted by kind; peoples that keep records (era >=
# SIM_ERA) count the signs (more where they struck, by character), read their archives when they reach that age, see a pattern past
# SIM_NOTE and suspect a hand past SIM_HAND (told once, a banner the first time, a mod by character); signs fade; the suspicion drives
# the Watcher future; random events do not count; card, panel; saved and sanitised.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = r'''() => { const A = window.__aoh; A.newWorld(7171); A.UI.random = false; for (let i = 0; i < 300; i++) A.step(0.1);
  const W = A.W; W.wars = []; for (const a of [...W.fates.active]) A.endFate(a.id, 'faded'); W.fates.ended = null; scrollTo(0, 0);
  const cs = W.civs.filter(c => c.alive); return JSON.stringify({ n: cs.length, era: cs.map(c => c.era) }); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        s = json.loads(await ev(SETUP))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), c = cs[0];
          const ok = [A.applyEvent(A.findEvent('drought'), c.x), A.applyEvent(A.findEvent('inventor'), c.x), A.applyEvent(A.findEvent('drought'), c.x, { random: true })];
          return JSON.stringify({ ok, n: W.sim && W.sim.n, k: W.sim && W.sim.k, seen: W.sim && Object.keys(W.sim.seen).length }); }'''))
        check('early acts are counted by kind; a random event is not; nobody keeps records yet', r['n'] == 2 and r['k']['dis'] == 1 and r['k']['gen'] == 1 and r['seen'] == 0, str(r) + ' ' + str(s['era']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, E = A.SIM.SIM_ERA, cs = W.civs.filter(c => c.alive); W.sim.n = 20;
          cs.forEach((c, i) => { c.era = i === cs.length - 1 ? E - 3 : E; c.machine = false; c.trait = i % 2 ? 'Devout' : 'Curious'; }); A.simTick(1);
          const s0 = cs.map(c => +A.simSeen(c).toFixed(2)); const c = cs[0]; A.applyEvent(A.findEvent('flood'), c.x); const s1 = cs.map(c => +A.simSeen(c).toFixed(2));
          return JSON.stringify({ s0, s1, tr: cs.map(c => c.trait), last: cs.length - 1 }); }'''))
        a, z, tr = r['s0'], r['s1'], r['tr']
        TR = {'Curious': 1.3, 'Devout': 1.2}
        arch = all(abs(a[i] - .35 * 20 * TR[tr[i]]) < .1 for i in range(len(a) - 1)) and a[-1] == 0
        check('a people reaching the age of records reads its archives: a share of every sign so far', arch, str(a))
        hit = abs(z[0] - a[0] - 1.3) < .05 and all(abs(z[i] - a[i] - .35 * TR[tr[i]]) < .05 for i in range(1, len(z) - 1)) and z[-1] == 0
        check('a sign counts in full where it struck, less as news elsewhere, by character; peoples without records see nothing', hit, str({'before': a, 'after': z}))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = A.SIM, cs = W.civs.filter(c => c.alive && A.simKeeps(c)), c = cs[0], d = cs[1]; V0 = A.V.banners.length;
          W.sim.seen[c.id] = S.SIM_NOTE + .5; A.simTick(.01); A.simTick(.01); const st1 = A.simStage(c);
          W.sim.seen[c.id] = S.SIM_HAND + 1; W.sim.seen[d.id] = S.SIM_HAND + 1; A.simTick(.01); A.simTick(.01); const st2 = [A.simStage(c), A.simStage(d)];
          const L = re => W.hist.filter(e => re.test(e.h)).length;
          const mods = [c, d].map(x => x.mods.filter(m => /god behind|Hunting the hand|Fear of the hand/.test(m.name)).map(m => [m.name, m.stab || 0, m.techMul || 1]));
          return JSON.stringify({ st1, st2, pat: L(/keep a strange list/), hand: L(/hand behind history\.|a god moves their history/), ban: W.sim.first, bel: document.querySelector('#banner').innerText, mods, tr: [c.trait, d.trait] }); }'''))
        check('past SIM_NOTE the scholars see a pattern (told once with the count by kind)', r['st1'] == 1 and r['pat'] >= 1, str(r))
        check('past SIM_HAND they suspect a hand behind history: told once each, one banner the first time', r['st2'] == [2, 2] and r['hand'] == 2 and r['ban'] == 1 and 'hand behind history' in r['bel'].lower(), str(r))
        m = r['mods']
        check('suspicion acts by character: the Curious hunt the hand (research), the Devout see a god (calm); one mod each', len(m[0]) == 1 and len(m[1]) == 1 and m[0][0][2] > 1 and m[1][0][1] > 0, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = A.SIM, c = W.civs.filter(c => c.alive && A.simKeeps(c))[0]; W.sim.seen[c.id] = 20; A.simTick(S.SIM_FORGET); const f = +A.simSeen(c).toFixed(2);
          W.sim.seen[c.id] = S.SIM_HAND * .4; A.simTick(.01); A.simTick(.01); return JSON.stringify({ f, st: A.simStage(c), fade: W.hist.filter(e => /talk of a hand behind history fades/.test(e.h) && e.h.includes(c.name)).length }); }'''))
        check('signs fade over SIM_FORGET; a long quiet stills the talk of a hand (told once)', abs(r['f'] - 20 / 2.718) < .2 and r['st'] == 1 and r['fade'] == 1, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = A.SIM, cs = W.civs.filter(c => c.alive && A.simKeeps(c)), set = v => cs.forEach(c => W.sim.seen[c.id] = v);
          set(0); const lo = A.fateDrives().simulation, m0 = A.simMean(); set(S.SIM_HAND * .7); const mid = A.fateDrives().simulation; set(S.SIM_HAND * 2); const hi = A.fateDrives().simulation, m1 = A.simMean();
          return JSON.stringify({ lo: +lo.toFixed(3), mid: +mid.toFixed(3), hi: +hi.toFixed(3), m0, m1 }); }'''))
        check('the suspicion drives the Watcher: low with no signs, higher as peoples suspect', r['lo'] < .1 and r['mid'] > r['lo'] + .3 and r['hi'] > r['mid'] and r['m1'] == 1, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && A.simKeeps(c)), n0 = W.sim.k.el; A.setTool({ kind: 'el', type: 'river' }); A.worldClick(c.x + 3); A.setTool(null);
          A.startFate('simulation', 'event'); A.updateUI(); const clock = document.querySelector('#futures').innerText, card = A.tipBody({ civ: c })[1].replace(/<[^>]+>/g, ' ');
          return JSON.stringify({ el: W.sim.k.el - n0, clock, card: card.slice(card.indexOf('Signs'), card.indexOf('Signs') + 70) }); }'''))
        check('an element placed by hand is a sign too', r['el'] == 1, str(r['el']))
        check('the Watcher panel counts the suspecting peoples and the signs; the card shows a people’s count and stage', 'suspect a hand' in r['clock'] and 'signs from nowhere' in r['clock'] and 'from nowhere' in r['card'], r['clock'].replace('\n', ' | ')[:200] + ' || ' + r['card'])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.sim = { n: -4, k: { dis: 'x', gen: 3 }, seen: { 5: 2, x: 9, 6: 'q' }, st: { 5: 7 }, first: 1 };
          const old = JSON.parse(JSON.stringify(d)); delete old.sim;
          return JSON.stringify({ same: JSON.stringify(back.sim) === JSON.stringify(d.sim), bad: A.sanitizeWorld(bad).sim, old: A.sanitizeWorld(old).sim }); }'''))
        check('the count is saved and loaded back; bad values cleaned; old saves have none', r['same'] and r['bad']['n'] == 0 and r['bad']['k']['gen'] == 3 and r['bad']['seen'] == {'5': 2, '6': 0} and r['bad']['st'] == {'5': 2} and r['old'] is None, str(r)[:300])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.riseAgain(); return JSON.stringify({ sim: W.sim }); }'''))
        check('a new cycle forgets the signs', r['sim'] is None, str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
