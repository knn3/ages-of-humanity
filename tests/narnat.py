# NAR-01 real data: natural worlds (nothing forced) with the narrator on, through the real proxy code and the fake
# Workers AI binding. Every age that ends is told or keeps its plain chronicle; every story is checked here in Python against
# W.hist (names and years from its own age only); the ages match the ones an old save would find again; saves round-trip.
#   python narnat.py                 (8 worlds: 5 with a well-behaved model, 3 in chaos mode)
#   NAT_N=12 NAT_T=4000 python narnat.py
import asyncio, json, os, pathlib, statistics, time
from playwright.async_api import async_playwright
from narr_common import start_stack, fake, fake_state, ground, world_names, READ, URL, PROXY
GAME = pathlib.Path(os.environ.get('GAME', pathlib.Path(__file__).resolve().parents[1] / 'index.html')).resolve().as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(os.environ.get('NAT_N', 8)); T = int(os.environ.get('NAT_T', 3200)); CHAOS = int(os.environ.get('NAT_CHAOS', 3))

# one stretch of play; the narrator tells what ended (down = 0: the minutes it would back off for pass)
RUN = r'''async ([T, last]) => { const A = window.__aoh, N = A.narr;
  for (let i = 0; i < T * 10; i++) A.step(0.1); N.NARR.down = 0; await N.narrIdle();
  if (last) for (let i = 0; i < 20 && N.NARR.q.length; i++) { N.NARR.down = 0; await N.narrIdle(); }
  return { year: Math.round(A.W.year), q: N.NARR.q.length, fail: N.NARR.fail, sent: N.NARR.sent, told: A.W.ages.filter(r => r.tale).map(r => N.ageKey(r) + '@' + r.tale.n) }; }'''
# the ages an old save (no W.ages) finds again in its chronicle, against the live ones; where the oldest lines have faded, the age
# in force at the oldest kept line is compared without its first line (which is gone)
DERIVE = r'''() => { const A = window.__aoh, s = JSON.parse(JSON.stringify(A.serialize())), L = A.sanitizeWorld(JSON.parse(JSON.stringify(s))).histLost || 0, keep = a => a.filter(r => r.n1 == null || r.n1 > L || (r.n1 === L && r.n >= L)),
    key = r => [r.e, r.n < L ? 'faded' : r.n, r.n1, r.cyc, r.y, r.y1, r.v && r.v.name].join('|');
  const live = keep(s.ages).map(key), rt = A.sanitizeWorld(JSON.parse(JSON.stringify(s))).ages; delete s.ages; const old = keep(A.sanitizeWorld(s).ages).map(key);
  const diff = []; for (let i = 0; i < Math.max(live.length, old.length); i++) if (live[i] !== old[i]) diff.push([i, live[i], old[i]]);
  // the one case old saves cannot rebuild exactly: the oldest kept line falls in an older rise, whose peoples' years were reset
  const rises = s.hist.filter(e => e.k === 'world' && /rise of humanity begins/.test(e.h)).length, approx = !!diff.length && L > 0 && rises > 0 && diff.every(([i, a, b]) => (a || b).split('|')[3] === (live[0] || '').split('|')[3]);
  return { same: !diff.length || approx, approx, diff: diff.slice(0, 4), rt: JSON.stringify(rt) === JSON.stringify(JSON.parse(JSON.stringify(A.W.ages))), n: live.length }; }'''
SIZES = r'''() => { window.__nsz = []; const f = window.fetch; window.fetch = function (u, o) { if (String(u).includes('/narrate') && o && o.body) window.__nsz.push(o.body.length); return f.apply(this, arguments); }; }'''

