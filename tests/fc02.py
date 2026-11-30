# FC-02 probation and uplift: a world that mostly welcomes the greeting is accepted on probation (the clock starts again); gifts of
# knowledge come down to welcoming peoples (never to refusers), each with its own effect, and can win wary peoples over; any war
# during probation means quarantine (its own ending: the envoy withdrawn, no ship leaves the solar system, a shell round the Sun in the
# galaxy view); a probation kept to the end makes humanity a member (Among the Stars). Panel, header, card, beams; saved, sanitised.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
T = pathlib.Path(__file__).with_name('fc01.py').read_text()
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
READY = T.split("READY = r'''")[1].split("'''")[0]
# start the Invitation with the given answers (by trait) and run it to the end of its span: probation begins
PRO = r'''([R, ans]) => { const A = window.__aoh, W = A.W, F = W.fates; eval(R)(); A.startFate('contact', 'event'); const cs = W.civs.filter(c => c.alive);
  for (const c of cs) W.fc.resp[c.id] = ans[c.trait]; const a = F.active.find(a => a.id === 'contact'); a.t0 = W.simTime - A.FATES.contact.span - 1; A.fateTick(1); return true; }'''
ANS = {'Curious': 1, 'Mercantile': 1, 'Devout': 0, 'Warlike': -1}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP, 13)
        await ev(PRO, [READY, ANS])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates, a = F.active.find(a => a.id === 'contact');
          return JSON.stringify({ on: !!a, ph: W.fc.ph, age: a ? +(W.simTime - a.t0).toFixed(1) : null, ended: F.ended, line: W.hist.filter(e => /<b>Probation\.<\/b>/.test(e.h)).length, ban: A.V.banners.map(b => b.main).concat(document.querySelector('#banner').innerText).join('|') }); }'''))
        check('a world that mostly welcomes the greeting is accepted on probation: the future goes on and its clock starts again', r['on'] and r['ph'] == 'pro' and r['age'] < 2 and r['ended'] is None and r['line'] == 1 and 'probation' in r['ban'].lower(), str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fc, a = W.fates.active.find(a => a.id === 'contact'), cs = W.civs.filter(c => c.alive);
          const ref = cs.filter(c => F.resp[c.id] === -1), yes0 = cs.filter(c => F.resp[c.id] === 1).map(c => c.id); const t0 = Object.fromEntries(cs.map(c => [c.id, c.era * 100 + c.tech]));
          for (let i = 0; i < 10; i++) { F.next = 0; A.fcProTick(a, 1); }
          return JSON.stringify({ gifts: F.gifts, got: F.got, kinds: F.gl.length, lines: W.hist.filter(e => /A gift from .* reaches/.test(e.h)).length, refGot: ref.reduce((s, c) => s + (F.got[c.id] | 0), 0),
            yesGot: yes0.reduce((s, id) => s + (F.got[id] | 0), 0), up: cs.filter(c => F.got[c.id]).every(c => c.era * 100 + c.tech > t0[c.id]), turned: W.hist.filter(e => /change their minds\. They welcome/.test(e.h)).length, wary: cs.filter(c => F.resp[c.id] === 0).length }); }'''))
        check('gifts of knowledge come down to the peoples that welcomed them, every kind of gift before any repeats, told once each, and lift their progress', r['gifts'] == 10 and r['lines'] == 10 and r['kinds'] == 8 and sum(r['got'].values()) == 10 and r['up'], str(r))
        check('those who refused get nothing', r['refGot'] == 0, str(r))
        check('the wary watch the gifts and come round', r['turned'] >= 1 and r['wary'] == 0, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, c = { food: 50, stability: 50, culture: 50, pop: 1e8, tech: 0, era: 13, x: 0, name: 'Test', alive: true }, G = A.FC2.FC_GIFTS; const o = {};
          const W = A.W, keep = JSON.parse(JSON.stringify(W.fc)); for (const k of [1, 2, 4, 6]) { const d = JSON.parse(JSON.stringify(c)); d.mods = []; d._ = {}; A.fcGiftTo(d, k); o[G[k][2]] = { food: d.food, stab: d.stability, cult: d.culture, pop: d.pop / 1e8 }; }
          W.fc = keep; return JSON.stringify(o); }'''))
        check('each gift has its own effect: crops feed, medicine grows the people, peace calms, music lifts culture', r['crops']['food'] > 50 and r['medicine']['pop'] > 1.05 and r['peace']['stab'] > 50 and r['music']['cult'] > 50, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V; A.updateUI(); const panel = document.querySelector('#futures').innerText, meta = document.querySelector('#meta').innerText;
          const cs = W.civs.filter(c => c.alive), c = cs.find(c => W.fc.resp[c.id] === 1); scrollTo(0, 0); V.focus = null; A.setZoom(1.2); A.render(); V.cam = c.x - V.vw / 2; W.fc.next = 0; A.fcProTick(W.fates.active.find(a => a.id === 'contact'), 1); V.fcBeams = 0; A.render();
          A.setZoom(.00002); A.render(); A.render(); const pk = V.orbPicks.find(q => q.kind === 'fchome'), card = pk ? A.tipBody({ orb: pk }).join(' ').replace(/<[^>]+>/g, ' ') : ''; A.setZoom(1); A.render();
          return JSON.stringify({ panel, meta, beams: V.fcBeams, card }); }'''))
        check('the panel shows the probation, its gifts and the warning; the header too', 'probation under' in r['panel'] and 'gifts of knowledge' in r['panel'] and 'quarantine' in r['panel'] and 'probation: membership in' in r['meta'], r['panel'].replace('\n', ' | ')[:220] + ' || ' + r['meta'][-70:])
        check('a gift comes down as a beam from the envoy; the galaxy card lists the gifts', r['beams'] >= 1 and 'on probation' in r['card'] and 'Gifts' in r['card'], str(r)[-260:])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d))); const same = JSON.stringify(back.fc) === JSON.stringify(d.fc);
          const bad = JSON.parse(JSON.stringify(d)); bad.fc.ph = 'pro'; bad.fc.got = { 3: 2, x: 1, 4: -1, 5: 'z' }; bad.fc.gl = [1, 1, 99, 'a', 2]; bad.fc.gifts = 1e9; const sb = A.sanitizeWorld(bad).fc;
          const old = JSON.parse(JSON.stringify(d)); delete old.fc.ph; const so = A.sanitizeWorld(old).fc; return JSON.stringify({ same, bad: [sb.got, sb.gl, sb.gifts], old: so.ph ?? null, a: same ? '' : JSON.stringify(back.fc), b: same ? '' : JSON.stringify(d.fc) }); }'''))
        check('the probation is saved and loaded back; bad values dropped; an older greeting has none', r['same'] and r['bad'][0] == {'3': 2} and r['bad'][1] == [1, 2] and r['bad'][2] == 999 and r['old'] is None, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates, cs = W.civs.filter(c => c.alive); A.startWar(cs[0], cs[1]); A.fateTick(1);
          const o = { ended: F.ended, out: W.fc.out, on: F.active.some(a => a.id === 'contact'), line: W.hist.filter(e => /<b>Quarantine\.<\/b>/.test(e.h)).length };
          const n0 = W.ships.length; for (const c of cs) { c.era = 14; c.trait = 'Curious'; } for (let i = 0; i < 400; i++) A.shipTick(1); o.ships = W.ships.length - n0;
          A.V.fcShell = 0; A.setZoom(.00002); A.render(); A.render(); o.shell = A.V.fcShell; A.setZoom(1); A.render(); return JSON.stringify(o); }'''))
        check('a war during probation means quarantine: its own ending', r['ended'] == 'quarantine' and r['out'] == 'quarantine' and not r['on'] and r['line'] == 1, str(r))
        check('under quarantine no ship leaves the solar system, and a shell closes round the Sun in the galaxy view', r['ships'] == 0 and r['shell'] >= 1, str(r))
        r = json.loads(await ev(r'''(args) => { const [R, ans, PRO] = args, A = window.__aoh, W = A.W, F = W.fates; F.ended = null; eval(PRO)([R, ans]); const a = F.active.find(a => a.id === 'contact'); const ph = W.fc.ph;
          a.t0 = W.simTime - A.FATES.contact.span * .5; A.fateTick(1); const mid = F.active.some(a => a.id === 'contact'); a.t0 = W.simTime - A.FATES.contact.span - 1; A.fateTick(1);
          const n0 = W.ships.length; for (let i = 0; i < 400; i++) A.shipTick(1); return JSON.stringify({ ph, mid, ended: F.ended, out: W.fc.out, ships: W.ships.length - n0 }); }''', [READY, ANS, PRO]))
        check('a probation kept to the end makes humanity a member: Among the Stars, and the ships still fly', r['ph'] == 'pro' and r['mid'] and r['ended'] == 'contact' and r['out'] == 'join' and r['ships'] > 0, str(r))
        r = json.loads(await ev(r'''(R) => { const A = window.__aoh, W = A.W, F = W.fates; eval(R)(); const cs = W.civs.filter(c => c.alive); for (const id in F.p) F.p[id] = 0; F.p.contact = 1.5; F.lastStart = -1e9; A.startWar(cs[0], cs[1]);
          A.fateTick(1); return JSON.stringify({ on: F.active.some(a => a.id === 'contact'), p: F.p.contact }); }''', READY))
        check('pressure built up before a war cannot start contact once the war breaks out', not r['on'], str(r))
        r = json.loads(await ev(r'''(R) => { const A = window.__aoh, W = A.W; eval(R)(); A.startFate('contact', 'event'); const cs = W.civs.filter(c => c.alive);
          W.fc.resp[cs[0].id] = 1; W.fc.resp[cs[1].id] = 1; W.fc.resp[cs[2].id] = -1; const o = { yes: A.fcHold(cs[0]), no: A.fcHold(cs[2]) }; A.endFate('contact', 'faded'); o.after = A.fcHold(cs[0]); return JSON.stringify(o); }''', READY))
        check('while the greeting waits or probation runs, welcoming peoples hold back from war; refusers do not; it lapses once it ends', r['yes'] and not r['no'] and not r['after'], str(r))
        r = json.loads(await ev(r'''([R, ans, PRO]) => { const A = window.__aoh, W = A.W, F = W.fates; F.ended = null; eval(PRO)([R, ans]); F.ended = 'galactic'; const a = F.active.find(a => a.id === 'contact'); a.t0 = W.simTime - A.FATES.contact.span - 1; A.fateTick(1);
          return JSON.stringify({ on: F.active.some(a => a.id === 'contact'), out: W.fc.out, ended: F.ended, line: W.hist.filter(e => /<b>Among the Stars\.<\/b>/.test(e.h)).length }); }''', [READY, ANS, PRO]))
        check('a probation kept in a world that already reached another ending is still told as membership', not r['on'] and r['out'] == 'join' and r['ended'] == 'galactic' and r['line'] >= 1, str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
