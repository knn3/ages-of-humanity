# TRV-01 border states: each people wishes for a border by relations, need and character; the stricter wish wins; one step at a time
# with a wait; war, plague and shut borders close at once; care, the Reservation; card and info; saved, sanitised, old saves.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
res = []
def check(n, ok, info=''):
    res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + (f'  [{info}]' if info else ''))
PRE = r'''const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), a = cs[0], b = cs[1];
  const calm = () => { W.wars = []; W.pandemic = null; W.care = null; W.occ = null; for (const c of cs) { c.era = 8; c.tech = 0; c.trait = 'Curious'; c.food = 70; c.stability = 60; c.closed = 0; c.machine = false; } W.brd = { p: {}, ill: {} }; };
  const run = n => { let o = []; for (let i = 0; i < n; i++) { W.simTime += 2; A.brdTick(); o.push(A.brdOf(a, b)); } return o; }; const lines = re => W.hist.filter(e => re.test(e.h)).length;'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        async def J(body): return json.loads(await pg.evaluate('() => { ' + PRE + body + ' }'))
        await pg.evaluate('() => { const A = window.__aoh; A.newWorld(777); A.UI.random = false; for (let i = 0; i < 300; i++) A.step(0.1); }')
        r = await J('calm(); A.relSet(a, b, 100); return JSON.stringify([run(70), lines(/open their borders to each other/), lines(/lasting alliance/)]);')
        s = r[0]; check('good relations open a border step by step, from wary to allied', s[0] == 1 and s[-1] == 3 and all(y - x in (0, 1) for x, y in zip(s, s[1:])), str(s))
        check('each step waits, and an alliance takes longer', s.index(2) >= 9 and s.index(3) >= 44, f'open {s.index(2) * 2} s, allied {s.index(3) * 2} s')
        check('opening and allying are told once each', r[1] == 1 and r[2] == 1, str(r[1:]))
        r = await J('W.wars.push({a: a.id, b: b.id, t: 0, adv: 0}); const now = A.brdOf(a, b); const k = run(1); W.wars = []; return JSON.stringify([now, k, run(25)]);')
        check('war closes an allied border at once', r[0] == 0 and r[1] == [0])
        check('after peace it reopens one step at a time', r[2][0] == 0 and max(r[2]) >= 1 and r[2].index(1) >= 8, str(r[2]))
        r = await J('calm(); A.relSet(a, b, 100); run(15); W.brd.ill[a.id] = W.simTime + 9; const k = run(1); return JSON.stringify([k, run(3), lines(/turn back every traveller/), run(6), Object.keys(W.brd.ill).length]);')
        check('plague shuts an open border at once and is told; the sickness passes', r[0] == [0] and r[2] >= 1 and r[4] == 0, str(r))
        r = await J('calm(); A.relSet(a, b, 100); run(15); W.pandemic = { inf: { [b.id]: .2 }, at: {}, rec: [], pop0: 1, t0: 0, src: b.id }; const k = run(1); W.pandemic = null; return JSON.stringify(k);')
        check('so does the engineered plague', r == [0])
        r = await J('calm(); A.relSet(a, b, 100); run(15); a.closed = W.simTime + 5; return JSON.stringify(run(1));')
        check('and a people that closes itself off', r == [0])
        r = await J('calm(); const w = {}; A.relSet(a, b, 20); for (const t of ["Mercantile","Curious","Devout","Warlike"]) { a.trait = t; w[t] = A.brdWish(a, b); } a.trait = "Devout"; const base = A.brdWish(a, b); a.food = 10; const hungry = A.brdWish(a, b); a.food = 70; a.stability = 10; const unrest = A.brdWish(a, b); return JSON.stringify([w, base, hungry, unrest]);')
        w = r[0]; check('character sets the wish; hunger opens, unrest tightens', w['Mercantile'] > w['Curious'] > w['Devout'] > w['Warlike'] and r[2] > r[1] > r[3], str(r))
        r = await J('calm(); a.trait = "Mercantile"; b.trait = "Warlike"; A.relSet(a, b, 15); const la = A.brdLevel(A.brdWish(a, b), 1), lb = A.brdLevel(A.brdWish(b, a), 1); return JSON.stringify([la, lb, A.brdAim(a, b, 1).to]);')
        check('the stricter wish wins', r[0] > r[1] and r[2] == r[1], str(r))
        r = await J('calm(); let v = []; for (const x of [5, 12, 5, 12, 5, 12]) { A.relSet(a, b, x - 6); v.push(...run(6)); } return JSON.stringify(v);')
        check('relations wavering at a mark do not flicker the border', sum(x != y for x, y in zip(r, r[1:])) == 0, str(r))
        r = await J('calm(); A.relSet(a, b, -90); const v = run(15); W.care = { free: [] }; A.relSet(a, b, -90); const both = A.brdAim(a, b, 0).to; W.care.free = [b.id]; A.relSet(a, b, 100); const one = A.brdAim(a, b, 2).to; W.care = null; return JSON.stringify([v, both, one]);')
        check('bad relations close it; in the machines’ care borders are open, with those outside at most guarded', r[0][-1] == 0 and r[1] == 2 and r[2] == 1, str(r))
        r = await J('calm(); A.relSet(a, b, 100); W.occ = { res: { l: a.x - 50, r: a.x + 50 } }; const t = A.brdAim(a, b, 3).to; W.occ = null; a.machine = true; const m = A.brdAim(a, b, 3).to; a.machine = false; return JSON.stringify([t, m]);')
        check('behind the reservation walls at most guarded; machine peoples closed', r == [1, 0], str(r))
        r = await J('calm(); A.relSet(a, b, 100); run(60); const s1 = A.serialize(), b1 = A.sanitizeWorld(JSON.parse(JSON.stringify(s1))).brd; const bad = A.sanitizeWorld(Object.assign(JSON.parse(JSON.stringify(s1)), { brd: { p: { "x": 1, "1-999": { s: 2 }, [Object.keys(s1.brd.p)[0]]: { s: 99, t: "z", g: {}, told: -4 } }, ill: { q: 3, [a.id]: "no" } } })).brd; return JSON.stringify([JSON.stringify(b1) === JSON.stringify(s1.brd), bad]);')
        e = list(r[1]['p'].values()); check('saved exactly, and bad data is cleaned', r[0] and len(e) == 1 and e[0]['s'] == 3 and e[0]['told'] == 0 and e[0]['t'] == 0 and r[1]['ill'] == {}, str(r))
        r = json.loads(await pg.evaluate('() => { const A = window.__aoh, s = A.serialize(); delete s.brd; const n = A.W.hist.length; A.loadWorld(s); const W = A.W, cs = W.civs.filter(c => c.alive); A.relSet(cs[0], cs[1], 60); A.relSet(cs[0], cs[2], -80); A.brdTick(); return JSON.stringify([A.brdOf(cs[0], cs[1]), A.brdOf(cs[0], cs[2]), W.hist.length - n]); }'))
        check('an old save takes its borders from relations at once, with no flood of lines', r[0] == 2 and r[1] == 0 and r[2] <= 0, str(r))
        await pg.evaluate("() => { const t = document.querySelector('[data-tab=peoples], #tab-peoples'); if (t) t.click(); }"); await pg.wait_for_timeout(700)
        await pg.evaluate('() => window.__aoh.UI.paused = true'); await pg.wait_for_timeout(700)
        h = await pg.evaluate("() => [...document.querySelectorAll('#civs [data-f=borders]')].map(e => e.textContent)")
        check('every card lists its borders', len(h) >= 3 and all('Borders' in x and ':' in x for x in h), str(h))
        x = await pg.evaluate("() => { const b = document.querySelector('#civs [data-info=\"ctl:borders\"]'); b.click(); return document.querySelector('#pop').textContent; }")
        check('the info button explains them', 'stricter' in x, x[:80])
        c = pg.locator('#civs .civ').first; await c.scroll_into_view_if_needed(); await pg.screenshot(path=os.environ.get('SHOT', '/tmp/trv01.png'))
        check('no page errors', not errs, str(errs[:2])); print(f'{sum(res)}/{len(res)}'); await b.close()
asyncio.run(main())
