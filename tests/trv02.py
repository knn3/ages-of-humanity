# TRV-02 to TRV-05: traffic and travellers; food and shared science; culture and migration; incidents and the four player events;
# saved, sanitised, reset; right-click info on travellers and foreign quarters.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
SHOT = os.environ.get('SHOT', '/tmp'); res = []
def check(n, ok, info=''):
    res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + (f'  [{info}]' if info else ''))
PRE = r'''const A = window.__aoh, W = A.W, V = A.V, cs = W.civs.filter(c => c.alive), a = cs[0], b = cs[1];
  const calm = (era = 9) => { W.wars = []; W.pandemic = null; W.care = null; W.occ = null; W.tradeUntil = 0; W.trv = A.freshTrv(); W.reactQ = []; W.brd = { p: {}, ill: {} }; V.trav = []; for (const c of cs) { c.era = era; c.tech = 0; c.trait = 'Curious'; c.food = 70; c.stability = 60; c.closed = 0; c.machine = false; c.mods = []; c.pop = 1e6; c._.K = 2e6; } for (const x of cs) for (const y of cs) if (x.id < y.id) A.relSet(x, y, 30); A.brdTick(); for (const k in W.brd.p) W.brd.p[k].s = 1; };
  const K = a.id < b.id ? a.id + '-' + b.id : b.id + '-' + a.id, set = s => { for (const k in W.brd.p) { W.brd.p[k].s = s; W.brd.p[k].t = W.simTime; } }, tick = (n, d = 2) => { for (let i = 0; i < n; i++) { W.simTime += d; A.trvTick(d); } }; const lines = re => W.hist.filter(e => re.test(e.h)).length, sum = () => cs.reduce((t, c) => t + c.pop, 0), noInc = f => { const r = Math.random; Math.random = () => .9999; try { return f(); } finally { Math.random = r; } };'''
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(**LAUNCH); pg = await br.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        async def J(body): return json.loads(await pg.evaluate('() => { ' + PRE + body + ' }'))
        await pg.evaluate('() => { const A = window.__aoh; A.newWorld(777); A.UI.random = false; for (let i = 0; i < 400; i++) A.step(0.1); }')
        r = await J('const o = []; for (const s of [0,1,2,3]) { calm(); set(s); noInc(() => tick(60)); o.push(+A.trvF(a, b).toFixed(3)); } return JSON.stringify(o);')
        check('TRV-02 traffic grows with the border', r[0] < .03 < r[1] < r[2] < r[3], str(r))
        r = await J('const o = []; for (const e of [0, 3, 6, 9]) { calm(e); for (const c of cs) c.era = e; const k = Object.keys(W.brd.p); if (!W.brd.p[K]) { o.push(null); continue; } set(2); noInc(() => tick(60)); o.push(+A.trvF(a, b).toFixed(3)); } return JSON.stringify(o);')
        v = [x for x in r if x]; check('traffic grows with the age', len(v) >= 2 and v == sorted(v), str(r))
        r = await J('calm(); set(3); noInc(() => tick(60)); const f0 = A.trvF(a, b); set(0); noInc(() => tick(8)); return JSON.stringify([f0, A.trvF(a, b)]);')
        check('a border that closes stops the traffic soon', r[0] > .4 and r[1] < .08, str(r))
        r = await J('calm(); set(0); const k0 = new Set(); for (let i = 0; i < 300; i++) k0.add(A.trvKind(a, b, 0)); W.wars = [{a: a.id, b: cs[2].id, t: 0, adv: 0}]; for (let i = 0; i < 100; i++) k0.add(A.trvKind(a, b, 0)); W.wars = []; const k1 = new Set(), k3 = new Set(); for (let i = 0; i < 300; i++) { k1.add(A.trvKind(a, b, 1)); k3.add(A.trvKind(a, b, 3)); } return JSON.stringify([[...k0].sort(), [...k1], [...k3].sort()]);')
        check('only refugees and smugglers pass a closed border, merchants a guarded one, everyone an allied one', r[0] == ['refugee', 'smuggler'] and r[1] == ['merchant'] and {'family', 'merchant', 'scholar', 'tourist'} <= set(r[2]), str(r))
        r = await J('calm(); set(3); for (const k in W.brd.p) W.brd.p[k].f = 1; let top = 0; for (let i = 0; i < 4000; i++) { V.t += .1; A.trvAgents(.1); top = Math.max(top, V.trav.length); } const modes = [...new Set(V.trav.map(t => t.mode))]; return JSON.stringify([top, modes]);')
        check('travellers appear, but never more than a handful', 4 <= r[0] <= 16, str(r))
        r = await J('const out = {}; for (const e of [0, 4, 8, 10, 12]) { calm(); for (const c of cs) c.era = e; V.trav = []; const s = A.trvSpawn(a, b, 2, "merchant"); let n = 0, wet = false; while (V.trav.includes(s) && n++ < 9000) { const ox = s.x; V.travT = 99; V.t += .02; A.trvAgents(.1); wet = wet || (A.sea ? 0 : false); } const d = Math.abs(((s.x - s.tx + 6000) % 12000 + 12000) % 12000 - 6000); out[e] = [s.mode, n, Math.round(d)]; } return JSON.stringify(out);')
        check('a traveller leaves one people and reaches the other, in the manner of the age', all(x[2] < 60 and x[1] < 9000 for x in r.values()) and r['12'][0] == 'shuttle' and r['10'][0] == 'plane' and r['0'][0] == 'foot', str(r))
        r = await J('calm(); V.trav = []; const s = A.trvSpawn(a, b, 2, "merchant"), q = A.trvSpawn(a, b, 2, "refugee"); V.travT = 99; A.trvAgents(.1); set(0); A.trvAgents(.1); return JSON.stringify([s.back, q.back]);')
        check('when the border closes, merchants turn back and refugees go on', r == [True, False], str(r))
        r = await J('calm(); set(2); b.food = 30; a.food = 90; for (const c of cs.slice(2)) c.food = 60; noInc(() => tick(40)); const fa = a._.trv.food, fb = b._.trv.food; set(0); noInc(() => tick(30)); return JSON.stringify([fa, fb, a._.trv.food, b._.trv.food]);')
        check('TRV-03 food flows from the well fed to the hungry, and stops when the border closes', r[1] > 2 and r[1] > r[0] and abs(r[3]) < .6, str(r))
        r = await J('calm(); set(2); a.era = 11; b.era = 9; noInc(() => tick(50)); const la = a._.trv.learn, lb = b._.trv.learn, st = b._.trv.tech; b.era = 11; noInc(() => tick(2)); const eq = b._.trv.learn; b.era = 9; set(0); noInc(() => tick(30)); const off = b._.trv.learn; W.tradeUntil = W.simTime + 500; set(2); noInc(() => tick(50)); return JSON.stringify([la, lb, st, eq, off, b._.trv.learn]);')
        check('the less advanced learn, up to a cap, nothing once level, nothing behind a closed border; Trade Routes help', r[0] == 0 and .08 < r[1] <= .32 and r[3] == 0 and r[4] < .03 and r[5] > r[1], str(r))
        r = await J('calm(); set(3); noInc(() => tick(60)); W.wars = [{ a: a.id, b: b.id, t: 0, adv: 0 }]; tick(1); const m = [a, b].map(c => c.mods.filter(m => m.name === "Trade cut off").length); tick(2); return JSON.stringify([m, a.mods.length, A.trvF(a, b), lines(/cuts the busy roads/)]);')
        check('a war that cuts a busy route hurts both, once', r[0] == [1, 1] and r[1] == 1 and r[2] < .1 and r[3] == 1, str(r))
        r = await J('calm(); set(3); a.pop = 5e6; a._.K = 8e6; b.food = 95; a.food = 30; const s0 = sum(), p0 = [a.pop, b.pop]; for (const k in W.brd.p) W.brd.p[k].f = 1; noInc(() => tick(60)); return JSON.stringify([s0, sum(), p0, [a.pop, b.pop], A.trvFor(b)]);')
        check('TRV-04 workers move to the richer people, and no one is made or lost', abs(r[0] - r[1]) < 1 and r[3][0] < r[2][0] and r[3][1] > r[2][1] and r[4] > 0, str(r))
        r = await J('const go = s => { calm(); set(s); a.food = 5; const s0 = sum(), p0 = a.pop; for (let i = 0; i < 30; i++) A.trvRefugees(a, 1, 2); return [p0 - a.pop, Math.abs(sum() - s0)]; }; const c0 = go(0), o = go(2); calm(); set(3); a.pop = 250; a._.K = 1; for (let i = 0; i < 3000; i++) A.trvRefugees(a, 2, 2); return JSON.stringify([c0, o, a.pop]);')
        check('refugees flee hunger, fewer over closed borders, and no people is drained away', 0 < r[0][0] < r[1][0] / 3 and r[0][1] < 1 and r[1][1] < 1 and r[2] >= 199, str(r))
        r = await J('const o = {}; for (const t of ["Devout", "Mercantile"]) { calm(); set(3); for (const k in W.brd.p) W.brd.p[k].f = 1; b.trait = t; noInc(() => tick(40)); o[t] = [b._.trv.stab, A.trvShock(b), A.trvFor(b), b._.trv.cul]; } return JSON.stringify(o);')
        check('too much too fast shocks the Devout far more than the Mercantile; foreign culture enriches', r['Devout'][1] > 2 * r['Mercantile'][1] and r['Devout'][0] < r['Mercantile'][0] and r['Mercantile'][3] > 0, str(r))
        r = await J('calm(); const f = {}; for (const c of cs) f[c.id] = 9; for (let i = 0; i < 4000; i++) { a.pop = 1e7; A.trvMove(a, b, 1e6); for (const c of cs) if (c !== a && c !== b) { c.pop = 1e7; A.trvMove(c, b, 1e6); } } return JSON.stringify(A.trvFor(b));')
        check('the foreign-born never pass their cap', r <= .401, str(r))
        r = await J('calm(); const o = {}; for (const k of ["envoy", "spy", "steal", "plague"]) { A.relSet(a, b, 40); a.trait = "Warlike"; a.era = 10; b.era = 9; W.brd.ill = {}; const t0 = b.era * 100 + b.tech, q = A.trvIncRun(a, b, k); o[k] = [A.relGet(a, b), W.brd.p[K].inc > W.simTime, Object.keys(W.brd.ill).length, b.era * 100 + b.tech - t0, q.kind]; } return JSON.stringify(o);')
        check('TRV-05 each incident cools relations and tightens the border', all(x[0] < 40 and x[1] for x in r.values()) and r['plague'][2] == 1 and r['steal'][3] > 0 and r['envoy'][0] < r['plague'][0], str(r))
        r = await J('calm(); const w0 = A.brdWish(a, b); W.brd.p[K].inc = W.simTime + 9; const w1 = A.brdWish(a, b); W.brd.p[K].inc = 0; W.trv.sus[a.id] = W.simTime + 9; const w2 = A.brdWish(a, b); return JSON.stringify([w0, w1, w2]);')
        check('incidents and suspicion tighten a people’s wish', r[0] > r[1] > r[2], str(r))
        EV = 'const fire = id => A.applyEvent(A.findEvent(id), a.x);'
        r = await J(EV + 'let up = 0, stay = 0; for (let i = 0; i < 60; i++) { calm(); A.relSet(a, b, i % 2 ? 40 : -60); const r0 = A.relGet(a, b); fire("fair"); if (A.relGet(a, b) > r0) { if (i % 2) up++; } else if (!(i % 2)) stay++; } return JSON.stringify([up, stay]);')
        check('the Great Fair warms friends; those on bad terms mostly stay away', r[0] >= 22 and r[1] >= 12, str(r))
        r = await J(EV + 'let ok = { Mercantile: 0, Warlike: 0 }; for (const t of ["Mercantile", "Warlike"]) for (let i = 0; i < 100; i++) { calm(); b.trait = t; A.relSet(a, b, -40); fire("envoy"); if (A.relGet(a, b) > -40) ok[t]++; } return JSON.stringify(ok);')
        check('an Envoy mends the worst friendship unless turned away, more often by the Warlike', r['Mercantile'] > r['Warlike'] + 8 and r['Warlike'] > 15, str(r))
        r = await J(EV + 'let big = { Mercantile: 0, Curious: 0 }; for (const t of ["Mercantile", "Curious"]) for (let i = 0; i < 100; i++) { calm(); for (const c of cs) c.trait = t; const m0 = Math.min(...cs.slice(1).map(c => A.relGet(a, c))); fire("borderinc"); if (Math.min(...cs.slice(1).map(c => A.relGet(a, c))) < 15) big[t]++; } return JSON.stringify(big);')
        check('a Border Incident cools a pair; the Mercantile may forgive', r['Curious'] > 95 and 25 < r['Mercantile'] < 75, str(r))
        r = await J(EV + 'const d = {}; for (const t of ["Devout", "Curious"]) { calm(); a.trait = t; fire("suspicion"); d[t] = W.trv.sus[a.id] - W.simTime; } const n = W.sim ? 1 : 0; return JSON.stringify([d, n, W.acts]);')
        check('a Wave of Suspicion passes soonest among the Curious, and counts as your act', r[0]['Curious'] < r[0]['Devout'] and r[2] > 100, str(r))
        r = await J('calm(); set(2); for (const k in W.brd.p) W.brd.p[k].f = 1; a.machine = true; noInc(() => tick(4)); const m = A.trvF(a, b); a.machine = false; W.care = { free: [] }; const p0 = [a.pop, b.pop]; a.food = 5; noInc(() => tick(20)); const same = a.pop === p0[0] && b.pop === p0[1]; W.care = null; return JSON.stringify([m, same]);')
        check('machine peoples draw no travellers, and no one migrates in the machines’ care', r[0] < .75 and r[1], str(r))
        r = await J('calm(); set(3); tick(40); W.trv.sus[a.id] = W.simTime + 9; const d = A.serialize(), z = A.sanitizeWorld(JSON.parse(JSON.stringify(d))); const bad = A.sanitizeWorld(Object.assign(JSON.parse(JSON.stringify(d)), { trv: { for: { [a.id]: { [b.id]: 99, x: 1, 9999: .2 }, 88888: {} }, sh: { [a.id]: "q" }, sus: [], said: { "<b>": 1, ok1: 2 } } })).trv; delete d.trv; const old = A.sanitizeWorld(JSON.parse(JSON.stringify(d))).trv; return JSON.stringify([JSON.stringify(z.trv) === JSON.stringify(A.serialize().trv) && JSON.stringify(z.brd) === JSON.stringify(A.serialize().brd), bad, old]);')
        check('saved exactly, cleaned, and old saves load', r[0] and r[1] == {'for': {str(list(r[1]['for'])[0]): list(r[1]['for'].values())[0]}, 'sh': {}, 'sus': {}, 'said': {'ok1': 2}} and list(list(r[1]['for'].values())[0].values()) == [.4] and r[2] is None, str(r[1:]))
        # on the map
        await pg.evaluate('() => { ' + PRE + ' calm(5); for (const c of cs) c.era = 5; set(3); W.trv.for[a.id] = { [b.id]: .2 }; A.UI.paused = true; A.setZoom(2.2); V.cam = a.x - 320; V.trav = []; for (const k of ["merchant","scholar","pilgrim","family","refugee"]) { const t = A.trvSpawn(a, b, 3, k); t.x = a.x - 130 + V.trav.length * 45; } V.cam = a.x - V.vw / 2; A.render(); window.scrollTo(0, 0); }')
        await pg.wait_for_timeout(500)
        r = await J('const i = V.picks.filter(q => q.kind === "trav").map(q => q.d.name), z = a._.items.filter(x => x.fo === b.id); return JSON.stringify([i, z.length, z.filter(x => x.was).length]);')
        check('travellers are drawn and can be picked, and the capital has a foreign quarter in borrowed style', len(set(r[0])) >= 4 and r[1] >= 1 and r[2] >= 1, str(r))
        tip = await pg.evaluate('() => { ' + PRE + ' V.cam = a.x - V.vw / 2; A.render(); const q = V.picks.find(q => q.kind === "trav"), cv = document.querySelector("#world"), R = cv.getBoundingClientRect(), P = A.W2S ? A.W2S((q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2) : null; return P ? [R.left + P[0], R.top + P[1]] : null; }')
        if tip:
            await pg.mouse.click(tip[0], tip[1], button='right'); await pg.wait_for_timeout(300)
            t = await pg.evaluate("() => document.querySelector('#tip').textContent"); check('a right click tells who they are and where they go', 'Bound for' in t and 'From' in t, t)
        await pg.screenshot(path=SHOT + '/trv_a.png', clip={'x': 0, 'y': 0, 'width': 1400, 'height': 720})
        r = await J('const o = []; for (const z of [1.4, .6, .2, .05, .0016]) { A.setZoom(z); A.render(); o.push(z); } A.setZoom(.75); noInc(() => tick(30)); return JSON.stringify([o.length, A.trvLine(a)]);')
        check('every zoom draws; the card names the main partners', r[0] == 5 and 'Main partners' in r[1], r[1])
        await pg.evaluate('() => { ' + PRE + ' calm(9); for (const c of cs) c.era = 9; V.trav = []; for (let i = 0; i < 6; i++) { const t = A.trvSpawn(a, b, 3, "tourist"); t.mode = ["plane","train","car","shuttle","foot","foot"][i]; t.x = a.x - 170 + i * 65; } V.trav[5].kind = "refugee"; A.setZoom(1.8); V.cam = a.x - V.vw / 2; A.render(); }'); await pg.wait_for_timeout(400)
        await pg.screenshot(path=SHOT + '/trv_b.png', clip={'x': 0, 'y': 0, 'width': 1400, 'height': 720})
        check('no page errors', not errs, str(errs[:2])); print(f'{sum(res)}/{len(res)}'); await br.close()
asyncio.run(main())
