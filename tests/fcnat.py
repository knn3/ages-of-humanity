# FC-01 real data: natural worlds with nothing forced. Reports when a people first reached Type I, the longest peace seen after that,
# when contact first became possible (fcCan), the Invitation's runs and outcomes (and whether any began while it was not possible),
# the answers, the ending and save round-trips. FC-02: probations, gifts, wary peoples won over, quarantine or membership.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
RUN = r'''([seed, total]) => { const A = window.__aoh; A.newWorld(seed); let t1 = null, peace = 0, can = null, bad = 0, was = false, ans = null;
  for (let i = 0; i < total * 10; i++) { A.step(0.1); const W = A.W; if (i % 10 === 0) { if (t1 == null && A.fcTop() >= 1) t1 = Math.round(W.year); if (t1 != null) peace = Math.max(peace, A.fcPeace()); if (can == null && A.fcCan()) can = Math.round(W.year); }
    const on = W.fates.active.some(a => a.id === 'contact'); if (on && !was && !A.fcCan() && W.fates.active.find(a => a.id === 'contact').t0 === W.simTime) bad++; was = on; if (W.fc) ans = A.fcVotes(); }
  const W = A.W, F = W.fates, H = W.hist || [], back = A.sanitizeWorld(JSON.parse(JSON.stringify(A.serialize())));
  return JSON.stringify({ top: Math.max(...W.civs.map(c => c.era)), t1, peace: Math.round(peace), can, bad, greet: H.filter(e => /The greeting\./.test(e.h)).length, ans, out: W.fc ? W.fc.out || (W.fc.ph === 'pro' ? 'probation' : 'open') : null, pro: H.filter(e => /<b>Probation\.<\/b>/.test(e.h)).length, gifts: W.fc ? W.fc.gifts | 0 : 0, kinds: W.fc && W.fc.gl ? W.fc.gl.length : 0, turned: H.filter(e => /change their minds\. They welcome/.test(e.h)).length, by: W.fc ? W.fc.name : null,
    fate: F.hist.filter(e => e.id === 'contact').map(e => e.y0 + (e.y1 ? '-' + e.y1 + ':' + e.out : '…')), ended: F.ended, saved: JSON.stringify(back.fc ?? null) === JSON.stringify(A.serialize().fc ?? null) }); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs: out.append(f'seed {seed}: ' + await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 3000))]))
    if errs: out.append('ERRORS ' + ' | '.join(errs[:3]))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); jobs = [9100 + 67 * i for i in range(N)]; out = []
        await asyncio.gather(*[worker(b, jobs[k::6], out) for k in range(6)]); await b.close()
    print('\n'.join(sorted(out)))
asyncio.run(main())
