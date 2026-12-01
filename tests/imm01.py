# IMM-01 life extension: while the Ageless future runs, treatments that stop ageing spread through each human people from the Future
# Age (an ageless elite first), at a pace set by character (some Devout refuse); deaths fall and the land holds more people, births
# fall; the gap between the ageless few and the mortal many costs calm and brings riots, a mostly ageless people is calmer;
# when the future ends, ageing returns; card, panel; saved and sanitised.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = r'''() => { const A = window.__aoh; A.newWorld(6262); A.UI.random = false; for (let i = 0; i < 12000 && A.W.fates.edgeT == null; i++) A.step(0.1);
  const W = A.W; for (const a of [...W.fates.active]) A.endFate(a.id, 'faded'); W.fates.done = []; W.fates.ended = null; W.care = null; W.wars = []; W.asc = null; W.gdn = null; W.imm = null;
  const cs = W.civs.filter(c => c.alive); const T = ['Curious', 'Devout', 'Warlike', 'Mercantile']; cs.forEach((c, i) => { c.era = 11; c.machine = false; c.merged = false; c.trait = T[i % 4]; c.stability = 60; });
  W.fates.lastStart = -1e9; for (const id in W.fates.p) W.fates.p[id] = 0; scrollTo(0, 0); return JSON.stringify(cs.map(c => [c.id, c.trait])); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        ids = json.loads(await ev(SETUP))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), low = cs[cs.length - 1]; low.era = 9; A.startFate('immortal', 'event'); A.immTick(1); const lowK = A.immOf(low), lowNo = W.imm.no[low.id]; low.era = 11;
          for (const c of cs) W.imm.no[c.id] = 0; W.imm.k = {}; W.imm.said = {};
          for (let i = 0; i < 8; i++) A.immTick(1); const o = { k: cs.map(c => [c.trait, c.era, +A.immOf(c).toFixed(3)]), rich: W.hist.filter(e => /The rich of .* stop ageing/.test(e.h)).length, n: cs.length, low: lowK, lowNo: lowNo == null };
          return JSON.stringify(o); }'''))
        check('the Ageless starts: Future Age peoples begin to stop ageing, the rich first, told once each; earlier ages do not', r['low'] == 0 and r['lowNo'] and all(k > 0 for t, e, k in r['k'] if e >= 11) and r['rich'] == r['n'], str(r))
        k = {t: v for t, e, v in r['k'] if e >= 11}
        check('the pace follows character: the Mercantile buy it first, the Devout are slowest', k['Mercantile'] > k['Curious'] > k['Devout'] and k['Warlike'] < k['Curious'], str(k))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Devout'), m = W.civs.find(c => c.alive && c.trait === 'Curious'); let n = 0; const k0 = { ...W.imm.k }, s0 = { ...W.imm.said };
          for (let i = 0; i < 1000; i++) { delete W.imm.no[c.id]; A.immTick(0); n += W.imm.no[c.id]; } W.imm.no[c.id] = 1; W.imm.k[c.id] = .1; A.immTick(5); const refK = A.immOf(c);
          W.imm.no[c.id] = 0; m.merged = true; const mk = A.immOf(m); A.immTick(5); const mk2 = A.immOf(m); m.merged = false; W.imm.k = k0; W.imm.said = s0;
          return JSON.stringify({ refuse: n / 1000, refK, mk, mk2, told: W.hist.filter(e => /theft from heaven/.test(e.h)).length > 0 }); }'''))
        check('some Devout peoples refuse the treatments and do not take them up; the merged have no use for them', .25 < r['refuse'] < .45 and r['refK'] <= .1 and r['mk2'] < r['mk'] and r['told'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive), set = k => { W.imm.k[c.id] = k; return { b: +A.immBirth(c).toFixed(2), d: +A.immDeath(c).toFixed(2), K: +A.immK(c).toFixed(2), s: +A.immStab(c).toFixed(2) }; };
          const o = { z: set(0), elite: set(.3), half: set(.6), all: set(1) }; return JSON.stringify(o); }'''))
        check('births and deaths fall with the ageless share, and the land holds more people', r['all']['b'] == .4 and r['all']['d'] == .3 and r['all']['K'] == 1.35 and r['z']['b'] == 1 and r['z']['d'] == 1 and r['half']['b'] < 1, str(r))
        check('an ageless elite costs calm (most near a third), a mostly ageless people is calmer than before', r['elite']['s'] < -14 and r['z']['s'] == 0 and r['half']['s'] < 0 and r['all']['s'] == 8, str(r))
        # population in the running game: the same people, the same start, with and without the treatments
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Curious'), snap = JSON.stringify(A.serialize());
          const run = (k, p0, sec) => { A.loadWorld(JSON.parse(snap)); const w = A.W, cc = w.civs.find(x => x.id === c.id); w.wars = []; for (const x of w.civs) x.mods = []; A.step(0.1); const K0 = cc._.K / (k ? A.immK(cc) : 1);
            for (const x of w.civs) if (x.alive) w.imm.k[x.id] = k; w.imm.no[cc.id] = 0; cc.pop = p0 * K0; cc.food = p0 < 1 ? 85 : 30; const P = cc.pop; let st = 0;
            for (let i = 0; i < sec * 10; i++) { for (const x of w.civs) if (x.alive) w.imm.k[x.id] = k; A.step(0.1); } return { g: +(cc.pop / P).toFixed(4), K: Math.round(cc._.K), st: +cc.stability.toFixed(1) }; };
          const o = { lowK0: run(0, .4, 6), lowK1: run(1, .4, 6), hiK0: run(0, 1.5, 6), hiK1: run(1, 1.5, 6), st3: run(.3, .5, 40), st1: run(1, .5, 40) }; A.loadWorld(JSON.parse(snap)); return JSON.stringify(o); }'''))
        check('in the running world a young, well-fed people grows more slowly when most are ageless (fewer births)', r['lowK1']['g'] < r['lowK0']['g'] and r['lowK0']['g'] > 1, str({k: r[k] for k in ('lowK0', 'lowK1')}))
        check('an overcrowded, hungry people loses fewer to death, and the land holds about a third more', r['hiK1']['g'] > r['hiK0']['g'] and abs(r['lowK1']['K'] / r['lowK0']['K'] - 1.35) < .05, str({k: r[k] for k in ('hiK0', 'hiK1', 'lowK0', 'lowK1')}))
        check('stability: a people ruled by an ageless elite ends less calm than an ageless one', r['st3']['st'] < r['st1']['st'] - 8, f"elite {r['st3']['st']} vs all {r['st1']['st']}")
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); if (!A.immOnF()) A.startFate('immortal', 'event'); for (const c of cs) { W.imm.k[c.id] = .3; W.imm.no[c.id] = 0; c.stability = 60; }
          const R = Math.random; Math.random = () => .0001; const n0 = W.imm.riots, s0 = cs[0].stability; A.immTick(1); Math.random = R;
          return JSON.stringify({ riots: W.imm.riots - n0, ds: +(cs[0].stability - s0).toFixed(1), lines: W.hist.filter(e => /riot outside the clinics of the ageless/.test(e.h)).length }); }'''))
        check('the mortal many riot against the ageless few, costing calm', r['riots'] >= 1 and r['ds'] <= -4 and r['lines'] >= 1, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Mercantile'); W.imm.k[c.id] = .7; A.updateUI(); const clock = document.querySelector('#futures').innerText; const card = A.tipBody({ civ: c })[1].replace(/<[^>]+>/g, ' ');
          return JSON.stringify({ clock, card: card.slice(card.indexOf('Ageless'), card.indexOf('Ageless') + 120) }); }'''))
        check('the Futures panel shows the ageless share of humanity and the riots; the card shows a people’s share, births and deaths', 'no longer ages' in r['clock'] and 'peoples treated' in r['clock'] and '70% no longer age' in r['card'] and 'births' in r['card'] and 'deaths' in r['card'], r['clock'].replace('\n', ' | ')[-170:] + ' || ' + r['card'])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.imm.k = { 5: 2, 6: -1, x: .5, 7: 'a', 8: .25 }; bad.imm.no = { 5: 7, y: 1 }; bad.imm.riots = -3;
          const old = JSON.parse(JSON.stringify(d)); delete old.imm; const sb = A.sanitizeWorld(bad).imm;
          return JSON.stringify({ same: JSON.stringify(back.imm) === JSON.stringify(d.imm), bad: sb, old: A.sanitizeWorld(old).imm }); }'''))
        check('the ageless are saved and loaded back; bad values clamped or dropped; old saves have none', r['same'] and r['bad']['k'] == {'5': 1, '8': .25} and r['bad']['no'] == {'5': 1} and r['bad']['riots'] == 0 and r['old'] is None, str(r['bad']) + ' old=' + str(r['old']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); for (const c of cs) { W.imm.k[c.id] = .5; W.imm.said[c.id] = 3; } A.endFate('immortal', 'faded'); const on = A.immOnF();
          const k1 = A.immShare(); for (let i = 0; i < 20; i++) A.immTick(1); const k2 = A.immShare(); for (let i = 0; i < 30; i++) A.immTick(1);
          return JSON.stringify({ on, k1: +k1.toFixed(2), k2: +k2.toFixed(2), gone: W.imm === null, back: W.hist.filter(e => /grow old again/.test(e.h)).length, n: cs.length }); }'''))
        check('when the Ageless ends, ageing returns: the share falls to nothing and each people is told once', not r['on'] and r['k2'] < r['k1'] and r['gone'] and r['back'] == r['n'], str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
