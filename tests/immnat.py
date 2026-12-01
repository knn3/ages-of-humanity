# IMM-01 real data: natural worlds with nothing forced. Reports the Ageless future's runs, the most of humanity that stopped ageing,
# peoples treated and refusing, riots against the ageless, the mean stability of peoples under an ageless elite, mostly ageless,
# and untreated while it ran, humanity's population when it began and at its height, the ending and save round-trips.
# IMM-02: peoples gone stagnant, revolts of the young (reformed or crushed), the verdict (out) and the future's outcome.
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright
GAME = pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
_CH = os.environ.get('CHROME')
LAUNCH = {'args': ['--no-sandbox'], **({'executable_path': _CH} if _CH else {})}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
RUN = r'''([seed, total]) => { const A = window.__aoh; A.newWorld(seed); let top = 0, p0 = null, pTop = null, treated = new Set(), st = { elite: [0, 0], ageless: [0, 0], none: [0, 0] }, gr = { elite: [0, 0], ageless: [0, 0], none: [0, 0] }, last = {};
  for (let i = 0; i < total * 10; i++) { A.step(0.1); const W = A.W; if (i % 10) continue; const on = A.immOnF(), cs = W.civs.filter(c => c.alive && !c.machine), P = cs.reduce((a, c) => a + c.pop, 0);
    if (on && p0 == null) p0 = P; if (!on) { last = {}; continue; } const sh = A.immShare(); if (sh > top) { top = sh; pTop = P; }
    for (const c of cs) { const k = A.immOf(c); if (k > 0) treated.add(c.id); if (c.era < 11) continue; const g = k >= .8 ? 'ageless' : k >= .12 && k <= .55 ? 'elite' : k === 0 ? 'none' : null; if (!g) continue;
      st[g][0] += c.stability; st[g][1]++; if (last[c.id] && !W.wars.length) { gr[g][0] += c.pop / last[c.id] - 1; gr[g][1]++; } last[c.id] = c.pop; } }
  const W = A.W, F = W.fates, H = W.hist || [], cnt = re => H.filter(e => re.test(e.h)).length, back = A.sanitizeWorld(JSON.parse(JSON.stringify(A.serialize()))), m = a => a[1] ? +(a[0] / a[1]).toFixed(a === gr.elite || a === gr.ageless || a === gr.none ? 4 : 1) : null;
  return JSON.stringify({ fate: F.hist.filter(e => e.id === 'immortal').map(e => e.y0 + (e.y1 ? '-' + e.y1 + ':' + e.out : '…')), top: +top.toFixed(2), treated: treated.size, refuse: cnt(/theft from heaven/), rich: cnt(/The rich of .* stop ageing/), half: cnt(/no longer age\. Cradles/), all: cnt(/Ageing is all but gone/), riots: cnt(/riot outside the clinics/), back: cnt(/grow old again/),
    stab: { elite: m(st.elite), ageless: m(st.ageless), none: m(st.none) }, grow: { elite: m(gr.elite), ageless: m(gr.ageless), none: m(gr.none) }, pop: p0 ? [+(p0 / 1e9).toFixed(2), +(pTop / 1e9).toFixed(2)] : null, ended: F.ended, stag: cnt(/The young of .* have nowhere to go/), revolts: cnt(/The young revolt\./), reformed: cnt(/ reform\. The ageless keep their lives/), crushed: cnt(/crush the revolt/), out: W.imm ? W.imm.out : null,
    saved: JSON.stringify(back.imm ?? null) === JSON.stringify(A.serialize().imm ?? null) }); }'''
async def worker(b, jobs, out):
    pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    await pg.goto(GAME); await pg.wait_for_timeout(600); await pg.keyboard.press('Space')
    for seed in jobs: out.append(f'seed {seed}: ' + await pg.evaluate(RUN, [seed, float(os.environ.get('TOTAL', 3000))]))
    if errs: out.append('ERRORS ' + ' | '.join(errs[:3]))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**LAUNCH); jobs = [9300 + 67 * i for i in range(N)]; out = []
        await asyncio.gather(*[worker(b, jobs[k::6], out) for k in range(6)]); await b.close()
    print('\n'.join(sorted(out)))
asyncio.run(main())
