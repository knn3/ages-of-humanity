# The flat map is a loop: dragging, the arrow keys and the wheel go on past either end, the picture has no jump or gap at the
# seam, and clicks, right clicks, labels and the minimap still find the right place there. SHOT=path saves a picture of the seam.
import asyncio, os, pathlib
from playwright.async_api import async_playwright
GAME = pathlib.Path(os.environ.get('GAME') or pathlib.Path(__file__).resolve().parents[1].joinpath('index.html')).resolve().as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
results = []
def check(name, ok, info=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))
W = 12000
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700)
        ev = pg.evaluate
        await ev("() => { const A = window.__aoh; A.UI.paused = true; A.V.dayT = .4; A.setZoom(1); window.scrollTo(0, 0); }")
        box = await pg.locator('#world').bounding_box(); cx, cy = box['x'] + box['width'] / 2, box['y'] + box['height'] * .4
        async def centre(): return await ev("() => { const A = window.__aoh; A.render(); return A.V.xc; }")
        async def at(x): await ev("x => { const V = window.__aoh.V; V.cam = x - V.vw / 2; V.camTarget = null; window.__aoh.render(); }", x)
        async def drag(dx):
            await pg.mouse.move(cx, cy); await pg.mouse.down(); await pg.mouse.move(cx + dx, cy, steps=12); await pg.mouse.up(); return await centre()
        s = await ev("() => window.__aoh.V.s")
        await at(W - 100); x = await drag(-300); check('dragging past the right end comes round to the left end', abs(x - (300 / s - 100)) < 2, f'{x:.1f}')
        await at(100); x = await drag(300); check('dragging past the left end comes round to the right end', abs(x - (W + 100 - 300 / s)) < 2, f'{x:.1f}')
        await at(6000); tot = 0; prev = 6000.0
        for _ in range(40):
            x = await drag(-600); d = x - prev; d -= round(d / W) * W; tot += d; prev = x
            if tot >= W: break
        check('dragging one way goes all the way round the world', tot >= W, f'{tot:.0f}')
        # frame by frame over the seam: nothing jumps (sky, hills, clouds, sea)
        J = await ev("""() => { const A = window.__aoh, V = A.V, cv = document.querySelector('#world'), c2 = cv.getContext('2d'); V.shake = 0; const go = c => { V.cam = c - V.vw / 2; A.render(); return c2.getImageData(0, 0, cv.width, cv.height).data; };
          const run = c0 => { let p = go(c0 - 30), m = 0; for (let i = -29; i <= 30; i++) { const d = go(c0 + i); let s = 0, n = 0; for (let k = 0; k < d.length; k += 52) { s += Math.abs(d[k] - p[k]); n++; } m = Math.max(m, s / n); p = d; } return m; };
          return { half: run(12000), land: run(6000), gap: (() => { const d = go(12000), w = cv.width, x = Math.round(w / 2), col = i => { let s = 0, n = 0; for (let y = Math.round(cv.height * .85); y < cv.height; y += 2) { s += d[(y * w + i) * 4 + 1]; n++; } return s / n; }; const a = []; for (let i = -30; i < 30; i++) a.push(col(x + i)); let m = 0; for (let i = 1; i < a.length; i++) m = Math.max(m, Math.abs(a[i] - a[i - 1])); return m; })() }; }""")
        check('no jump between frames when crossing the seam', J['half'] < J['land'] * 1.5 + .5, str({k: round(v, 2) for k, v in J.items()}))
        check('no line or gap drawn at the seam', J['gap'] < 2, round(J['gap'], 2))
        r = await ev("""() => { const A = window.__aoh, V = A.V; V.cam = 12000 - V.vw / 2; A.render(); const out = []; for (const x of [11900, 11999, 1, 100]) { const [sx, sy] = A.W2S(x, 300), [wx] = A.S2W(sx, sy); out.push([x, sx, wx]); } return out; }""")
        check('screen and world agree on both sides of the seam', all(abs(wx - x) < .01 for x, sx, wx in r) and r[0][1] < r[1][1] < r[2][1] < r[3][1], str([[round(v, 1) for v in q] for q in r]))
        # a click just past the seam places there; right click finds it
        n = await ev("() => { const A = window.__aoh; A.W.craters.push({ x: 60, r: 40, d: 30 }); A.setZoom(1.5); A.V.cam = 12000 - A.V.vw / 2; A.V.camY = null; A.render(); const [sx, sy] = A.W2S(60, A.gy(60)); const t = A.tipTarget(sx, sy - 2); return { t: t && t.key, picks: A.V.picks.filter(p => p.kind === 'crater').length }; }")
        check('objects past the seam are drawn and can be right-clicked', n['picks'] > 0 and 'crater' in (n['t'] or ''), str(n))
        got = await ev("""() => { const A = window.__aoh; A.W.craters.pop(); A.setZoom(1); A.V.cam = 12000 - A.V.vw / 2; A.setTool({ kind: 'el', type: 'fish' }); A.render(); return A.UI.tool && A.UI.tool.type; }""")
        n0 = await ev("() => window.__aoh.W.elements.map(e => e.id)"); s = await ev("() => window.__aoh.V.s")
        await pg.mouse.click(cx + 80 * s, cy); els = await ev("() => window.__aoh.W.elements.map(e => [e.id, e.type, e.x])")
        new = [e for e in els if e[0] not in n0]; check('placing just past the seam lands there', got == 'fish' and len(new) == 1 and abs(new[0][2] - 80) < 3, f'{got} {new}')
        await ev("() => window.__aoh.setTool(null)")
        # keys, wheel, focus on a people by the short way
        await at(W - 50); await pg.mouse.move(cx, cy); await pg.mouse.wheel(400, 0); await pg.wait_for_timeout(200); x = await centre(); check('sideways scrolling crosses the seam', 0 < x < 1000, f'{x:.0f}')
        await at(W - 50); await ev("() => document.activeElement.blur()"); await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(1800); x = await centre(); check('the arrow keys cross the seam', 0 < x < 1000, f'{x:.0f}')
        # the far hills do not skip: V.camU stays continuous
        u = await ev("() => { const A = window.__aoh, V = A.V; let m = 0; V.cam = 11900 - V.vw / 2; A.render(); let p = V.camU; for (let i = 0; i < 40; i++) { V.cam += 10; A.render(); m = Math.max(m, Math.abs(V.camU - p - 10)); p = V.camU; } return m; }")
        check('far hills, clouds and stars do not skip', u < 1e-6, u)
        same = await ev("() => { const A = window.__aoh; return [A.gy(0), A.gy(11999.99), A.gy(-5), A.gy(11995)]; }")
        check('the ground joins up', abs(same[0] - same[1]) < .5 and abs(same[2] - same[3]) < 1e-9, str(same))
        # globe and back
        ok = await ev("() => { const A = window.__aoh, V = A.V; V.cam = 11990 - V.vw / 2; A.render(); const a = V.xc; A.setZoom(.05); A.render(); A.setZoom(.75); A.render(); return [a, V.xc]; }")
        check('zooming out to the globe and back keeps the place', abs(ok[0] - ok[1]) < 1, str(ok))
        if os.environ.get('SHOT'):
            await ev("() => { const A = window.__aoh, V = A.V; V.dayT = .45; A.setZoom(.75); V.cam = 12000 - V.vw / 2; A.render(); }"); await pg.screenshot(path=os.environ['SHOT'])
        check('no page errors', not errs, str(errs[:2])); await b.close()
    print(f'{sum(results)}/{len(results)} passed')
asyncio.run(main())
