# NAR-01 the chronicle narrator: focused checks through the real proxy code (narrator/src/worker.js) and a fake
# Workers AI binding, so no Cloudflare account is needed. Off by default; turned on from the header; each finished age gets a story that
# names only what its own age's lines name (checked here in Python, apart from the game's own check); failures of every
# kind keep the plain chronicle without page errors; the Story view; on demand telling; saves, old saves, garbage.
#   python nar01.py            (needs node; the proxy has no dependencies)
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
from narr_common import start_stack, fake, fake_state, ground, world_names, READ, URL, PROXY
GAME = pathlib.Path(os.environ.get('GAME', pathlib.Path(__file__).resolve().parents[1] / 'index.html')).resolve().as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
OUT = pathlib.Path(__file__).resolve().parent / 'out'; OUT.mkdir(exist_ok=True)
RES = []
def ok(name, cond, info=''):
    RES.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(info)[:600]))

RUN = r'''async ([T, chunk]) => { const A = window.__aoh; for (let t = 0; t < T; t += chunk) { for (let i = 0; i < chunk * 10; i++) A.step(0.1); await A.narr.narrIdle(); } return Math.round(A.W.year); }'''
TO_AGE = r'''async ([e, max]) => { const A = window.__aoh; for (let i = 0; i < max * 10 && A.W.topEra < e; i++) A.step(0.1); await A.narr.narrIdle(); return A.W.topEra; }'''
NEXT_AGE = r'''async (max) => { const A = window.__aoh, n0 = A.W.ages.length; for (let i = 0; i < max * 10 && A.W.ages.length === n0; i++) A.step(0.1); return A.W.ages.length > n0; }'''

def check_tales(d, label):
    names = world_names(d); told = few = 0; probs = []; words = []
    for i, r in enumerate(d['ages']):
        if r.get('n1') is None: continue
        if r.get('tale'):
            told += 1; t = r['tale']
            bad, nl = ground(t['t'], r, d, names, t['n']); words.append(len(t['t'].split()))
            if bad: probs.append((r['e'], bad))
            if t['n'] != r['n1']: probs.append((r['e'], 'covers %d not %d' % (t['n'], r['n1'])))
        else:
            n = len(d['hist'][max(0, r['n'] - d['lost']):max(0, r['n1'] - d['lost'])]); few += n < 3
    return told, few, probs, words

