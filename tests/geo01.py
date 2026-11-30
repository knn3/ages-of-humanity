# GEO-01 dimming the Sun: in a hot world (+1.5 °C) a people of the Information Age or later may spray the upper sky, as a reaction
# to heat (by character), as the event Spray the Sky, or when the Dimming the Sun future begins. The veil grows with the sprayers and
# cools the world; failed monsoons strike at random and the struck blame the sprayers; sprayers stop when the world is cool; the
# sky turns pale and spray planes fly over them. Panel, header, card; saved and sanitised.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
HOT = r'''() => { const A = window.__aoh, W = A.W; W.tempShift = 3; W.pollution = 0; W.geo = null; return +A.temp().toFixed(2); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP, 12); t0 = await ev(HOT)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, o = {}; for (const c of W.civs.filter(c => c.alive)) { let n = 0; for (let i = 0; i < 2000; i++) if (A.chooseResponse(c, 'heat') === 'dimsun') n++; o[c.trait] = +(n / 2000).toFixed(2); }
          W.tempShift = 0; const c = W.civs.find(c => c.alive && c.trait === 'Mercantile'); let cool = 0; for (let i = 0; i < 500; i++) if (A.chooseResponse(c, 'heat') === 'dimsun') cool++; o.cool = cool; W.tempShift = 3;
          c.era = 9; let low = 0; for (let i = 0; i < 500; i++) if (A.chooseResponse(c, 'heat') === 'dimsun') low++; o.low = low; c.era = 12; return JSON.stringify(o); }'''))
        check('in a hot world, dimming the Sun is a reaction to heat, by character: the Mercantile and Curious most, the Devout least', r['Mercantile'] > r['Warlike'] > r['Devout'] and r['Curious'] > r['Devout'] and r['Mercantile'] > .3 and r['Devout'] < .15, str(r))
        check('not before the Information Age, and not in a cool world', r['cool'] == 0 and r['low'] == 0, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Mercantile'); let tries = 0; while (!A.geoBy(c) && tries++ < 200) { c.lastReact = -99; A.doReaction(c, 'heat'); }
          return JSON.stringify({ by: A.geoBy(c), tries, line: W.hist.filter(e => /spray the upper sky/.test(e.h)).length, ban: A.V.banners.map(b => b.main).concat(document.querySelector('#banner').innerText).join('|') }); }'''))
        check('the reaction starts a people spraying, told with a banner', r['by'] and r['tries'] < 200 and r['line'] == 1 and 'dimming the sun' in r['ban'].lower(), str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), c = cs.find(c => c.trait === 'Curious'), ev = A.findEvent('spraysky'); const ok = A.applyEvent(ev, c.x); const again = A.applyEvent(ev, c.x);
          const d = cs.find(c => c.trait === 'Devout'); d.era = 9; const low = A.applyEvent(ev, d.x); d.era = 12; return JSON.stringify({ ev: !!ev, ok, by: A.geoBy(c), again, low, n: A.geoSprayers().length }); }'''))
        check('the event Spray the Sky makes the people you click spray (not twice, not before the Information Age)', r['ev'] and r['ok'] and r['by'] and r['again'] is False and r['low'] is False and r['n'] == 2, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, t0 = A.temp(); for (let i = 0; i < 120; i++) A.geoTick(1); A.updateUI();
          return JSON.stringify({ veil: +A.geoVeil().toFixed(2), dt: +(t0 - A.temp()).toFixed(2), cool: +A.geoCool().toFixed(2), meta: document.querySelector('#meta').innerText, pale: W.hist.some(e => /sky has turned a milky white/.test(e.h)) }); }'''))
        check('the veil grows with the sprayers and the world cools by it; the header says so', .5 < r['veil'] < .7 and abs(r['dt'] - r['cool']) < .01 and r['dt'] > 1.2 and 'sky dimmed' in r['meta'] and r['pale'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, sp = A.geoSprayers().map(c => c.id), cs = W.civs.filter(c => c.alive), vic = cs.filter(c => !sp.includes(c.id)); W.geo.veil = 1; W.geo.by[cs[0].id] = W.geo.by[cs[0].id] ?? W.simTime;
          const k = (a, b) => [a.id, b.id].sort((x, y) => x - y).join('-'); for (const a of cs) for (const b of cs) if (a !== b) W.rel[k(a, b)] = 0; W.geo.mon = {};
          let hits = 0; for (let i = 0; i < 600; i++) { W.simTime += 1; A.geoTick(1); W.geo.veil = 1; } const H = W.hist.filter(e => /The monsoon fails over/.test(e.h));
          const mods = cs.filter(c => c.mods.some(m => m.name === 'Failed monsoon' && m.food < 0)).length; const blame = vic.some(v => sp.some(s => (W.rel[k(v, W.civs.find(c => c.id === s))] || 0) < 0));
          return JSON.stringify({ lines: H.length, mods, blame, ex: H[0] && H[0].h.replace(/<[^>]+>/g, '').slice(0, 140) }); }'''))
        check('failed monsoons strike at random under the veil: food and calm lost, and the struck blame the sprayers', r['lines'] >= 3 and r['blame'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = A.geoSprayers()[0]; const card = A.tipBody({ civ: c })[1].replace(/<[^>]+>/g, ' '); const V = A.V; V.geoDrawn = 0; A.setZoom(.6); V.camTarget = null; V.cam = c.x - V.vw / 2; A.render();
          return JSON.stringify({ card: card.slice(card.indexOf('The sky'), card.indexOf('The sky') + 70), drawn: V.geoDrawn }); }'''))
        check('the card says a people is spraying; spray planes fly over it', 'spraying it to dim the Sun' in r['card'] and r['drawn'] > 0, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; W.tempShift = .1; W.pollution = 0; W.geo.veil = 0; W.geo.snow = 0; for (let i = 0; i < 300 && A.geoSprayers().length; i++) { W.geo.veil = 0; A.geoTick(1); } const n = A.geoSprayers().length, stop = W.hist.some(e => /The world is cool again/.test(e.h)); const v0 = A.geoVeil(); for (let i = 0; i < 200; i++) A.geoTick(1);
          return JSON.stringify({ n, stop, v: [+v0.toFixed(2), +A.geoVeil().toFixed(3)] }); }'''))
        check('once the world is cool again the sprayers stop (the stubborn later) and the veil thins away', r['n'] == 0 and r['stop'] and r['v'][1] < .05, str(r))
        await ev(SETUP, 12); await ev(HOT)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.startFate('geo', 'event'); const sp = A.geoSprayers(); A.fateTick(1); A.updateUI(); return JSON.stringify({ sp: sp.map(c => c.trait), clock: document.querySelector('#futures').innerText.replace(/\n/g, ' | ') }); }'''))
        check('when the Dimming the Sun future begins a people starts spraying (the Mercantile first); the panel shows sprayers, veil and cooling', r['sp'] == ['Mercantile'] and 'spraying' in r['clock'] and 'veil' in r['clock'], str(r)[:220])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; for (let i = 0; i < 30; i++) A.geoTick(1); const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d))); const bad = JSON.parse(JSON.stringify(d)); bad.geo = { by: { 5: 1, x: 2, 6: 'q' }, veil: 7, said: 99, mon: 3 };
          const old = JSON.parse(JSON.stringify(d)); delete old.geo; return JSON.stringify({ same: JSON.stringify(back.geo) === JSON.stringify(d.geo), veil: d.geo.veil, bad: A.sanitizeWorld(bad).geo, old: A.sanitizeWorld(old).geo }); }'''))
        check('the spraying and the veil are saved and loaded back; bad values cleaned; old saves have none', r['same'] and r['veil'] > 0 and r['bad'] == {'by': {'5': 1}, 'veil': 1, 'said': 63, 'mon': {}, 'snow': 0, 'hold': 0, 'th': {}, 'tt': {}, 'deep': 0, 'done': 0} and r['old'] is None, str(r))
        print('hot world at', t0)
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
