() => { const A = window.__aoh, W = A.W, O = W.occ, R = O && O.res, h = W.fates.hist.find(e => e.id === 'threebody');
  if (!R) return JSON.stringify({ tb: h ? h.out : null, ended: W.fates.ended, res: false });
  const cs = W.civs.filter(c => c.alive && !c.machine), pick = re => W.hist.filter(e => re.test(e.h)).length;
  return JSON.stringify({ ended: W.fates.ended, w: R.r - R.l, moved: R.n, peoples: cs.length, outside: cs.filter(c => c.l < R.l - 1 || c.r > R.r + 1).length, tiers: cs.map(c => A.tierOf(c)).join(''), maxH: Math.max(0, ...cs.flatMap(c => (c._.items || []).map(b => b.h))),
    pop: cs.map(c => Math.round(c.pop / 1e3) + 'k').join(' '), towersIn: O.towers.filter(t => t.x >= R.l && t.x <= R.r).length, alIn: Math.max(0, ...O.al.slice(Math.ceil(R.l / 100), Math.floor(R.r / 100))), said: R.said, carried: pick(/outside the walls and carry them/), marched: pick(/marched from their cities/), eras: cs.map(c => c.era).join(','), ships: W.ships.length }); }