async def main():
    stack = start_stack()
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(**LAUNCH)
            ctx = await b.new_context(viewport={'width': 1360, 'height': 900})
            pg = await ctx.new_page(); errs = []; reqs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('request', lambda r: reqs.append(r.url) if str(PROXY) in r.url else None)
            await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', f'http://127.0.0.1:{PROXY}')) else r.abort())
            await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')

            # 1. off by default: nothing leaves the page
            st = await pg.evaluate('''() => ({ on: window.__aoh.narr.NARR.on, pressed: document.querySelector('#narrBtn').getAttribute('aria-pressed'), story: !document.querySelector('#storyBtn').hidden, fs: !document.querySelector('#fsStory').hidden, ls: localStorage.getItem('aoh.narr') })''')
            ok('narrator is off by default (button, state, no Story button)', st == {'on': False, 'pressed': 'false', 'story': False, 'fs': False, 'ls': None}, st)
            await pg.evaluate('() => window.__aoh.newWorld(4242)')
            top = await pg.evaluate(TO_AGE, [6, 1200])
            ok('off: a world runs through six ages and sends nothing', top >= 6 and not reqs and all(not r.get('tale') for r in await pg.evaluate('() => window.__aoh.W.ages')), (top, reqs[:3]))
            await pg.click('#seeAll'); has = await pg.evaluate('''() => !!document.querySelector('#hFilters [data-hf="story"]')''')
            ok('off: the whole chronicle looks as before (no Story tab)', not has); await pg.keyboard.press('Escape')
            ages = await pg.evaluate('() => window.__aoh.W.ages.map(r => [r.e, r.n, r.n1])')
            ok('ages are recorded even while off, one per age, contiguous', [a[0] for a in ages] == list(range(len(ages))) and all(ages[i][2] == ages[i + 1][1] for i in range(len(ages) - 1)) and ages[-1][2] is None, ages)

            # 2. turn it on from the header: no address yet, so a dialog asks for one
            await pg.evaluate('() => window.scrollTo(0, 0)'); await pg.click('#narrBtn')
            dlg = await pg.evaluate('''() => !!document.querySelector('#narrUrl') && document.querySelector('#modal').classList.contains('open')''')
            await pg.fill('#narrUrl', 'not a url'); await pg.click('#narrSave'); msg = await pg.text_content('#narrMsg')
            await pg.fill('#narrUrl', URL); await pg.click('#narrSave')
            st = await pg.evaluate('''() => ({ on: window.__aoh.narr.NARR.on, url: window.__aoh.narr.NARR.url, pressed: document.querySelector('#narrBtn').getAttribute('aria-pressed'), ls: localStorage.getItem('aoh.narr'), lsu: localStorage.getItem('aoh.narr.url'), story: !document.querySelector('#storyBtn').hidden })''')
            ok('turning on asks for the address, refuses a bad one, then is on and remembered', dlg and 'web address' in (msg or '') and st == {'on': True, 'url': URL, 'pressed': 'true', 'ls': '1', 'lsu': URL, 'story': True}, (dlg, msg, st))
            ok('turning on does not send the ages that ended before', not reqs, reqs[:2])

            # 3. a natural world, narrated as it goes
            fake(mode='ok', delay=0)
            await pg.evaluate('() => window.__aoh.newWorld(5100)')
            await pg.evaluate(TO_AGE, [14, 2600])
            d = await pg.evaluate(READ)
            told, few, probs, words = check_tales(d, 'natural')
            closed = sum(1 for r in d['ages'] if r.get('n1') is not None)
            ok(f'every finished age is told ({told} told, {few} too short, of {closed})', told + few == closed and told >= 10, (told, few, closed))
            ok('no story names anything from outside its age or gives a year outside it (Python check on W.hist)', not probs, probs)
            ok(f'stories are short ({min(words)}–{max(words)} words)', words and min(words) >= 40 and max(words) <= 450, words)
            n_req = len(reqs); calls = fake_state()['calls']
            ok(f'one request per finished age ({n_req} requests, {calls} model calls)', n_req == told and calls == told, (n_req, calls, told))
            last = fake_state()['last']; MODEL = '@cf/meta/llama-3.3-70b-instruct-fp8-fast'
            ms = {r['tale']['m'] for r in d['ages'] if r.get('tale')}
            ok('the proxy asks the default Workers AI model, with a token cap, a system and a user message; each story keeps the model name', last['model'] == MODEL and last['max_tokens'] == 700 and last['roles'] == ['system', 'user'] and ms == {MODEL}, (last, ms))
            S = await pg.evaluate('() => { const N = window.__aoh.narr, r = window.__aoh.W.ages.find(a => a.e === 12); return N.narrSummary(r); }')
            C = await pg.evaluate('() => window.__aoh.narr.C')
            sz = S and (len(S['lines']), sum(len(l['t']) for l in S['lines']), len(json.dumps(S, ensure_ascii=False).encode()))
            ok(f'the summary is compact: plain lines, no markup, no "real history" notes, a voice and dates ({sz[0]} lines, {sz[1]:,} characters, {sz[2]:,} bytes)', S and all('<' not in l['t'] and 'real history' not in l['t'] for l in S['lines']) and S['people'] and S['from'] and S['to'] and sz[0] <= C['NARR_LINES'] and sz[1] <= C['NARR_CHARS'] and sz[2] < 48000, (sz, [l['t'] for l in S['lines'] if '<' in l['t'] or 'real history' in l['t']][:3]))

            # 4. the Story view
            await pg.evaluate('() => window.scrollTo(0, 0)')
            unread = await pg.evaluate('() => window.__aoh.narr.NARR.unread')
            label = await pg.text_content('#storyBtn')
            await pg.click('#storyBtn'); await pg.wait_for_timeout(200)
            sv = await pg.evaluate('''() => { const s = document.querySelector('#hStory'); return { shown: !s.hidden, list: !document.querySelector('#hLog').hidden, tales: s.querySelectorAll('.tale').length, told: s.querySelectorAll('.tale .tt').length, by: s.querySelector('.tale .by') && s.querySelector('.tale .by').textContent, pressed: document.querySelector('#hFilters [data-hf="story"]').getAttribute('aria-pressed'), unread: window.__aoh.narr.NARR.unread, ages: window.__aoh.W.ages.length, first: s.querySelector('.tale h4').textContent } }''')
            ok('Story opens the whole chronicle on its Story view, newest age first, every age listed', sv['shown'] and sv['list'] is False and sv['pressed'] == 'true' and sv['tales'] == sv['ages'] and sv['told'] == told and 'Galactic' in sv['first'], sv)
            ok(f'the Story button counts new stories ("{label}") and opening them clears it', unread == told and f'{told} new' in label and sv['unread'] == 0, (unread, label))
            ok('each story says whose voice tells it', sv['by'] and 'in the voice of the' in sv['by'] and 'people' in sv['by'], sv['by'])
            await pg.screenshot(path=str(OUT / 'nar01_story.png'))
            await pg.click('#hOrder'); await pg.wait_for_timeout(150)
            first = await pg.evaluate('''() => document.querySelector('#hStory .tale h4').textContent''')
            ok('Oldest first puts the Prehistoric Age on top', 'Prehistoric' in first, first)
            await pg.click('#hFilters [data-hf="war"]'); back = await pg.evaluate('''() => ({ list: !document.querySelector('#hLog').hidden, story: !document.querySelector('#hStory').hidden, search: !document.querySelector('#hSearch').hidden })''')
            ok('another filter brings back the list and the search', back == {'list': True, 'story': False, 'search': True}, back)
            await pg.keyboard.press('Escape')

            # 5. saves: round trip, reload, old saves, garbage
            rt = await pg.evaluate('() => { const A = window.__aoh, s = A.serialize(), w = A.sanitizeWorld(JSON.parse(JSON.stringify(s))); return [JSON.stringify(w.ages) === JSON.stringify(s.ages), s.ages.filter(r => r.tale).length]; }')
            ok(f'stories survive the save round trip exactly ({rt[1]} stories)', rt[0] and rt[1] == told, rt)
            old = await pg.evaluate('() => { const A = window.__aoh, s = JSON.parse(JSON.stringify(A.serialize())), live = s.ages.map(r => [r.e, r.n, r.n1, r.cyc, r.y, r.y1, r.v && r.v.name]); delete s.ages; const w = A.sanitizeWorld(s); return [JSON.stringify(w.ages.map(r => [r.e, r.n, r.n1, r.cyc, r.y, r.y1, r.v && r.v.name])) === JSON.stringify(live), w.ages.length, w.ages.some(r => r.tale)]; }')
            ok('an old save (no ages) finds the same ages again in its chronicle, without stories', old[0] and old[1] > 10 and not old[2], old)
            g = await pg.evaluate(r'''() => { const A = window.__aoh, s = A.serialize(); s.ages = [{ n: 'x' }, 'str', null, { e: 99, n: -5, y: 'NaN', cyc: -3, v: { name: '<b>x</b>', trait: 'Evil', color: 'red' }, tale: { t: '<script>window.__pwned=1</script># Title\n\n**Bold** words and a color. '.repeat(300), m: 'claude<img>', v: { name: 7 } } }, { e: 2, n: 3, cyc: 1, tale: { t: 'Told.', v: { name: 'Arvani', trait: 'Warlike', color: '#123456' } } }, { e: 3, n: 1e12, n1: 5, cyc: 2, tale: { t: 5 } }, { e: 1, n: 2 }];
              const w = A.sanitizeWorld(s); return w.ages.map(r => ({ e: r.e, n: r.n, n1: r.n1, cyc: r.cyc, y: r.y, v: r.v, tl: r.tale ? r.tale.t.length : null, lt: r.tale ? /[<>]|\*\*|^#|color|pwned/m.test(r.tale.t) : null, m: r.tale && r.tale.m, tv: r.tale ? r.tale.v || null : null })); }''')
            N = await pg.evaluate('() => window.__aoh.narr.histN()')
            ok('garbage ages are cleaned: numbers clamped, out of order dropped, each closed where the next begins, voices and stories made safe',
               len(g) == 3 and [r['e'] for r in g] == [14, 2, 3] and [r['n'] for r in g] == [0, 3, N] and [r['n1'] for r in g] == [3, N, N] and [r['cyc'] for r in g] == [1, 1, 2]
               and g[0]['v'] == {'name': '<b>x</b>', 'trait': 'Curious', 'color': '#c9a27c'} and g[0]['tl'] <= 3000 and g[0]['lt'] is False and g[0]['m'] == 'claudeimg' and g[0]['tv'] is None
               and g[1]['tv'] == {'name': 'Arvani', 'trait': 'Warlike', 'color': '#123456'} and g[2]['tl'] is None, g)
            await pg.evaluate("() => localStorage.setItem('aoh.world.v2', JSON.stringify(window.__aoh.serialize()))")
            await pg.reload(); await pg.wait_for_timeout(800); await pg.keyboard.press('Space')
            st = await pg.evaluate('''() => ({ on: window.__aoh.narr.NARR.on, url: window.__aoh.narr.NARR.url, tales: window.__aoh.W.ages.filter(r => r.tale).length, story: !document.querySelector('#storyBtn').hidden })''')
            ok('after a reload the narrator is still on and the stories are back', st == {'on': True, 'url': URL, 'tales': told, 'story': True}, st)

            # 6. the narrator cannot be reached, or answers badly: the plain chronicle stands, no page errors
            STATE = """async (k) => { const A = window.__aoh, N = A.narr; await N.narrIdle(); const r = k ? A.W.ages.find(a => N.ageKey(a) === k) : A.W.ages[A.W.ages.length - 2];
              return { st: N.NARR.st, tale: r.tale || null, key: N.ageKey(r), fail: N.NARR.fail[N.ageKey(r)] || null, down: N.NARR.down > Date.now(), lines: N.ageLines(r).length }; }"""
            AGAIN = """(k) => { const N = window.__aoh.narr, r = window.__aoh.W.ages.find(a => N.ageKey(a) === k); delete r.tale; N.narrQueue(r, true); return !!N.narrPump(); }"""
            async def age_with(mode, again=None, **kw):
                # the next age ends with the fake in this mode (again=None), or a finished age is told again on demand (again=its key)
                await pg.evaluate('() => window.__aoh.narr.narrIdle()')   # a telling still on its way (the frame loop pumps too) finishes first
                fake(mode=mode, delay=kw.get('delay', 0), **({'leakName': kw['leak']} if 'leak' in kw else {}))
                await pg.evaluate('() => { const N = window.__aoh.narr.NARR; N.down = 0; N.back = 0; N.fail = {}; N.q = []; }')
                c0 = fake_state()['calls']; r0 = len(reqs)
                grew = await pg.evaluate(AGAIN, again) if again else await pg.evaluate(NEXT_AGE, 900)
                st = await pg.evaluate(STATE, again)
                st['calls'] = fake_state()['calls'] - c0; st['reqs'] = len(reqs) - r0; st['grew'] = grew
                return st
            await pg.evaluate('() => window.__aoh.newWorld(777)')
            for _ in range(3): await pg.evaluate(NEXT_AGE, 900)     # into the Bronze Age: ages with a few lines
            await pg.evaluate('() => window.__aoh.narr.narrIdle()')
            r = await age_with('e500')
            ok('a failing model: no story, backs off, will try again later', r['grew'] and r['tale'] is None and r['st'] == 'down' and r['down'] and r['fail'] and r['fail']['n'] == 1 and r['reqs'] == 1, r)
            q = await pg.evaluate('() => window.__aoh.narr.NARR.q.map(q => q.k)')
            ok('the failed age waits in the queue for the next try', r['key'] in q, (r['key'], q))
            await pg.route(f'http://127.0.0.1:{PROXY}/**', lambda rt: rt.abort('connectionrefused'))
            r = await age_with('ok')
            ok('the proxy is down: no story, backs off, the queue keeps the age', r['grew'] and r['tale'] is None and r['st'] == 'down' and r['down'] and r['calls'] == 0, r)
            sv = await pg.evaluate('''() => { window.__aoh.openHistory('story'); const s = document.querySelector('#hStory'); return { note: s.querySelector('#narrSt').textContent, plain: s.querySelectorAll('.tale')[1].textContent, li: s.querySelectorAll('.tale')[1].querySelectorAll('.log li').length }; }''')
            ok('the Story view shows the plain chronicle and says the narrator could not be reached', 'could not be reached' in sv['note'] and 'could not be reached' in sv['plain'] and sv['li'] >= 1, sv)
            await pg.keyboard.press('Escape')
            await pg.unroute(f'http://127.0.0.1:{PROXY}/**')
            await pg.route(f'http://127.0.0.1:{PROXY}/**', lambda rt: rt.fulfill(status=403, content_type='application/json', body='{"error":"origin"}', headers={'Access-Control-Allow-Origin': '*'}))
            r = await age_with('ok')
            b403 = await pg.evaluate('() => [window.__aoh.narr.NARR.back, window.__aoh.narr.narrStatus()]')
            ok('a refused page address: backs off for ten minutes and says so', r['grew'] and r['tale'] is None and r['st'] == 'refused' and b403[0] == 600000 and 'refused' in b403[1], (r, b403))
            await pg.unroute(f'http://127.0.0.1:{PROXY}/**')
            await pg.route('**/*', lambda rt: rt.continue_() if rt.request.url.startswith(('file:', f'http://127.0.0.1:{PROXY}')) else rt.abort())
            # the rest tell one finished age again and again (a world has only fifteen ages to end)
            RT = await pg.evaluate('() => { const N = window.__aoh.narr, r = window.__aoh.W.ages.filter(r => r.n1 != null && N.ageLines(r).length >= 5).pop(); return N.ageKey(r); }')
            for mode in ('refuse', 'cut', 'empty', 'garbage', 'e429'):
                r = await age_with(mode, RT)
                ok(f'model answer "{mode}": no story, the plain chronicle stands', r['grew'] and r['tale'] is None and r['st'] == 'down' and r['reqs'] == 1, r)
            # the day's free allowance is used up (Workers AI error 3036): wait for 00:00 UTC, without spending this age's tries
            r = await age_with('daily', RT)
            dl = await pg.evaluate('''(k) => { const N = window.__aoh.narr, d = new Date(); window.__aoh.openHistory('story'); const a = document.querySelector(`#hStory .tale[data-age="${k}"]`);
              return { down: N.NARR.down, want: Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() + 1) + 60000, q: N.NARR.q.map(q => q.k), status: N.narrStatus(), pump: N.narrPump() === null, note: document.querySelector('#narrSt').textContent, plain: a ? a.textContent : '' }; }''', RT)
            await pg.keyboard.press('Escape')
            ok('the free daily allowance is used up: no story, not counted as a try, the age waits first in the queue until 00:00 UTC',
               r['tale'] is None and r['st'] == 'daily' and r['reqs'] == 1 and r['fail'] and r['fail']['n'] == 0 and r['fail']['why'] == 'daily limit' and dl['down'] == dl['want'] and dl['q'][:1] == [RT] and dl['pump'], (r, {k: v for k, v in dl.items() if k != 'plain'}))
            ok('the narrator says the day’s free stories are used up and when it starts again', 'midnight UTC' in dl['status'] and 'midnight UTC' in dl['note'] and 'free stories for today' in dl['plain'], (dl['status'], dl['plain'][:200]))
            fake(mode='ok'); c0 = fake_state()['calls']
            r2 = await pg.evaluate('async (k) => { const N = window.__aoh.narr; N.NARR.down = 0; await N.narrIdle(); const r = window.__aoh.W.ages.find(a => N.ageKey(a) === k); return { st: N.NARR.st, tale: !!r.tale, fail: N.NARR.fail[k] || null }; }', RT)
            ok('after midnight the waiting age is told', r2 == {'st': 'told', 'tale': True, 'fail': None} and fake_state()['calls'] - c0 == 1, (r2, fake_state()['calls'] - c0))
            meret = await pg.evaluate('''() => { const A = window.__aoh, used = new Set(A.W.civs.map(c => c.name)); return ['Meret', 'Qoro', 'Ilyan', 'Senet'].find(n => !used.has(n)) || 'Meret'; }''')
            r = await age_with('leakhard', RT, leak=meret)
            lb = await pg.evaluate('() => window.__aoh.narr.NARR.lastBad')
            ok(f'a story that names "{meret}" (not in its age) is refused twice, then the plain chronicle stands', r['tale'] is None and r['st'] == 'unfaithful' and r['calls'] == 2 and lb and meret in lb['bad'] and r['fail']['why'] == 'unfaithful', (r, lb))
            log = fake_state()['log'][-2:]
            ok('the second try tells the model which names to leave out', not log[0]['avoid'] and log[1]['avoid'], log)
            r = await age_with('leak', RT, leak=meret)
            ok('a model that listens on the second try: the story is kept', r['tale'] and meret not in r['tale']['t'] and r['calls'] == 2, r)
            r = await age_with('future', RT)
            lb = await pg.evaluate('() => window.__aoh.narr.NARR.lastBad')
            ok('a story that names a later age is refused', r['tale'] is None and r['st'] == 'unfaithful' and 'Galactic Age' in lb['bad'], (r, lb))
            r = await age_with('html', RT)
            pw = await pg.evaluate('''() => { window.__aoh.openHistory('story'); return [window.__pwned || 0, document.querySelectorAll('#hStory .tt img, #hStory .tt script, #hStory .tt b').length]; }'''); await pg.keyboard.press('Escape')
            ok('markup in a story is stripped, script text and all, and never runs', r['tale'] and not any(x in r['tale']['t'] for x in ('<', '>', 'onerror', 'pwned', '&amp;')) and pw == [0, 0], (r.get('tale'), pw))
            r = await age_with('american', RT)
            ok('American spelling becomes British', r['tale'] and all(w in r['tale']['t'] for w in ('civilisation', 'colour', 'neighbour', 'harbour')) and 'color' not in r['tale']['t'], r.get('tale'))
            r = await age_with('markdown', RT)
            ok('a title, bold words and list marks are removed', r['tale'] and not r['tale']['t'].startswith(('#', 'The Age')) and '**' not in r['tale']['t'] and '\n- ' not in r['tale']['t'], r.get('tale'))
            r = await age_with('think', RT)
            ok('a model that thinks out loud: its thinking is dropped, the story kept', r['tale'] and 'Zorvath' not in r['tale']['t'] and 'think' not in r['tale']['t'], r.get('tale'))

            # 7. the world changes while the narrator is speaking
            fake(mode='ok', delay=2500)
            GONE = """async ([k, wait]) => { const A = window.__aoh, N = A.narr, old = A.W, r = old.ages.find(a => N.ageKey(a) === k), s0 = N.NARR.sent; delete r.tale; N.narrQueue(r, true);
              const p = N.narrPump(); if (wait) await new Promise(z => setTimeout(z, wait)); A.newWorld(31337 + wait); const res = p ? await p : 'none'; return { res, sent: N.NARR.sent - s0, newTales: A.W.ages.filter(r => r.tale).length, oldTale: !!r.tale, q: N.NARR.q.length }; }"""
            gone = await pg.evaluate(GONE, [RT, 0])
            ok('a new world before the telling starts: nothing is sent, nothing kept', gone == {'res': 'gone', 'sent': 0, 'newTales': 0, 'oldTale': False, 'q': 0}, gone)
            await pg.evaluate('() => window.__aoh.newWorld(777)')
            for _ in range(5): await pg.evaluate(NEXT_AGE, 900)
            await pg.evaluate('() => window.__aoh.narr.narrIdle()')
            RT = await pg.evaluate('() => { const N = window.__aoh.narr, r = window.__aoh.W.ages.filter(r => r.n1 != null && N.ageLines(r).length >= 5).pop(); return N.ageKey(r); }')
            gone = await pg.evaluate(GONE, [RT, 400])
            ok('a story that arrives after a new world began is dropped, not given to either world', gone == {'res': 'gone', 'sent': 1, 'newTales': 0, 'oldTale': False, 'q': 0}, gone)
            fake(mode='ok', delay=0)

            # 8. on demand from the Story view: an untold age, and the story so far of the current one
            await pg.evaluate('() => { const A = window.__aoh; A.narr.narrSet(false); A.newWorld(9001); }')
            await pg.evaluate(TO_AGE, [5, 900])
            await pg.evaluate('() => { const A = window.__aoh, N = A.narr; for (let i = 0; i < 20000 && N.ageLines(N.ageOpen()).length < 4; i++) A.step(0.1); }')
            await pg.evaluate('() => window.__aoh.narr.narrSet(true)')
            await pg.evaluate('() => window.scrollTo(0, 0)'); await pg.click('#storyBtn'); await pg.wait_for_timeout(150)
            k = await pg.evaluate('''() => { const A = window.__aoh, r = A.W.ages.find(r => r.n1 != null && A.narr.ageLines(r).length >= 3 && !r.tale); return r ? A.narr.ageKey(r) : null; }''')
            lab0 = await pg.text_content(f'#hStory [data-tell="{k}"]')
            await pg.click(f'#hStory [data-tell="{k}"]')
            await pg.evaluate('() => window.__aoh.narr.narrIdle()'); await pg.wait_for_timeout(300)
            t = await pg.evaluate(f'''() => {{ const a = document.querySelector('#hStory [data-age="{k}"]'); return {{ tt: !!a.querySelector('.tt'), btn: a.querySelector('[data-tell]') && a.querySelector('[data-tell]').textContent }}; }}''')
            ok(f'"{lab0}" tells an untold age and shows it in place', lab0 == 'Tell this age' and t['tt'] and t['btn'] == 'Tell it again', t)
            ko = await pg.evaluate('() => { const A = window.__aoh; return A.narr.ageKey(A.W.ages[A.W.ages.length - 1]); }')
            lab = await pg.text_content(f'#hStory [data-tell="{ko}"]')
            await pg.click(f'#hStory [data-tell="{ko}"]'); await pg.evaluate('() => window.__aoh.narr.narrIdle()')
            await pg.keyboard.press('Escape'); await pg.evaluate('() => { const A = window.__aoh, n = A.narr.histN(); for (let i = 0; i < 20000 && A.narr.histN() === n; i++) A.step(0.1); }')
            so = await pg.evaluate('''() => { const A = window.__aoh, r = A.W.ages[A.W.ages.length - 1]; A.openHistory('story'); const a = document.querySelector(`#hStory [data-age="${A.narr.ageKey(r)}"]`); return { open: r.n1 == null, tale: !!r.tale, part: r.tale && r.tale.n < A.narr.histN(), by: a.querySelector('.by') && a.querySelector('.by').textContent, btn: a.querySelector('[data-tell]').textContent }; }''')
            ok(f'"{lab}" tells the current age up to now, marked as the story so far', lab == 'Tell the story so far' and so['open'] and so['tale'] and so['part'] and so['by'].startswith('The story so far') and so['btn'] == 'Tell the story so far', (lab, so))
            await pg.keyboard.press('Escape')
            d = await pg.evaluate(READ); _, _, probs, _ = check_tales(d, 'on demand')
            sofar = [r for r in d['ages'] if r.get('n1') is None and r.get('tale')]
            probs += [(r['e'], ground(r['tale']['t'], r, d, world_names(d), r['tale']['n'])[0]) for r in sofar]
            ok('stories told on demand pass the same check', sofar and not [p for p in probs if p[1]], probs)

            # 9. turned off again: nothing more leaves the page, the stories stay
            await pg.evaluate('() => window.scrollTo(0, 0)'); await pg.click('#narrBtn')
            r0 = len(reqs); await pg.evaluate(RUN, [400, 50])
            st = await pg.evaluate('''() => ({ on: window.__aoh.narr.NARR.on, story: !document.querySelector('#storyBtn').hidden, tales: window.__aoh.W.ages.filter(r => r.tale).length })''')
            ok('turned off: ages keep ending, nothing is sent, the stories already told stay', not st['on'] and len(reqs) == r0 and st['story'] and st['tales'] >= 2, (st, len(reqs) - r0))

            ok('no page errors', not errs, errs[:3])
            await b.close()
    finally:
        stack.kill()
    print(f'{sum(RES)}/{len(RES)} PASS')

asyncio.run(main())
