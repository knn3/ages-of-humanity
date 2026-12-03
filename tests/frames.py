# FND-08 frame time: busy late-game natural worlds (run headless to the Galactic Age with colonies and ships), then each view of the
# zoom chain is drawn live by the game's own loop at speed 1 and speed 8 for a few seconds. Reports, per view: frames per second and
# the worst frame (from requestAnimationFrame), plus the cost of one render() and of the sim steps a frame needs at that speed.
# "Smooth" here: median frame within a 60 Hz budget (~17 ms) and render() well under it on this machine.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
# the GPU, as a player's browser has it: plain headless Chromium draws canvas with SwiftShader (software), far slower than real
LAUNCH = {'args': ['--no-sandbox', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-gpu-rasterization'] + (['--use-angle=metal'] if sys.platform == 'darwin' else []) + (['--disable-gpu'] if os.environ.get('SOFT') else []), **({'executable_path': _CH} if _CH else {})}
SEEDS = [int(s) for s in (sys.argv[1:] or ['41000', '41377', '41754'])]
VIEWS = [('land close', 1.4), ('land', .6), ('bending', .2), ('bent', .12), ('nearly round', .08), ('globe', .05), ('solar system', .0016), ('outer system', .00011), ('galaxy', .00003)]
BUILD = r'''([seed, total]) => { const A = window.__aoh; A.newWorld(seed); A.UI.random = false; let t = 0;
  for (let i = 0; i < total * 10; i++) { A.step(0.1); const W = A.W; if (Math.max(...W.civs.map(c => c.era)) >= 14 && W.simTime > total * .6) break; }
  const W = A.W; return JSON.stringify({ year: Math.round(W.year), era: Math.max(...W.civs.map(c => c.era)), alive: W.civs.filter(c => c.alive).length, ships: (W.ships || []).length, cols: (W.colonies || []).length, el: W.elements.length, ended: W.fates.ended }); }'''
MEASURE = r'''async ([z, speed, secs]) => { const A = window.__aoh, V = A.V; V.focus = null; A.setZoom(z); A.UI.speed = speed; A.UI.paused = false;
  const m = document.getElementById('modal'); if (m) m.classList.remove('open');
  await new Promise(r => setTimeout(r, 400)); const ts = []; await new Promise(res => { const t0 = performance.now(); const f = now => { ts.push(now); if (now - t0 < secs * 1000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
  A.UI.paused = true; const d = ts.slice(1).map((t, i) => t - ts[i]).sort((a, b) => a - b), q = p => d[Math.min(d.length - 1, Math.floor(p * d.length))];
  const r = []; for (let i = 0; i < 30; i++) { const s = performance.now(); A.render(); r.push(performance.now() - s); } r.sort((a, b) => a - b);
  // sim cost of one frame at this speed: speed × 16.7 ms of sim time, in steps of at most 0.1 s
  const st = []; for (let i = 0; i < 20; i++) { const s = performance.now(); let sdt = .0167 * speed; while (sdt > 1e-6) { const h = Math.min(.1, sdt); A.step(h); sdt -= h; } st.push(performance.now() - s); } st.sort((a, b) => a - b);
  return JSON.stringify({ fps: Math.round(1000 * d.length / (ts[ts.length - 1] - ts[0])), med: +q(.5).toFixed(1), p95: +q(.95).toFixed(1), worst: +d[d.length - 1].toFixed(1), render: +r[15].toFixed(1), renderMax: +r[29].toFixed(1), step: +st[10].toFixed(1) }); }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); errs = []; rows = []
        pg = await b.new_page(viewport={'width': 1400, 'height': 900}); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
        await pg.goto(GAME); await pg.wait_for_timeout(700); await pg.keyboard.press('Space')
        print('renderer:', await pg.evaluate("() => { const g = document.createElement('canvas').getContext('webgl'); const e = g && g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'unknown'; }"))
        for seed in SEEDS:
            await pg.evaluate("() => { window.__aoh.UI.paused = true; }")
            info = json.loads(await pg.evaluate(BUILD, [seed, float(os.environ.get('TOTAL', 3000))]))
            print(f'seed {seed}: {info}')
            for name, z in VIEWS:
                for sp in (1, 8):
                    r = json.loads(await pg.evaluate(MEASURE, [z, sp, float(os.environ.get('SECS', 3))])); rows.append((name, sp, r))
                    print(f'  {name:13} x{sp}  {r["fps"]:3} fps  frame med {r["med"]:5} p95 {r["p95"]:5} worst {r["worst"]:6} ms   render {r["render"]:5} (max {r["renderMax"]:5})  sim/frame {r["step"]:5} ms')
        await b.close()
    bad = [(n, s, r) for n, s, r in rows if r['med'] > 20 or r['render'] + r['step'] > 16]
    print('views over the 60 Hz budget:', ', '.join(f'{n} x{s} (med {r["med"]} ms, render+sim {r["render"] + r["step"]:.1f} ms)' for n, s, r in bad) if bad else 'none')
    print('errors:', errs[:3] if errs else 'none')
asyncio.run(main())
