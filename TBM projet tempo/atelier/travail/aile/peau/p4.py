import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)
r("def refends(xs, f0, f1, face, trou=None, marge=.9, pas=2.2):", "def refends(xs, f0, f1, face, trous=(), marge=.9, pas=2.2):")
r("interrompues autour d'un trou (contour a plat)", "interrompues autour des trous (contours a plat)")
r("g = np.ones(200, bool) if trou is None else ~T.dedans(P, trou) & (T.distance(P, trou) > marge)", "g = np.ones(200, bool)\n        for t in trous: g &= ~T.dedans(P, t) & (T.distance(P, t) > marge)")
r('refends(X_REFENDS, av_b, G.LEVRE_B, "b", tr[0])', 'refends(X_REFENDS, av_b, G.LEVRE_B, "b", tr)')
open(f, "w", encoding="utf-8", newline="\n").write(s)
