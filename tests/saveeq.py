# Full save round-trip on natural worlds: serialize, load the copy back (loadWorld, which sanitises), serialize again and list every
# path that differs (absent vs null counted equal), at several points of each run.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
RUN = r'''([seed, total]) => { const A = window.__aoh; A.newWorld(seed); A.UI.random = false; const out = {};
  const diff = (a, b, p, acc) => { if (acc.length > 40) return; if (a == null && b == null) return; if (typeof a === 'number' && typeof b === 'number') { if (Math.abs(a - b) > 1e-3 * Math.max(1, Math.abs(a))) acc.push(p + ' ' + a + '→' + b); return; }
    if (typeof a !== 'object' || typeof b !== 'object' || a === null || b === null) { if (JSON.stringify(a) !== JSON.stringify(b)) acc.push(p + ' ' + JSON.stringify(a)?.slice(0, 40) + '→' + JSON.stringify(b)?.slice(0, 40)); return; }
    for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) diff(a[k], b[k], p + '.' + k, acc); };
  for (let i = 1; i <= total * 10; i++) { A.step(0.1); if (i % 5000) continue;
    const d = A.serialize(), keep = JSON.stringify(d); A.loadWorld(JSON.parse(keep)); const d2 = A.serialize(), acc = []; diff(JSON.parse(keep), d2, '', acc);
    for (const p of acc) { const k = p.split(' ')[0].replace(/\.\d+/g, '.#'); out[k] = out[k] || p; } }
  return JSON.stringify(out); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs: out.append(f'seed {seed}: ' + await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 3000))]))
    for e in errs: out.append('ERROR ' + e)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); jobs = [21000 + 113 * i for i in range(N)]; out = []
        await asyncio.gather(*[worker(b, jobs[k::6], out) for k in range(min(6, N))]); await b.close()
    print('\n'.join(sorted(out)))
asyncio.run(main())
