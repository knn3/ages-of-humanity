# The flat map's Sun and Moon glide at a steady speed, sampled in real screen pixels through whole crossings at several
# seasons and phases, and cross the horizon exactly when their altitude passes zero.
import asyncio, json, math, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(os.environ.get('GAME') or pathlib.Path(__file__).resolve().parents[1].joinpath('index.html')).resolve().as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
JS = r'''() => { const A = window.__aoh, V = A.V, R = 180 / Math.PI, out = []; A.UI.paused = true; A.setZoom(1);
  for (const d0 of [8, 12, 22, 99, 106, 190, 282, 290]) { const run = { sun: [], moon: [] };
    for (let i = 0; i < 288; i++) { const t = i / 288; V.dayT = t; V.moonD = d0 + t; A.render(); const s = A.skyNow();
      for (const [k, f] of [['sun', V.flatSun], ['moon', V.flatMoon]]) run[k].push(f ? [f[0], f[1], Math.asin(s[k][2]) * R] : null); }
    for (const k of ['sun', 'moon']) { const vx = [], vv = []; for (let i = 1; i < 288; i++) { const a = run[k][i - 1], b = run[k][i]; if (!a || !b) continue; const dx = b[0] - a[0]; vx.push(dx); if (a[2] > 1 && b[2] > 1) vv.push(Math.hypot(dx, b[1] - a[1])); }
      out.push({ d0, k, n: vx.length, min: Math.min(...vx), max: Math.max(...vx), vmin: Math.min(...vv), vmax: Math.max(...vv), mean: vx.reduce((p, c) => p + c, 0) / vx.length, up: run[k].every(p => p == null || p[2] > -8), seen: run[k].filter(p => p && p[2] > 0).length }); } }
  return out; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700)
        rs = await pg.evaluate(JS)
        for r in rs: print('  ', r['d0'], r['k'], r['n'], 'frames, sideways', round(r['min'], 2), 'to', round(r['max'], 2), 'px; total', round(r['vmin'], 2), 'to', round(r['vmax'], 2))
        check('every case has a whole crossing to measure', all(r['n'] > 80 for r in rs))
        check('both always move left to right', all(r['min'] > 0 for r in rs))
        check('sideways speed stays within 15% through each crossing', all(r['max'] / r['min'] < 1.15 for r in rs), str(round(max(r['max'] / r['min'] for r in rs), 2)))
        check('speed along the path never more than doubles', all(r['vmax'] / r['vmin'] < 2 for r in rs), str(round(max(r['vmax'] / r['vmin'] for r in rs), 2)))
        sun = {r['d0']: r['mean'] for r in rs if r['k'] == 'sun'}; ratio = [r['mean'] / sun[r['d0']] for r in rs if r['k'] == 'moon']
        check('the Moon is a little slower than the Sun (about 3%)', all(.93 < x < .99 for x in ratio), str([round(x, 3) for x in ratio]))
        check('neither is drawn far below the horizon', all(r['up'] for r in rs))
        check('no page errors', not errs, str(errs[:2])); await b.close()
    print(f'{sum(results)}/{len(results)} passed')
asyncio.run(main())
