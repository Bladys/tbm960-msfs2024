# -*- coding: utf-8 -*-
"""Bride de l'amortisseur redessinee sur les photos de dessus et de face (coin avant rond, flanc droit en S, face avant qui se perd dans le bras), conge regulier sous le bord arriere des plateaux, bords courbes du dessus usine. maj36.py <sortie> : part de pieces_v31.py"""
import io, sys
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/pieces_v31.py"; S = sys.argv[1]; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


def bloc(a, b, neuf):
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60]); i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + neuf + s[j:]


bloc("def _bride(f):", "def _entaille(f):", '''def _arete(f, g, r):
    """Intersection a arete ronde exacte, quel que soit l'angle des deux faces (fonte.inter creuse quand elles sont presque paralleles)."""
    def h(P):
        a, b = f(P), g(P); t = np.maximum(a, b); m = np.nonzero((np.minimum(a, b) > -2 * r) & (abs(t) < .4))[0]
        if len(m): t[m] = -_conge(-a[m], -b[m], r, np.clip((fd.gradient(f, P[m], .003) * fd.gradient(g, P[m], .003)).sum(1), -.9, .999))
        return t
    return h


N_BRIDE = np.array([(-.2243, -.1426, .9640), (0, -.4226, .9063)])      # face avant de la bride, et sa bascule vers l'axe du bras


def _bride(f):
    """Bride triangulaire de l'amortisseur de shimmy, lue sur la photo de dessus et portee a la place que donne le contrat : coin avant droit rond, flanc droit en S ; la face avant bascule vers l'axe du bras et s'y perd, sans dessous visible [C]."""
    c = [(1.75, .60)] + _courbe([(2.40, .60), (2.53, .78), (2.69, 1.02), (2.84, 1.16), (3.06, 1.27)], 3) + [(3.533, 1.28)] + _courbe([(3.43, 1.88), (3.31, 1.99), (3.23, 2.17), (3.183, 2.33), (3.165, 2.55)], 3) + [(3.165, 3.6), (1.86, 3.6), (.84, 2.07), (1.12, 1.75), (1.6, 1.2)]
    avant = _arete(plan((2.86, K.Y_SOMMET, 2.90), N_BRIDE[0]), plan((0, Y0, Z0) + .80 * N_BRIDE[1], N_BRIDE[1]), 1.4)
    c = adouci([(z, x) for x, z in c], [.08 if q in ((3.533, 1.28), (3.43, 1.88)) else 0 for q in c]); b = _pres(inter(_arete(prisme(c, PXZ, 26.92, K.Y_SOMMET + .5, .05), avant, .33), plan((0, 27.95, 1.05), (0, -1, -.8)), r=.05), (.8, 26.9, .55), (3.6, K.Y_SOMMET + .1, 2.95))

    def h(P):
        d, e = f(P), b(P); t = np.minimum(d, e); m = np.nonzero((d < .42) & (e < .42) & (t > -.2))[0]
        if len(m): c = np.clip((fd.gradient(f, P[m], .003) * fd.gradient(b, P[m], .003)).sum(1), -.9, 1); t[m] = _conge(d[m], e[m], .22 + .9 * _s((c - .75) / .2)[0], c)      # plus large la ou la facette rase le bras
        return t
    return h


''')
# sous le bord arriere des plateaux : conge exact d'au moins .12, qui s'efface avec le debord
r("return _u2v(f(P), g(P), r + (np.minimum(b, r) - r) * m)", '''r = r + (np.minimum(np.maximum(b, .12 * (1 - k)), r) - r) * m; r = r + (np.minimum(r, .14) - r) * k * _s((x - .2) / .3)[0] * _s((z - .9) / .4)[0]; d, e = f(P), g(P); c = np.zeros(len(P)); i = np.nonzero((y > 27.5) & (d < r) & (e < r) & (np.minimum(d, e) > -.3))[0]
        if len(i): c[i] = np.clip((fd.gradient(f, P[i], .003) * fd.gradient(g, P[i], .003)).sum(1), 0, 1) * _s((y[i] - 27.5) / .3)[0]
        return _conge(d, e, r, c)''')
