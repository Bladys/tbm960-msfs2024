p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("def _triangles(p):\n", '''def _defroisse(f, V, F, tours=12):
    """Defait les plis que laisse la reduction : les sommets des faces retournees vont vers le milieu de leurs voisins, sur la surface."""
    for k in range(tours):
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; G = np.cross(b - a, c - a); N = fd.gradient(f, fd._projette(f, (a + b + c) / 3, 1, .03), .003); m = (N * G).sum(1) < .35 * np.linalg.norm(G, axis=1)
        if k in (0, tours - 1) or not m.any(): print("      plis", k, int(m.sum()))
        if not m.any(): break
        S, n = np.zeros_like(V), np.zeros(len(V))
        for i, j in ((0, 1), (1, 2), (2, 0)): np.add.at(S, F[:, i], V[F[:, j]]); np.add.at(n, F[:, i], 1)
        q = np.unique(F[m]); V = V.copy(); V[q] = fd._projette(f, .5 * V[q] + .5 * S[q] / n[q, None], 3, .05)
    return V


def _triangles(p):
''')
r("v, t = _reduit(_aretes(g, v, t, pas) if nettes else v, t, n, soin, force); v, t = _taille", "v, t = _reduit(_aretes(g, v, t, pas) if nettes else v, t, n, soin, force); v = _defroisse(g, v, t); v, t = _taille")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
