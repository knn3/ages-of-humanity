# OCC-05 a client species: after the colonies have stood long enough (sooner behind the reservation walls) humanity serves the
# Hevari. Each people gives levies of workers and soldiers that go off-world and are recorded; some sail in human ships under the
# Hevari banner (violet in the lens, the chronicle, the ship card and the galaxy), which found Hevari labour worlds; a mutiny can
# tear the banner down; saved and sanitised; old saves load.
import asyncio, json, pathlib
from playwright.async_api import async_playwright
_src = pathlib.Path(__file__).parent.joinpath('occ01.py').read_text(); exec(_src[:_src.index('async def main')].split('results = []')[0]); exec("SETUP" + _src.split('\nSETUP', 1)[1].split('async def main')[0])
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
PREP = r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); const T = ['Devout', 'Warlike', 'Mercantile', 'Curious']; cs.forEach((c, i) => { c.trait = T[i % 4]; c.pop = Math.max(c.pop, 2e6); });
  W.occ.towers.forEach(t => t.g = .3); W.wars = []; W.reactQ = []; W.ships = []; W.stars = []; W.lost = []; A.occStTick(.01); return cs.length; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        K = await ev("() => window.__aoh.CLI")
        await ev(SETUP, 7311); await ev(ARRIVE); n = await ev(PREP)
        r = json.loads(await ev(r'''(K) => { const A = window.__aoh, W = A.W; W.occ.t0 = W.simTime - K.CLI_T - 5; A.cliTick(1); const a = A.cliOn();
          W.occ.towers.forEach(t => t.g = .6); W.occ.t0 = W.simTime - K.CLI_T + 30; A.cliTick(1); const b = A.cliOn();
          W.occ.t0 = W.simTime - K.CLI_T - 1; const rnd = Math.random; Math.random = () => .99; try { A.cliTick(.01); A.cliTick(.01); } finally { Math.random = rnd; }
          return JSON.stringify({ a, b, c: A.cliOn(), told: W.hist.filter(e => /becomes a client species/.test(e.h)).length, k: W.hist.filter(e => /client species/.test(e.h)).map(e => e.k) }); }''', K))
        check('no client species while the towers are small or young; then it begins, told once', not r['a'] and not r['b'] and r['c'] and r['told'] == 1 and r['k'][0] == 'fate', str(r))
        # levies
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive && !c.machine), p0 = Object.fromEntries(cs.map(c => [c.id, c.pop])); W.occ.cli.t0 -= 200;
          for (let i = 0; i < 400; i++) { A.cliTick(1); for (const c of cs) c.pop = Math.max(c.pop, 2e6); } const C = W.occ.cli;
          return JSON.stringify({ nl: C.nl, n: C.n, len: C.lev.length, per: cs.map(c => A.cliOf(c).k), kinds: [...new Set(C.lev.map(e => e.k))], sum: C.lev.reduce((s, e) => s + e.n, 0), said: C.said, lines: W.hist.filter(e => /levy|send .* to the Hevari/.test(e.h)).length }); }'''))
        check('every people gives levies over time; workers and soldiers; recorded (capped list, running totals) and told', r['nl'] >= 3 * n and all(k >= 1 for k in r['per']) and set(r['kinds']) == {'w', 's'} and r['len'] == K['CLI_LEV_MAX'] and r['n'] >= r['sum'] and r['lines'] >= r['nl'] * .6, str(r))
        check('the slow change into a servant people is told in three lines', r['said'] == 7, str(r['said']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, f = t => { const c = W.civs.find(c => c.alive && c.trait === t); let s = 0; for (let i = 0; i < 60; i++) { c.pop = 1e7; const e = A.cliLevy(c, true); s += e.n / 1e7; } return s / 60; };
          const w = f('Devout'), r = f('Warlike'), c = W.civs.find(c => c.alive && c.trait === 'Warlike'); const rnd = Math.random; let amb = 0; Math.random = () => .1; try { const p0 = c.pop = 1e7; amb = A.cliLevy(c) === null && c.pop < p0 ? 1 : 0; } finally { Math.random = rnd; }
          const ships = A.cliShips().length; return JSON.stringify({ w, r, amb, ambl: W.hist.filter(e => /ambush a Hevari levy convoy/.test(e.h)).length, ships }); }'''))
        check('Collaborators give more than Rebels; Rebels may ambush a convoy (it never leaves)', r['w'] > 1.6 * r['r'] and r['amb'] == 1 and r['ambl'] >= 1, str(r))
        # a ship under the Hevari banner
        r = json.loads(await ev(r'''(K) => { const A = window.__aoh, W = A.W, V = A.V; W.ships = W.ships.filter(s => !s.hev); const c = W.civs.find(c => c.alive && c.trait === 'Curious'); c.pop = 1e7; const e = A.cliLevy(c, 'ship'), sh = W.ships.find(s => s.id === e.ship);
          const line = W.chron.find(x => x.sh === sh.id); A.shipFocus(sh.id, true); A.render(); const L = V.lens; const pk = V.orbPicks.find(q => q.kind === 'voyage' && q.d === sh); const tip = pk ? A.tipBody({ orb: pk }) : null;
          const ul = document.querySelector('#log li.shiplink[data-sh="' + sh.id + '"]');
          return JSON.stringify({ hev: sh.hev, crew: sh.crew, n: e.n, name: sh.name, line: line && line.k, lineH: line && line.h.replace(/<[^>]+>/g, '').slice(0, 120), lens: L && { hev: L.hev, col: L.col, id: L.id }, tip: tip && tip[1].replace(/<[^>]+>/g, ' ').slice(0, 300), dom: !!ul }); }''', K))
        check('a levy sails in a human ship under the Hevari banner, told as a ship line (a link) in the chronicle', r['hev'] == 1 and r['crew'] == r['n'] and r['line'] == 'fate' and 'Hevari banner' in r['lineH'] and r['dom'], str(r)[:300])
        check('its lens is violet and says so; its card says it flies the Hevari banner', r['lens'] and r['lens']['hev'] and r['lens']['col'] == K['CLI_COL'] and r['tip'] and 'Hevari banner' in r['tip'] and 'Levy' in r['tip'], str(r['lens']) + ' ' + str(r['tip'])[:160])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V; const sh = A.cliShips()[0]; let tries = 0; for (; tries < 20 && A.cliShips().length < 4; tries++) { const c = W.civs.find(c => c.alive && c.trait === 'Devout'); c.pop = 1e7; A.cliLevy(c, 'ship'); }
          const c = W.civs.find(c => c.alive && c.trait === 'Devout'); c.pop = 1e7; const n0 = W.ships.length; A.cliLevy(c, 'ship'); const cap = W.ships.length === n0;
          return JSON.stringify({ k: A.cliShips().length, cap }); }'''))
        check('no more than a few banner ships at once', r['k'] == K['CLI_SHIPS'] and r['cap'], str(r))
        # mutiny tears the banner down
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V; const sh = A.cliShips()[0]; sh.t0 = W.simTime - sh.dur * .3; sh.told = 0; const rnd = Math.random; Math.random = () => .1; try { A.shipTick(.001); } finally { Math.random = rnd; }
          A.shipFocus(sh.id, true); A.render(); const L = V.lens; return JSON.stringify({ hev: !!sh.hev, freed: sh.freed, log: sh.log.map(e => e.k), mark: L && L.marks.map(m => m.k), col: L && L.col, line: W.hist.filter(e => /tear down the Hevari banner/.test(e.h)).length }); }'''))
        check('a mutiny can tear the banner down: the ship is human again, marked on its path', not r['hev'] and r['freed'] == 1 and 'free' in r['log'] and r['mark'] and 'free' in r['mark'] and r['col'] != K['CLI_COL'] and r['line'] == 1, str(r))
        # arrival: a Hevari labour world
        r = json.loads(await ev(r'''(K) => { const A = window.__aoh, W = A.W, V = A.V; const sh = A.cliShips()[0], id = sh.id; sh.t0 = W.simTime - sh.dur - 1; sh.told = 3; A.shipTick(.001); const st = W.stars.find(s => s.sid === id);
          st.pop = 1e9; st.t0 = -1e5; const n0 = W.ships.length; const rnd = Math.random; Math.random = () => 0; try { A.shipTick(1); } finally { Math.random = rnd; }
          const fromIt = W.ships.some(s => s.from === st.star); const lines = A.worldLines(st); const k = W.hist.filter(e => e.sh === id).slice(-1)[0];
          const s0 = st.star; st.star = 9; A.setZoom(A.LENS_Z); V.lensShip = null; A.render(); const dot = V.orbPicks.find(q => q.kind === 'starcol' && q.d === st); st.star = s0;
          return JSON.stringify({ hev: st && st.hev, fromIt, lines: lines.join(' | ').slice(0, 300), k: k && k.k, kh: k && k.h.replace(/<[^>]+>/g, '').slice(0, 200), dot: !!dot }); }''', K))
        check('a banner ship founds a Hevari labour world: told, its close-up says so, it sends no ships of its own', r['hev'] == 1 and not r['fromIt'] and 'labour colony of the Hevari' in r['lines'] and r['k'] == 'fate' and 'for the Hevari' in r['kh'] and r['dot'], str({k: r[k] for k in r if k != 'lines'}))
        # the civ card
        r = await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Devout'); const h = A.infoContent('civ:' + c.id); return (Array.isArray(h) ? h.join(' ') : String(h)).replace(/<[^>]+>/g, ' '); }''')
        check('each people\'s card counts its levies', 'Levies' in r and 'sent off-world for the Hevari' in r, r[-220:])
        # the reservation brings it sooner
        r = json.loads(await ev(r'''(K) => { const A = window.__aoh, W = A.W; const d = W.occ.cli; W.occ.cli = null; W.occ.t0 = W.simTime - 10; A.resBegin(); W.occ.res.t0 = W.simTime - K.CLI_RES_T - 1; A.cliTick(.01); const on = A.cliOn(); W.occ.cli = d; return JSON.stringify({ on, res: A.resOn() }); }''', K))
        check('behind the reservation walls humanity becomes a client species sooner', r['on'] and r['res'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.occWithdraw(); const n0 = W.occ.cli.nl; for (let i = 0; i < 200; i++) A.cliTick(1); return JSON.stringify({ d: W.occ.cli.nl - n0 }); }'''))
        check('with every colony gone, no more levies', r['d'] == 0, str(r))
        # saving
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; if (!A.cliShips().length) { const c = W.civs.find(c => c.alive); c.pop = 1e7; W.occ.towers[0].state = 'grow'; A.cliLevy(c, 'ship'); }
          const canon = v => JSON.stringify(v, (k, x) => x && typeof x === 'object' && !Array.isArray(x) ? Object.fromEntries(Object.keys(x).sort().map(q => [q, x[q]])) : x); const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const pick = w => ({ cli: w.occ.cli, ships: w.ships.filter(s => s.hev || s.freed).map(s => [s.id, s.hev, s.lev, s.freed]), stars: w.stars.filter(s => s.hev || s.freed).map(s => [s.sid, s.hev, s.freed]), lost: (w.lost || []).filter(s => s.hev).length });
          const bad = JSON.parse(JSON.stringify(d)); bad.occ.cli = { t0: 'x', n: -5, nl: 1e99, said: 99, lev: [{ y: 1, civ: 'q', n: -3, k: 'zz', ship: 'b' }, null, 7] }; bad.ships.forEach(s => { if (s.hev) s.lev = 'qq'; }); const bb = A.sanitizeWorld(bad);
          const old = JSON.parse(JSON.stringify(d)); delete old.occ.cli; old.ships.forEach(s => { delete s.hev; delete s.lev; delete s.freed; }); old.stars.forEach(s => { delete s.hev; delete s.freed; }); const o = A.sanitizeWorld(old);
          A.loadWorld(d); const L = pick(JSON.parse(JSON.stringify(A.W)));
          return JSON.stringify({ dd: (() => { const x = canon(pick(back)), y = canon(pick(d)); let i = 0; while (i < x.length && x[i] === y[i]) i++; return [x.slice(i - 80, i + 80), y.slice(i - 80, i + 80)]; })(), same: canon(pick(back)) === canon(pick(d)), loaded: canon(L) === canon(pick(d)), has: !!d.occ.cli && pick(d).ships.length > 0 && pick(d).stars.length > 0, b: bb.occ.cli, blev: bb.ships.filter(s => s.hev).map(s => s.lev), old: [o.occ.cli || null, o.ships.some(s => s.hev)] }); }'''))
        check('levies, banner ships and labour worlds are saved and loaded back exactly', r['same'] and r['loaded'] and r['has'], str(r['dd']) if not r['same'] else str(r)[:300])
        bb = r['b']
        check('bad values are clamped; old saves load without them', bb['n'] == 0 and bb['said'] == 7 and bb['nl'] == 1e7 and len(bb['lev']) == 1 and bb['lev'][0]['k'] == 'w' and bb['lev'][0]['n'] == 0 and 'ship' not in bb['lev'][0] and all(x == 'w' for x in r['blev']) and r['old'] == [None, False], str(r)[:300])
        print('errors:', errs[:3] if errs else 'no errors'); results.append(not errs)
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
