# SIM-04 breaking out: while the Watcher runs, peoples that suspect a hand take a side (break out or ask to be kept) by character and
# by how they stand toward you; each side builds its own progress; their messages and your replies push it; the Watcher ends when one
# side is done: Beyond the Glass (they leave) or Remember Us (they ask to be kept). Both epilogues hand you the world's own code as the
# peoples' last message, and the code loads. Seams and beacons drawn; card row; panel clock; saved and sanitised; old saves load.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = open(pathlib.Path(__file__).with_name('sim02.py')).read().split("SETUP = r'''")[1].split("'''")[0]
# every record keeper suspects a hand, then the Watcher begins
HAND = r'''() => { const A = window.__aoh, W = A.W; for (let i = 0; i < 3; i++) { W.simTime += 1; for (const c of W.civs.filter(c => c.alive)) W.sim.seen[c.id] = 60; A.simTick(1); }
  W.sim.msgs = []; W.sim.next = {}; A.startFate('simulation', 'event'); return W.fates.active.map(a => a.id).join(); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, o = {}; W.simTime += 1; A.simTick(1); o.before = Object.keys(W.sim.out).length; return JSON.stringify(o); }'''))
        check('no people takes a side before the Watcher begins', r['before'] == 0, str(r))
        act = await ev(HAND)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.simTick(.1); A.simTick(.1); const cs = W.civs.filter(c => c.alive);
          const re = /if their world is made, it can be unmade|ask it, instead, to keep them/; return JSON.stringify({ out: cs.map(c => c.trait.slice(0, 3) + ':' + A.simOut(c)), lines: W.hist.filter(e => re.test(e.h)).length, n: cs.length }); }'''))
        check('once the Watcher runs, every people that suspects a hand takes a side, told once each', 'simulation' in act and all(x.split(':')[1] in ('break', 'save') for x in r['out']) and r['lines'] == r['n'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, o = {}, c = W.civs.find(c => c.alive);
          for (const t of ['Devout', 'Mercantile', 'Curious', 'Warlike', 'Merged']) { let k = 0; for (let i = 0; i < 2000; i++) if (A.simOutPick({ id: -1, trait: t }) === 'break') k++; o[t] = +(k / 2000).toFixed(2); }
          const t0 = W.sim.tr[c.id], a0 = W.sim.att[c.id]; W.sim.att[c.id] = -1; o.res = A.simOutPick(c); W.sim.att[c.id] = 1; o.tru = A.simOutPick(c); delete W.sim.att[c.id]; if (a0) W.sim.att[c.id] = a0; return JSON.stringify(o); }'''))
        check('sides follow character (the Devout ask to be kept; the Curious, Merged and Warlike break out) and trust (resisting peoples break, trusting ones ask)', r['Devout'] < .3 and r['Mercantile'] < .5 and r['Curious'] > .6 and r['Warlike'] > .7 and r['Merged'] > .75 and r['res'] == 'break' and r['tru'] == 'save', str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim, cs = W.civs.filter(c => c.alive), [a, b] = cs; for (const c of cs) S.out[c.id] = 'save'; S.out[a.id] = 'break';
          S.bp = 0; S.sp = 0; for (let i = 0; i < 10; i++) { W.simTime += 1; A.simTick(1); } const R = A.SIMOUT.SIM_OUT_RATE, n = cs.length;
          return JSON.stringify({ bp: +S.bp.toFixed(4), sp: +S.sp.toFixed(4), eb: +(10 * R / n).toFixed(4), es: +(10 * R * (n - 1) / n).toFixed(4), ma: a.mods.filter(m => m.name === 'Testing the walls').map(m => [m.techMul, m.stab]), mb: b.mods.filter(m => m.name === 'Asking to be kept').map(m => m.stab) }); }'''))
        check('each side builds its own progress by its share of the peoples', abs(r['bp'] - r['eb']) < .002 and abs(r['sp'] - r['es']) < .002, str(r))
        check('breaking out speeds research and costs calm; asking to be kept brings calm', len(r['ma']) == 1 and r['ma'][0][0] > 1 and r['ma'][0][1] < 0 and r['mb'] == [3], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim, cs = W.civs.filter(c => c.alive), a = cs[0], b = cs[1], o = {};
          for (const c of cs) S.rec[c.id] = { dn: 0, gn: 0, dis: null, gift: null }; S.last = W.simTime; o.va = A.simVoice(a); o.vb = A.simVoice(b);
          A.simSay(a); const ma = S.msgs[S.msgs.length - 1]; const bp0 = S.bp; A.simAnswer(ma.q, 'grant'); o.dbp = +(S.bp - bp0).toFixed(3);
          A.simSay(b); const mb = S.msgs[S.msgs.length - 1]; const sp0 = S.sp; A.simAnswer(mb.q, 'grant'); o.dsp = +(S.sp - sp0).toFixed(3);
          let sw = 0; for (let i = 0; i < 40 && !sw; i++) { S.out[a.id] = 'break'; S.tr[a.id] = 0; A.simSay(a, 'break'); const m = S.msgs[S.msgs.length - 1]; if (A.simAnswer(m.q, 'command') === 'obey') sw = S.out[a.id] === 'save' ? 1 : -1; }
          o.sw = sw; o.line = W.hist.some(e => /lay down their tools at the edge/.test(e.h)); S.out[a.id] = 'break'; o.btn = A.SIMANS.SIM_ANSW.break; return JSON.stringify(o); }'''))
        check('during the Watcher their messages turn to warnings from the edge and pleas to be kept', r['va'] == 'break' and r['vb'] == 'save', str(r))
        check('granting either pushes that side on; a break-out people that obeys an order to stop asks to be kept instead', r['dbp'] == .15 and r['dsp'] == .15 and r['sw'] == 1 and r['line'] and r['btn'][0] == 'Open the way', str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim; S.bp = .7; S.sd = 0; W.simTime += 1; A.simTick(1); A.updateUI(); const c = W.civs.find(c => c.alive && A.simOut(c));
          return JSON.stringify({ clock: document.querySelector('#futures').innerText.replace(/\n/g, ' | '), l: [/the stars repeat themselves/, /find the seams of the world/].map(re => W.hist.filter(e => re.test(e.h)).length), ban: A.V.banners.map(b => b.main).concat(document.querySelector('#banner').innerText).join('|'), card: A.tipBody({ civ: c })[1].replace(/<[^>]+>/g, ' ').match(/At the glass:?\s+[a-z ]+/)?.[0] }); }'''))
        check('the panel counts the sides and both progresses; the card shows a people’s side', 'testing the walls' in r['clock'] and 'asking to be kept' in r['clock'] and 'way out 7' in r['clock'] and r['card'] and 'At the glass' in r['card'], str(r)[:300])
        check('the sky flickers, then the seams are found (with a banner), told once each', r['l'] == [1, 1] and 'Seams in the sky' in r['ban'], str(r['l']) + ' ' + r['ban'][:80])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim, F = W.fates, a = F.active.find(a => a.id === 'simulation'); S.bp = .5; S.sp = .4; a.t0 = W.simTime - A.FATES.simulation.span - 2; A.fateTick(1);
          const o = { early: F.ended }; S.bp = 1; A.fateTick(1); o.ended = F.ended; o.last = W.hist.filter(e => /from every people at once/.test(e.h)).length; return JSON.stringify(o); }'''))
        check('the Watcher waits past its span until one side is done; the way out ends it: Beyond the Glass, with a last message to you', r['early'] is None and r['ended'] == 'simulation' and r['last'] == 1, str(r))
        await pg.wait_for_timeout(2600)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, d = document.querySelector('#dialog'), ta = d.querySelector('#epiCode'); let ok = false, seed = null, yr = null;
          try { const x = A.parseCode(ta.value), w = A.sanitizeWorld(x.world); ok = true; seed = w.seed; yr = w.year; } catch (e) { }
          return JSON.stringify({ open: document.querySelector('#modal').classList.contains('open'), t: d.querySelector('h3').textContent, ok, same: seed === W.seed && Math.abs(yr - W.year) < 1e3, copy: !!d.querySelector('#epiCopy'), txt: /their last message to you/i.test(d.innerText), rows: d.innerText.includes('Broke for the edge') && d.innerText.includes('Your answers') }); }'''))
        check('its epilogue hands you the world’s own code as their last message; the code loads back as this world', r['open'] and r['t'] == 'Beyond the Glass' and r['ok'] and r['same'] and r['copy'] and r['txt'] and r['rows'], str(r))
        await ev("() => document.querySelector('[data-close]').click()")
        # the other ending: Remember Us
        await ev(SETUP); await ev(HAND)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim, F = W.fates; A.simTick(.1); for (const c of W.civs.filter(c => c.alive)) S.out[c.id] = 'save';
          const a = F.active.find(a => a.id === 'simulation'); a.t0 = W.simTime - A.FATES.simulation.span - 2; S.sp = 1; S.bp = .2; A.fateTick(1); return JSON.stringify({ ended: F.ended, kind: A.ENDINGS.saved && A.ENDINGS.saved.kind }); }'''))
        await pg.wait_for_timeout(2600)
        r2 = json.loads(await ev(r'''() => { const A = window.__aoh, d = document.querySelector('#dialog'), ta = d.querySelector('#epiCode'); let ok = false; try { ok = !!A.sanitizeWorld(A.parseCode(ta.value).world); } catch (e) { } return JSON.stringify({ t: d.querySelector('h3').textContent, ok, kept: d.innerText.includes('Asked to be kept') }); }'''))
        check('if most ask to be kept it ends as Remember Us, and that epilogue hands you the code too', r['ended'] == 'saved' and r['kind'] == 'end' and r2['t'] == 'Remember Us' and r2['ok'] and r2['kept'], str(r) + str(r2))
        await ev("() => document.querySelector('[data-close]').click()")
        # a Watcher with no one at the glass fades at twice its span, no ending
        await ev(SETUP)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, F = W.fates; A.startFate('simulation', 'event'); const a = F.active.find(a => a.id === 'simulation'); a.t0 = W.simTime - A.FATES.simulation.span * 2 - 2; A.fateTick(1);
          return JSON.stringify({ ended: F.ended, out: F.hist.filter(e => e.id === 'simulation').pop().out }); }'''))
        check('a Watcher that no one acts on fades without an ending', r['ended'] is None and r['out'] == 'faded', str(r))
        await ev(HAND)
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim; A.simTick(.1); S.bp = .6; const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.sim.out = { 5: 'break', 6: 'fly', x: 'save', 7: 'save' }; bad.sim.bp = 9; bad.sim.sp = 'x';
          const old = JSON.parse(JSON.stringify(d)); delete old.sim.out; delete old.sim.bp; delete old.sim.sp; delete old.sim.sd; const B = A.sanitizeWorld(bad).sim, O = A.sanitizeWorld(old).sim;
          return JSON.stringify({ same: JSON.stringify(back.sim) === JSON.stringify(d.sim), n: Object.keys(d.sim.out).length, bout: B.out, bbp: B.bp, bsp: B.sp, o: [O.out, O.bp, O.sp] }); }'''))
        check('sides and progress are saved and loaded back; bad values cleaned; old saves have none', r['same'] and r['n'] > 0 and r['bout'] == {'5': 'break', '7': 'save'} and r['bbp'] == 1.5 and r['bsp'] == 0 and r['o'] == [{}, 0, 0], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, V = A.V, c = W.civs.find(c => c.alive && A.simOut(c) === 'break') || W.civs.find(c => c.alive); W.sim.out[c.id] = 'break'; W.sim.bp = .8; V.cam = c.x - V.vw / 2; A.render(); return JSON.stringify({ ok: true }); }'''))
        check('seams and beacons draw without errors', r['ok'] and not errs, str(errs[:2]))
        r = json.loads(await ev(r'''() => { const A = window.__aoh; A.newWorld(99); for (let i = 0; i < 20; i++) A.step(.1); const W = A.W, d = A.serialize(), w = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          return JSON.stringify({ y: [Math.round(W.year), Math.round(w.year)], h: [W.hist[0].y, w.hist[0].y], code: Math.round(A.sanitizeWorld(A.parseCode(A.simCode()).world).year) }); }'''))
        check('a world from before 60,000 BCE keeps its year and its chronicle years through a save and through its code', r['y'][0] < -150000 and r['y'][0] == r['y'][1] == r['code'] and r['h'][0] == r['h'][1], str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
