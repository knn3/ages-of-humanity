# GEO-02 overshoot: stubborn sprayers keep flying in a cool world; under -0.5 °C ice spreads from the poles, cools the world on its
# own and past a point feeds itself; advanced peoples fight it and the sprayers give up; the event Thaw the World helps; ice to the
# equator held long enough ends the world in Snowball Earth, ice beaten back is told as a reversal. Globe, sea and strip show it.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
# a mild world (+1 °C) with two stubborn sprayers already flying
OVER = r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); W.tempShift = 1; W.pollution = 0; W.geo = null; W.fates.ended = null;
  for (const c of cs) c.trait = c.trait === 'Curious' || c.trait === 'Devout' ? 'Warlike' : 'Mercantile'; A.geoStart(cs[0], 'event'); A.geoStart(cs[1], 'event'); W.geo.veil = .7; return +A.temp().toFixed(2); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        r = json.loads(await ev(r'''() => { const A = window.__aoh, o = {}; for (const t of ['Curious', 'Devout', 'Merged', 'Mercantile', 'Warlike']) o[t] = A.GEO2.GEO_QUIT[t]; return JSON.stringify(o); }'''))
        check('the Mercantile and Warlike are slow to stop spraying; the Curious and Devout quick', r['Warlike'] < .05 and r['Mercantile'] < .05 and r['Curious'] > .2 and r['Devout'] > .2, str(r))
        await ev(SETUP, 12); t0 = await ev(OVER)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, o = { t0: +A.temp().toFixed(2) }; for (let i = 0; i < 40; i++) A.geoTick(1); o.sp = A.geoSprayers().length; o.snow = +A.geoSnow().toFixed(3); o.cool = +A.geoSnowCool().toFixed(2); o.t = +A.temp().toFixed(2); return JSON.stringify(o); }'''))
        check('under the veil in a world cooled below -0.5 °C, ice begins to spread and adds its own cooling', r['t0'] < -.5 and r['snow'] > .02 and r['cool'] > .2, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, s0 = W.geo.snow, v0 = W.geo.veil, b0 = W.geo.by; W.geo.snow = .1; W.geo.veil = 0; W.geo.by = {}; const t0 = W.tempShift; W.tempShift = -3; for (let i = 0; i < 30; i++) A.geoTick(1); const s1 = W.geo.snow; W.tempShift = t0; W.geo.snow = s0; W.geo.veil = v0; W.geo.by = b0; return JSON.stringify({ s1: +s1.toFixed(3) }); }'''))
        check('natural cold alone (no veil) does not start a snowball: the ice melts back', r['s1'] < .1, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; W.geo.snow = .5; W.geo.by = {}; W.geo.veil = 0; W.geo.th = {}; const T = A.temp(), s0 = W.geo.snow; for (const c of W.civs) c.era = Math.min(c.era, 9); for (let i = 0; i < 30; i++) A.geoTick(1); for (const c of W.civs.filter(c => c.alive)) c.era = 12;
          return JSON.stringify({ T: +T.toFixed(2), s: [s0, +W.geo.snow.toFixed(3)], veil: A.geoVeil() }); }'''))
        check('past a point the ice feeds itself: with no veil and no one fighting it, it still grows', r['T'] < -.5 and r['veil'] == 0 and r['s'][1] > r['s'][0], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; W.geo.th = {}; A.geoStart(W.civs.find(c => c.alive), 'event'); for (let i = 0; i < 120; i++) A.geoTick(1); const th = Object.keys(W.geo.th).length;
          return JSON.stringify({ th, sp: A.geoSprayers().length, lines: W.hist.filter(e => /fight the ice: they scatter soot/.test(e.h)).length, late: W.hist.some(e => /Too late, .* ground their spraying fleets/.test(e.h)), snow: +W.geo.snow.toFixed(3) }); }'''))
        check('advanced peoples fight the ice, each told once per overshoot, and the sprayers give up', r['th'] >= 2 and r['lines'] == r['th'] and r['sp'] == 0 and r['late'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, o = {}; let t = 0; while (W.geo.snow > .05 && t++ < 2000) A.geoTick(1); o.t = t; o.snow = +W.geo.snow.toFixed(3); o.rev = W.hist.some(e => /The overshoot has been reversed/.test(e.h)); o.ended = W.fates.ended;
          o.lines = [/Ice creeps down from the poles/, /Half the world lies under ice/].map(re => W.hist.filter(e => re.test(e.h)).length); return JSON.stringify(o); }'''))
        check('the peoples fighting it can beat the ice back: a reversal, told, and no ending', r['snow'] <= .05 and r['rev'] and r['ended'] is None and r['lines'] == [1, 1], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; W.geo.snow = .6; const ok = A.applyEvent(A.findEvent('thaw'), null); const s1 = W.geo.snow; W.geo.snow = 0; const no = A.applyEvent(A.findEvent('thaw'), null); return JSON.stringify({ ok, s1: +s1.toFixed(2), no }); }'''))
        check('the event Thaw the World drives the ice back; with no ice it does nothing', r['ok'] and abs(r['s1'] - .3) < .01 and r['no'] is False, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, o = {}; W.geo.snow = 0; A.updateUI(); A.render(); o.meta0 = document.querySelector('#meta').innerText.includes('ice spreading');
          W.geo.snow = .9; A.updateUI(); o.meta = document.querySelector('#meta').innerText.includes('ice spreading'); o.temp = +A.temp().toFixed(1); V.snowDrawn = 0; A.setZoom(.6); V.camTarget = null; V.cam = W.civs.find(c => c.alive).x - V.vw / 2; A.render(); o.snowDrawn = V.snowDrawn; return JSON.stringify(o); }'''))
        check('the header warns of the spreading ice; the strip shows a snow cover and a frozen-cold world', not r['meta0'] and r['meta'] and r['snowDrawn'] > 0 and r['temp'] < -8, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, o = {}; for (let i = 0; i < A.GEO2.GEO_HOLD + 5 && !W.fates.ended; i++) { W.geo.th = {}; for (const c of W.civs) c.era = Math.min(c.era, 9); W.geo.snow = 1; A.geoTick(1); } o.ended = W.fates.ended; return JSON.stringify(o); }'''))
        check('ice to the equator, held, ends the world: Snowball Earth', r['ended'] == 'geo', str(r))
        await pg.wait_for_timeout(2600)
        await ev("() => { const x = document.querySelector('[data-close]'); if (x) x.click(); }")
        await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates; W.tempShift = 3; A.startFate('geo', 'event'); const a = F.active.find(a => a.id === 'geo'); F.bias.geo = 1; a.t0 = W.simTime - A.FATES.geo.span - 2; A.fateTick(1); const early = F.ended;
          W.geo.snow = 1; W.geo.hold = A.GEO2.GEO_HOLD; W.geo.th = {}; for (const c of W.civs) c.era = Math.min(c.era, 9); A.geoTick(1); return JSON.stringify({ early, ended: F.ended, out: F.hist.filter(e => e.id === 'geo').pop().out }); }'''))
        check('the Dimming the Sun future no longer ends in a snowball by pressure alone; a real snowball ends it', r['early'] is None and r['ended'] == 'geo' and r['out'] == 'ending', str(r))
        await pg.wait_for_timeout(2600)
        await ev("() => { const x = document.querySelector('[data-close]'); if (x) x.click(); }")
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.riseAgain(); return JSON.stringify({ geo: W.geo, cyc: W.fates.cycle }); }'''))
        check('after the Snowball the survivors rise into a thawed world: the ice is gone', r['geo'] is None and r['cyc'] >= 2, str(r))
        await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; W.geo = { by: {}, veil: 0, said: 0, mon: {}, snow: .4, hold: 3, th: { [W.civs[0].id]: 1 }, tt: { [W.civs[0].id]: 1 }, deep: 1, done: 0 }; const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.geo.snow = 4; bad.geo.hold = -2; bad.geo.th = { x: 1 }; const B = A.sanitizeWorld(bad).geo; const old = JSON.parse(JSON.stringify(d)); delete old.geo.snow; delete old.geo.th; const O = A.sanitizeWorld(old).geo;
          return JSON.stringify({ same: JSON.stringify(back.geo) === JSON.stringify(d.geo), b: [B.snow, B.hold, B.th], o: [O.snow, O.th] }); }'''))
        check('the ice, its hold and the peoples fighting it are saved and loaded back; bad values clamped; old saves have none', r['same'] and r['b'] == [1, 0, {}] and r['o'] == [0, {}], str(r))
        print('mild world under the veil at', t0)
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
