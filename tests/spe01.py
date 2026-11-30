# SPE-01 new branches of humanity: from the Future Age on (faster while the Branching runs) parts of a people split off as branches
# with their own name, colour, character and look: ocean folk on a coast (floating towns), engineered humans (Curious, Mercantile),
# uploaded minds (merged or uploading peoples). Colony peoples become their world's branch (Mars-born). Mods, card row, clock, drive,
# drawing, saved and sanitised.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
# four peoples, all big and in the Future Age (era given), traits fixed; no futures running
SETUP = r'''(era) => { const A = window.__aoh; A.newWorld(6161); A.UI.random = false; for (let i = 0; i < 300; i++) A.step(0.1);
  const W = A.W; W.wars = []; for (const a of [...W.fates.active]) A.endFate(a.id, 'faded'); W.fates.ended = null; W.spe = null; scrollTo(0, 0);
  const cs = W.civs.filter(c => c.alive), T = ['Curious', 'Devout', 'Mercantile', 'Warlike']; cs.forEach((c, i) => { c.era = era; c.machine = false; c.trait = T[i % 4]; c.merged = false; c.pop = 5e8; });
  return cs.map(c => [c.name, c.trait, Math.round(c.l), Math.round(c.r), A.speCoast(c)]); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP, 9)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.startFate('speciation', 'event'); for (let i = 0; i < 300; i++) A.speTick(1); const n = A.speCount(); A.endFate('speciation', 'faded'); return JSON.stringify({ n }); }'''))
        check('no people branches before the Future Age, even while the Branching runs', r['n'] == 0, str(r))
        civs = await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), o = {};
          for (const c of cs) o[c.trait] = { ocean: A.speCan(c, 'ocean'), eng: A.speCan(c, 'eng'), up: A.speCan(c, 'up'), coast: A.speCoast(c) };
          const c = cs.find(c => c.trait === 'Devout'); c.merged = true; o.mergedUp = A.speCan(c, 'up'); c.merged = false; return JSON.stringify(o); }'''))
        check('who can branch: ocean folk only from a coast, engineered from the Curious and Mercantile, uploaded only where minds have merged or uploaded',
              all(v['ocean'] == (v['coast'] != 0) for k, v in r.items() if k != 'mergedUp') and r['Curious']['eng'] and r['Mercantile']['eng'] and not r['Devout']['eng'] and not r['Warlike']['eng'] and not any(v['up'] for k, v in r.items() if k != 'mergedUp') and r['mergedUp'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Curious'), l0 = c.l, r0 = c.r, p0 = c.pop;
          const h = A.speSplit(c, 'eng'); const ban = A.V.banners.map(b => b.main + ' ' + b.sub).concat(document.querySelector('#banner').innerText).join('|'); const h2 = A.W.civs.find(x => x.alive && !A.speOf(x) && x !== c); if (h2) { const L = A.V.lands.find(L => h2.x >= L.l && h2.x <= L.r); h2.r = L.r - 20; } const o2 = h2 ? A.speSplit(h2, 'ocean') : null;
          return JSON.stringify({ kind: A.speOf(h), from: W.spe.from[h.id] === c.id, trait: h.trait, col: A.SPE.eng.colors.includes(h.color), name: h.name, edge: (h.l === l0 || h.r === r0) && h.l >= l0 - 1 && h.r <= r0 + 1, gap: h.r < c.l || h.l > c.r,
            pop: [+(h.pop / p0).toFixed(2), +(c.pop / p0).toFixed(2)], again: A.speCan(c, 'eng'), line: W.hist.some(e => e.h.includes(h.name) && /designed children/.test(e.h)), ban,
            ocean: o2 ? { side: A.speCoast(h2) > 0 ? o2.l > h2.x : o2.r < h2.x, kind: A.speOf(o2), trait: o2.trait } : null }); }'''))
        check('a branch splits off an edge of its people’s land, with its own name, colour and character, told with a banner', r['kind'] == 'eng' and r['from'] and r['trait'] == 'Curious' and r['col'] and r['edge'] and r['gap'] and r['line'] and 'Engineered' in r['ban'], str(r)[:300])
        check('the branch takes a share of the people; the same people does not put out that branch twice', r['pop'] == [.35, .65] and r['again'] is False, str(r['pop']) + ' ' + str(r['again']))
        check('ocean folk take the coast side of the land', bool(r['ocean']) and r['ocean']['side'] and r['ocean']['kind'] == 'ocean' and r['ocean']['trait'] in ('Mercantile', 'Devout'), str(r['ocean']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Devout' && !A.speOf(c)); c.merged = true; c.trait = 'Merged'; const h = A.speSplit(c, 'up');
          A.speTick(1); const m = k => W.civs.filter(c => c.alive && A.speOf(c) === k).map(c => c.mods.filter(m => m.name === A.SPE[k].mod.name).length);
          return JSON.stringify({ up: [A.speOf(h), h.trait, h.merged], mods: { eng: m('eng'), ocean: m('ocean'), up: m('up') } }); }'''))
        check('uploaded minds branch from a merged people as one mind (Merged)', r['up'] == ['up', 'Merged', True], str(r))
        check('each branch wears its own way of life (one mod each)', r['mods']['eng'] == [1] and r['mods']['ocean'] == [1] and r['mods']['up'] == [1], str(r['mods']))
        # natural branching while the Branching runs, from a fresh start
        await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.startFate('speciation', 'event'); let t = null; for (let i = 0; i < 400; i++) { A.speTick(1); if (t == null && A.speCount()) t = i; }
          const br = W.civs.filter(c => c.alive && A.speOf(c)).map(c => A.speOf(c)); A.updateUI(); return JSON.stringify({ t, br, n: A.speCount(), max: A.SPECFG.SPE_MAX, clock: document.querySelector('#futures').innerText.replace(/\n/g, ' | ') }); }'''))
        check('while the Branching runs, branches appear on their own within minutes, up to a cap', r['t'] is not None and r['t'] < 200 and 1 <= r['n'] <= r['max'], str(r)[:200])
        check('the Branching’s panel counts the branches', 'branch' in r['clock'] and str(r['n']) in r['clock'], r['clock'][:160])
        await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, o = {}; let n = 0; for (let k = 0; k < 6; k++) { W.spe = null; for (let i = 0; i < 300; i++) A.speTick(1); n += A.speCount(); for (const c of W.civs.filter(c => c.alive && A.speOf(c))) { c.alive = false; } }
          o.drift = n; return JSON.stringify(o); }'''))
        check('without the Branching, branches still drift apart now and then, far more slowly', r['drift'] <= 6, str(r))
        await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive); W.colonies = [{ id: 9001, name: 'Tharsians', color: '#ff9f6b', trait: 'Curious', body: 'mars', base: 'Jezero', pop: 6e7, parent: c.id, free: true, tension: 0, war: null, era: 12, tech: 0, born: Math.round(W.year) - 10 }];
          A.speTick(1); const before = !!(W.spe && W.spe.col[9001]); W.colonies[0].born = Math.round(W.year) - A.SPECFG.SPE_SPACE - 1; A.speTick(1); A.speTick(1);
          return JSON.stringify({ before, after: !!W.spe.col[9001], lines: W.hist.filter(e => /are Mars-born now/.test(e.h)).length, info: A.bodyLines('Mars').join(' ') }); }'''))
        check('a colony people on Mars becomes Mars-born after enough years, told once; the Mars close-up says so', not r['before'] and r['after'] and r['lines'] == 1 and 'Mars-born' in r['info'], str(r)[:260])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Curious'), S0 = W.spe; const d0 = A.fateDrives().speciation; const h = A.speSplit(c, 'eng'); const d1 = A.fateDrives().speciation;
          const card = A.tipBody({ civ: h })[1].replace(/<[^>]+>/g, ' '); return JSON.stringify({ d: +(d1 - d0).toFixed(3), card: card.slice(card.indexOf('Branch'), card.indexOf('Branch') + 130) }); }'''))
        check('branches feed the Branching future; the card names the branch and where it came from', r['d'] >= .11 and 'Engineered' in r['card'] and 'once part of the' in r['card'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V; const c = W.civs.find(c => c.alive && A.speOf(c) === 'eng') ; const oc = W.civs.find(x => x.alive && !A.speOf(x)); if (oc) { const L = V.lands.find(L => oc.x >= L.l && oc.x <= L.r); oc.r = L.r - 20; } const o = W.civs.find(c => c.alive && A.speOf(c) === 'ocean') || (oc ? A.speSplit(oc, 'ocean') : null);
          const look = x => { V.speDrawn = 0; V.speTowns = 0; A.setZoom(1); V.camTarget = null; V.cam = x - V.vw / 2; for (let i = 0; i < 40; i++) A.step(.05); A.render(); return [V.speDrawn, V.speTowns]; };
          const e = look(c.x), oo = o ? look(o.x) : null; return JSON.stringify({ e, oo }); }'''))
        check('branches are drawn their own way: their people on the strip, ocean towns on the sea off their coast', r['e'][0] > 0 and bool(r['oo']) and r['oo'][1] > 0, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d))); const bad = JSON.parse(JSON.stringify(d)); bad.spe.br = { 5: 'ocean', 6: 'fish', x: 'eng' }; bad.spe.n = { 5: 99, 6: 'a' };
          const old = JSON.parse(JSON.stringify(d)); delete old.spe; const B = A.sanitizeWorld(bad).spe;
          return JSON.stringify({ same: JSON.stringify(back.spe) === JSON.stringify(d.spe), n: Object.keys(d.spe.br).length, bbr: B.br, bn: B.n, old: A.sanitizeWorld(old).spe }); }'''))
        check('branches are saved and loaded back; bad values dropped; old saves have none', r['same'] and r['n'] >= 2 and r['bbr'] == {'5': 'ocean'} and r['bn'] == {'5': 7} and r['old'] is None, str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
