import sys, time
A_ = sys.argv[sys.argv.index("--") + 1:]; src = open(A_[3], encoding="utf-8").read().split("# lieu de repos")[0]; exec(src)
tr_ = [tuple(int(i) for i in t) for t in tr]; cen = fin.mean(0); l_ = AR.lisse
kc = np.isin(N, ("CAISSON_ISOLE", "CAISSON_FERRURES")); TC = BVHTree.FromPolygons(V.tolist(), F[kc].tolist()); TA = BVHTree.FromPolygons(V.tolist(), F[~kc].tolist()); NA = N[~kc]
def libre(c): return not BVHTree.FromPolygons((fin + c).tolist(), tr_).overlap(T)
def surcaisson(x, a):
    e = TC.ray_cast(Vector((x + .55, 4.0, a - .55)), Vector((0, -1, 0)), 4.0)
    if e[0] is None: return None
    y = e[0][1] + 1.2; lo, hi = y - .8, y; L = lambda y: not BVHTree.FromPolygons((fin + np.array([x, y, a])).tolist(), tr_).overlap(TC)
    if L(lo) or not L(hi): return None
    for _ in range(9):
        m = (lo + hi) / 2
        if L(m): hi = m
        else: lo = m
    return hi + .004
def ecart(c):
    m = (9, "", None)
    for p, r in zip(fin + c, fin):
        e = TA.find_nearest(Vector(p), 1.0)
        if e[0] is not None and e[3] < m[0]: m = (e[3], str(NA[e[2]]), (r - cen).round(2))
    return m
# lieux de repos : pres du tube ou du collier, sans contact plus serre que .012
rng = np.random.default_rng(5); L = []
for x0, a0 in ((21.6, -62.6), (21.0, -62.9), (20.4, -60.5), (21.4, -61.6), (21.9, -62.2), (21.2, -61.0)):
    b = None; ec = .3
    for k in range(200):
        x, a = (x0, a0) if b is None else (b[1][0], b[1][2]); x += rng.normal(0, ec); a += rng.normal(0, ec); ec = max(.01, ec * .98); y = surcaisson(x, a)
        if y is None or not libre(np.array([x, y, a])): continue
        c = np.array([x, y, a]); e = ecart(c); n_ = abs(e[0] - .015)
        if b is None or n_ < b[0]: b = (n_, c, e)
    if b and b[0] < .02: L.append(b); print("repos", b[1].round(3), "ecart %.3f %s en %s" % b[2], flush=True)
V1, V2 = np.array((.388, .739, -.388)), np.array((-1.23, .46, -.85))
def chemin(p, cf):
    v3, v4, w3, w4, w5 = p; return [(V1, (28, 40)), (V2, (34, 50)), (v3, w3), (v4, w4), (cf - t0 - V1 - V2 - v3 - v4, w5)]
def pos(C, i): return t0 + sum(v * l_(*w, i) for v, w in C)
def note(C, cf, seuil=0):
    if max(pos(C, i)[0] for i in range(46, 100, 3)) > 26.8: return -5, None
    m = 9; ou = None
    for i in np.arange(46, 100, 1.5):
        c = pos(C, i); d_ = np.linalg.norm(c - cf)
        if d_ < 3.0: break
        e = proche(S + c, min(m, 2.0))
        if e[0] < m: m, ou = e[0], (round(float(i), 1), e[1], c.round(1).tolist())
        if m < seuil: return m, ou
    for i in np.arange(i, 99.9, .75):
        c = pos(C, i); d_ = np.linalg.norm(c - cf)
        if not libre(c): return -d_, ("croise", round(float(i), 1), c.round(1).tolist())
    return m, ou
tout = (-99,); h0 = time.time()
for _, cf, e in L:
    p0 = (np.array((.66, 7.71, -.03)), np.array((22.5, -10.5, 1.0)), (42, 56), (50, 82), (68, 99)); best = (*note(chemin(p0, cf), cf), p0); h = time.time(); ec = 1.0; k = 0
    while time.time() - h < 22:
        k += 1; p = best[2]; ec = max(.12, .996 * ec); q = (p[0] + rng.normal(0, .4 * ec, 3), p[1] + rng.normal(0, 2.0 * ec, 3), (42, int(np.clip(p[2][1] + rng.integers(-2, 3), 55, 66))), tuple(int(v) for v in np.clip(np.array(p[3]) + rng.integers(-2, 3, 2), 48, 90)), (int(np.clip(p[4][0] + rng.integers(-2, 3), 62, 80)), 99))
        if q[3][1] - q[3][0] < 20: continue
        r = note(chemin(q, cf), cf, best[0])
        if r[0] > best[0]: best = (*r, q)
    print("repos", cf.round(2), k, "essais, jeu", best[:2], flush=True)
    if best[0] > tout[0]: tout = (*best, cf)
C = [(np.round(v, 3), w) for v, w in chemin(tout[2], tout[3])]; print("CHEMIN_BOUCHON =", [(tuple(v.tolist()), w) for v, w in C]); ko = [(float(i), proche(fin + pos(C, i))) for i in np.arange(50, 100.1, .5) if not libre(pos(C, i))]; print("croisements", ko[:5], "ecart final", ecart(pos(C, 100)), pos(C, 100).round(3))
