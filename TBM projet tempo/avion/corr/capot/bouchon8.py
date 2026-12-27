import sys
A_ = sys.argv[sys.argv.index("--") + 1:]; src = open(A_[3], encoding="utf-8").read().split("# lieu de repos")[0]; exec(src)
tr_ = [tuple(int(i) for i in t) for t in tr]; cen = fin.mean(0)
def libre(c, P=fin): return not BVHTree.FromPolygons((P + c).tolist(), tr_).overlap(T)
def surcaisson(x, a):
    e = T.ray_cast(Vector((x + .55, 4.0, a - .55)), Vector((0, -1, 0)), 4.0)
    if e[0] is None or N[e[2]] != "CAISSON_ISOLE": return None
    y = e[0][1] + .95
    if not libre(np.array([x, y, a])): return None
    lo, hi = y - .5, y
    if libre(np.array([x, lo, a])): return None
    for _ in range(8):
        m = (lo + hi) / 2
        if libre(np.array([x, m, a])): hi = m
        else: lo = m
    return hi + .003
res = []
for a0 in np.arange(-70, -60, .25):
    for x0 in (23.0, 22.6, 22.2, 21.8):
        t = 0.0; ok = surcaisson(x0, a0)
        if ok is None: continue
        while t < 4 and (y := surcaisson(x0 - .707 * (t + .05), a0 + .707 * (t + .05))) is not None: t += .05; ok = y
        c = np.array([x0 - .707 * t, ok, a0 + .707 * t]); q = [(T.find_nearest(Vector(p), .07), r - cen) for p, r in zip(fin + c, fin)]; q = [(str(N[e[2]]), r, e[3]) for e, r in q if e[0] is not None]; w = [(r, e, n_) for n_, r, e in q if n_ not in ("CAISSON_ISOLE",) and r @ [-.707, 0, .707] > .30]; s = [r for n_, r, e in q if n_ == "CAISSON_ISOLE"]
        if w and s: res.append((min(e for _, e, _ in w), len(w), *c.round(3), sorted({n_ for *_, n_ in w}), np.mean([r for r, *_ in w], 0).round(2), np.mean(s, 0).round(2)))
        break
res.sort(key=lambda r: r[0]); [print("  ecart %.3f n %d  x %.2f y %.3f a %.2f %s bord releve %s bord bas %s" % r) for r in res[:20]]
