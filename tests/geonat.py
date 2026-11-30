# GEO-01 real data: natural worlds with nothing forced. Reports the hottest the world got, how many peoples sprayed the sky (by
# reaction, event or future), the thickest veil and the most cooling, failed monsoons, the Dimming the Sun future's runs, the end, saves.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
RUN = r'''([seed, total]) => { const A = window.__aoh; A.newWorld(seed); let hot = -9, veil = 0, first = null, snow = 0;
  for (let i = 0; i < total * 10; i++) { A.step(0.1); if (i % 10 === 0) { const t = A.temp() + A.geoCool(); if (t > hot) hot = t; const v = A.geoVeil(); if (v > veil) veil = v; const sn = A.geoSnow(); if (sn > snow) snow = sn; if (first == null && A.W.geo) first = Math.round(A.W.year); } }
  const W = A.W, F = W.fates, H = W.hist || [], back = A.sanitizeWorld(JSON.parse(JSON.stringify(A.serialize())));
  return JSON.stringify({ top: Math.max(...W.civs.map(c => c.era)), hot: +hot.toFixed(1), first, spray: H.filter(e => /spray the upper sky/.test(e.h)).length, veil: +veil.toFixed(2), cool: +(veil * A.GEO.GEO_COOL).toFixed(1),
    milky: H.filter(e => /milky white/.test(e.h)).length, mon: H.filter(e => /The monsoon fails over/.test(e.h)).length, stop: H.filter(e => /The world is cool again/.test(e.h)).length,
    // GEO-02: the furthest the ice spread, peoples that fought it, reversals and snowballs, stubborn sprayers still flying in a cool world
    snow: +snow.toFixed(2), fought: H.filter(e => /fight the ice: they scatter soot/.test(e.h)).length, rev: H.filter(e => /overshoot has been reversed/.test(e.h)).length, keep: H.filter(e => /keep flying/.test(e.h)).length,
    fate: F.hist.filter(e => e.id === 'geo').map(e => e.y0 + (e.y1 ? '-' + e.y1 + ':' + e.out : '…')), ended: F.ended, saved: JSON.stringify(back.geo ?? null) === JSON.stringify(A.serialize().geo ?? null) }); }'''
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
