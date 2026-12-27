# corrections de geometrie et d'UV : atlas.py, pieces_capot.py
import io
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a)
        if n != 1: raise SystemExit("%s : %d fois : %s" % (f, n, a[:90]))
        t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print("ecrit", f, len(L))

rempl("atlas.py", [
# normales : la composante x n'est annulee que sur l'axe ; les deux nappes partagent leur normale au creux
('''        Lh = {s: float(self._long(PC.haut(s))[-1]) for s in r}; self.lmax = 0.0
        for rangs, courbe, dec in ((r, PC.haut, None), (ri, PC.bas, Lh)):
            C = [courbe(s) for s in rangs]; n = len(C[0]); L = [self._long(q) + (dec[s] if dec else 0.0) for s, q in zip(rangs, C)]; self.lmax = max(self.lmax, max(q[-1] for q in L))
            for c in (1, -1):
                b = len(self.V); P = np.array([[(c * x, y, A_S - s) for x, y in q] for s, q in zip(rangs, C)])
                # normales lissees sur la grille, symetriques par rapport au plan x = 0
                du = np.gradient(P, axis=1); dv = np.gradient(P, np.array(rangs), axis=0); nn = np.cross(dv, du) * c
                for j in (0, n - 1):
                    nn[:, j, 0] = 0
                l_ = np.linalg.norm(nn, axis=2, keepdims=True); nn = nn / np.maximum(l_, 1e-9); m = P - np.array([0, -6.0, 0]); m[..., 2] = 0
                nn = np.where((nn * m).sum(2, keepdims=True).mean() < 0, -nn, nn); self.V += P.reshape(-1, 3).tolist(); self.N += nn.reshape(-1, 3).tolist()
''',
'''        Lh = {s: float(self._long(PC.haut(s))[-1]) for s in r}; self.lmax = 0.0; creux = {}
        for rangs, courbe, dec in ((r, PC.haut, None), (ri, PC.bas, Lh)):
            C = [courbe(s) for s in rangs]; n = len(C[0]); L = [self._long(q) + (dec[s] if dec else 0.0) for s, q in zip(rangs, C)]; self.lmax = max(self.lmax, max(q[-1] for q in L))
            for c in (1, -1):
                b = len(self.V); P = np.array([[(c * x, y, A_S - s) for x, y in q] for s, q in zip(rangs, C)])
                # normales lissees sur la grille ; sur l'axe (x = 0), et la seulement, elles restent dans le plan de symetrie
                du = np.gradient(P, axis=1); dv = np.gradient(P, np.array(rangs), axis=0); nn = np.cross(dv, du) * c
                for j in (0, n - 1):
                    nn[np.abs(P[:, j, 0]) < 1e-6, j, 0] = 0
                l_ = np.linalg.norm(nn, axis=2, keepdims=True); nn = nn / np.maximum(l_, 1e-9); m = P - np.array([0, -6.0, 0]); m[..., 2] = 0
                nn = np.where((nn * m).sum(2, keepdims=True).mean() < 0, -nn, nn); j = 0 if dec else n - 1      # fond du creux : bout de la nappe du haut, debut de celle du bas
                for i, s in enumerate(rangs):
                    if abs(P[i, j, 0]) > 1e-6: creux.setdefault((c, s), []).append((b + i * n + j, P[i, j], nn[i, j]))
                self.V += P.reshape(-1, 3).tolist(); self.N += nn.reshape(-1, 3).tolist()
'''),
('''        self.V = np.array(self.V); self.N = np.array(self.N); self.arbre''',
'''        self.V = np.array(self.V); self.N = np.array(self.N)
        for q in creux.values():                          # les deux nappes se raccordent sans arete au fond du creux : une seule normale, la moyenne des deux
            if len(q) == 2 and np.linalg.norm(q[0][1] - q[1][1]) < 1e-3: self.N[[q[0][0], q[1][0]]] = norme(q[0][2] + q[1][2])
        self.arbre'''),
# faces cachees sous une autre peau : hors de la carte de la peau, sinon elles partagent ses pixels
('''    ppi = min((taille / 2 - marge) / R.lmax, (taille / 2 - 2 * marge) / 73.6); out = {}; pose = {}
    for o in objs:
        me = o.data; _prepare(me, 5)
        co = np''',
'''    ppi = min((taille / 2 - marge) / R.lmax, (taille / 2 - 2 * marge) / 73.6); out = {}; pose = {}; V, F = [], []
    for o in objs:
        _prepare(o.data, 5); b = len(V); V += [(v.co[0] / IN, v.co[2] / IN, -v.co[1] / IN) for v in o.data.vertices]; F += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
    tout = BVHTree.FromPolygons(V, F)

    def cache(P, c, lu):
        """Une face enfoncee, comme le plancher d'une ecope, passe-t-elle sous une autre peau ? Elle tomberait sur les memes pixels qu'elle."""
        return max(x[3] for x in lu) > .3 and any(tout.ray_cast(Vector(R.vers(q, c, k) + x[4] * .03), Vector(x[4]), 4.0)[0] is not None for k in (.02, .30) for q, x in zip(P, lu))
    for o in objs:
        me = o.data
        co = np'''),
('''(c[0] and any(x[2] != (1 if c[0] > 0 else -1) for x in lu)):
                continue
            reste[p.index] = False''',
'''(c[0] and any(x[2] != (1 if c[0] > 0 else -1) for x in lu)) or cache(P, c, lu):
                continue
            reste[p.index] = False'''),
('''    def vers(q, c, k=.02):
        """Point decale de k pouce au plus vers le centre de la face."""
        v = c - q; return q + v * min(.04, k / max(np.linalg.norm(v), 1e-9))''',
'''    def vers(q, c, k=.02):
        """Point decale de k pouce au plus vers le centre de la face."""
        v = c - q; return q + v * min(2 * k, k / max(np.linalg.norm(v), 1e-9))'''),
])