# le logement central de la bride est profond, comme sur la photo de dessus ; son bord reste a .50 pour porter le socle
r("cylindre((2.15, K.Y_SOMMET - .10, 1.95), (2.15, 30, 1.95), .50, 0)", "cylindre((2.15, K.Y_SOMMET - .70, 1.95), (2.15, 30, 1.95), .50, 0)")
r("cylindre((2.15, K.Y_SOMMET - .11, 1.95), (2.15, 30, 1.95), .515, 0)", "cylindre((2.15, K.Y_SOMMET - .71, 1.95), (2.15, 30, 1.95), .515, 0)")
r("((2.15, V - .12, 1.95), (2.15, V + .1, 1.95), .50, 26)", "((2.15, V - .72, 1.95), (2.15, V + .1, 1.95), .50, 26)")
# bords courbes du dessus usine
r("def fonderie(f, lo, hi, nom, triangles", '''def _bords(f, V, F, y, r, tol=.007):
    """Bords courbes d'une face usinee d'altitude y, a plus de r de l'axe : coupe chaque corde dont le milieu s'ecarte du vrai contour de plus que tol."""
    V = [np.array(v, float) for v in V]; F = [tuple(int(v) for v in t) for t in F]; n0 = len(F)
    for _ in range(3):
        haut = lambda t: all(abs(V[v][1] - y) < .004 for v in t); bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) for k in range(3)}; E = [e for e, i in bord.items() if haut(F[i]) and (e[1], e[0]) in bord and not haut(F[bord[e[1], e[0]]]) and min(math.hypot(V[v][0], V[v][2]) for v in e) > r]
        if not E: break
        M = np.array([(V[i] + V[j]) / 2 for i, j in E]); Q = M.copy(); Q[:, 1] = y - .02
        for _ in range(4): d = f(Q); g = fd.gradient(f, Q, .003); g[:, 1] = 0; q = (g * g).sum(1); Q -= g * (d / np.maximum(q, .3))[:, None]
        e = np.linalg.norm((Q - M)[:, [0, 2]], axis=1); lg = np.array([np.linalg.norm(V[i] - V[j]) for i, j in E]); Q[:, 1] = y; pris = set(); fait = 0
        for k in np.nonzero((e > tol) & (e < .25 * lg) & (lg > .08))[0]:
            i, j = E[k]; m, o = bord[i, j], bord[j, i]
            if m in pris or o in pris: continue
            a, b = (next(v for v in F[x] if v not in (i, j)) for x in (m, o)); n = len(V)
            if min(np.cross(Q[k] - V[i], V[a] - V[i])[1], np.cross(V[j] - Q[k], V[a] - V[j])[1]) < 1e-4: continue
            V.append(Q[k]); F[m], F[o] = (i, n, a), (n, i, b); F += [(n, j, a), (j, n, b)]; pris |= {m, o}; fait += 1
        if not fait: break
    print("   bords courbes : %d faces de plus" % (len(F) - n0), flush=True); return np.array(V), np.array(F, np.int64)


def _plats(f, V, F, n, tours=2):
    """Coupe les longues aretes la ou la surface cesse d'etre plane : une face plane s'arrete a la ligne ou son conge commence, au lieu de deborder dedans par un long triangle dont l'ombre dessine une fausse arete. n = faces a ajouter au plus."""
    V = [np.array(v, float) for v in V]; F = [tuple(int(v) for v in t) for t in F]; n0 = len(F)
    def normale(P): return fd.gradient(f, fd._projette(f, P, 1, .03), .003)
    for tour in range(tours):
        bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) for k in range(3)}; P = np.array(V); E = np.array([e for e in bord if (e[1], e[0]) in bord]); A, B = P[E[:, 0]], P[E[:, 1]]; lg = np.linalg.norm(B - A, axis=1); m = lg > .22; E, A, B, lg = E[m], A[m], B[m], lg[m]
        T = np.arange(1, 9) / 9; G = normale((A[:, None] + (B - A)[:, None] * T[:, None]).reshape(-1, 3)).reshape(-1, 8, 3); c = (G * G[:, :1]).sum(2); plat = np.cumprod(c > math.cos(math.radians(.8)), axis=1).sum(1); fin = np.degrees(np.arccos(np.clip(c[:, -1], -1, 1)))
        m = (plat >= 3) & (plat < 8) & (fin > 3) & (fin < 75); E, A, B, lg, G, plat, fin = E[m], A[m], B[m], lg[m], G[m], plat[m], fin[m]; a, b = T[plat - 1], T[np.minimum(plat, 7)]
        for _ in range(4): x = (a + b) / 2; ok = (normale(A + (B - A) * x[:, None]) * G[:, 0]).sum(1) > math.cos(math.radians(.8)); a, b = np.where(ok, x, a), np.where(ok, b, x)
        X = fd._projette(f, A + (B - A) * a[:, None], 2, .02); fait = 0; note = lg * a * np.minimum(fin, 15)
        for k in np.argsort(-note):
            i, j = (int(v) for v in E[k])
            if len(F) - n0 >= n * (tour + 1) / tours or note[k] < 1.2: break
            if (i, j) not in bord or (j, i) not in bord or lg[k] * (1 - a[k]) < .05: continue
            p, q = bord[i, j], bord[j, i]; u, v = (next(w for w in F[t] if w not in (i, j)) for t in (p, q)); d = (B[k] - A[k]) / lg[k]
            if min(np.linalg.norm(np.cross(V[w] - A[k], d)) for w in (u, v)) < .03: continue                 # aiguille : la couper n'arrange rien
            w = len(V); V.append(X[k]); F[p], F[q] = (i, w, u), (w, i, v); F += [(w, j, u), (j, w, v)]; fait += 1
            for t in (p, q, len(F) - 2, len(F) - 1):
                for z in range(3): bord[F[t][z], F[t][(z + 1) % 3]] = t
        if not fait: break
    print("   faces planes arretees a leur conge : %d faces de plus" % (len(F) - n0), flush=True); return np.array(V), np.array(F, np.int64)


def fonderie(f, lo, hi, nom, triangles''')
r("vif=.035, ronds=()):", "vif=.035, ronds=(), plat=None, plats=0):")
r("return _arrondit(*_repare(f_, *_reduit(f_, _aretes(f_, V, F, pas_), F, triangles)), ronds)", "V, F = _arrondit(*_repare(f_, *_reduit(f_, _aretes(f_, V, F, pas_), F, triangles)), ronds)\n        V, F = _plats(f_, V, F, plats) if plats else (V, F); return _bords(f_, V, F, *plat) if plat else (V, F)")
r("ronds=ronds())", "ronds=ronds(), plat=(K.Y_SOMMET, 2.02), plats=240)")
# normales : une grande face vraiment plane garde la sienne jusqu'aux coins, sinon un arrondi voisin y dessine une fausse arete
r("def fondues(o, angle=50.0, tours=2):", "def fondues(o, angle=50.0, tours=2, f=None):")
r("    for _ in range(tours):\n        S = N * w[:, None]", """    if champ:
        W = np.diag([IN, IN, IN, 1.0]) @ fd.VERS_BLENDER @ K.T2H; J = np.linalg.inv(W); X = T @ J[:3, :3].T + J[:3, 3]; m = X.mean(1)[:, None]; Q = np.concatenate([m, .3 * m + .7 * X], 1).reshape(-1, 3); q = (fd.gradient(champ, Q, .003) @ (W[:3, :3] / IN).T).reshape(-1, 4, 3)
        plan_ = np.nonzero(((q * g[:, None]).sum(2).min(1) > math.cos(math.radians(1.5))) & (h > .02 * IN) & (A > .015 * IN * IN))[0]; i = (3 * plan_[:, None] + np.arange(3)).ravel(); N[i] = np.repeat(g[plan_], 3, 0); w[i] *= 8; print("   %d faces planes" % len(plan_), flush=True)
    for _ in range(tours):
        S = N * w[:, None]""")
r("    me = o.data; m = len(me.loops); v = np.empty(m, np.int32); me.loops.foreach_get(\"vertex_index\", v)", "    champ = f; me = o.data; m = len(me.loops); v = np.empty(m, np.int32); me.loops.foreach_get(\"vertex_index\", v)")
r("return fondues(fonderie(champ_corps(), (-6.05, 14.1, -3.0), (6.05, 29.25, 3.95), \"CORPS_FUT\", 10700, zones=[(nu, \"alu_brut\")], ronds=ronds(), plat=(K.Y_SOMMET, 2.02), plats=240))",
  "f = champ_corps(); return fondues(fonderie(f, (-6.05, 14.1, -3.0), (6.05, 29.25, 3.95), \"CORPS_FUT\", 10700, zones=[(nu, \"alu_brut\")], ronds=ronds(), plat=(K.Y_SOMMET, 2.02), plats=240), f=f)")
io.open(S, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
