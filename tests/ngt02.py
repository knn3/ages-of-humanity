# NGT-02 archives: a new element you can place; while the Forecast runs believers build archives (up to 2 each), deniers seldom;
# when the night falls each archive or great library survives by chance (its own people's land at peace keeps it best); the
# survivors set the dark age, from 30,000 years with none down to 1,000; the rise waits longer for a long night, the year jumps by
# its length, and a people with a surviving archive begins again in a later age. Epilogue, panel, card; saved and sanitised.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
# the Long Night with its Forecast; no archives or libraries anywhere
NIGHT = r'''() => { const A = window.__aoh, W = A.W; W.elements = W.elements.filter(e => e.type !== 'archive' && e.type !== 'library'); A.startFate('longnight', 'event'); return W.ngt.sch; }'''
# make the night fall now: a world in crisis, past its span
FALL = r'''() => { const A = window.__aoh, W = A.W, F = W.fates, a = F.active.find(a => a.id === 'longnight'); F.bias.longnight = 1; const cs = W.civs.filter(c => c.alive); for (const c of cs) c.stability = 10;
  W.wars = [{ a: cs[0].id, b: cs[1].id, t: 0, adv: 0 }]; a.t0 = W.simTime - A.FATES.longnight.span - 2; A.fateTick(1); W.wars = []; return F.ended; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP, 12); await ev(NIGHT)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive), n0 = W.elements.length; A.setTool({ kind: 'el', type: 'archive' }); A.worldClick(c.x + 20); A.setTool(null);
          const tb = !!document.querySelector('[data-el="archive"], [data-type="archive"], [data-tool="archive"]') || document.body.innerText.includes('Archive'); const info = A.infoContent('el:archive');
          return JSON.stringify({ placed: W.elements.length - n0, el: W.elements.some(e => e.type === 'archive'), tb, info: info && info[1].replace(/<[^>]+>/g, ' ').slice(0, 160) }); }'''))
        check('you can place an archive yourself; it is in the toolbox with its own info', r['placed'] == 1 and r['el'] and r['tb'] and r['info'] and 'dark age' in r['info'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, N = W.ngt, cs = W.civs.filter(c => c.alive), o = {}; W.elements = W.elements.filter(e => e.type !== 'archive'); for (const c of cs) N.bel[c.id] = c.trait === 'Warlike' ? -1 : 1;
          for (let i = 0; i < 400; i++) A.ngtBuild(1); for (const c of cs) o[c.trait] = W.elements.filter(e => e.type === 'archive' && e.x >= c.l && e.x <= c.r).length;
          return JSON.stringify({ o, lines: W.hist.filter(e => /archive built to outlast|seal an archive under|build an archive\. Just in case/.test(e.h)).length, total: W.elements.filter(e => e.type === 'archive').length }); }'''))
        check('believers build archives in their land, up to two each, each told; deniers far less', all(1 <= r['o'][t] <= 2 for t in ('Curious', 'Devout', 'Mercantile')) and r['o']['Warlike'] <= 2 and sum(r['o'][t] for t in ('Curious', 'Devout', 'Mercantile')) >= 5 and r['lines'] == r['total'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh; return JSON.stringify([0, 1, 2, 4, 6, 8, 12].map(A.ngtYears)); }'''))
        check('the dark age runs from 30,000 years with no archive to 1,000 with many', r[0] == 30000 and all(r[i] >= r[i + 1] for i in range(len(r) - 1)) and r[-1] == 1000 and r[2] < 15000, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), c = cs.find(c => c.trait === 'Curious'), w = cs.find(c => c.trait === 'Warlike'), keep = W.elements.slice(), N = W.ngt, o = {};
          const trial = (x, war) => { let s = 0; for (let i = 0; i < 400; i++) { W.elements = keep.filter(e => e.type !== 'archive' && e.type !== 'library').concat([{ id: 99950, type: 'archive', x }]); W.wars = war ? [{ a: war.id, b: cs.find(o => o !== war).id, t: 0, adv: 0 }] : []; s += A.ngtFall().s; } return +(s / 400).toFixed(2); };
          const L = A.W.civs.find(x => x.alive); let gap = null; for (let x = 0; x < 20000; x += 40) if (!cs.some(c => x >= c.l && x <= c.r) && A.speCoast) { const land = A.V.lands.some(L => x >= L.l + 30 && x <= L.r - 30); if (land) { gap = x; break; } }
          o.peace = trial(c.x); o.war = trial(c.x, c); o.none = gap != null ? trial(gap) : null; W.elements = keep; W.wars = []; N.dark = null; return JSON.stringify(o); }'''))
        check('an archive survives best on its own people’s land at peace; war or no one to keep it lowers the odds', .7 < r['peace'] < .9 and r['war'] < r['peace'] - .15 and (r['none'] is None or r['none'] < r['peace'] - .2), str(r))
        # a short night: many archives
        await ev(SETUP, 12); await ev(NIGHT)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), c = cs.find(c => c.trait === 'Devout'); window._keep = c.id; window._none = cs.find(c => c.trait === 'Warlike').id; let k = 0;
          for (const o of cs) if (o.trait !== 'Warlike') for (let i = 0; i < 3; i++) W.elements.push({ id: 99960 + k++, type: 'archive', x: Math.round(o.l + 40 + i * 50) }); W.elements = W.elements.filter(e => !(e.type === 'archive' && cs.find(c => c.trait === 'Warlike' && e.x >= c.l && e.x <= c.r)));
          A.updateUI(); const clock = document.querySelector('#futures').innerText; return JSON.stringify({ k, clock: (clock.match(/\d+ archives/) || [''])[0] }); }'''))
        k = r['k']
        check('the Long Night’s panel counts the archives', r['clock'] == f'{k} archives', str(r))
        ended = await ev(FALL)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates, D = W.ngt.dark; return JSON.stringify({ D, wait: +(F.riseAt - W.simTime).toFixed(1), line: W.hist.filter(e => /built against the night/.test(e.h)).length }); }'''))
        check('when the night falls the surviving archives set its length, told in the chronicle', ended == 'longnight' and r['D']['n'] == k and r['D']['L'] == [30000, 19500, 12700, 8200, 5400, 3500, 2300, 1500, 1000][min(8, r['D']['s'])] and r['line'] == 1, str(r))
        await pg.wait_for_timeout(2600)
        r = json.loads(await ev(r'''() => { const d = document.querySelector('#dialog'); return JSON.stringify({ t: d.querySelector('h3') && d.querySelector('h3').textContent, rows: d.innerText.includes('Archives') && d.innerText.includes('The dark age') }); }'''))
        check('the epilogue tells how many archives survived and how long the dark age lasts', r['t'] == 'The Long Night' and r['rows'], str(r))
        await ev("() => document.querySelector('[data-close]').click()")
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates, D = W.ngt.dark; { const k = W.civs.find(c => c.alive && W.elements.some(e => e.type === 'archive' && e.x >= c.l && e.x <= c.r)); if (k) window._keep = k.id; } W.simTime = F.riseAt + .01; for (let i = 0; i < 4 && W.fates.cycle === 1; i++) A.step(.5); const y1 = W.year; A.step(.1); const per = W.year - y1, y0 = A.W.year; const c = W.civs.find(c => c.id === window._keep), w = W.civs.find(c => c.id === window._none);
          return JSON.stringify({ L: D.L, dy: Math.round(W.year - (W.year - (W.yOff || 0))), off: W.yOff, cyc: W.fates.cycle, e: [c.era, w.era], line: W.hist.filter(e => /pass in darkness/.test(e.h)).length, relearn: W.hist.some(e => /relearn what the world forgot/.test(e.h)) }); }'''))
        check('when the survivors rise the year has moved on by the length of the dark age', r['cyc'] == 2 and r['off'] == r['L'] and abs(r['dy'] - r['L']) < 50 and r['line'] == 1, str(r))
        check('a people with a surviving archive begins again in a later age than one without', r['e'][0] > r['e'][1] and r['e'][0] >= 3 and r['relearn'], str(r))
        # a long night: no archives at all
        await ev(SETUP, 12); await ev(NIGHT)
        await ev(FALL)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates; return JSON.stringify({ D: W.ngt.dark, wait: +(F.riseAt - W.simTime).toFixed(1), base: A.SIM ? 40 : 40, line: W.hist.some(e => /No one built an archive against the night/.test(e.h)) }); }'''))
        check('with no archive the dark age lasts 30,000 years and the survivors wait three times as long to rise', r['D']['n'] == 0 and r['D']['L'] == 30000 and abs(r['wait'] - 120) < 2 and r['line'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d))); const bad = JSON.parse(JSON.stringify(d)); bad.yOff = -5; bad.ngt.dark = { n: 'x', s: 3, L: 9e9, y: 1 };
          const old = JSON.parse(JSON.stringify(d)); delete old.yOff; delete old.ngt.dark; const B = A.sanitizeWorld(bad), O = A.sanitizeWorld(old);
          return JSON.stringify({ same: JSON.stringify(back.ngt) === JSON.stringify(d.ngt), dark: back.ngt.dark, yoff: [B.yOff, O.yOff], bd: B.ngt.dark, od: O.ngt.dark === undefined }); }'''))
        check('the dark age and the year jump are saved and loaded back; bad values clamped; old saves have none', r['same'] and r['dark']['L'] == 30000 and r['yoff'] == [0, 0] and r['bd'] == {'n': 0, 's': 3, 'L': 30000, 'y': 1} and r['od'], str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
