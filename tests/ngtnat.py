# NGT-01 real data: natural worlds with nothing forced. Reports the Long Night's runs (year, outcome), the Forecast (scholar,
# people, its age, the top age then), belief and denial, warnings told, how the world ended, and whether the Forecast survives a save.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
RUN = r'''([seed, total]) => { const A = window.__aoh; A.newWorld(seed); let at = null; for (let i = 0; i < total * 10; i++) { A.step(0.1); if (at == null && A.W.ngt) at = { top: Math.max(...A.W.civs.filter(c => c.alive).map(c => c.era)), y: Math.round(A.W.year) }; }
  const W = A.W, N = W.ngt, F = W.fates, H = W.hist || [], back = A.sanitizeWorld(JSON.parse(JSON.stringify(A.serialize())));
  return JSON.stringify({ top: Math.max(...W.civs.map(c => c.era)), night: F.hist.filter(e => e.id === 'longnight').map(e => e.y0 + (e.y1 ? '-' + e.y1 + ':' + e.out : '…')), at,
    forecast: H.filter(e => /^<b>The Forecast\.<\/b>/.test(e.h)).length, by: N ? N.sch + ' of the ' + N.byName : null, bel: N ? Object.values(N.bel).reduce((o, v) => (o[v > 0 ? 'yes' : 'no']++, o), { yes: 0, no: 0 }) : null,
    warn: [/Half the time the Forecast/, /The Forecast's last years/, /The lights are going out/].map(re => H.filter(e => re.test(e.h)).length).join(''), wrong: H.filter(e => /proves wrong, or was heeded/.test(e.h)).length, ended: F.ended,
    // NGT-02: archives built and standing, how the night fell (built, survived, years), the year jump, peoples relearning from archives
    built: H.filter(e => /archive built to outlast|seal an archive under|build an archive\. Just in case/.test(e.h)).length, stand: W.elements.filter(e => e.type === 'archive').length,
    dark: H.filter(e => /built against the night|No one built an archive against the night/.test(e.h)).map(e => (e.h.match(/last about ([\d,]+ years)/) || [])[1]), yOff: W.yOff || 0, relearn: H.filter(e => /relearn what the world forgot/.test(e.h)).length,
    saved: JSON.stringify(back.ngt ?? null) === JSON.stringify(A.serialize().ngt ?? null) }); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs: out.append(f'seed {seed}: ' + await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 3000))]))
    if errs: out.append('ERRORS ' + ' | '.join(errs[:3]))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); jobs = [8000 + 61 * i for i in range(N)]; out = []
        await asyncio.gather(*[worker(b, jobs[k::6], out) for k in range(6)]); await b.close()
    print('\n'.join(sorted(out)))
asyncio.run(main())
