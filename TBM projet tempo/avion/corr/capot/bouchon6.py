import sys
A_ = sys.argv[sys.argv.index("--") + 1:]; src = open(A_[3], encoding="utf-8").read().split("# lieu de repos")[0]; exec(src)
tr_ = [tuple(int(i) for i in t) for t in tr]; cen = fin.mean(0); print("centre du bouchon (barycentre)", cen.round(2))
def libre(c): return not BVHTree.FromPolygons((fin + c).tolist(), tr_).overlap(T)
res = []
for x in np.arange(11.5, 24, .25):
    for a in np.arange(-75, -59, .25):
        e = T.ray_cast(Vector((x + .55, 4.0, a - .55)), Vector((0, -1, 0)), 4.0)
        if e[0] is None or N[e[2]] != "CAISSON_ISOLE" or e[0][1] < 1.2: continue
        y = e[0][1] + .80 + .12; c = np.array([x, y, a])
        if not libre(c): continue
        lo, hi = y - .4, y
        if libre(np.array([x, lo, a])): continue
        for _ in range(6):
            m = (lo + hi) / 2
            if libre(np.array([x, m, a])): hi = m
            else: lo = m
        c = np.array([x, hi, a]); ct = {}
        for p, r in zip(fin + c, fin):
            q = T.find_nearest(Vector(p), .10)
            if q[0] is not None: ct.setdefault(str(N[q[2]]), []).append(r - cen)
        autres = {k: np.array(v) for k, v in ct.items() if k != "CAISSON_ISOLE"}
        if autres:
            for k, v in autres.items():
                m = v.mean(0); res.append((x, hi, a, k, len(v), m.round(2), float(m @ np.array([-.707, 0, .707]))))
print(len(res), "positions appuyees")
for r in sorted(res, key=lambda r: -r[6])[:45]: print("x %.2f y %.2f a %.2f %s n %d en %s cote releve %.2f" % r)
