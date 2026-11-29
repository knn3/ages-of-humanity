# OCC-06 four endings of the occupation: Liberation (the colonies burn, the walls fall, the land heals), Assimilation (one new
# people, the Halveri), The Zoo (a glass dome, visitors, no more levies), Exodus (a hidden ark escapes and refounds humanity at
# a far star). Each replaces the Reservation ending, has its own epilogue (story, rows) and scene; only one happens; saved.
import asyncio, json, pathlib
from playwright.async_api import async_playwright
_src = pathlib.Path(__file__).parent.joinpath('occ01.py').read_text(); exec(_src[:_src.index('async def main')].split('results = []')[0]); exec("SETUP" + _src.split('\nSETUP', 1)[1].split('async def main')[0])
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
# an occupation behind the reservation: four peoples, one of each character, colonies grown, the client species begun
STAGE = r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); const T = ['Devout', 'Warlike', 'Mercantile', 'Curious']; cs.forEach((c, i) => { c.trait = T[i % 4]; c.pop = Math.max(c.pop, 2e6); });
  W.occ.towers.forEach(t => t.g = .8); W.wars = []; W.reactQ = []; W.ships = []; W.stars = []; W.lost = []; W.fates.ended = null; A.reachEnding('occupation'); A.occStTick(.01); A.cliBegin(); A.cliLevy(cs[0], true); W.occ.fin = { asim: 0, zoo: 0, ark: 0 };
  document.querySelectorAll('#modal').forEach(m => m.classList.remove('open')); return JSON.stringify({ ended: W.fates.ended, res: A.resOn(), n: cs.length }); }'''
EPI = r'''() => { const A = window.__aoh; A.showEpilogue(); const t = document.querySelector('#modal').innerText; document.querySelector('#modal [data-close]') && document.querySelector('#modal [data-close]').click(); return t; }'''
async def fresh(ev):
    await ev(SETUP, 7311); await ev(ARRIVE); return json.loads(await ev(STAGE))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        K = await ev("() => window.__aoh.OCCEND")
        r = await fresh(ev)
        check('staged: the Reservation has ended the story, the walls stand', r['ended'] == 'occupation' and r['res'] and r['n'] >= 4, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive && !c.machine), st = W.occ.st, keep = { ...st };
          const mk = k => { for (const c of cs) st[c.id] = k; return A.occRates(); }; const all = { w: mk('worship'), r: mk('rebel'), m: mk('smuggle'), s: mk('study') }; Object.assign(st, keep); const mixed = A.occRates();
          return JSON.stringify({ all, mixed }); }'''))
        a = r['all']
        check('the roads run by character: Collaborators push Assimilation, Rebels hold it and the Zoo back, Watchers alone build an ark once they know enough', a['w']['asim'] > 0 and a['r']['asim'] <= 0 and a['r']['zoo'] < .4 * a['w']['zoo'] and a['s']['ark'] == 0 and a['w']['ark'] == 0, str(r)[:300])
        # Liberation
        r = json.loads(await ev(r'''(K) => { const A = window.__aoh, W = A.W, V = A.V, c = W.civs.find(c => c.alive && c.trait === 'Warlike'); W.elements = W.elements.filter(e => e.type !== 'cache'); const f0 = A.occFloor(c); W.occ.tech = K.OCC_LIB_TECH; const f1 = A.occFloor(c);
          const t = A.occNearest(c.x); let i = 0; for (; i < 80 && t.state === 'grow'; i++) { c.lastReact = -1e9; A.doReaction(c, 'occupied'); } const smug = W.hist.filter(e => /Smuggled Hevari tech makes the blaze worse/.test(e.h)).length;
          const N = W.nat; let land = 0, f0s = 0; for (let k = 0; k < N.f.length; k++) if (!V.seaCell[k]) { land++; f0s += N.f[k]; }
          for (const u of W.occ.towers) if (u.state === 'grow') A.occBurn(u, 2, 0); const R = { ...W.occ.res }; A.occEndTick(.1);
          const F = W.occ.fin; for (let k = 0; k < 60; k++) A.occEndTick(1); let f1s = 0; for (let k = 0; k < N.f.length; k++) if (!V.seaCell[k]) f1s += N.f[k];
          A.setZoom(1.4); V.focus = null; V.cam = R.l - V.vw / 2; V.camY = null; A.render(); const pk = V.picks.filter(q => q.kind === 'resfallen').length;
          return JSON.stringify({ f0, f1, burnt: t.state, i, smug, out: F.out, ended: W.fates.ended, res: A.resOn(), fallen: F.fallen, heal: [f0s / land, f1s / land], pk, told: W.hist.filter(e => /last Hevari colony falls/.test(e.h)).length }); }''', K))
        check('smuggled Hevari tech lets the Rebels burn a colony to the ground without a cache (told)', r['f0'] > 0 and r['f1'] == 0 and r['burnt'] == 'empty' and r['smug'] >= 1, str(r))
        check('Liberation: when the last colony burns it replaces the Reservation; the walls fall (stumps on the strip), told', r['out'] == 'liberation' and r['ended'] == 'liberation' and not r['res'] and r['fallen'] and r['pk'] >= 1 and r['told'] == 1, str(r))
        check('the scarred land heals', r['heal'][1] > r['heal'][0] + .02, str(r['heal']))
        t = await ev(EPI)
        check('Liberation has its own epilogue: story, years and colonies burnt', 'Liberation' in t and 'HUMANITY ARRIVES' in t.upper() and 'COLONIES BURNT' in t.upper() and 'burnt to the ground' in t, t[200:700].replace('\n', ' | '))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.occ.fin; F.zoo = .9999; F.asim = .9999; A.occEndTick(5); A.updateUI(); return JSON.stringify({ out: F.out, ended: W.fates.ended, filter: document.querySelector('#world').style.filter }); }'''))
        check('only one ending: the others no longer come; its scene tints the world', r['out'] == 'liberation' and r['ended'] == 'liberation' and r['filter'] != '', str(r))
        # Assimilation
        await fresh(ev)
        r = json.loads(await ev(r'''(K) => { const A = window.__aoh, W = A.W, V = A.V, cs = W.civs.filter(c => c.alive && !c.machine), names = cs.map(c => c.name), pop = cs.reduce((s, c) => s + c.pop, 0), nl = W.occ.cli.nl;
          W.occ.fin.asim = .9999; A.occEndTick(1); const F = W.occ.fin, h = W.civs.find(c => c.id === F.halv), live = W.civs.filter(c => c.alive && !c.machine);
          for (let i = 0; i < 100; i++) A.cliTick(1); A.setZoom(1.4); V.focus = null; V.cam = h.x - V.vw / 2; V.camY = null; A.render(); const pk = V.picks.filter(q => q.kind === 'occmixed' && q.d.c === h).length;
          return JSON.stringify({ out: F.out, ended: W.fates.ended, live: live.map(c => c.name), name: h && h.name, col: h && h.color, popOk: h && Math.abs(h.pop - pop) < pop * .02, fell: W.civs.filter(c => !c.alive && c.fellTo === K.HALV.name).length, res: A.resOn(), lev: W.occ.cli.nl - nl, pk, told: W.hist.filter(e => /one people now, the/.test(e.h)).length, n: names.length }); }''', K))
        check('Assimilation: every people becomes one new people, the Halveri (numbers kept, others folded in, told)', r['out'] == 'assimilation' and r['ended'] == 'assimilation' and r['live'] == [K['HALV']['name']] and r['col'] == K['HALV']['color'] and r['popOk'] and r['fell'] == r['n'] - 1 and r['told'] == 1, str(r))
        check('the walls come down, the levies stop, and the Halveri live among mixed spires', not r['res'] and r['lev'] == 0 and r['pk'] == 3, str(r))
        t = await ev(EPI)
        check('Assimilation has its own epilogue', 'Assimilation' in t and 'HISTORY CHANGES FOR GOOD' in t.upper() and 'Halveri' in t and 'LEVIES' in t.upper(), t[200:700].replace('\n', ' | '))
        # The Zoo
        await fresh(ev)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, R = W.occ.res; const z0 = W.occ.fin.zoo; for (let i = 0; i < 20; i++) A.occEndTick(1); const grew = W.occ.fin.zoo > z0;
          W.occ.fin.zoo = .9999; A.occEndTick(1); const F = W.occ.fin, nl = W.occ.cli.nl; W.reactQ = []; for (let i = 0; i < 200; i++) { A.cliTick(1); A.occStTick(1); }
          A.setZoom(1.35); V.focus = null; V.cam = (R.l + R.r) / 2 - V.vw / 2; V.camY = null; A.render(); const dome = V.picks.filter(q => q.kind === 'zoodome').length, vis = V.picks.filter(q => q.kind === 'zoovisit').length;
          const q = V.picks.find(q => q.kind === 'zoodome'), tip = q ? A.tipBody({ p: q })[1].replace(/<[^>]+>/g, ' ') : '';
          return JSON.stringify({ grew, out: F.out, ended: W.fates.ended, res: A.resOn(), lev: W.occ.cli.nl - nl, acts: W.reactQ.filter(x => x.s === 'occupied').length, dome, vis, tip: tip.slice(0, 120) }); }'''))
        check('The Zoo: a quiet reservation drifts toward it; then the dome closes (dome, visitors, a card), the walls stay', r['grew'] and r['out'] == 'zoo' and r['ended'] == 'zoo' and r['res'] and r['dome'] == 1 and r['vis'] >= 1 and 'dome of glass' in r['tip'], str(r))
        check('in the Zoo no more levies are taken and nobody acts against the Hevari', r['lev'] == 0 and r['acts'] == 0, str(r))
        t = await ev(EPI)
        check('The Zoo has its own epilogue', 'The Zoo' in t and 'before the dome closed' in t, t[:300].replace('\n', ' | '))
        # Exodus
        await fresh(ev)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, c = W.civs.find(c => c.alive && c.trait === 'Curious'); const r0 = A.occRates().ark; W.occ.kn = { [c.id]: 2.1 }; const r1 = A.occRates().ark; W.occ.tech = 10; const r2 = A.occRates().ark;
          for (let i = 0; i < 40; i++) A.occEndTick(1); const F = W.occ.fin, by = F.by, a0 = F.ark;
          A.setZoom(1.4); V.focus = null; V.cam = c.x - V.vw / 2; V.camY = null; A.render(); const yard = V.picks.filter(q => q.kind === 'occark').length;
          const rnd = Math.random; Math.random = () => 0; try { A.occEndTick(.01); } finally { Math.random = rnd; } const a1 = F.ark;
          return JSON.stringify({ r0, r1, r2, by, cid: c.id, a0, a1, yard, told: W.hist.filter(e => /begin to build a ship of their own/.test(e.h)).length, found: W.hist.filter(e => /find the hidden shipyard/.test(e.h)).length }); }'''))
        check('Watchers who know the Hevari build a hidden ark (faster with smuggled tech), told, its yard on the strip', r['r0'] == 0 and r['r1'] > 0 and r['r2'] > r['r1'] and r['by'] == r['cid'] and r['a0'] > 0 and r['told'] == 1 and r['yard'] == 1, str(r))
        check('a patrol can find the yard and burn half of it', abs(r['a1'] - r['a0'] * .5) < 1e-3 and r['found'] == 1, str(r))
        r = json.loads(await ev(r'''(K) => { const A = window.__aoh, W = A.W, V = A.V, F = W.occ.fin; F.ark = .9999; A.occEndTick(1); const sh = W.ships.find(s => s.id === F.ship);
          A.shipFocus(sh.id, true); A.render(); const L = V.lens; const far = Math.max(...A.XSTARS.map((s, i) => A.starsTaken().has(i) && i !== sh.star ? 0 : s[1]));
          const line = W.chron.find(x => x.sh === sh.id); sh.t0 = W.simTime - sh.dur * .3; sh.told = 0; const rnd = Math.random; Math.random = () => .53; try { A.shipTick(.001); } finally { Math.random = rnd; } const kept = W.ships.includes(sh);
          const out0 = F.out || null; sh.t0 = W.simTime - sh.dur - 1; sh.told = 3; A.shipTick(.001); const st = W.stars.find(s => s.sid === sh.id);
          return JSON.stringify({ ark: sh.ark, name: sh.name, dur: sh.dur, star: A.XSTARS[sh.star][1], far, lens: L && L.col, line: line && line.k, out0, kept, out: F.out, ended: W.fates.ended, st: st && st.ark, lines: st ? A.worldLines(st).join(' ') : '' }); }''', K))
        check('the ark escapes to the farthest free star: a gold ship line and lens; never lost on the way', r['ark'] == 1 and r['name'] == K['ARK_NAME'] and r['dur'] == K['OCC_ARK_DUR'] and r['star'] == r['far'] and r['lens'] == K['ARK_COL'] and r['line'] == 'fate' and r['out0'] is None and r['kept'], str(r)[:300])
        check('Exodus: when the ark arrives humanity is refounded there; its world says so', r['out'] == 'exodus' and r['ended'] == 'exodus' and r['st'] == 1 and 'hidden ark' in r['lines'], str(r)[:300])
        t = await ev(EPI)
        check('Exodus has its own epilogue: the world it settled, the ark', 'Exodus' in t and 'HUMANITY ARRIVES' in t.upper() and 'THE ARK' in t.upper() and 'settled' in t, t[:400].replace('\n', ' | '))
        # never over another ending
        await fresh(ev)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; W.fates.ended = 'agi'; W.occ.fin.zoo = .9999; A.occEndTick(1); const a = W.occ.fin.out || null; W.fates.ended = 'occupation'; return JSON.stringify({ a }); }'''))
        check('no occupation ending over another future\'s ending', r['a'] is None, str(r))
        # saving
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; W.occ.fin = { asim: .3, zoo: .2, ark: .4, by: W.civs.find(c => c.alive).id }; W.occ.fin.ark = 1; A.occEndTick(.01);
          const canon = v => JSON.stringify(v, (k, x) => x && typeof x === 'object' && !Array.isArray(x) ? Object.fromEntries(Object.keys(x).sort().map(q => [q, x[q]])) : x); const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const pick = w => ({ fin: w.occ.fin, ships: w.ships.filter(s => s.ark).map(s => [s.id, s.ark]) });
          const bad = JSON.parse(JSON.stringify(d)); bad.occ.fin = { asim: 9, zoo: -1, ark: 'x', out: 'nope', by: 'q', fallen: { l: 'a' } }; const bb = A.sanitizeWorld(bad).occ.fin;
          const old = JSON.parse(JSON.stringify(d)); delete old.occ.fin; old.ships.forEach(s => delete s.ark); const o = A.sanitizeWorld(old);
          A.loadWorld(d); const L = pick(JSON.parse(JSON.stringify(A.W)));
          return JSON.stringify({ same: canon(pick(back)) === canon(pick(d)), loaded: canon(L) === canon(pick(d)), has: !!d.occ.fin && d.occ.fin.ship != null && pick(d).ships.length === 1, bb, old: [o.occ.fin || null, o.ships.some(s => s.ark)] }); }'''))
        check('the roads, the ark and the ending are saved and loaded back exactly', r['same'] and r['loaded'] and r['has'], str(r)[:300])
        check('bad values clamped, unknown endings dropped; old saves load', r['bb'] == {'asim': 1, 'zoo': 0, 'ark': 0} and r['old'] == [None, False], str(r)[:300])
        print('errors:', errs[:3] if errs else 'no errors'); results.append(not errs)
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
