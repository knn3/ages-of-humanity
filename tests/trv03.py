# Refugees drawn on the map: they go only where refugees are taken in, stop at a house (never the landmark), and say why they flee.
# Then natural worlds with nothing forced (N, default 8).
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
NAT = r'''(seed) => { const A = window.__aoh, W0 = A.newWorld(seed), V = A.V, seen = new Set(), o = { n: 0, ref: 0, enemy: 0, hungry: 0, care: 0, noWhy: 0, mark: 0, war: 0, era: 0, kinds: {} };
  for (let i = 0; i < 25000; i++) { A.step(.1); A.trvAgents(.1); V.t += .1; const W = A.W;
    for (const t of V.trav) { const a = W.civs.find(c => c.id === t.from), b = W.civs.find(c => c.id === t.to); if (!a || !b) continue; if (!t.back && W.wars.some(w => (w.a === a.id && w.b === b.id) || (w.a === b.id && w.b === a.id))) o.war++; if (seen.has(t)) continue; seen.add(t); o.n++; o.kinds[t.kind] = (o.kinds[t.kind] || 0) + 1;
      const m = (b._.items || []).find(q => q.k === 0 && q.t === A.PLAN0[b.era]); if (m && t.tx > m.x && t.tx < m.x + m.w && !b.merged) o.mark++;
      if (t.kind === 'refugee' && !t.back) { o.ref++; if (b.food <= 24) o.hungry++; if (!t.why) o.noWhy++; } } o.era = Math.max(o.era, W.topEra); }
  return JSON.stringify(o); }'''
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(**LAUNCH); pg = await br.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        async def J(body): return json.loads(await pg.evaluate('() => { ' + PRE + body + ' }'))
        await pg.evaluate('() => { const A = window.__aoh; A.newWorld(777); A.UI.random = false; for (let i = 0; i < 400; i++) A.step(0.1); }')
        r = await J('calm(); set(2); const c = cs[2]; for (const q of cs) q.food = 60; a.food = 10; b.food = 20; W.wars = [{ a: a.id, b: c.id, t: 0, adv: 0 }]; const out = {}; for (let i = 0; i < 400; i++) { const t = A.trvSpawn(a, b, 2); if (t.kind === "refugee") out[t.to] = (out[t.to] || 0) + 1; } const H = A.trvHavens(a).map(q => q[0].id); return JSON.stringify([out, H, b.id, c.id, A.trvWhy(a), c.name]);')
        check('refugees go only to havens, never to the hungry or an enemy', sum(r[0].values()) > 50 and {int(k) for k in r[0]} <= set(r[1]) and r[2] not in r[1] and r[3] not in r[1], str(r))
        check('the reason names the war and the hunger', r[4] == 'war with the ' + r[5] + ', hunger', r[4])
        r = await J('calm(); set(2); const o = []; for (const e of [0, 3, 6, 9, 12, 14]) { for (const c of cs) c.era = e; A.render(); for (let i = 0; i < 30; i++) for (const k of ["refugee", "tourist", "merchant"]) { const x = A.trvDoor(b, a, k), m = (b._.items || []).find(q => q.k === 0 && q.t === A.PLAN0[b.era]); o.push(!(m && x > m.x && x < m.x + m.w)); } } return JSON.stringify([o.length, o.filter(x => x).length]);')
        check('no road ends at the landmark, in any age', r[0] == r[1], str(r))
        r = await J('calm(); set(2); for (const c of cs) c.food = 60; a.food = 10; V.trav = []; V.travT = 99; const t = A.trvSpawn(a, b, 2, "refugee"); W.wars = [{ a: a.id, b: b.id, t: 0, adv: 0 }]; A.trvAgents(.1); const r1 = [t.back, t.to !== b.id]; W.wars = cs.slice(1).map(q => ({ a: a.id, b: q.id, t: 0, adv: 0 })); A.trvAgents(.1); return JSON.stringify([r1, t.back]);')
        check('a war on the way sends refugees to another haven, or home', r == [[False, True], True], str(r))
        r = await J('calm(); set(2); V.trav = []; V.travT = 99; const t = A.trvSpawn(a, b, 2, "refugee"); t.x = t.tx - 30; let n = 0, inn = 0; while (V.trav.includes(t) && n++ < 400) { A.trvAgents(.1); if (t.in > 0) inn++; } return JSON.stringify([n, inn]);')
        check('the group goes in one after another, then is gone', r[0] < 100 and r[1] > 5, str(r))
        await pg.evaluate('() => { ' + PRE + ' calm(9); a.food = 10; V.trav = []; A.setZoom(1.6); const t = A.trvSpawn(a, b, 2, "refugee"); V.cam = a.x - V.vw / 2; A.render(); }')
        tip = await pg.evaluate('() => { const A = window.__aoh, V = A.V, q = V.picks.find(q => q.kind === "trav"), cv = document.querySelector("#world"), R = cv.getBoundingClientRect(); const P = q && A.W2S((q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2); return P ? [R.left + P[0], R.top + P[1]] : null; }')
        await pg.mouse.click(tip[0], tip[1], button='right'); await pg.wait_for_timeout(300); t = await pg.evaluate("() => document.querySelector('#tip').textContent")
        check('a right click says what they flee', 'Fleeing: ' in t, t); await pg.screenshot(path=SHOT + '/trv_why.png')
        N = int(os.environ.get('N', 8)); T = {}
        for i in range(N):
            o = json.loads(await pg.evaluate(NAT, 8800 + 61 * i)); print('world', i, o)
            for k, v in o.items():
                if k != 'kinds': T[k] = T.get(k, 0) + v
        check('natural worlds: no one walks to an enemy', T['war'] == 0, str(T)); check('natural worlds: refugees have a reason, none to the hungry, none to the landmark', T['ref'] > 0 and T['noWhy'] == T['hungry'] == T['mark'] == 0)
        check('no page errors', not errs, str(errs[:2])); print(f'{sum(res)}/{len(res)}'); await br.close()
asyncio.run(main())
