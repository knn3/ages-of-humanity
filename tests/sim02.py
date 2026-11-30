# SIM-02 messages to you: peoples that suspect a hand write to it, reacting to what you did to them lately: pleas to stop a
# disaster by name (the Warlike threaten), thanks for a gift, "are you still there?" after a long quiet, else a voice by character
# (Devout offerings that cost food and bring calm, Curious questions, Mercantile terms, Warlike defiance). Chronicle lines addressed
# to you, kept for replies, banners for first messages and pleas (rate limited); sooner after a disaster; saved and sanitised.
import asyncio, json, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
SETUP = r'''() => { const A = window.__aoh; A.newWorld(7272); A.UI.random = false; for (let i = 0; i < 300; i++) A.step(0.1);
  const W = A.W; W.wars = []; for (const a of [...W.fates.active]) A.endFate(a.id, 'faded'); W.fates.ended = null; scrollTo(0, 0);
  const cs = W.civs.filter(c => c.alive), T = ['Devout', 'Curious', 'Mercantile', 'Warlike']; cs.forEach((c, i) => { c.era = A.SIM.SIM_ERA; c.machine = false; c.trait = T[i % 4]; });
  A.applyEvent(A.findEvent('inventor'), cs[0].x); for (const c of cs) W.sim.rec[c.id] = { dn: 0, gn: 0, dis: null, gift: null }; return cs.length; }'''
