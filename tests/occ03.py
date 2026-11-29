# OCC-03 the reservation: when the occupation holds (TB-08's Reservation ending), the Hevari move every people onto one strip of land,
# away from their colonies; walls at its edges with fences running out, patrol craft overhead; the towns left outside stand empty
# as ruins; inside, towns cannot grow past a village, no people leaves, advances an age or goes to space; saved and sanitised.
import asyncio, json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from playwright.async_api import async_playwright
_src = pathlib.Path(__file__).parent.joinpath('occ01.py').read_text(); exec(_src[:_src.index('async def main')].split('results = []')[0]); exec("SETUP" + _src.split('\nSETUP', 1)[1].split('async def main')[0])
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
HOLD = r'''() => { const A = window.__aoh, W = A.W, T = W.tb, a = W.fates.active.find(a => a.id === 'threebody'); W.occ.towers.forEach(t => t.g = .7);
  window.__pre = W.civs.filter(c => c.alive).map(c => ({ id: c.id, x: c.x })); window.__ru = (W.ruins || []).length;
  T.occ.res = 0; T.occ.foe = 1e9; T.occ.t0 = W.simTime - 121; A.tbAdvanced(a, .1); return JSON.stringify({ ended: W.fates.ended, res: W.occ && W.occ.res }); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        K = await ev("() => window.__aoh.RES")
        n = await ev(SETUP, 7311); await ev(ARRIVE)
        r = json.loads(await ev(HOLD))
        R = r['res']
        check('the Reservation ending builds the reservation', r['ended'] == 'occupation' and R and R['r'] > R['l'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, R = W.occ.res, cs = W.civs.filter(c => c.alive && !c.machine), L = V.lands.find(L => R.l >= L.l && R.r <= L.r);
          const wd = (a, b) => { const d = Math.abs(a - b) % 12000; return Math.min(d, 12000 - d); };
          return JSON.stringify({ n: cs.length, w: R.r - R.l, lw: L ? L.r - L.l : 0, inside: cs.every(c => c.x >= R.l && c.x <= R.r && c.l >= R.l - 1 && c.r <= R.r + 1), oneLand: !!L,
            towersIn: W.occ.towers.filter(t => t.x >= R.l && t.x <= R.r).length, gap: Math.min(...cs.map(c => Math.min(...cs.filter(o => o !== c).map(o => Math.abs(o.x - c.x)), 1e9))) }); }'''))
        want = min(max(K['RES_PER'] * r['n'], K['RES_MIN']), K['RES_MAX'])
        check('every people is moved onto one strip of one land, each with its own share, with no Hevari colony inside', r['inside'] and r['oneLand'] and r['towersIn'] == 0 and r['gap'] >= 60 and abs(r['w'] - min(want, r['lw'] - 60)) < 2, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, R = W.occ.res, pre = window.__pre, out = pre.filter(p => p.x < R.l || p.x > R.r), nr = (W.ruins || []).slice(window.__ru);
          const h = W.hist.map(e => e.h.replace(/<[^>]+>/g, ''));
          return JSON.stringify({ out: out.length, n: R.n, ruins: nr.length, near: out.every(p => nr.some(q => Math.abs(q.x - p.x) < 400)), marched: h.filter(x => /marched from their cities to the reservation/.test(x)).length, main: h.filter(x => /gather every people of the world onto one strip/.test(x)).length }); }'''))
        check('the towns left outside stand empty as ruins, and each moved people is told', r['out'] >= 1 and r['n'] == r['out'] and r['near'] and r['marched'] == r['out'] and r['main'] == 1, str(r))
        # villages only
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive && !c.machine); cs.forEach(c => c.pop = 5e9);
          const t = cs.map(c => A.tierOf(c)), s = cs.map(c => A.sitesOf(c).length); for (let i = 0; i < 300; i++) A.resTick(1);
          const save = W.occ.res; W.occ.res = null; const t0 = cs.map(c => A.tierOf(c)); W.occ.res = save; cs.forEach(c => A.ensureLayout(c));
          return JSON.stringify({ t, s, t0, pop: cs.map(c => Math.round(c.pop)), mil: Math.max(...cs.map(c => c.military)), hmax: Math.max(...cs.flatMap(c => c._.items.map(b => b.h))) }); }'''))
        check('towns inside cannot grow past a village, however many people there are', max(r['t']) <= K['RES_TIER'] and max(r['s']) <= 2 and min(r['t0']) > K['RES_TIER'] and r['hmax'] <= K['RES_H'], str(r))
        check('their numbers fall towards the Hevari limit and their armies stay small', max(r['pop']) <= 2 * K['RES_POP'] and r['mil'] <= 20, str(r['pop']))
        # running the world: borders stay inside, no new age, no space
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, R = W.occ.res, cs = W.civs.filter(c => c.alive && !c.machine); cs.forEach(c => { c.tech = 99.5; c.pop = 3e4; }); const e0 = cs.map(c => c.era), s0 = W.ships.filter(s => !s.hev && !s.freed).length, b0 = W.bases.length;
          const rnd = Math.random; let bad = 0; Math.random = () => 0.001; try { for (let i = 0; i < 40; i++) { A.shipTick(1); A.spaceTick(1); } } finally { Math.random = rnd; }
          for (let i = 0; i < 2500; i++) { A.step(0.1); if (W.civs.some(c => c.alive && !c.machine && (c.l < R.l - 1 || c.r > R.r + 1 || c.x < R.l || c.x > R.r))) bad++; }
          return JSON.stringify({ bad, locked: A.tbLocked(), era: cs.every((c, i) => !c.alive || c.era === e0[i]), ships: W.ships.filter(s => !s.hev && !s.freed).length - s0, bases: W.bases.length - b0, alive: W.civs.filter(c => c.alive).length, said: W.occ.res.said }); }'''))
        check('in the running world every border stays inside the walls', r['bad'] == 0 and r['alive'] >= 1, str(r))
        check('no people inside advances to a new age, and no ship of their own or base goes to space (OCC-05 levy ships under the Hevari banner aside)', r['locked'] and r['era'] and r['ships'] == 0 and r['bases'] == 0, str(r))
        check('life in the reservation is told over the years', r['said'] == 7, str(r['said']))
        # leaving: a new people can only appear inside; one found outside is carried back
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, R = W.occ.res, V = A.V, L = V.lands.find(L => L.r < R.l - 800 || L.l > R.r + 800) || V.lands[0], x = (L.l + L.r) / 2;
          const sp = A.spawnPeople(x), c = W.civs.find(c => c.alive && !c.machine); c.x = R.r + 900 > 11990 ? R.l - 900 : R.r + 900; c.l = c.x - 100; c.r = c.x + 100; A.resTick(1);
          return JSON.stringify({ sp, back: c.x >= R.l && c.x <= R.r && c.l >= R.l - 1 && c.r <= R.r + 1, told: W.hist.some(e => /outside the walls and carry them/.test(e.h)) }); }'''))
        check('no people may settle outside, and one found outside is carried back in', r['sp'] is False and r['back'] and r['told'], str(r))
        # no strange ground inside
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, R = W.occ.res, al = W.occ.al; for (let i = Math.floor(R.l / 100); i <= Math.floor(R.r / 100); i++) if (!A.V.seaCell[i]) al[i] = .6; W.occ.towers.forEach(t => t.state = 'grow');
          for (let i = 0; i < 60; i++) A.occAlTick(1); let inS = 0, n = 0; for (let i = Math.ceil(R.l / 100); i < Math.floor(R.r / 100); i++) { inS = Math.max(inS, al[i]); n++; } return JSON.stringify({ inS, n, out: A.occAlShare() }); }'''))
        check('the Hevari ground never takes root inside the reservation, but goes on outside', r['inS'] < .02 and r['n'] > 3 and r['out'] > .01, str(r))
        # on screen
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, R = W.occ.res; V.focus = null; A.setZoom(1.4); V.camY = null; V.dayT = .5;
          const look = x => { V.cam = x - V.vw / 2; A.render(); return V.picks; };
          const l = look(R.l), wl = l.filter(p => p.kind === 'reswall').length, fl = l.filter(p => p.kind === 'resfence').length, rr = look(R.r), wr = rr.filter(p => p.kind === 'reswall').length;
          let pat = 0; for (let x = R.l; x <= R.r; x += 400) pat = Math.max(pat, look(x).filter(p => p.kind === 'respatrol').length);
          const cv = document.querySelector('#world'), k = cv.width / cv.clientWidth, c2 = cv.getContext('2d');
          const cnt = () => { V.cam = R.l - V.vw / 2; A.render(); const [sx] = A.W2S(R.l, 0), [, sy0] = A.W2S(R.l, A.gy(R.l) - 90), [, sy1] = A.W2S(R.l, A.gy(R.l)); const d = c2.getImageData(Math.round((sx - 14) * k), Math.round(sy0 * k), Math.round(28 * k), Math.max(1, Math.round((sy1 - sy0) * k))).data;
            let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 170 && d[i + 2] > 190 && d[i + 2] >= d[i + 1]) n++; return n; };
          const on = cnt(); W.occ.res = null; const off = cnt(); W.occ.res = R; return JSON.stringify({ wl, fl, wr, pat, on, off }); }'''))
        check('walls stand at both edges with fences running out, and patrol craft fly over the strip', r['wl'] == 1 and r['fl'] >= 1 and r['wr'] == 1 and r['pat'] >= 1, str(r))
        check('the wall shows on screen (pale violet pixels)', r['on'] > 150 and r['on'] > 4 * (r['off'] + 1), str(r))
        tip = await ev(r'''() => { const A = window.__aoh, V = A.V, R = A.W.occ.res; V.cam = R.l - V.vw / 2; A.render(); const q = V.picks.find(p => p.kind === 'reswall'), cv = document.querySelector('#world'), rc = cv.getBoundingClientRect(), [sx, sy] = A.W2S((q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2);
          cv.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true, clientX: rc.left + sx, clientY: rc.top + sy, button: 2 })); const el = document.querySelector('#tip'); return el.style.display !== 'none' ? el.innerText : 'hidden'; }''')
        check('right-clicking the wall tells about the reservation', 'Reservation wall' in tip and 'Peoples inside' in tip, tip.replace('\n', ' | ')[:200])
        await ev("() => { const b = document.querySelector('#tipClose'); if (b) b.click(); }")
        r = json.loads(await ev(r'''() => { const A = window.__aoh, V = A.V, R = A.W.occ.res, out = {}; for (const k of ['resfence', 'respatrol']) { let q = null; for (let x = R.l; x <= R.r && !q; x += 300) { V.cam = x - V.vw / 2; A.render(); q = V.picks.find(p => p.kind === k); } out[k] = q ? A.tipBody({ p: q }).join(' ').replace(/<[^>]+>/g, ' ') : 'none'; }
          const c = A.W.civs.find(c => c.alive && !c.machine); out.card = A.tipBody({ civ: c }).join(' ').replace(/<[^>]+>/g, ' '); return JSON.stringify(out); }'''))
        check('the fence, the patrol craft and each people card have their own info', 'fence' in r['resfence'] and 'patrol craft' in r['respatrol'] and 'Reservation' in r['card'] and 'villages only' in r['card'], str(r)[:260])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, T = A.TEX, R = W.occ.res; A.buildTex(); const c = ((Math.round(R.l / 12000 * T.tw) % T.tw) + T.tw) % T.tw; let idx = -1; for (let r = 0; r < 6; r++) if (T.land[r * T.tw + c]) { idx = r * T.tw + c; break; }
          const on = [T.col[idx * 3], T.col[idx * 3 + 1], T.col[idx * 3 + 2]]; W.occ.res = null; A.buildTex(); const off = [T.col[idx * 3], T.col[idx * 3 + 1], T.col[idx * 3 + 2]]; W.occ.res = R; A.buildTex(); return JSON.stringify({ idx, on, off }); }'''))
        check('on the globe the walls show as pale violet lines', r['idx'] >= 0 and r['on'][2] > r['off'][2] + 40 and r['on'][2] >= r['on'][1], str(r))
        # saving
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.occ.res = { l: -50, r: 99999, said: 99, n: 'x' }; const b2 = A.sanitizeWorld(bad).occ.res;
          const b3 = A.sanitizeWorld(Object.assign(JSON.parse(JSON.stringify(d)), { occ: Object.assign(JSON.parse(JSON.stringify(d.occ)), { res: 'q' }) })).occ.res || null;
          const only = A.sanitizeWorld(Object.assign(JSON.parse(JSON.stringify(d)), { occ: { towers: [], res: d.occ.res } })).occ;
          const old = JSON.parse(JSON.stringify(d)); delete old.occ.res; const o2 = A.sanitizeWorld(old).occ;
          A.loadWorld(d); const loaded = JSON.parse(JSON.stringify(A.W.occ.res)); A.W.fates.ended = 'collapse'; A.riseAgain();
          return JSON.stringify({ same: JSON.stringify(back.occ.res) === JSON.stringify(d.occ.res), loaded: JSON.stringify(loaded) === JSON.stringify(d.occ.res), b2, b3, only: !!(only && only.res), old: (o2 && o2.res) || null, cycle: A.W.occ, lock: A.tbLocked() }); }'''))
        check('the reservation is saved and loaded back exactly', r['same'] and r['loaded'], str(r)[:200])
        b2 = r['b2']
        check('bad values are clamped or dropped; old saves have none; a new cycle starts without it', b2 and b2['l'] == 0 and b2['r'] == 12000 and b2['said'] == 7 and b2['n'] == 0 and r['b3'] is None and r['only'] and r['old'] is None and r['cycle'] is None and not r['lock'], str(r)[:260])
        print('errors:', errs[:3] if errs else 'no errors'); results.append(not errs)
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
