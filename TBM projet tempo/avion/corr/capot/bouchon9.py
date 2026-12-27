import sys
A_ = sys.argv[sys.argv.index("--") + 1:]; src = open(A_[3], encoding="utf-8").read().split("# lieu de repos")[0]; exec(src)
tr_ = [tuple(int(i) for i in t) for t in tr]; cen = fin.mean(0)
def libre(c, P=fin): return not BVHTree.FromPolygons((P + c).tolist(), tr_).overlap(T)
kc = np.isin(N, ("CAISSON_ISOLE", "CAISSON_FERRURES")); TC = BVHTree.FromPolygons(V.tolist(), F[kc].tolist()); arb = {}
def surcaisson(x, a):
    e = TC.ray_cast(Vector((x + .55, 4.0, a - .55)), Vector((0, -1, 0)), 4.0)
    if e[0] is None: return None
    y = e[0][1] + 1.2; lo, hi = y - .8, y; L = lambda y: not BVHTree.FromPolygons((fin + np.array([x, y, a])).tolist(), tr_).overlap(TC)
    if L(lo) or not L(hi): return None
    for _ in range(9):
        m = (lo + hi) / 2
        if L(m): hi = m
        else: lo = m
    y = hi + .002; return y if libre(np.array([x, y, a])) else None
rng = np.random.default_rng(1)
def eval_(x, a):
    y = surcaisson(x, a)
    if y is None: return None
    c = np.array([x, y, a]); m = (9, "", None)
    for p, r in zip(fin + c, fin):
        if (r - cen) @ np.array([-.707, 0, .707]) < .30: continue
        e = T.find_nearest(Vector(p), 1.0)
        if e[0] is not None and not N[e[2]].startswith("CAISSON") and e[3] < m[0]: m = (e[3], str(N[e[2]]), (r - cen).round(2))
    return (*m, c)
for x0, a0 in ((21.5, -63.0), (21.75, -62.75), (22.3, -65), (22.3, -64), (22.2, -66), (21.5, -67.5), (20.5, -67.5), (17.5, -59.5), (18.5, -70.0), (16.25, -59.75)):
    b = None; ec = .5
    for k in range(260):
        x, a = (x0, a0) if b is None else (b[3][0], b[3][2]); x += rng.normal(0, ec); a += rng.normal(0, ec); ec = max(.02, ec * .985); r = eval_(x, a)
        if r is not None and (b is None or r[0] < b[0]): b = r
    if b: print("depart", x0, a0, "-> ecart %.3f %s en %s position %s" % (b[0], b[1], b[2], b[3].round(3)), flush=True)