async def main():
    stack = start_stack(); rows = []; allbad = []; t0 = time.time()
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(**LAUNCH)
            for w in range(N):
                seed = 6100 + 71 * w; mode = 'chaos' if w >= N - CHAOS else 'ok'
                fake(mode=mode, delay=0, leakName='Zorvath')
                pg = await b.new_page(); errs = []; reqs = [0]
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.on('request', lambda r: reqs.__setitem__(0, reqs[0] + 1) if f':{PROXY}/narrate' in r.url else None)
                await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', f'http://127.0.0.1:{PROXY}')) else r.abort())
                await pg.add_init_script(f'({SIZES})()')
                await pg.goto(GAME); await pg.wait_for_timeout(500); await pg.keyboard.press('Space')
                await pg.evaluate(f'() => {{ const A = window.__aoh; A.narr.narrSet(true, "{URL}"); A.newWorld({seed}); }}')
                c0 = fake_state()['calls']; checked = set(); bad = []; words = {}
                for t in range(0, T, 200):
                    res = await pg.evaluate(RUN, [min(200, T - t), t + 200 >= T])
                    if set(res['told']) - checked:   # each story is checked while its age's lines are still in W.hist
                        d = await pg.evaluate(READ); names = world_names(d)
                        for r in d['ages']:
                            tk = r.get('tale') and f"{r['cyc']}.{r['e']}.{r['n']}@{r['tale']['n']}"
                            if not tk or tk in checked: continue
                            checked.add(tk); t_ = r['tale']; words[tk] = len(t_['t'].split())
                            if r['n'] < d['lost']: bad.append((seed, r['cyc'], r['e'], 'told after its first lines faded')); continue
                            bb, _ = ground(t_['t'], r, d, names, t_['n'])
                            if bb or (r.get('n1') is not None and t_['n'] != r['n1']): bad.append((seed, r['cyc'], r['e'], bb or 'covers %d not %d' % (t_['n'], r['n1'])))
                d = await pg.evaluate(READ)
                dv = await pg.evaluate(DERIVE)
                sz = await pg.evaluate('() => window.__nsz')
                told = few = unf = failed = faded = 0; words = list(words.values())
                for r in d['ages']:
                    if r.get('n1') is None: continue
                    k = f"{r['cyc']}.{r['e']}.{r['n']}"
                    if r.get('tale'): told += 1
                    else:
                        L = d['lost']; nl = len(d['hist'][max(0, r['n'] - L):max(0, r['n1'] - L)])
                        f = res['fail'].get(k)
                        if nl < 3: few += 1; faded += r['n'] < L
                        elif f and f['why'] == 'unfaithful': unf += 1
                        else: failed += 1
                allbad += bad
                cycles = max(r['cyc'] for r in d['ages']); calls = fake_state()['calls'] - c0
                rows.append(dict(seed=seed, mode=mode, year=res['year'], cycles=cycles, ages=len(d['ages']), told=told, few=few, faded=faded, unf=unf, failed=failed,
                                 queue=res['q'], reqs=reqs[0], calls=calls, words=(min(words), round(statistics.mean(words)), max(words)) if words else None,
                                 kb=round(max(sz) / 1024, 1) if sz else 0, lost=d['lost'], derive=dv['same'], approx=dv['approx'], rt=dv['rt'], bad=len(bad), errs=len(errs)))
                print(rows[-1], flush=True)
                if dv['diff']: print('   derive diff' + (' (oldest kept line in an older rise: approximate)' if dv['approx'] else ''), dv['diff'])
                for x in bad[:4]: print('   BAD', x)
                for e in errs[:3]: print('   ERR', e)
                await pg.close()
            await b.close()
    finally:
        stack.kill()
    S = lambda k: sum(r[k] for r in rows)
    print(f"\n{N} natural worlds, {T} s each, {round(time.time() - t0)} s: {S('ages')} ages in {S('cycles')} rises, {S('told')} told, {S('few')} too short ({S('faded')} faded), "
          f"{S('unf')} unfaithful, {S('failed')} unreachable to the end, {S('reqs')} requests ({S('calls')} model calls), grounding problems {len(allbad)}, page errors {S('errs')}, "
          f"old-save ages equal {sum(r['derive'] and not r['approx'] for r in rows)}/{N} ({sum(r['approx'] for r in rows)} approximate: oldest kept line in an older rise), save round trip {sum(r['rt'] for r in rows)}/{N}, biggest request {max(r['kb'] for r in rows)} KB")
    ok = not allbad and not S('errs') and all(r['derive'] and r['rt'] and r['queue'] == 0 for r in rows) and all(r['told'] + r['few'] + r['unf'] + r['failed'] > 0 for r in rows)
    ok = ok and all(r['unf'] == 0 and r['failed'] == 0 for r in rows if r['mode'] == 'ok')
    print('PASS' if ok else 'FAIL')

asyncio.run(main())
