# FC-01 the invitation: a galactic community greets humanity only when the world is at peace (no war for FC_PEACE) and a people
# has reached Type I on the energy scale; otherwise the drive is zero and the event is refused, saying why. The greeting comes from
# one of FC_NAMES; every people answers once by character (welcome, wary, refuse) with effects; a war breaks it off, a divided
# world lets it go quiet, a world at peace that mostly welcomes them answers it (Among the Stars). Panel, header, event info,
# galaxy mark with right-click info, envoy over the strip; saved, sanitised, cleared on a new cycle.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = open(pathlib.Path(__file__).with_name('spe01.py')).read().split("SETUP = r'''")[1].split("'''")[0]
# a world ready for contact: long peace, everyone in the Stellar Age (Type I and more)
READY = r'''() => { const A = window.__aoh, W = A.W; W.wars = []; W.lastWarT = W.simTime - A.FC.FC_PEACE - 50; W.fc = null; const F = W.fates; F.done = F.done.filter(id => id !== 'contact'); for (const a of [...F.active]) A.endFate(a.id, 'faded'); F.done = []; F.ended = null; W.sil = null; if (F.edgeT == null) F.edgeT = W.simTime;
  for (const c of W.civs.filter(c => c.alive)) { c.era = 13; c.tech = 30; } return A.fcCan(); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP, 13)
        r = json.loads(await ev(r'''(R) => { const A = window.__aoh, W = A.W, o = {}, cs = W.civs.filter(c => c.alive), ev = A.findEvent('f_contact'), F = W.fates;
          const t = k => { const before = F.active.length; const ok = A.applyEvent(ev, cs[0].x); return { ok: !!ok && F.active.some(a => a.id === 'contact'), can: A.fcCan(), d: +A.fateDrives().contact.toFixed(3), toast: document.querySelector('#toast').textContent }; };
          eval(R)(); A.startWar(cs[0], cs[1]); o.war = t();
          eval(R)(); W.lastWarT = W.simTime - 10; o.short = t();
          eval(R)(); for (const c of cs) { c.era = 12; c.tech = 0; c._.megaK = 0; } o.low = t();
          eval(R)(); W.sil = { t0: W.simTime, stance: Object.fromEntries(cs.map(c => [c.id, 'race'])), sites: [], y: 0 }; W.lastWarT = W.simTime - 10; let d = 0; try { d = A.fateDrives().contact; } catch (e) { d = 'err ' + e; } o.silRace = d; W.sil = null;
          eval(R)(); o.ready = { can: A.fcCan(), d: +A.fateDrives().contact.toFixed(3) };
          return JSON.stringify(o); }''', READY))
        check('at war, contact cannot happen: the drive is zero and the event is refused, saying why', not r['war']['ok'] and not r['war']['can'] and r['war']['d'] == 0 and 'war' in r['war']['toast'], str(r['war']))
        check('after only a short peace, it is refused too', not r['short']['ok'] and r['short']['d'] == 0 and 'peace is only' in r['short']['toast'], str(r['short']))
        check('with no people at Type I, it is refused', not r['low']['ok'] and r['low']['d'] == 0 and 'Type' in r['low']['toast'], str(r['low']))
        check('a world racing outward after the ruins still cannot open it without the peace', r['silRace'] == 0, str(r['silRace']))
        check('after a long peace with a Type I people, the drive is on', r['ready']['can'] and r['ready']['d'] > .2, str(r['ready']))
        r = json.loads(await ev(r'''(R) => { const A = window.__aoh, W = A.W, F = W.fates; eval(R)(); F.p.contact = 1.2; F.lastStart = -1e9; W.wars = [];
          for (const id in F.p) if (id !== 'contact') F.p[id] = 0; A.fateTick(1); const on = F.active.some(a => a.id === 'contact');
          const cs = W.civs.filter(c => c.alive), C = W.fc; return JSON.stringify({ on, fc: !!C, name: C && A.FC.FC_NAMES.includes(C.name), by: C && C.byName, resp: C ? cs.filter(c => C.resp[c.id] != null).length : 0, n: cs.length,
            greet: W.hist.filter(e => /The greeting\./.test(e.h)).length, ans: W.hist.filter(e => /hear the greeting as a blessing|want to answer at once|hold back\. Their councils|greeting a scouting party|want no part of it/.test(e.h)).length }); }''', READY))
        check('once the pressure builds in a ready world, the Invitation begins: a named community greets humanity', r['on'] and r['fc'] and r['name'] and r['greet'] == 1, str(r))
        check('every people answers once, told once each', r['resp'] == r['n'] and r['ans'] == r['n'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, o = {}; for (const t of ['Curious', 'Mercantile', 'Devout', 'Warlike']) { const n = { 1: 0, 0: 0, '-1': 0 }; for (let i = 0; i < 3000; i++) n[A.fcPick({ trait: t })]++; o[t] = { yes: +(n[1] / 3000).toFixed(2), no: +(n['-1'] / 3000).toFixed(2) }; } return JSON.stringify(o); }'''))
        check('answers follow character: the Curious welcome them most, the Warlike refuse most', r['Curious']['yes'] > .7 and r['Curious']['yes'] > r['Mercantile']['yes'] > r['Devout']['yes'] > r['Warlike']['yes'] and r['Warlike']['no'] > .35 and r['Curious']['no'] < .1, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), C = W.fc, a = W.fates.active.find(a => a.id === 'contact');
          C.resp[cs[0].id] = 1; C.resp[cs[1].id] = -1; cs[1].military = 20; const m0 = cs[1].military; A.fcTick(a, 1); A.fcTick(a, 1);
          const m = (c, n) => c.mods.filter(x => x.name === n); return JSON.stringify({ yes: m(cs[0], 'Answering the stars').map(x => [x.techMul, x.stab]), no: m(cs[1], 'Watching the sky').map(x => x.stab), dm: +(cs[1].military - m0).toFixed(2) }); }'''))
        check('welcomers grow curious and calm; refusers grow uneasy and arm', len(r['yes']) == 1 and r['yes'][0][0] > 1 and r['yes'][0][1] > 0 and len(r['no']) == 1 and r['no'][0] < 0 and r['dm'] > 0, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.updateUI(); const panel = document.querySelector('#futures').innerText, meta = document.querySelector('#meta').innerText;
          A.UI.evTab = 'Futures'; const info = A.EVINFO ? '' : ''; return JSON.stringify({ panel, meta }); }'''))
        check('the Futures panel counts the answers and the time left; the header shows the answer due', 'welcome' in r['panel'] and 'refuse' in r['panel'] and 'answer is due in' in r['panel'] and 'answer to the stars due in' in r['meta'], r['panel'].replace('\n', ' | ')[:200] + ' || ' + r['meta'][-60:])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V; scrollTo(0, 0); const c = A.civById ? null : null, by = W.civs.find(x => x.id === W.fc.by); V.focus = null; A.setZoom(1.4); A.render(); V.cam = by.x - V.vw / 2; V.fcDrawn = 0; A.render(); const strip = V.fcDrawn;
          A.setZoom(.00002); A.render(); A.render(); const pk = V.orbPicks.filter(q => q.kind === 'fchome'); let tip = null; if (pk.length) { const t = A.tipBody({ orb: pk[0] }); tip = t ? (t[0] + ' ' + t[1]).replace(/<[^>]+>/g, ' ') : null; } A.setZoom(1); A.render();
          return JSON.stringify({ strip, pk: pk.length, tip }); }'''))
        check('a violet envoy hangs over the people that heard it first; the galaxy marks where it came from', r['strip'] >= 1 and r['pk'] == 1, str(r)[:200])
        r = json.loads(await ev(r'''(R) => { const A = window.__aoh, W = A.W, F = W.fates, cs = W.civs.filter(c => c.alive), o = {};
          A.startWar(cs[0], cs[1]); A.fateTick(1); o.war = { on: F.active.some(a => a.id === 'contact'), out: W.fc.out, line: W.hist.filter(e => /stops in the middle of a sentence/.test(e.h)).length, h: F.hist.filter(e => e.id === 'contact').map(e => e.out) };
          eval(R)(); A.startFate('contact', 'event'); for (const c of cs) W.fc.resp[c.id] = -1; const a = F.active.find(a => a.id === 'contact'); a.t0 = W.simTime - A.FATES.contact.span - 2; A.fateTick(1);
          o.split = { on: F.active.some(a => a.id === 'contact'), out: W.fc.out, line: W.hist.filter(e => /cannot agree on an answer/.test(e.h)).length, ended: F.ended };
          eval(R)(); A.startFate('contact', 'event'); for (const c of cs) W.fc.resp[c.id] = 1; const b = F.active.find(a => a.id === 'contact'); b.t0 = W.simTime - A.FATES.contact.span * .5; A.fateTick(1); o.early = F.active.some(a => a.id === 'contact') && W.fc.ph === 'pro';
          b.t0 = W.simTime - A.FATES.contact.span - 2; A.fateTick(1); o.join = { ended: F.ended, out: W.fc.out };
          return JSON.stringify(o); }''', READY))
        check('a war breaks off the greeting', not r['war']['on'] and r['war']['out'] == 'war' and r['war']['line'] == 1, str(r['war']))
        check('a world too divided to answer lets it go quiet', not r['split']['on'] and r['split']['out'] == 'split' and r['split']['line'] == 1 and r['split']['ended'] is None, str(r['split']))
        check('a world at peace that mostly welcomes them answers once FC_WAIT has passed (FC-02: on probation, then Among the Stars)', r['early'] and r['join']['ended'] == 'contact' and r['join']['out'] == 'join', str(r))
        r = json.loads(await ev(r'''(R) => { const A = window.__aoh, W = A.W; eval(R)(); A.startFate('contact', 'event'); const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.fc.resp = { 3: 1, 4: 7, x: -1, 5: -1 }; bad.fc.name = '<b>x</b>'; bad.fc.out = 'boom'; bad.fc.home = { r: 9, a: 'q' };
          const old = JSON.parse(JSON.stringify(d)); delete old.fc; const sb = A.sanitizeWorld(bad).fc;
          const same = JSON.stringify(A.sanitizeWorld(JSON.parse(JSON.stringify(A.serialize()))).fc) === JSON.stringify(A.serialize().fc);
          A.riseAgain(); return JSON.stringify({ same, bad: [sb.resp, sb.name, sb.out || null, sb.home], old: A.sanitizeWorld(old).fc, rise: A.W.fc ?? null }); }''', READY))
        check('the greeting is saved and loaded back; bad values dropped; old saves have none; a new cycle clears it', r['same'] and r['bad'][0] == {'3': 1, '5': -1} and r['bad'][2] is None and r['bad'][3]['r'] == 1 and r['old'] is None and r['rise'] is None, str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
