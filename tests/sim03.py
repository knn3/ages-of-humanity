# SIM-03 answering: each message waits for a reply (a button in the Futures panel opens them); grant, command or refuse. Granting
# earns trust (pleas and terms become a promise to spare them, kept or broken), commands are obeyed by character, refusing costs a
# little, ignoring more. A trusting people is calmer and your gifts land stronger; a resisting one weakens your events and hides from
# your tools. Messages turn to faith or warnings. Card row; saved and sanitised; old saves load.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SRC = open(pathlib.Path(__file__).with_name('sim02.py')).read()
SETUP = SRC.split("SETUP = r'''")[1].split("'''")[0]
RUN = SRC.split("RUN = r'''")[1].split("'''")[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        await ev(SETUP); await ev(RUN, [40, 60])
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; A.updateUI(); const P = A.simPending(), b = document.querySelector('#simAns');
          return JSON.stringify({ p: P.length, n: W.civs.filter(c => c.alive).length, box: !document.querySelector('#futures').hidden, b: b && b.textContent, ct: document.querySelector('#futCount').textContent }); }'''))
        check('every new message waits for a reply; the Futures panel shows a button to answer them', r['p'] == r['n'] and r['box'] and r['b'] and 'Answer' in r['b'] and 'message' in r['ct'], str(r))
        await pg.click('#simAns'); await pg.wait_for_timeout(200)
        r = json.loads(await ev(r'''() => { const d = document.querySelector('#dialog'); return JSON.stringify({ open: document.querySelector('#modal').classList.contains('open'), t: d.querySelector('h3').textContent, b: d.querySelectorAll('[data-sa]').length, p: window.__aoh.simPending().length }); }'''))
        check('the button opens the messages, each with three replies', r['open'] and r['t'] == 'Messages to you' and r['b'] == 3 * r['p'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, m = A.simPending()[0], c = W.civs.find(c => c.id === m.id); const t0 = A.simTr(c);
          document.querySelector(`[data-sa="${m.q}:grant"]`).click(); return JSON.stringify({ dt: +(A.simTr(c) - t0).toFixed(2), a: m.a, left: document.querySelectorAll('[data-sa]').length, p: A.simPending().length, line: W.hist.filter(e => /^<b[^>]*>You answer<\/b>/.test(e.h)).length }); }'''))
        check('clicking a reply answers that message, logs it and earns trust; the rest stay open', r['dt'] == .3 and r['a'] == 'grant' and r['line'] == 1 and r['left'] == 3 * r['p'], str(r))
        await ev("() => document.querySelector('[data-close]').click()")
        # a plea granted is a promise: kept, it earns trust; broken, it costs a lot
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim, cs = W.civs.filter(c => c.alive), [a, b] = cs; const o = {};
          for (const c of [a, b]) { S.rec[c.id].dn = 2; S.rec[c.id].dis = 'drought'; A.simSay(c); S.tr[c.id] = 0; }
          const ma = S.msgs.filter(m => m.id === a.id).pop(), mb = S.msgs.filter(m => m.id === b.id).pop(); o.k = [ma.k, mb.k]; A.simAnswer(ma.q, 'grant'); A.simAnswer(mb.q, 'grant');
          o.pr = S.pr[a.id] > W.simTime && S.pr[b.id] > W.simTime; o.t1 = [A.simTr(a), A.simTr(b)].map(v => +v.toFixed(2));
          A.applyEvent(A.findEvent('drought'), b.x); o.t2 = +A.simTr(b).toFixed(2); o.broke = W.hist.some(e => /You promised to spare/.test(e.h)); o.ban = A.V.banners.map(x => x.main).concat(document.querySelector('#banner').innerText).join('|');
          W.simTime = S.pr[a.id] + 1; A.simTick(.01); o.t3 = +A.simTr(a).toFixed(2); o.kept = W.hist.some(e => /kept its word/.test(e.h)); return JSON.stringify(o); }'''))
        check('granting a plea is a promise to spare them', r['pr'] and r['t1'] == [.3, .3] and set(r['k']) <= {'plea', 'threat'}, str(r))
        check('a disaster sent on them breaks it: trust falls hard, with a banner', r['t2'] <= -.29 and r['broke'] and 'broken promise' in r['ban'].lower(), str(r))
        check('a promise kept earns trust back', r['t3'] > .3 and r['kept'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim, o = {};
          for (const t of ['Devout', 'Warlike']) { let ob = 0; const c = W.civs.find(c => c.alive && c.trait === t);
            for (let i = 0; i < 300; i++) { S.tr[c.id] = 0; A.simSay(c, 'defy'); const m = S.msgs[S.msgs.length - 1]; if (A.simAnswer(m.q, 'command') === 'obey') ob++; } o[t] = +(ob / 300).toFixed(2); S.tr[c.id] = 0; }
          const c = W.civs.find(c => c.alive && c.trait === 'Devout'); A.simSay(c, 'offer'); const m = S.msgs[S.msgs.length - 1]; A.simAnswer(m.q, 'refuse'); o.ref = +A.simTr(c).toFixed(2);
          S.tr[c.id] = 0; A.simSay(c, 'offer'); const m2 = S.msgs[S.msgs.length - 1]; const g0 = W.hist.filter(e => /silence as one/.test(e.h)).length; W.simTime += A.SIMANS.SIM_ANS + 1; A.simTick(.01);
          o.ign = [m2.a, +A.simTr(c).toFixed(2)]; o.after = A.simAnswer(m2.q, 'grant'); return JSON.stringify(o); }'''))
        check('commands are obeyed by character: the Devout mostly obey, the Warlike mostly refuse', r['Devout'] > .7 and r['Warlike'] < .35, str(r))
        check('refusing costs a little trust; ignoring a message until it lapses costs more, and it can no longer be answered', r['ref'] == -.1 and r['ign'][0] == 'ign' and abs(r['ign'][1] + .2) < .01 and r['after'] is None, str(r))
        # resisting: weaker events, tools torn out, warning voice, mod; trusting: stronger gifts, calm, faith
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim, c = W.civs.find(c => c.alive && c.trait === 'Curious') || W.civs.find(c => c.alive), o = {};
          const hit = t => { S.tr[c.id] = t; const snap = JSON.stringify([c.pop, c.food, c.stability]); const p0 = c.pop; A.applyEvent(A.findEvent('plague'), c.x); const d = p0 - c.pop; [c.pop, c.food, c.stability] = JSON.parse(snap); return d; };
          o.d0 = hit(0); o.dR = hit(-.8); o.pow = [A.simPow(c, A.findEvent('golden')), (S.tr[c.id] = .8, A.simPow(c, A.findEvent('golden'))), A.simPow(c, A.findEvent('plague'))].map(v => +v.toFixed(2));
          S.tr[c.id] = -.9; S.att[c.id] = 0; A.simAnsTick(c, .01); o.att = A.simAtt(c); o.mod = c.mods.some(m => m.name === 'Hiding from the hand'); o.voice = (S.rec[c.id].dn = 0, S.rec[c.id].gn = 0, S.last = W.simTime, A.simVoice(c));
          A.setTool({ kind: 'el', type: 'herd' }); let hid = 0; const h0 = S.hid | 0; for (let i = 0; i < 60; i++) { S.tr[c.id] = -.9; A.worldClick(c.x + (i % 5) * 3); } o.hid = (S.hid | 0) - h0;
          S.tr[c.id] = 0; const h1 = S.hid; for (let i = 0; i < 40; i++) A.worldClick(c.x); o.hid0 = S.hid - h1; A.setTool(null);
          S.tr[c.id] = .9; S.rec[c.id].gn = 0; S.rec[c.id].dn = 0; A.simAnsTick(c, .01); o.att2 = A.simAtt(c); o.mod2 = c.mods.some(m => m.name === 'Trust in the hand'); o.voice2 = A.simVoice(c);
          o.lines = [/turn against the hand/, /come to trust the hand/].map(re => W.hist.some(e => re.test(e.h))); return JSON.stringify(o); }'''))
        check('a resisting people takes your events weaker', r['dR'] < r['d0'] * .7 and r['d0'] > 0 and r['pow'][2] == 1, str(r))
        check('a resisting people hides from your tools; a neutral one never does', 10 < r['hid'] < 45 and r['hid0'] == 0, str(r))
        check('resistance and trust are told, worn as mods and heard in their messages; gifts land stronger where trusted', r['att'] == -1 and r['mod'] and r['voice'] == 'resist' and r['att2'] == 1 and r['mod2'] and r['voice2'] == 'faith' and all(r['lines']) and r['pow'][1] > 1.2, str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, S = W.sim, c = W.civs.find(c => c.alive); S.tr[c.id] = .5; const t0 = S.tr[c.id]; for (let i = 0; i < 300; i++) { W.simTime += 1; A.simAnsTick(c, 1); }
          const card = A.tipBody({ civ: c })[1].replace(/<[^>]+>/g, ' '); return JSON.stringify({ t: +(A.simTr(c) / t0).toFixed(2), card: card.slice(card.indexOf('Toward you'), card.indexOf('Toward you') + 60) }); }'''))
        check('trust fades with time; the card shows how a people stands toward you', .7 < r['t'] < .9 and 'Toward you' in r['card'] and 'trust +' in r['card'], str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.sim.tr = { 5: 9, x: 1, 6: 'a' }; bad.sim.att = { 5: 3, 6: 0 }; bad.sim.msgs.push({ k: 'plea', id: 3, t: 'x', T: 5, q: 9, a: 'boom' });
          const old = JSON.parse(JSON.stringify(d)); for (const m of old.sim.msgs) { delete m.T; delete m.q; delete m.a; } delete old.sim.tr; delete old.sim.pr; delete old.sim.att; delete old.sim.qn; delete old.sim.hid; delete old.sim.igl; delete old.sim.resB;
          const B = A.sanitizeWorld(bad).sim, O = A.sanitizeWorld(old).sim;
          const dif = Object.keys(d.sim).filter(k => JSON.stringify(back.sim[k]) !== JSON.stringify(d.sim[k]));
          return JSON.stringify({ dif, same: JSON.stringify(back.sim) === JSON.stringify(d.sim), btr: B.tr, batt: B.att, ba: B.msgs[B.msgs.length - 1].a, otr: O.tr, oa: [...new Set(O.msgs.map(m => m.a))], opend: (() => { const S0 = W.sim; W.sim = O; const n = A.simPending().length; W.sim = S0; return n; })() }); }'''))
        check('replies, trust and promises are saved and loaded back; bad values cleaned', r['same'] and r['btr'] == {'5': 1, '6': 0} and r['batt'] == {'5': 1} and r['ba'] is None, str(r))
        check('old saves load: their messages are closed, no one trusts or resists you yet', r['otr'] == {} and r['oa'] == ['gone'] and r['opend'] == 0, str(r))
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