# run the record-keeping clock: advance sim time by hand and tick SIM only
RUN = r'''([secs, keep]) => { const A = window.__aoh, W = A.W; for (let i = 0; i < secs; i++) { W.simTime += 1; if (keep) { W.sim.last = W.simTime; for (const c of W.civs) if (c.alive && A.simKeeps(c)) W.sim.seen[c.id] = Math.max(W.sim.seen[c.id] || 0, keep); } A.simTick(1); } return W.sim.msgs.length; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH)
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        ev = pg.evaluate
        n = await ev(SETUP)
        m0 = await ev(RUN, [400, 15])
        check('peoples that only see a pattern (not yet a hand) do not write', m0 == 0, str(m0))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, t0 = W.simTime; let first = {};
          for (let i = 0; i < 40; i++) { W.simTime += 1; W.sim.last = W.simTime; for (const c of W.civs.filter(c => c.alive)) W.sim.seen[c.id] = 60; A.simTick(1); for (const m of W.sim.msgs) if (first[m.id] == null) first[m.id] = W.simTime - t0; }
          const L = W.hist.filter(e => /^<b[^>]*>To you<\/b>, from /.test(e.h)); return JSON.stringify({ first: Object.values(first), n: W.civs.filter(c => c.alive).length, lines: L.length, msgs: W.sim.msgs.length, k: W.sim.msgs.map(m => m.k), ex: L[0] && L[0].h, kind: L[0] && L[0].k, ban: document.querySelector('#banner').innerText + ' ' + A.V.banners.map(b => b.main + ' ' + b.sub).join(' ') }); }'''))
        check('once a people suspects a hand it writes to you within half a minute', len(r['first']) == r['n'] and max(r['first']) <= 31, str(r['first']))
        check('each message is a chronicle line addressed to you, kept for replies', r['lines'] == r['msgs'] and r['kind'] == 'fate' and '“' in (r['ex'] or ''), str(r['ex'])[:160])
        check('the first message shows as a banner (plain names, no markup)', 'message to you' in r['ban'].lower() and '<' not in r['ban'], r['ban'].replace('\n', ' | '))
        check('with nothing done to them lately each people speaks in its own voice: offerings, questions, terms, defiance', sorted(r['k']) == sorted(['offer', 'question', 'bargain', 'defy'][:r['n']]) if r['n'] <= 4 else set(r['k']) <= {'offer', 'question', 'bargain', 'defy'}, str(r['k']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Devout'); const f0 = c.food = 50, s0 = c.stability = 50; A.simSay(c, 'offer'); return JSON.stringify({ df: c.food - f0, ds: c.stability - s0 }); }'''))
        check('an offering costs food and brings calm', r['df'] < 0 and r['ds'] > 0, str(r))
        m1 = await ev(RUN, [1500, 60]); m0 = await ev("() => window.__aoh.W.sim.msgs.length")
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); const per = {}; for (const m of W.sim.msgs) per[m.id] = (per[m.id] || 0) + 1; return JSON.stringify({ hist: W.hist.filter(e => /^<b[^>]*>To you<\/b>/.test(e.h)).length, n: cs.length }); }'''))
        per = r['hist'] / r['n']
        check('they keep writing now and then (about one message per people every SIM_MSG)', 8 <= per <= 18, f'{per:.1f} per people in ~1,540 s; kept {m0}')
        check('only the last SIM_MSGS messages are kept', m0 == 40, str(m0))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive), c = cs.find(c => c.trait === 'Curious'), w = cs.find(c => c.trait === 'Warlike'); const o = {};
          for (const x of [c, w]) { W.sim.next[x.id] = W.simTime + 999; A.applyEvent(A.findEvent('flood'), x.x); }
          const t0 = W.simTime, lastM = W.sim.msgs[W.sim.msgs.length - 1]; let got = {};
          for (let i = 0; i < 10; i++) { W.simTime += 1; for (const x of cs) W.sim.seen[x.id] = 60; A.simTick(1); for (const m of W.sim.msgs.slice(W.sim.msgs.indexOf(lastM) + 1)) if ((m.id === c.id || m.id === w.id) && !got[m.id]) got[m.id] = [W.simTime - t0, m.k, m.t]; }
          return JSON.stringify({ c: got[c.id], w: got[w.id], ban: document.querySelector('#banner').innerText }); }'''))
        check('a disaster brings a plea within seconds, naming it', r['c'] and r['c'][0] <= 7 and r['c'][1] == 'plea' and 'flood' in r['c'][2].lower(), str(r['c']))
        check('the Warlike answer a disaster with a threat', r['w'] and r['w'][1] == 'threat' and 'flood' in r['w'][2].lower(), str(r['w']))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Curious'); return JSON.stringify({ v: A.simVoice(c), dn: +A.simRec(c).dn.toFixed(2) }); }'''))
        check('once said, the plea is not repeated without a new disaster', r['v'] != 'plea', str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Mercantile'); if (W.sim.tr) delete W.sim.tr[c.id]; A.setTool({ kind: 'el', type: 'river' }); A.worldClick(c.x); A.setTool(null);
          const k = A.simSay(c); return JSON.stringify({ k, t: W.sim.msgs[W.sim.msgs.length - 1].t }); }'''))
        check('a gift in their land brings thanks, naming it', r['k'] == 'thanks' and 'river' in r['t'].lower(), str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, c = W.civs.find(c => c.alive && c.trait === 'Curious'); A.simRec(c).dn = 0; A.simRec(c).gn = 0; W.sim.last = W.simTime - A.SIMMSG.SIM_QUIET - 5; return JSON.stringify({ v: A.simVoice(c) }); }'''))
        check('after a long quiet they ask if you are still there', r['v'] == 'quiet', str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W, cs = W.civs.filter(c => c.alive); W.sim.banT = W.simTime - 10; const before = document.querySelector('#banner').innerText; const b0 = W.sim.banT;
          A.simRec(cs[1]).dn = 2; A.simRec(cs[1]).dis = 'drought'; A.simSay(cs[1]); const held = W.sim.banT === b0; W.sim.banT = W.simTime - 200; A.simRec(cs[1]).dn = 2; A.simSay(cs[1]);
          return JSON.stringify({ held, ban: document.querySelector('#banner').innerText + ' ' + A.V.banners.map(b => b.main + ' ' + b.sub).join(' ') }); }'''))
        check('pleas show as a banner, at most one every SIM_BAN', r['held'] and 'begging' in r['ban'].lower(), str(r))
        r = json.loads(await ev(r'''() => { const A = window.__aoh, W = A.W; const d = A.serialize(), back = A.sanitizeWorld(JSON.parse(JSON.stringify(d)));
          const bad = JSON.parse(JSON.stringify(d)); bad.sim.msgs.push({ y: 1, id: 3, k: 'curse', t: 'x' }, null, { y: 'q', id: 2, k: 'plea', t: 7 }); bad.sim.rec = { 4: { dn: -3, gn: 'x', dis: 'lava', gift: 'river' }, z: {} };
          const b = A.sanitizeWorld(bad).sim; return JSON.stringify({ same: JSON.stringify(back.sim) === JSON.stringify(d.sim), last: b.msgs[b.msgs.length - 1], n: b.msgs.length, rec: b.rec }); }'''))
        check('messages and what they react to are saved; bad values cleaned', r['same'] and r['n'] == 40 and r['last']['k'] == 'plea' and r['last']['t'] == '7' and r['rec'] == {'4': {'dn': 0, 'gn': 0, 'dis': None, 'gift': 'river'}}, str(r)[:300])
        print('errors:', errs[:3] if errs else 'no errors')
        print(f'{sum(results)}/{len(results)} passed')
        await b.close()
asyncio.run(main())
