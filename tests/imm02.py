# IMM-02 stagnation and revolt: the ageless slow progress and calm a people; past half ageless the young grow restless and revolt;
# a revolt ends in reform (share held low, progress back) or is crushed (an ageless empire); once its span has run the world's
# verdict by population closes the Ageless: the Ageless Empire ending, or the Reform; told even after another ending; panel, card,
# saved and sanitised.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = open(pathlib.Path(__file__).with_name('imm01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
# the Ageless running, every people treated with the given share, no refusals, no revolts yet
ON = r'''(k) => { const A = window.__aoh, W = A.W; if (!A.immOnF()) A.startFate('immortal', 'event'); A.immTick(0); const M = W.imm; M.y = {}; M.rv = {}; M.out = null;
  for (const c of W.civs.filter(c => c.alive)) { M.no[c.id] = 0; M.k[c.id] = k; M.said[c.id] = 7; } W.fates.ended = null; return true; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP); await ev(ON, .8)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive), M = W.imm, o = {};
          for (const [k, rv] of [[0, 0], [.5, 0], [1, 0], [1, 1], [1, 2]]) { M.k[c.id] = k; if (rv) M.rv[c.id] = rv; else delete M.rv[c.id]; o[k + ':' + rv] = [+A.immSlow(c).toFixed(3), +(A.immStab(c) + A.immStill(c)).toFixed(2)]; }
          delete M.rv[c.id]; M.k[c.id] = .8; return JSON.stringify(o); }'''))
        check('the ageless slow progress (half at all ageless; a third of that once reformed, as slow in an empire)', r['0:0'][0] == 1 and r['0.5:0'][0] == .75 and r['1:0'][0] == .5 and abs(r['1:1'][0] - .833) < .01 and r['1:2'][0] == .5, str(r))
        check('and a people ruled by its ageless grows calmer (most in an ageless empire, least once reformed)', r['1:0'][1] == 16 and r['1:2'][1] == 20 and r['1:1'][1] < r['1:0'][1] and r['0:0'][1] == 0, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Curious'), snap = JSON.stringify(A.serialize());
          const run = k => { A.loadWorld(JSON.parse(snap)); const w = A.W, cc = w.civs.find(x => x.id === c.id); w.wars = []; for (const x of w.civs) x.mods = []; for (const x of w.civs) if (x.alive) w.imm.k[x.id] = k; w.imm.y = {}; A.step(0.1); const m = cc._.mult;
            cc.stability = 50; let s = 0; for (let i = 0; i < 300; i++) { for (const x of w.civs) if (x.alive) { w.imm.k[x.id] = k; w.imm.y[x.id] = 0; } A.step(0.1); } return { m: +m.toFixed(3), st: +cc.stability.toFixed(1) }; };
          const o = { k0: run(0), k8: run(.8) }; A.loadWorld(JSON.parse(snap)); return JSON.stringify(o); }'''))
        check('in the running world: progress falls (research pace about 0.6× at 80% ageless) and stability rises', abs(r['k8']['m'] / r['k0']['m'] - .6) < .05 and r['k8']['st'] > r['k0']['st'] + 5, str(r))
        await ev(ON, .8)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, M = W.imm, cs = W.civs.filter(c => c.alive), o = {};
          const lo = cs[0]; const y = {}; for (const c of cs) M.y[c.id] = 0; A.immYouthTick(lo, .3, 10); o.below = M.y[lo.id];
          for (const c of cs) A.immYouthTick(c, .8, 5); for (const c of cs) y[c.trait] = M.y[c.id]; o.y = y;
          const c = cs.find(c => c.trait === 'Curious'); M.y[c.id] = .49; A.immYouthTick(c, .8, 1); o.half = W.hist.filter(e => /have nowhere to go/.test(e.h)).length;
          const R = Math.random; Math.random = () => .01; M.y[c.id] = .999; A.immYouthTick(c, .8, 1); Math.random = R; o.rv = M.rv[c.id]; o.yAfter = M.y[c.id] == null;
          o.told = W.hist.filter(e => /The young revolt\./.test(e.h)).length; return JSON.stringify(o); }'''))
        check('below half ageless the young stay quiet; above it they grow restless by character (Warlike fastest, Devout slowest)', r['below'] == 0 and r['y']['Warlike'] > r['y']['Curious'] > r['y']['Mercantile'] > r['y']['Devout'] > 0, str(r))
        check('restlessness is told at half; at full the young revolt and it is told', r['half'] == 1 and r['rv'] in (1, 2) and r['yAfter'] and r['told'] == 1, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, M = W.imm, c = W.civs.find(c => c.alive && c.trait === 'Curious'), w = W.civs.find(c => c.alive && c.trait === 'Warlike'), o = {};
          M.k[c.id] = .5; o.c5 = A.immRefP(c); M.k[c.id] = .9; o.c9 = A.immRefP(c); M.k[w.id] = .5; o.w5 = A.immRefP(w);
          let n = 0; for (let i = 0; i < 600; i++) { M.k[c.id] = .6; delete M.rv[c.id]; if (A.immRevolt(c) === 'reform') n++; } o.share = n / 600; delete M.rv[c.id]; return JSON.stringify(o); }'''))
        check('reform is likelier with more mortal young and among the Curious than the Warlike; both outcomes happen', r['c5'] > r['c9'] and r['c5'] > r['w5'] and .4 < r['share'] < .85, str(r))
        await ev(ON, .8)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, M = W.imm, cs = W.civs.filter(c => c.alive), a = cs[0], b = cs[1];
          const s0 = a.stability = 60; A.immRevolt(a, 'reform'); A.immRevolt(b, 'empire'); const sa = a.stability; for (let i = 0; i < 40; i++) A.immTick(1);
          return JSON.stringify({ ka: A.immOf(a), kb: A.immOf(b), sa, sa0: s0, sl: [+A.immSlow(a).toFixed(2), +A.immSlow(b).toFixed(2)], ref: W.hist.filter(e => /reform\. The ageless keep their lives/.test(e.h)).length, cr: W.hist.filter(e => /crush the revolt/.test(e.h)).length }); }'''))
        check('a reformed people holds its ageless to about a third and gets its progress back; a crushed one stays ageless and slow', abs(r['ka'] - .35) < .01 and r['kb'] >= .8 and r['sl'][0] > .9 and r['sl'][1] < .6 and r['ref'] >= 1 and r['cr'] >= 1 and r['sa'] < r['sa0'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, M = W.imm, cs = W.civs.filter(c => c.alive), o = {}; M.rv = {}; o.none = A.immVerdict();
          cs[0].pop = 1e9; cs[1].pop = 3e9; M.rv[cs[0].id] = 1; M.rv[cs[1].id] = 2; o.big = A.immVerdict(); cs[0].pop = 5e9; o.flip = A.immVerdict(); return JSON.stringify(o); }'''))
        check('the verdict goes by population among the peoples that revolted (none: no verdict yet)', r['none'] is None and r['big'] == 'empire' and r['flip'] == 'reform', str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates, M = W.imm, cs = W.civs.filter(c => c.alive); const snap = JSON.stringify(A.serialize()), o = {};
          const close = v => { A.loadWorld(JSON.parse(snap)); const w = A.W, F = w.fates, M = w.imm; F.ended = null; const a = F.active.find(a => a.id === 'immortal'); a.t0 = w.simTime - A.FATES.immortal.span - 2; M.rv = {};
            const cs = w.civs.filter(c => c.alive); for (const c of cs) M.k[c.id] = .8; M.rv[cs[0].id] = v === 'reform' ? 1 : 2; A.fateTick(1); document.querySelectorAll('#modal').forEach(m => m.style.display = 'none');
            const before = { a: A.immOf(cs[0]), b: A.immOf(cs[1]) }; for (let i = 0; i < 80; i++) A.immTick(1);
            return { ended: F.ended, out: w.imm && w.imm.out, hist: F.hist.filter(e => e.id === 'immortal').map(e => e.out).pop(), a: +A.immOf(cs[0]).toFixed(2), b: +A.immOf(cs[1]).toFixed(2), text: w.hist.filter(e => /^<b>The Ageless(?: Empire)?\.<\/b>/.test(e.h)).map(e => e.h.slice(0, 60)).pop() || '' }; };
          o.emp = close('empire'); o.ref = close('reform'); A.loadWorld(JSON.parse(snap)); return JSON.stringify(o); }'''))
        check('a world mostly crushed ends history in the Ageless Empire; its ageless stay', r['emp']['ended'] == 'immortal' and r['emp']['out'] == 'empire' and r['emp']['hist'] == 'ending' and r['emp']['b'] >= .8, str(r['emp']))
        check('a world mostly reformed ends the Ageless in the Reform: reformed peoples keep their ageless under terms, the rest grow old again', r['ref']['ended'] is None and r['ref']['out'] == 'reform' and r['ref']['hist'] == 'reform' and abs(r['ref']['a'] - .35) < .01 and r['ref']['b'] == 0 and 'Reform' in r['ref']['text'], str(r['ref']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates, M = W.imm; F.ended = 'galactic'; const a = F.active.find(a => a.id === 'immortal'); a.t0 = W.simTime - A.FATES.immortal.span - 2;
          const cs = W.civs.filter(c => c.alive); M.rv = {}; M.rv[cs[0].id] = 2; A.fateTick(1); const o = { on: A.immOnF(), ended: F.ended, out: W.imm.out, told: W.hist.filter(e => /^<b>The Ageless Empire\.<\/b>/.test(e.h)).length }; F.ended = null; return JSON.stringify(o); }'''))
        check('in a world that already reached another ending the verdict is still told (no second ending)', not r['on'] and r['ended'] == 'galactic' and r['out'] == 'empire' and r['told'] >= 1, str(r))
        await ev(ON, .8)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, M = W.imm, cs = W.civs.filter(c => c.alive); M.rv[cs[0].id] = 1; M.rv[cs[1].id] = 2; M.y[cs[2].id] = .4; A.updateUI(); const clock = document.querySelector('#futures').innerText;
          const card = i => { const t = A.tipBody({ civ: cs[i] })[1].replace(/<[^>]+>/g, ' '); return t.slice(t.indexOf('Ageless'), t.indexOf('Ageless') + 200); }; return JSON.stringify({ clock, c0: card(0), c1: card(1), c2: card(2) }); }'''))
        check('the panel counts stagnant peoples and revolts; the card shows slower progress and each people’s revolt', 'stagnant' in r['clock'] and '1 reformed, 1 crushed' in r['clock'] and 'progress' in r['c2'] and '40% of the way to revolt' in r['c2'] and 'reformed' in r['c0'] and 'ageless empire' in r['c1'], r['clock'].replace('\n', ' | ')[-150:] + ' || ' + r['c2'])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.imm.y = { 5: 3, x: .2, 6: .5 }; bad.imm.rv = { 5: 9, 6: 1, 7: 0, z: 2 }; bad.imm.out = 'boom'; const old = JSON.parse(JSON.stringify(d)); delete old.imm.y; delete old.imm.rv; delete old.imm.out;
          const sb = A.sanitizeWorld(bad).imm, so = A.sanitizeWorld(old).imm; return JSON.stringify({ same: JSON.stringify(back.imm) === JSON.stringify(d.imm), y: sb.y, rv: sb.rv, out: sb.out, old: [so.y, so.rv, so.out] }); }'''))
        check('revolts and the verdict are saved and loaded back; bad values clamped or dropped; IMM-01 saves load with none', r['same'] and r['y'] == {'5': 1, '6': .5} and r['rv'] == {'5': 2, '6': 1} and r['out'] is None and r['old'] == [{}, {}, None], str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
