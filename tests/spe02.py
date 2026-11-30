# SPE-02 needs and conflicts: each branch needs one thing it cannot make (ocean folk and uploaded minds: energy; engineered: data;
# space-born colonies: air or water from home); it buys from its best supplier at peace (relations warm, both calmer), rivals bid
# for the same supplier (relations sour); with no supplier a shortage builds and ends in rationing or a war for the goods.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP0 = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
# three branches: ocean folk (from the Mercantile, on a coast), engineered (from the Curious), uploaded (from the Devout, merged);
# no goods anywhere; the parents keep their names in window._p
BR = r'''() => { const A = window.__aoh, W = A.W, V = A.V, cs = W.civs.filter(c => c.alive), by = t => cs.find(c => c.trait === t);
  const m = by('Mercantile'), L = V.lands.find(L => m.x >= L.l && m.x <= L.r); m.r = L.r - 20; const o = A.speSplit(m, 'ocean'), e = A.speSplit(by('Curious'), 'eng'); const d = by('Devout'); d.merged = true; d.trait = 'Merged'; const u = A.speSplit(d, 'up');
  W.elements = W.elements.filter(x => !['river', 'oil', 'coal', 'uranium', 'silicon', 'forest'].includes(x.type)); W.wars = []; for (const a of W.civs) for (const b of W.civs) if (a !== b) W.rel[[a.id, b.id].sort((x, y) => x - y).join('-')] = 0;
  window._b = { o: o.id, e: e.id, u: u.id, war: by('Warlike').id }; return JSON.stringify(window._b); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP0, 12); await ev(BR)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, B = window._b, c = id => W.civs.find(c => c.id === id), w = c(B.war);
          const s0 = A.speSupply(w, 'energy'); W.elements.push({ id: 99901, type: 'oil', x: w.x }, { id: 99902, type: 'coal', x: w.x + 5 }); const s1 = A.speSupply(w, 'energy'); W.elements = W.elements.filter(x => x.id < 99900);
          return JSON.stringify({ need: A.SPENEED.SPE_NEED, s: [s0, s1], ocean: [A.speSupply(c(B.o), 'water'), A.speSupply(c(B.o), 'air'), A.speSupply(c(B.o), 'energy')], up: A.speSupply(c(B.u), 'data'), eng: A.speSupply(c(B.e), 'data') }); }'''))
        check('each branch needs one thing it cannot make: ocean folk and the uploaded energy, the engineered data, the space-born air', r['need'] == {'ocean': 'energy', 'eng': 'data', 'up': 'energy', 'space': 'air'} and r['ocean'][2] == 0 and r['eng'] == 0, str(r['need']))
        check('supply comes from the land and from branches: oil and coal give energy, ocean folk give water and air, the uploaded give data', r['s'] == [0, 2] and r['ocean'][0] > 0 and r['ocean'][1] > 0 and r['up'] >= 2, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, B = window._b, c = id => W.civs.find(c => c.id === id), e = c(B.e), u = c(B.u); const r0 = A.W.rel[[e.id, u.id].sort((x, y) => x - y).join('-')] || 0;
          for (let i = 0; i < 30; i++) A.speNeedTick(1); const N = A.speNd(e), r1 = W.rel[[e.id, u.id].sort((x, y) => x - y).join('-')];
          return JSON.stringify({ s: N.s === u.id, dr: +(r1 - r0).toFixed(2), mb: e.mods.filter(m => m.name === 'Buying data').length, ms: u.mods.filter(m => m.name === 'Selling data').length, lines: W.hist.filter(x => /need data more than anything/.test(x.h)).length }); }'''))
        check('the engineered buy data from the uploaded: relations warm, both wear the trade, told once', r['s'] and r['dr'] >= 4 and r['mb'] == 1 and r['ms'] == 1 and r['lines'] == 1, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, B = window._b, c = id => W.civs.find(c => c.id === id), o = c(B.o), u = c(B.u), w = c(B.war), k = (a, b) => [a.id, b.id].sort((x, y) => x - y).join('-');
          W.elements.push({ id: 99903, type: 'oil', x: w.x }, { id: 99904, type: 'uranium', x: w.x + 4 }); const r0 = W.rel[k(o, u)] || 0; for (let i = 0; i < 30; i++) A.speNeedTick(1);
          return JSON.stringify({ so: A.speNd(o).s === w.id, su: A.speNd(u).s === w.id, dr: +((W.rel[k(o, u)] || 0) - r0).toFixed(2), line: W.hist.filter(x => /bid against each other/.test(x.h)).length }); }'''))
        check('ocean folk and the uploaded both buy energy from the same people and become rivals, told once', r['so'] and r['su'] and r['dr'] <= -2 and r['line'] == 1, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, B = window._b, c = id => W.civs.find(c => c.id === id), o = c(B.o), w = c(B.war), k = (a, b) => [a.id, b.id].sort((x, y) => x - y).join('-'), out = {};
          W.rel[k(o, w)] = -50; A.speNeedTick(1); out.hated = A.speNd(o).s; W.rel[k(o, w)] = 0; W.wars.push({ a: o.id, b: w.id, t: 0, adv: 0 }); A.speNeedTick(1); out.war = A.speNd(o).s; W.wars = []; return JSON.stringify(out); }'''))
        check('no one buys from a people it hates or is at war with', r['hated'] is None and r['war'] is None, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, B = window._b, c = id => W.civs.find(c => c.id === id), o = c(B.o), w = c(B.war), k = (a, b) => [a.id, b.id].sort((x, y) => x - y).join('-'), out = {};
          W.rel[k(o, w)] = -50; o.trait = 'Warlike'; o.stability = 60; const N = A.speNd(o); N.sh = 0; N.said = 0; let t = null;
          for (let i = 0; i < 200 && t == null; i++) { A.speNeedTick(1); if (W.wars.some(x => (x.a === o.id && x.b === w.id) || (x.b === o.id && x.a === w.id))) t = i; if (i === 50) { out.sh = +N.sh.toFixed(2); out.mod = o.mods.some(m => m.name === 'Short of energy'); out.st = o.stability; } }
          out.t = t; out.told = W.hist.filter(x => /run short of energy/.test(x.h)).length; out.war = W.hist.some(x => /go to war with .* for their energy/.test(x.h)); return JSON.stringify(out); }'''))
        check('with no one to buy from, a shortage builds: rationing, unrest, told once', .3 < r['sh'] < .6 and r['mod'] and r['st'] < 60 and r['told'] == 1, str(r))
        check('at its peak a Warlike branch goes to war for the goods', r['t'] is not None and 100 <= r['t'] <= 125 and r['war'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, B = window._b, c = id => W.civs.find(c => c.id === id), d = c(B.u), u = c(B.u), home = W.civs.find(x => x.alive && !A.speOf(x));
          W.elements.push({ id: 99905, type: 'river', x: home.x }); const other = W.civs.find(x => x.alive && x !== home && A.speSupply(x, 'air') + A.speSupply(x, 'water') === 0 && !A.speOf(x));
          W.colonies = [{ id: 9101, name: 'Tharsians', color: '#ff9f6b', trait: 'Curious', body: 'mars', base: 'Jezero', pop: 6e7, parent: home.id, free: false, tension: .5, war: null, era: 12, tech: 0, born: -9e4 },
            { id: 9102, name: 'Lunari', color: '#b8c4ff', trait: 'Curious', body: 'moon', base: 'Tycho', pop: 3e6, parent: other ? other.id : 1e8, free: false, tension: .5, war: null, era: 12, tech: 0, born: -9e4 }];
          W.spe.col[9101] = 1; W.spe.col[9102] = 1; for (let i = 0; i < 50; i++) A.speNeedTick(1); const [a, b] = W.colonies;
          return JSON.stringify({ a: [+a.tension.toFixed(2), Math.round(a.pop / 1e6)], b: [+b.tension.toFixed(2), +(b.pop / 3e6).toFixed(3)], la: W.hist.some(x => /still live on air and water shipped up/.test(x.h)), lb: W.hist.some(x => /No air or water comes up from Earth/.test(x.h)) }); }'''))
        check('space-born colonies live on air and water from home: supplied they calm down; cut off they shrink and grow restless', r['a'][0] < .5 and r['b'][0] > .5 and r['b'][1] < 1 and r['la'] and r['lb'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, B = window._b, c = id => W.civs.find(c => c.id === id), e = c(B.e); A.startFate('speciation', 'event'); A.updateUI();
          const card = A.tipBody({ civ: e })[1].replace(/<[^>]+>/g, ' '); return JSON.stringify({ card: card.slice(card.indexOf('Needs'), card.indexOf('Needs') + 60), clock: document.querySelector('#futures').innerText.replace(/\n/g, ' | ') }); }'''))
        check('the card says what a branch needs and who sells it; the Branching panel counts trading and short branches', 'Needs' in r['card'] and 'data' in r['card'] and 'buying from' in r['card'] and 'trading' in r['clock'], str(r)[:260])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, B = window._b, c = id => W.civs.find(c => c.id === id), e = c(B.e), s = c(A.speNd(e).s); V.speArcs = 0; A.setZoom(.3); V.camTarget = null; V.cam = (e.x + s.x) / 2 - V.vw / 2; A.render(); return JSON.stringify({ arcs: V.speArcs, d: Math.abs(e.x - s.x) }); }'''))
        check('trade routes are drawn as arcs between buyer and seller', r['arcs'] > 0, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d))); const bad = JSON.parse(JSON.stringify(d)); bad.spe.nd = { 5: { s: 'x', sh: 9, said: 99 }, 6: 3, z: {} }; bad.spe.ca = { 7: 2, 8: 'q' };
          const old = JSON.parse(JSON.stringify(d)); delete old.spe.nd; delete old.spe.ca; const B = A.sanitizeWorld(bad).spe, O = A.sanitizeWorld(old).spe;
          return JSON.stringify({ same: JSON.stringify(back.spe) === JSON.stringify(d.spe), n: Object.keys(d.spe.nd).length, bnd: B.nd, bca: B.ca, o: [O.nd, O.ca] }); }'''))
        check('needs, partners and shortages are saved and loaded back; bad values cleaned; old saves have none', r['same'] and r['n'] >= 3 and r['bnd'] == {'5': {'s': None, 'sh': 1, 'p': None, 'said': 7}} and r['bca'] == {'7': 2, '8': 1} and r['o'] == [{}, {}], str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
