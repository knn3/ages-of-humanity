# OCC-04 collaborators, rebels and smugglers: under the Hevari each people takes a stance by its character (Devout collaborate,
# Warlike rebel, Mercantile smuggle, Curious watch), acts on it as a reaction with its own chronicle lines and look; a Hidden Cache
# makes a people bolder (and patrols hunt for it); the Sabotage event sets a colony on fire; saved and sanitised.
import asyncio, json, pathlib
from playwright.async_api import async_playwright
_src = pathlib.Path(__file__).parent.joinpath('occ01.py').read_text(); exec(_src[:_src.index('async def main')].split('results = []')[0]); exec("SETUP" + _src.split('\nSETUP', 1)[1].split('async def main')[0])
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
# four peoples, one of each character, with the fleet landed and colonies half grown
PREP = r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); const T = ['Devout', 'Warlike', 'Mercantile', 'Curious']; cs.forEach((c, i) => c.trait = T[i % 4]);
  W.occ.towers.forEach(t => t.g = .6); W.wars = []; W.reactQ = []; return cs.length; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        K = await ev("() => window.__aoh.OCCST")
        await ev(SETUP, 7311); await ev(ARRIVE); n = await ev(PREP)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; const rnd = Math.random; Math.random = () => .99; try { A.occStTick(1); A.occStTick(1); } finally { Math.random = rnd; }
          const cs = W.civs.filter(c => c.alive); return JSON.stringify({ st: cs.map(c => c.trait + ':' + A.occStOf(c)), told: cs.map(c => W.hist.filter(e => e.h.includes('Under the Hevari') && e.h.includes(c.name)).length) }); }'''))
        want = {'Devout': 'worship', 'Warlike': 'rebel', 'Mercantile': 'smuggle', 'Curious': 'study'}
        check('each people takes a stance by its character, told once', n >= 4 and all(want[s.split(':')[0]] == s.split(':')[1] for s in r['st']) and all(t == 1 for t in r['told']), str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); return JSON.stringify(cs.map(c => { const n = {}; for (let i = 0; i < 40; i++) { const k = A.chooseResponse(c, 'occupied'); n[k] = (n[k] || 0) + 1; } return c.trait + ':' + Object.keys(n).join('/'); })); }'''))
        check('the occupied stress always draws the stance\'s own act', all(x in r for x in ['Devout:kneel', 'Warlike:sabot', 'Mercantile:blackmarket', 'Curious:studyhev']), str(r))
        # Collaborators
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Devout'), s0 = c.stability = 40, f0 = c.food = 40; const rnd = Math.random; Math.random = () => .99; try { for (let i = 0; i < 10; i++) A.occStTick(1); } finally { Math.random = rnd; }
          const ds = c.stability - s0, df = c.food - f0; for (let i = 0; i < 3; i++) { c.lastReact = -1e9; A.doReaction(c, 'occupied'); } const mix = W.occ.mix[c.id];
          let bet = 0; for (let i = 0; i < 12; i++) { c.lastReact = -1e9; A.doReaction(c, 'occupied'); } bet = W.hist.filter(e => /betray a rebel cell/.test(e.h)).length;
          const V = A.V; V.focus = null; A.setZoom(1.4); V.cam = c.x - V.vw / 2; V.camY = null; V.dayT = .5; A.render(); const pk = V.picks.filter(p => p.kind === 'occmixed' && p.d.c === c).length;
          const cl = A.W.civs.find(o => o.alive && o.trait === 'Curious');
          return JSON.stringify({ ds, df, mix, lines: W.hist.filter(e => /pale spires rise among its houses|mixed town together/.test(e.h)).length, bet, pk }); }'''))
        check('Collaborators are calmed and fed, build a mixed town (3 steps, told), then betray rebels', r['ds'] > 0.8 and r['df'] > 8 and r['mix'] == 3 and r['lines'] == 3 and r['bet'] >= 1 and r['pk'] == 3, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, d = W.civs.find(c => c.alive && c.trait === 'Devout'), m = W.civs.find(c => c.alive && c.trait === 'Mercantile'); const st = W.occ.st[m.id];
          const a = A.occClearPow(d); W.occ.st[d.id] = 'rebel'; const b = A.occClearPow(d); W.occ.st[d.id] = 'worship'; return JSON.stringify({ a, b }); }'''))
        check('Collaborators hardly clear the Hevari ground', r['a'] < .4 * r['b'], str(r))
        # Rebels
        r = json.loads(await ev(r'''(F) => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Warlike'), t = A.occNearest(c.x); W.elements = W.elements.filter(e => e.type !== 'cache'); c.era = Math.max(c.era, 12); const g0 = t.g;
          c.lastReact = -1e9; A.doReaction(c, 'occupied'); const g1 = t.g, burning = W.simTime - t.burn < 1; A.occTick(5); const g2 = t.g;
          for (let i = 0; i < 30; i++) { c.lastReact = -1e9; A.doReaction(c, 'occupied'); } const g3 = t.g;
          const h = W.hist.map(e => e.h); return JSON.stringify({ g0, g1, g2, g3, burning, state: t.state, set: h.filter(x => /Rebels of .* (set|strike at)/.test(x)).length, rep: h.filter(x => /The Hevari strike back/.test(x)).length }); }''', K['OCC_FLOOR']))
        check('Rebels set the nearest tower on fire; growth stops while it burns; alone they cannot bring it below the floor', r['g1'] < r['g0'] - .05 and r['burning'] and abs(r['g2'] - r['g1']) < 1e-9 and r['state'] == 'grow' and abs(r['g3'] - K['OCC_FLOOR']) < 1e-6 and r['set'] >= 30, str(r))
        check('the Hevari strike back at the rebels about half the time', 8 <= r['rep'] <= 24, str(r['rep']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, c = W.civs.find(c => c.alive && c.trait === 'Warlike'); V.cam = c.x - V.vw / 2; A.render(); const pk = V.picks.filter(p => p.kind === 'occrebel' && p.d.c === c).length;
          let x = -1; for (let dx = 0; dx < 400 && x < 0; dx += 10) for (const s of [1, -1]) { const q = c.x + s * dx; if (q > c.l + 20 && q < c.r - 20 && A.isLand(q) && x < 0) x = q; }
          A.placeElement('cache', x); const k = A.occK(c), t = A.occNearest(c.x); let i = 0; for (; i < 60 && t.state === 'grow'; i++) { c.lastReact = -1e9; A.doReaction(c, 'occupied'); }
          V.cam = t.x - V.vw / 2; A.render(); const q = V.picks.find(p => p.kind === 'occtower' && p.d.t === t), tip = q ? A.tipBody({ p: q })[1].replace(/<[^>]+>/g, ' ') : '';
          return JSON.stringify({ pk, k, i, state: t.state, burnt: t.burnt, n: W.occ.burnt, told: W.hist.filter(e => /burns to the ground/.test(e.h)).length, tip }); }'''))
        check('a rebel banner flies at their capital', r['pk'] == 1, str(r['pk']))
        check('with a Hidden Cache their acts are bolder, and they burn the colony to the ground (told; its card says so)', abs(r['k'] - K['OCC_CACHE_K']) < 1e-9 and r['state'] == 'empty' and r['burnt'] == 1 and r['n'] == 1 and r['told'] == 1 and 'burnt to the ground' in r['tip'], str(r)[:220])
        # Smugglers
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, c = W.civs.find(c => c.alive && c.trait === 'Mercantile'); c.tech = 10; const t0 = W.occ.tech || 0, e0 = c.tech; const rnd = Math.random;
          Math.random = () => .9; try { c.lastReact = -1e9; A.doReaction(c, 'occupied'); } finally { Math.random = rnd; } const t1 = W.occ.tech, e1 = c.tech;
          Math.random = () => .01; try { c.lastReact = -1e9; A.doReaction(c, 'occupied'); } finally { Math.random = rnd; } const t2 = W.occ.tech;
          V.cam = c.x - V.vw / 2; A.render(); const pk = V.picks.filter(p => p.kind === 'occcart' && p.d.c === c).length; const h = W.hist.map(e => e.h);
          return JSON.stringify({ t0, t1, t2, de: e1 - e0, sold: h.filter(x => /Smugglers of .* (sell|trade) stolen/.test(x)).length, seized: h.filter(x => /seize a smugglers/.test(x)).length, pk }); }'''))
        check('Smugglers trade stolen Hevari tech (it adds up and teaches them), get caught sometimes, and drive a glowing cart', r['t1'] == r['t0'] + 1 and r['de'] > 3 and r['t2'] == r['t1'] and r['sold'] == 1 and r['seized'] == 1 and r['pk'] == 1, str(r))
        # Watchers
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, c = W.civs.find(c => c.alive && c.trait === 'Curious'); W.elements = W.elements.filter(e => !(e.type === 'cache' && e.x >= c.l && e.x <= c.r)); const p0 = A.occClearPow(c); let n = 0, steps = [];
          for (; n < 20 && A.occKn(c) < 3; n++) { c.lastReact = -1e9; A.doReaction(c, 'occupied'); steps.push(A.occKn(c)); } const p1 = A.occClearPow(c), h = W.hist.map(e => e.h);
          V.cam = c.x - V.vw / 2; A.render(); const pk = V.picks.filter(p => p.kind === 'occstudy' && p.d.c === c).length;
          return JSON.stringify({ n, p0, p1, d: [/poison its roots/, /read the three-sun glyph/, /how the patrol craft see/].map(re => h.filter(x => re.test(x)).length), pk }); }'''))
        check('Watchers make three discoveries in order (told once each), clear the Hevari ground faster, and keep a hidden sky-lens', r['n'] == 9 and r['d'] == [1, 1, 1] and r['p1'] > 1.5 * r['p0'] and r['pk'] == 1, str(r))
        # patrols find caches, but not on the Watchers' land
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, w = W.civs.find(c => c.alive && c.trait === 'Curious'), m = W.civs.find(c => c.alive && c.trait === 'Mercantile');
          W.elements = W.elements.filter(e => e.type !== 'cache'); const spot = c => { for (let dx = 0; dx < 400; dx += 10) for (const s of [1, -1]) { const q = c.x + s * dx; if (q > c.l + 20 && q < c.r - 20 && A.isLand(q)) return q; } return c.x; };
          A.placeElement('cache', spot(w)); A.placeElement('cache', spot(m)); const n0 = W.elements.filter(e => e.type === 'cache').length; const rnd = Math.random; Math.random = () => .0001; try { A.occStTick(1); } finally { Math.random = rnd; }
          const left = W.elements.filter(e => e.type === 'cache').map(e => A.W.civs.find(c => c.alive && e.x >= c.l && e.x <= c.r).trait); return JSON.stringify({ n0, left, told: W.hist.filter(e => /Hevari patrols find a hidden cache/.test(e.h)).length }); }'''))
        check('Hevari patrols find and burn hidden caches, except on land whose Watchers have learned to hide them', r['n0'] == 2 and r['left'] == ['Curious'] and r['told'] == 1, str(r))
        # in the running world
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); W.elements = W.elements.filter(e => e.type !== 'cache'); W.occ.towers.forEach(t => { t.state = 'grow'; t.g = .7; delete t.burnt; delete t.burn; });
          const lab = /Under the Hevari|kneel to|mixed town|betray a rebel|festival at the foot|Rebels of|strike back|Smugglers of|seize a smugglers|Watchers of/, h0 = W.hist.length; const ar = A.W.civs.filter(c => c.alive).map(c => c.id);
          const K = () => cs.filter(c => c.trait === 'Curious').reduce((s, c) => s + (W.occ.kn[c.id] || 0), 0); W.occ.kn = {};
          // towers are kept standing (the rebels may burn them all), and Watchers are counted by what they learn (they go on unremarked)
          for (let i = 0; i < 2500; i++) { if (W.occ) W.occ.towers.forEach(t => { if (t.state !== 'grow' || t.g < .3) { t.state = 'grow'; t.g = .7; delete t.burnt; } }); A.step(0.1); const m = document.querySelector('#modal.open [data-close]'); if (m) m.click(); }
          const hs = W.hist.slice(h0).map(e => e.h); return JSON.stringify(Object.fromEntries(cs.filter(c => c.alive).map(c => [c.trait, c.trait === 'Curious' ? Math.round(K() / .35) : hs.filter(x => lab.test(x) && x.includes(c.name)).length]))); }'''))
        check('in the running world every stance acts again and again on its own (about every 25 s)', len(r) >= 4 and all(v >= 2 for v in r.values()), str(r))
        # the Sabotage event
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, ev = A.findEvent('sabotage'), t = W.occ.towers.find(t => t.state === 'grow'); t.g = .9; const far = (t.x + 6000) % 12000; const live = W.occ.towers.filter(q => q.state === 'grow' && Math.min(Math.abs(q.x - far), 12000 - Math.abs(q.x - far)) <= 500).length;
          const a = live ? null : A.applyEvent(ev, far), g0 = t.g, b = A.applyEvent(ev, t.x + 200), g1 = t.g; const h = W.hist.map(e => e.h);
          const save = W.occ.towers.map(q => q.state); W.occ.towers.forEach(q => q.state = 'empty'); const c = A.applyEvent(ev, t.x); W.occ.towers.forEach((q, i) => q.state = save[i]);
          return JSON.stringify({ a, b, c, g0, g1, set: h.filter(x => /Saboteurs slip past/.test(x)).length, blame: h.filter(x => /blame .* for the fire/.test(x)).length, info: !!A.EVINFO.sabotage, cinfo: !!A.ELINFO.cache }); }'''))
        check('the Sabotage event sets the nearest colony ablaze (far clicks and no colony refused); the Hevari blame the locals', r['a'] in (None, False) and r['b'] is True and r['c'] is False and r['g1'] <= r['g0'] - .44 and r['set'] == 1 and r['blame'] == 1, str(r))
        r = json.loads(await ev(r'''() => { const tb = document.querySelector('#tab-elements [data-tool="el:cache"]'), eb = document.querySelector('#tab-events [data-ev="sabotage"]'), A = window.__aoh;
          return JSON.stringify({ tool: !!tb, ev: !!eb, ei: !!document.querySelector('[data-info="el:cache"], [data-info="cache"]'), vi: !!document.querySelector('[data-info="ev:sabotage"], [data-info="sabotage"]'), cinfo: A.ELINFO.cache.slice(0, 40), sinfo: A.EVINFO.sabotage.slice(0, 40) }); }'''))
        check('the Hidden Cache and Sabotage are in the toolbox with info texts', r['tool'] and r['ev'] and r['ei'] and r['vi'] and r['cinfo'] and r['sinfo'], str(r))
        # burning on screen, and the cards
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, t = W.occ.towers.find(t => t.state === 'grow'), cv = document.querySelector('#world'), k = cv.width / cv.clientWidth, c2 = cv.getContext('2d'); V.cam = t.x - V.vw / 2; V.dayT = .5;
          const cnt = () => { A.render(); const [sx] = A.W2S(t.x, 0), [, sy0] = A.W2S(t.x, A.gy(t.x) - 60), [, sy1] = A.W2S(t.x, A.gy(t.x) + 2); const d = c2.getImageData(Math.round((sx - 110) * k), Math.round(sy0 * k), Math.round(220 * k), Math.max(1, Math.round((sy1 - sy0) * k))).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i + 1] > 90 && d[i + 1] < 190 && d[i + 2] < 110) n++; return n; };
          t.burn = W.simTime; const on = cnt(); t.burn = null; const off = cnt(); t.burn = W.simTime;
          A.occStTick(.001); const cs = W.civs.filter(c => c.alive && !c.machine), cards = cs.map(c => A.tipBody({ civ: c }).join(' ').replace(/<[^>]+>/g, ' ')); const kinds = {}; for (const c of cs) { V.cam = c.x - V.vw / 2; A.render(); for (const q of V.picks) if (/^occ(mixed|rebel|cart|study)$/.test(q.kind) && !kinds[q.kind]) kinds[q.kind] = A.tipBody({ p: q }).join(' ').replace(/<[^>]+>/g, ' '); }
          return JSON.stringify({ on, off, cards: cards.map(x => (x.match(/Under the Hevari:\s+(\w+): they/) || [])[1] || ''), kinds }); }'''))
        check('a burning tower shows flames on screen', r['on'] > 40 and r['on'] > 4 * (r['off'] + 1), f"{r['on']} vs {r['off']}")
        check('each people card says its stance; mixed town, banner, cart and sky-lens each have info', all(r['cards']) and all(k in r['kinds'] for k in ['occmixed', 'occrebel', 'occcart', 'occstudy']) and 'Stance' in r['kinds']['occrebel'], str(r['cards']) + ' ' + str(list(r['kinds'])))
        # when the Hevari leave, the stances fall quiet
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.occWithdraw(); W.reactQ = []; for (let i = 0; i < 200; i++) A.occStTick(1); return JSON.stringify({ q: W.reactQ.filter(q => q.s === 'occupied').length }); }'''))
        check('with no colony standing, nobody acts on the occupation any more', r['q'] == 0, str(r))
        # saving
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; W.occ.towers[0].burn = W.simTime; const canon = v => JSON.stringify(v, (k, x) => x && typeof x === 'object' && !Array.isArray(x) ? Object.fromEntries(Object.keys(x).sort().map(q => [q, x[q]])) : x); const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); Object.assign(bad.occ, { st: { 1: 'zz', x: 'rebel', 2: 'smuggle' }, kn: { 3: 99, 4: 'q' }, mix: { 5: 9 }, tech: -4, burnt: 'x' }); bad.occ.towers[0].burnt = 'yes'; bad.occ.towers[0].burn = 'q'; const b = A.sanitizeWorld(bad).occ;
          const old = JSON.parse(JSON.stringify(d)); for (const k of ['st', 'kn', 'mix', 'tech', 'burnt', 'sab', 'found', 'betray']) delete old.occ[k]; old.occ.towers.forEach(t => { delete t.burn; delete t.burnt; }); const o = A.sanitizeWorld(old).occ;
          A.loadWorld(d); const L = JSON.parse(JSON.stringify(A.W.occ));
          return JSON.stringify({ same: canon(back.occ) === canon(d.occ), loaded: canon(L) === canon(d.occ), keys: Object.keys(d.occ), diff: Object.keys(d.occ).filter(k => canon(d.occ[k]) !== canon(back.occ[k])).map(k => k + ' ' + canon(d.occ[k]).slice(0, 150) + ' | ' + canon(back.occ[k]).slice(0, 150)), b: { st: b.st, kn: b.kn, mix: b.mix, tech: b.tech, burnt: b.burnt, t0: b.towers[0] }, old: { st: o.st || null, kn: o.kn || null, t: o.towers[0].burnt || null } }); }'''))
        check('stances, discoveries, mixed towns, smuggled tech and fires are saved and loaded back exactly', r['same'] and r['loaded'] and all(k in r['keys'] for k in ['st', 'kn', 'mix', 'tech', 'burnt']), str(r['diff']))
        bb = r['b']
        check('bad values are dropped or clamped; old saves load without them', bb['st'] == {'2': 'smuggle'} and bb['kn'] == {'3': 9} and bb['mix'] == {'5': 3} and bb['tech'] == 0 and 'burn' not in bb['t0'] and bb['t0'].get('burnt') == 1 and r['old']['st'] is None and r['old']['t'] is None, str(r['b'])[:240])
        print('errors:', errs[:3] if errs else 'no errors'); results.append(not errs)
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
