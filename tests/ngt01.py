# NGT-01 the forecast: the Long Night needs a people in the Future Age; when it begins the scholar of the most advanced people
# publishes the Forecast (named, banner); a countdown shows in the Futures panel and the header, with warnings on the way; each
# people believes or denies it by character (believers prepare); the night comes or the forecast proves wrong; card row; saved.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP, 9)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); for (const c of cs) c.stability = 15; W.wars = [{ a: cs[0].id, b: cs[1].id, t: 0, adv: 0 }]; const lo = A.fateDrives().longnight;
          for (const c of cs) c.era = 12; const hi = A.fateDrives().longnight; W.wars = []; return JSON.stringify({ lo, hi: +hi.toFixed(2) }); }'''))
        check('the Long Night needs a people in the Future Age: before it the pressure is nil', r['lo'] == 0 and r['hi'] > .6, str(r))
        await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), top = cs.find(c => c.trait === 'Warlike'); top.era = 13; A.startFate('longnight', 'event'); const N = W.ngt;
          const line = W.hist.filter(e => /^<b>The Forecast\.<\/b>/.test(e.h)); return JSON.stringify({ by: N.by === top.id, byName: N.byName, sch: N.sch, ok: A.NGT.NGT_SCHOLARS.includes(N.sch), line: line.length, has: line[0] && line[0].h.includes(N.sch) && line[0].h.includes(top.name), ban: A.V.banners.map(b => b.main + ' ' + b.sub).concat(document.querySelector('#banner').innerText).join('|') }); }'''))
        check('the scholar of the most advanced people publishes the Forecast, by name, with a banner', r['by'] and r['ok'] and r['line'] == 1 and r['has'] and 'The Forecast' in r['ban'] and r['sch'] in r['ban'], str(r)[:260])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, N = W.ngt, cs = W.civs.filter(c => c.alive); const told = W.hist.filter(e => /take the Forecast seriously|hear the Forecast as a prophecy|call the Forecast/.test(e.h)).length; A.ngtBelieve(); const again = W.hist.filter(e => /take the Forecast seriously|hear the Forecast as a prophecy|call the Forecast/.test(e.h)).length;
          const o = {}; for (const c of cs) { let y = 0; for (let i = 0; i < 400; i++) { N.bel = {}; if (c.id === N.by) continue; A.ngtBelieve(); if (N.bel[c.id] > 0) y++; } o[c.trait] = +(y / 400).toFixed(2); } N.bel = {}; A.ngtBelieve();
          return JSON.stringify({ n: cs.length, told, again, rates: o, own: N.bel[N.by] }); }'''))
        check('every people believes or denies it, told once each; the scholar’s own people believe', r['told'] == r['n'] and r['again'] == r['told'] and r['own'] == 1, str(r))
        check('belief follows character: the Curious and Devout mostly believe, the Mercantile and Warlike mostly deny', r['rates'].get('Curious', 1) > .6 and r['rates'].get('Devout', 1) > .45 and r['rates'].get('Mercantile', 0) < .5, str(r['rates']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.fateTick(1); A.updateUI(); return JSON.stringify({ clock: document.querySelector('#futures').innerText.replace(/\n/g, ' | '), meta: document.querySelector('#meta').innerText, left: A.ngtLeft() }); }'''))
        check('the countdown shows in the Futures panel (scholar, believers, years left) and in the header', 'Forecast by' in r['clock'] and 'the dark age in' in r['clock'] and 'believe' in r['clock'] and 'dark age forecast' in r['meta'] and r['left'] > 0, r['clock'][:200] + ' || ' + r['meta'][-60:])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, a = W.fates.active.find(a => a.id === 'longnight'), sp = A.FATES.longnight.span, o = []; const res = [/Half the time the Forecast gave is gone/, /The Forecast's last years/, /The lights are going out/];
          for (const f of [.3, .55, .85, .97, .99]) { a.t0 = W.simTime - sp * f; A.fateTick(1); o.push(res.map(re => W.hist.filter(e => re.test(e.h)).length).join('')); }
          const ban = A.V.banners.map(b => b.main).concat(document.querySelector('#banner').innerText).join('|'); a.t0 = W.simTime - sp * .2; return JSON.stringify({ o, ban }); }'''))
        check('warnings come at half, 80% and 95% of the countdown, once each; the last with a banner', r['o'] == ['000', '100', '110', '111', '111'] and 'night is close' in r['ban'].lower(), str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, N = W.ngt, cs = W.civs.filter(c => c.alive), a = W.fates.active.find(a => a.id === 'longnight'); A.FATES.longnight.tick(a, 1);
          const yes = cs.filter(c => N.bel[c.id] > 0), no = cs.filter(c => N.bel[c.id] < 0), m = c => c.mods.filter(m => m.name === 'Preparing for the night');
          const card = A.tipBody({ civ: cs.find(c => c.id === N.by) })[1].replace(/<[^>]+>/g, ' ');
          return JSON.stringify({ yes: yes.map(c => m(c).map(x => [x.stab, x.techMul])), no: no.map(c => m(c).length), card: card.slice(card.indexOf('The Forecast'), card.indexOf('The Forecast') + 80) }); }'''))
        check('believers prepare for the night (calmer, a little slower); deniers do not', all(len(x) == 1 and x[0][0] > 0 and x[0][1] < 1 for x in r['yes']) and all(n == 0 for n in r['no']), str(r))
        check('the card says what a people makes of the Forecast', 'The Forecast' in r['card'] and 'own' in r['card'], r['card'])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates, a = F.active.find(a => a.id === 'longnight'); F.bias.longnight = 1; for (const c of W.civs.filter(c => c.alive)) c.stability = 90; W.wars = []; W.pollution = 0;
          a.t0 = W.simTime - A.FATES.longnight.span * 2 - 2; A.fateTick(1); return JSON.stringify({ ended: F.ended, out: W.ngt.out, wrong: W.hist.some(e => /proves wrong, or was heeded in time/.test(e.h)), meta: (A.updateUI(), document.querySelector('#meta').innerText.includes('dark age forecast')) }); }'''))
        check('if the world calms down the Forecast proves wrong: no night, told, the countdown goes', r['ended'] is None and r['out'] == 'wrong' and r['wrong'] and not r['meta'], str(r))
        await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates; A.startFate('longnight', 'event'); const a = F.active.find(a => a.id === 'longnight'); F.bias.longnight = 1; const cs = W.civs.filter(c => c.alive); for (const c of cs) c.stability = 10; W.wars = [{ a: cs[0].id, b: cs[1].id, t: 0, adv: 0 }];
          a.t0 = W.simTime - A.FATES.longnight.span - 2; A.fateTick(1); return JSON.stringify({ ended: F.ended, out: W.ngt.out }); }'''))
        check('if it does not, the night falls when the countdown ends: The Long Night', r['ended'] == 'longnight' and r['out'] == 'night', str(r))
        await ev(SETUP, 12)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.startFate('longnight', 'event'); const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d))); const bad = JSON.parse(JSON.stringify(d)); bad.ngt.bel = { 5: 1, 6: 7, x: -1, 8: -1 }; bad.ngt.sch = '<b>x'; bad.ngt.said = 99;
          const old = JSON.parse(JSON.stringify(d)); delete old.ngt; const B = A.sanitizeWorld(bad).ngt;
          return JSON.stringify({ same: JSON.stringify(back.ngt) === JSON.stringify(d.ngt), n: Object.keys(d.ngt.bel).length, bel: B.bel, sch: B.sch, said: B.said, old: A.sanitizeWorld(old).ngt }); }'''))
        check('the Forecast is saved and loaded back; bad values cleaned; old saves have none', r['same'] and r['n'] >= 4 and r['bel'] == {'5': 1, '8': -1} and r['sch'] == 'Ilse Varro' and r['said'] == 7 and r['old'] is None, str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
