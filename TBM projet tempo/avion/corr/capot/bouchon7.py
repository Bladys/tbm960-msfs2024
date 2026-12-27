import sys
A_ = sys.argv[sys.argv.index("--") + 1:]; src = open(A_[3], encoding="utf-8").read().split("# lieu de repos")[0]; exec(src)
tr_ = [tuple(int(i) for i in t) for t in tr]; cen = fin.mean(0)
def libre(c, P=fin): return not BVHTree.FromPolygons((P + c).tolist(), tr_).overlap(T)
# 1. repos : sur le caisson, bord releve appuye sur le tube de prelevement ou son collier
res = []
for x in np.arange(20.6, 22.6, .1):
    for a in np.arange(-66, -60.4, .1):
        e = T.ray_cast(Vector((x + .55, 4.0, a - .55)), Vector((0, -1, 0)), 4.0)
        if e[0] is None or N[e[2]] != "CAISSON_ISOLE": continue
        y = e[0][1] + .92; c = np.array([x, y, a])
        if not libre(c) or libre(np.array([x, y - .4, a])): continue
        lo, hi = y - .4, y
        for _ in range(7):
            m = (lo + hi) / 2
            if libre(np.array([x, m, a])): hi = m
            else: lo = m
        c = np.array([x, hi + .004, a]); q = [(T.find_nearest(Vector(p), .06), r - cen) for p, r in zip(fin + c, fin)]; q = [(str(N[e[2]]), r, e[3]) for e, r in q if e[0] is not None]; w = [r for n_, r, _ in q if n_ != "CAISSON_ISOLE" and r @ [-.707, 0, .707] > .35]
        if w: res.append((len(w), -min(e for n_, r, e in q if n_ != "CAISSON_ISOLE"), *c, sorted({n_ for n_, _, _ in q}), np.mean(w, 0).round(2)))
res.sort(key=lambda r: (-r[0], -r[1])); print(len(res), "reposes"); [print("  n %d ecart %.3f  x %.2f y %.3f a %.2f %s %s" % (r[0], -r[1], *r[2:5], r[5], r[6])) for r in res[:12]]
if not res: sys.exit()
cf = np.array(res[0][2:5]) if len(A_) < 5 else np.array([float(v) for v in A_[4].split(",")]); print("repos retenu", cf.round(3), "libre", libre(cf))
# 2. chemin
V1, V2 = np.array((.388, .739, -.388)), np.array((-1.23, .46, -.85)); l_ = AR.lisse; vis = (AR.VISSE, np.radians(AR.TOUR_BOUCHON)); D = np.array(AR.D_BOUCHON)
def rot(t):
    K_ = np.array(((0, -D[2], D[1]), (D[2], 0, -D[0]), (-D[1], D[0], 0))); return np.eye(3) + np.sin(t) * K_ + (1 - np.cos(t)) * K_ @ K_
rng = np.random.default_rng(3); best = (-9, None)
def chemin(p):
    v3, v4, w3, w4, w5 = p; v5 = cf - t0 - V1 - V2 - v3 - v4; return [(V1, (28, 40)), (V2, (34, 50)), (v3, w3), (v4, w4), (v5, w5)]
def pos(C, i): return t0 + sum(v * l_(*w, i) for v, w in C)
def note(C, pas=1.5, detail=False, seuil=0):
    m = 9; ou = None
    for i in np.arange(46, 100.01, pas):
        c = pos(C, i); d_ = np.linalg.norm(c - cf)
        if d_ < 1.0: break
        e = proche(S + c, min(m, 2.0)); e = (e[0] + max(0, 0) if d_ > 2.2 else e[0] + .35 * (2.2 - d_), e[1])
        if e[0] < m: m, ou = e[0], (round(float(i), 1), e[1], c.round(1).tolist())
        if m < seuil: break
    return m, ou
p0 = (np.array((.75, 6.5, .5)), np.array((20.0, -.5, -1.5)), (42, 64), (56, 80), (72, 99)); best = (*note(chemin(p0)), p0); print("depart", best[:2], flush=True); import time; h = time.time(); k = 0; ec = 1.0
while time.time() - h < 60:
    k += 1; p = best[2]; ec = max(.15, .997 * ec)
    q = (p[0] + rng.normal(0, .5 * ec, 3), p[1] + rng.normal(0, 2.0 * ec, 3), (42, int(np.clip(p[2][1] + rng.integers(-2, 3), 56, 72))), tuple(int(v) for v in np.clip(np.array(p[3]) + rng.integers(-2, 3, 2), 50, 90)), (int(np.clip(p[4][0] + rng.integers(-2, 3), 64, 84)), 99))
    if q[3][1] - q[3][0] < 18 or q[4][1] - q[4][0] < 18: continue
    m, ou = note(chemin(q), seuil=best[0])
    if m > best[0]: best = (m, ou, q)
print(k, "essais ; jeu", best[0], best[1]); C = chemin(best[2]); print([(tuple(np.round(v, 2).tolist()), w) for v, w in C])
