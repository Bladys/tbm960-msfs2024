import sys, time
A_ = sys.argv[sys.argv.index("--") + 1:]; src = open(A_[3], encoding="utf-8").read().split("# lieu de repos")[0]; exec(src)
tr_ = [tuple(int(i) for i in t) for t in tr]; l_ = AR.lisse; rng = np.random.default_rng(7)
def libre(c): return not BVHTree.FromPolygons((fin + c).tolist(), tr_).overlap(T)
cf = np.array((21.378, 2.514, -62.838)); V1, V2 = np.array((.388, .739, -.388)), np.array((-1.23, .46, -.85))
def chemin(p):
    v3, B, Cc, w3, w4, w5, w6 = p; A = t0 + V1 + V2 + v3; return [(V1, (28, 40)), (V2, (34, 50)), (v3, w3), (B - A, w4), (Cc - B, w5), (cf - Cc, w6)]
def pos(C, i): return t0 + sum(v * l_(*w, i) for v, w in C)
def note(C, seuil=0):
    m = 9; ou = None
    for i in np.arange(46, 99, 1.0):
        c = pos(C, i); d_ = np.linalg.norm(c - cf); e = proche(S + c, min(m, 2.0)) if d_ > 2.5 else (9, ""); 
        if e[0] < m: m, ou = e[0], (round(float(i), 1), e[1], c.round(1).tolist())
        if m < seuil: return m, ou
    for i in np.arange(80, 99.9, .5):
        c = pos(C, i)
        if np.linalg.norm(c - cf) < 3.2 and not libre(c): return -float(np.linalg.norm(c - cf)), ("croise", float(i), c.round(2).tolist())
    return m, ou
p0 = (np.array((.66, 7.71, -.03)), np.array((26.0, 10.5, -66.0)), np.array((25.4, 3.0, -64.2)), (42, 56), (50, 74), (62, 88), (80, 99)); best = (*note(chemin(p0)), p0); print("depart", best[:2], flush=True); h = time.time(); ec = 1.0; k = 0
while time.time() - h < 40:
    k += 1; p = best[2]; ec = max(.12, .995 * ec); j = lambda w, a, b: (int(np.clip(w[0] + rng.integers(-2, 3), a, b)), int(np.clip(w[1] + rng.integers(-2, 3), a + 14, 99)))
    q = (p[0] + rng.normal(0, .3 * ec, 3), p[1] + rng.normal(0, 1.2 * ec, 3), p[2] + rng.normal(0, .6 * ec, 3), (42, int(np.clip(p[3][1] + rng.integers(-1, 2), 54, 62))), j(p[4], 48, 60), j(p[5], 58, 74), (int(np.clip(p[6][0] + rng.integers(-2, 3), 74, 86)), 99))
    if q[1][0] > 27 or q[2][0] > 27 or min(q[4][1] - q[4][0], q[5][1] - q[5][0]) < 16 or q[5][1] > 94: continue
    r = note(chemin(q), best[0])
    if r[0] > best[0]: best = (*r, q)
C = [(np.round(v, 3), w) for v, w in chemin(best[2])]; print(k, "essais, jeu", best[:2]); print("CHEMIN_BOUCHON =", [(tuple(v.tolist()), w) for v, w in C]); ko = [(float(i), proche(fin + pos(C, i))) for i in np.arange(50, 100.1, .5) if not libre(pos(C, i))]; print("croisements", ko[:5], "ecart final", proche(fin + pos(C, 100)), pos(C, 100).round(3))
print(" | ".join("%d %s %.2f" % (i, pos(C, i).round(1), proche(S + pos(C, i))[0]) for i in range(46, 101, 3)))
