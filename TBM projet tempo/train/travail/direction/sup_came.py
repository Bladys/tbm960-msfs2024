import io, contextlib, sys
from trace import *
with contextlib.redirect_stdout(io.StringIO()):
    import came_mesure as c1, came_mesure2 as c2
f = sys.argv[1] if len(sys.argv) > 1 else "came_reelle.npz"; L = charge(f, None); P = {}
G = np.array([(x, y) for x in range(60, 900, 120) for y in range(200, 480, 60)], float)
X = c1.f(G); P["steer1_01"] = (np.c_[X[:, 0], np.full(len(X), 30.22), X[:, 1]], G, (0, 1, .02), (0, 150, 950, 520))
X = c2.f(G); P["steer1_00"] = (np.c_[X[:, 0], np.full(len(X), 29.97), X[:, 1]], G, (0, -1, .02), (0, 150, 950, 520))
for n, (p3, p2, vue, cad) in P.items():
    q, e = cale(p3 - [0, 30, 0], p2, [depart(vue, 9.0, r) for r in (0, 90, 180, 270)]); M = [(a, V - [0, 30, 0], T, N, c) for a, V, T, N, c in L]
    print(n, "ecart de calage max %.1f px" % e.max(), "camera", np.round(centre(q), 1)); np.savez(D + "pose_%s.npz" % n, q=q); print(planche(n, M, q, "s_%s.jpg" % n, 1.0, cad))
