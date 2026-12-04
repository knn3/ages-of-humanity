# NAR-01 shared helpers: the local narrator stack (real proxy + fake Workers AI binding) and an independent check that a
# story names only what its own age's lines name. The check is written here in Python on purpose, apart from the
# game's own narrCheck, and reads the age's lines straight from W.hist by line number.
import html, json, os, pathlib, re, subprocess, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROXY = int(os.environ.get('NARR_PORT', 8787)); API = PROXY + 1
URL = f'http://127.0.0.1:{PROXY}/narrate'
AGES = ['Prehistoric Age', 'Stone Age', 'Copper Age', 'Bronze Age', 'Iron Age', 'Classical Age', 'Medieval Age', 'Renaissance Age', 'Industrial Age', 'Modern Age', 'Information Age', 'Future Age', 'Planetary Age', 'Stellar Age', 'Galactic Age']
REAL = ['Rome', 'Roman', 'Greece', 'Greek', 'Egypt', 'China', 'Babylon', 'Europe', 'America', 'Jesus', 'Christ', 'Caesar', 'Napoleon', 'Trisolaris']

def start_stack():
    p = subprocess.Popen(['node', str(ROOT / 'tests' / 'narr_stack.mjs'), str(PROXY), str(API)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    line = p.stdout.readline()
    if 'narrator proxy' not in line: p.kill(); raise RuntimeError('stack did not start: ' + line)
    return p

def fake(**kw):
    req = urllib.request.Request(f'http://127.0.0.1:{API}/__mode', data=json.dumps(kw).encode(), method='POST', headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=5).read())

def fake_state():
    return json.loads(urllib.request.urlopen(f'http://127.0.0.1:{API}/__state', timeout=5).read())

def plain(h):
    h = re.sub(r'<span class="delta">([^<]*real history[^<]*)</span>', '', h)
    t = html.unescape(re.sub(r'<[^>]+>', '', h))
    return re.sub(r'\b([Tt]he) the\b', r'\1', re.sub(r'\s+', ' ', t)).strip()

def world_names(d):
    """d: {civs, colonies, bases, ships, fates, endings, hist} as read from the page. Every proper name this world uses."""
    s = set()
    def add(x):
        if not isinstance(x, str): return
        x = re.sub(r'^the\s+', '', x, flags=re.I).rstrip('.:!,;').strip()
        if 3 <= len(x) <= 40: s.add(x)
    for k in ('civs', 'colonies', 'bases', 'ships', 'fates', 'endings'):
        for x in d.get(k, []): add(x)
    for a in AGES: add(a)
    for _, _, h in d['hist']:
        for m in re.finditer(r'<b[^>]*>([^<]{3,60})</b>', h): add(html.unescape(m.group(1)))
    return s

def ground(text, rec, d, names, n1=None):
    """Problems with one story: names from outside its age's lines, years outside the age, a wrong length."""
    L = d['lost']; a = max(0, rec['n'] - L); b = max(0, (n1 if n1 is not None else rec['n1'] if rec.get('n1') is not None else L + len(d['hist'])) - L)
    lines = d['hist'][a:b]; low = '\n'.join(plain(h) for _, _, h in lines).lower()
    tv = (rec.get('tale') or {}).get('v')
    own = {AGES[rec['e']]} | ({rec['v']['name']} if rec.get('v') else set()) | ({tv['name']} if tv else set())
    bad = []
    for nm in names | set(REAL):
        if nm in own or nm.lower() in low: continue
        if re.search(r'(?<![\w])' + re.escape(nm) + r'(?![\w])', text): bad.append(nm)
    ys = [y for y, _, _ in lines]; y0 = min([rec['y']] + ys); y1 = max([rec.get('y1') if rec.get('y1') is not None else d['year']] + ys); tol = max(5, (y1 - y0) * .03)
    for m in re.finditer(r'\b(\d{1,3}(?:,\d{3})+|\d+)\s*(BCE|BC|CE|AD)\b', text):
        v = int(m.group(1).replace(',', '')); y = -v if m.group(2).startswith('B') else v
        if y < y0 - tol or y > y1 + tol: bad.append(m.group(0))
    w = len(text.split())
    if w < 40 or w > 450: bad.append(f'{w} words')
    if re.search(r'[<>]|\*\*|^#|\bcolor\b|\bcivilization\b', text, re.M): bad.append('markup or American spelling')
    return bad, len(lines)

READ = r'''() => { const W = window.__aoh.W, F = window.__aoh.FATES, E = window.__aoh.ENDINGS;
  return { hist: W.hist.map(e => [e.y, e.k, e.h]), lost: W.histLost || 0, year: Math.round(W.year), ages: W.ages, cycle: W.fates.cycle,
    civs: W.civs.map(c => c.name), colonies: (W.colonies || []).map(k => k.name), bases: (W.bases || []).map(b => b.name),
    ships: [...(W.ships || []), ...(W.lost || []), ...(W.stars || [])].flatMap(x => [x.name, x.world]).filter(Boolean),
    fates: Object.values(F).map(f => f.name), endings: Object.values(E).map(e => e.name) }; }'''
